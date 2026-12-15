"""Real-browser checks of the gallery and the wallpaper maker on many screens.

These start a small web server, open the page in Chromium at phone, tablet,
laptop, desktop and ultrawide sizes, and check that the page loads without
errors, never scrolls sideways, plays its video smoothly, and produces
wallpapers of the right size that loop without a jump.

They are skipped when Playwright or Chromium is not installed:
    pip install playwright && playwright install chromium
"""

import functools
import http.server
import re
import shutil
import subprocess
import threading
from pathlib import Path

import pytest

pytest.importorskip("playwright.sync_api")
np = pytest.importorskip("numpy")
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

IPHONE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
             "AppleWebKit/605.1.15 Mobile/15E148")
ANDROID_UA = "Mozilla/5.0 (Linux; Android 14; Pixel 8) Mobile"

# name: (css width, css height, device pixel ratio, touch/phone-like, user agent)
DEVICES = {
    "small-phone-320": (320, 568, 2, True, ANDROID_UA),
    "iphone-se": (375, 667, 2, True, IPHONE_UA),
    "iphone-15": (393, 852, 3, True, IPHONE_UA),
    "pixel-8": (412, 915, 2.625, True, ANDROID_UA),
    "folded-phone": (280, 653, 3, True, ANDROID_UA),
    "phone-landscape": (844, 390, 3, True, ANDROID_UA),
    "tablet-portrait": (820, 1180, 2, True, ANDROID_UA),
    "tablet-landscape": (1180, 820, 2, True, ANDROID_UA),
    "laptop-1366": (1366, 768, 1, False, None),
    "desktop-1080p": (1920, 1080, 1, False, None),
    "retina-laptop": (1440, 900, 2, False, None),
    "ultrawide": (3440, 1440, 1, False, None),
}
SAMPLE = ["small-phone-320", "iphone-15", "pixel-8", "tablet-portrait", "retina-laptop", "ultrawide"]
LOOP_SECONDS = 6.283185307179586 / 0.6


@pytest.fixture(scope="session")
def site():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *args: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/index.html"
    server.shutdown()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        except Exception as error:  # Chromium not installed
            pytest.skip(f"Chromium unavailable: {error}")
        yield b
        b.close()


def open_page(browser, site, name, init_script=None, **extra):
    width, height, dpr, touch, ua = DEVICES[name]
    options = dict(
        viewport={"width": width, "height": height}, screen={"width": width, "height": height},
        device_scale_factor=dpr, has_touch=touch, is_mobile=touch, accept_downloads=True,
    )
    if ua:
        options["user_agent"] = ua
    options.update(extra)
    context = browser.new_context(**options)
    if init_script:
        context.add_init_script(init_script)
    page = context.new_page()
    problems = []
    page.on("console", lambda m: problems.append(f"console: {m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: problems.append(f"page error: {e}"))
    # A video the page stops loading on purpose (for example when you switch
    # bouquets) is reported as aborted; that is not a failure.
    page.on("requestfailed", lambda r: None if "ERR_ABORTED" in (r.failure or "")
            else problems.append(f"request failed: {r.url} {r.failure}"))
    page.on("response", lambda r: problems.append(f"HTTP {r.status}: {r.url}") if r.status >= 400 else None)
    page.goto(site)
    page.wait_for_selector("#picker button", state="attached")
    page.wait_for_timeout(500)
    return context, page, problems


@pytest.mark.parametrize("name", DEVICES)
def test_page_loads_cleanly_and_fits_the_screen(browser, site, name):
    context, page, problems = open_page(browser, site, name)
    try:
        assert problems == []
        assert page.evaluate("document.documentElement.scrollWidth - innerWidth") <= 0, "sideways scroll"
        assert page.locator("#picker button").count() == 11
        if DEVICES[name][3]:  # touch screens: every button big enough to tap
            for selector in ("#prev-button", "#next-button", "#wallpaper-home", "#dev-toggle"):
                box = page.locator(selector).bounding_box()
                assert box and box["width"] >= 44 and box["height"] >= 44, (selector, box)
    finally:
        context.close()


@pytest.mark.parametrize("name", SAMPLE)
def test_gallery_video_plays_smoothly(browser, site, name):
    """Frames must keep arriving: no long freezes and few dropped frames."""
    context, page, problems = open_page(browser, site, name)
    try:
        page.wait_for_function(
            "() => { const v = document.querySelector('.stage-media video'); return v && v.readyState >= 3 && !v.paused; }",
            timeout=15000,
        )
        stats = page.evaluate("""() => new Promise((resolve) => {
          const v = document.querySelector('.stage-media video');
          const times = [];
          let last = performance.now();
          const gaps = [];
          const start = v.currentTime;
          function onFrame(now) {
            times.push(now);
            if (times.length > 1) gaps.push(now - times[times.length - 2]);
            if (now - times[0] < 3000) v.requestVideoFrameCallback(onFrame); else {
              const q = v.getVideoPlaybackQuality();
              resolve({frames: times.length, maxGap: Math.max(...gaps), dropped: q.droppedVideoFrames,
                       total: q.totalVideoFrames, advanced: v.currentTime - start});
            }
          }
          v.requestVideoFrameCallback(onFrame);
        })""")
        assert stats["frames"] >= 20, stats          # about 3 s of video
        assert stats["maxGap"] < 400, stats          # no freeze longer than 0.4 s
        assert stats["dropped"] <= max(3, 0.1 * stats["total"]), stats
        assert problems == []
    finally:
        context.close()


def dense_box(img):
    """Where the bouquet is: rows and columns with plenty of non-background pixels."""
    a = np.asarray(img.convert("RGB")).astype(int)
    h, w, _ = a.shape
    mask = np.abs(a - [26, 28, 35]).sum(2) > 40
    xs = np.where(mask.sum(0) >= h * 0.02)[0]
    ys = np.where(mask.sum(1) >= w * 0.02)[0]
    return w, h, xs[0], ys[0], xs[-1], ys[-1]


@pytest.mark.parametrize("name", DEVICES)
def test_still_wallpaper_matches_screen_and_fills_it(browser, site, name):
    context, page, problems = open_page(browser, site, name)
    try:
        page.evaluate("navigator.canShare = undefined")  # take the download path
        label = page.locator("#wallpaper-size").inner_text()
        w, h = map(int, re.search(r"(\d+) × (\d+)", label).groups())
        width, height, dpr, touch, _ua = DEVICES[name]
        if touch and min(width, height) < 600:   # phones always get the tall shape
            width, height = min(width, height), max(width, height)
        assert abs(w - round(width * dpr)) <= 3 and abs(h - round(height * dpr)) <= 3, label
        with page.expect_download() as info:
            page.click("#wallpaper-home")
        img = Image.open(info.value.path())
        assert img.size == (w, h)
        iw, ih, x0, y0, x1, y1 = dense_box(img)
        assert x0 >= iw * 0.01 and y0 >= ih * 0.01 and x1 <= iw * 0.99 and y1 <= ih * 0.99, "bouquet is cut off"
        assert max((x1 - x0) / iw, (y1 - y0) / ih) >= 0.75, "bouquet is too small for the screen"
        assert problems == []
    finally:
        context.close()


def decode_frames(path):
    # passthrough keeps every frame as recorded. Browser WebM files have a
    # 1000 fps clock, and ffmpeg would otherwise repeat frames to fill it.
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-fps_mode", "passthrough", "-vf", "scale=240:-2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True,
    ).stdout
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True,
    ).stdout.strip().split(",")
    w, h = int(probe[0]), int(probe[1])
    # ffmpeg scaled to width 240; recompute the height it used
    sh = round(h * 240 / w / 2) * 2
    return np.frombuffer(out, dtype=np.uint8).reshape(-1, sh, 240, 3).astype(int)


def video_duration(path):
    """Length in seconds. Browser-recorded WebM files carry no duration in their
    header, so fall back to the time stamp of the last frame."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True).stdout.split()
    first_fields = (line.split(",")[0] for line in out)   # ffprobe may add extra columns
    times = sorted(float(x) for x in first_fields if re.fullmatch(r"[0-9.]+", x))
    step = (times[-1] - times[0]) / max(1, len(times) - 1)
    return times[-1] + step


def seam_ratio(frames):
    """How big the jump from the last frame to the first is, compared with the
    normal change between neighbouring frames. About 1 means a clean loop."""
    d = lambda a, b: (np.abs(a - b).sum(2) > 40).sum()
    steps = [d(frames[i], frames[i + 1]) for i in range(len(frames) - 1)]
    return d(frames[-1], frames[0]) / max(1, np.median(steps))


needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")


NO_MP4 = "MediaRecorder.isTypeSupported = (t) => t.startsWith('video/webm');"


@needs_ffmpeg
@pytest.mark.parametrize("name, webm_only", [
    ("iphone-15", False), ("pixel-8", False), ("retina-laptop", False),
    ("pixel-8", True),  # browsers that cannot record MP4 fall back to WebM
])
def test_recorded_moving_wallpaper_is_exact_size_and_loops(browser, site, name, webm_only, tmp_path):
    context, page, problems = open_page(browser, site, name, init_script=NO_MP4 if webm_only else None)
    try:
        if "iPhone" in (DEVICES[name][4] or ""):
            pytest.skip("iPhone gets stills only")
        if webm_only:
            assert page.locator("#wallpaper-moving").is_visible()
        with page.expect_download(timeout=60000) as info:
            page.click("#wallpaper-moving")
        path = tmp_path / info.value.suggested_filename
        info.value.save_as(path)
        w, h = map(int, re.search(r"(\d+) × (\d+)", page.locator("#wallpaper-size").inner_text()).groups())
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
             "-show_entries", "stream=width,height,nb_read_packets:format=duration",
             "-of", "default=nw=1", str(path)], capture_output=True, text=True, check=True).stdout
        values = dict(line.split("=") for line in probe.split())
        # Up to about 2560x1440 the video is the exact screen size; bigger screens
        # get the same shape at that cap (the system scales a video to fit anyway).
        k = min(1.0, (4100000 / (w * h)) ** 0.5)
        assert abs(int(values["width"]) - round(w * k)) <= 2 and abs(int(values["height"]) - round(h * k)) <= 2, probe
        duration = video_duration(path)
        assert abs(duration - LOOP_SECONDS) < 0.6, f"video lasts {duration}s, one turn is {LOOP_SECONDS:.1f}s"
        assert int(values["nb_read_packets"]) >= 130, "too few frames: choppy"
        frames = decode_frames(path)
        assert seam_ratio(frames) < 2.5, "visible jump when the video repeats"
        assert problems == []
    finally:
        context.close()


@needs_ffmpeg
@pytest.mark.parametrize("shape", ["1920x1080", "1080x2340"])
def test_shipped_wallpaper_videos_loop_without_a_jump(shape):
    folder = ROOT / "some_previews" / "wallpapers"
    for bouquet in (1, 6, 11):
        path = folder / f"bouquet_{bouquet}_{shape}.webm"
        frames = decode_frames(path)
        assert 150 <= len(frames) <= 165, (path.name, len(frames))
        assert seam_ratio(frames) < 2.0, path.name
