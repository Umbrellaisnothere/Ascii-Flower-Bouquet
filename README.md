# Ascii Flower Bouquet

A spinning 3D flower bouquet that runs right in your terminal. This update keeps the original motion, tilt, camera, and wrapping from [Umbrellaisnothere/Ascii-Flower-Bouquet](https://github.com/Umbrellaisnothere/Ascii-Flower-Bouquet) (originally by [Alish Sharma](https://github.com/alishsharma17/Ascii-Flower-Bouquet-)) and changes the flowers and the band that holds them together.

The bouquet is made of three flower types, each in its own file:

- **Light green tulips**
- **Pink lilies**
- **White roses**
- **Yellow dandelions** 
- **purple orchids**
- **cherry blossoms**
- **red hibiscus**
- **orange dahlias**

They are combined into **11 selectable or cycling 12-flower bouquets**, each tied with an **ocean-blue ribbon band and bow** that rotates with the bouquet.

<p align="center">
  <img src="some_previews/bouquet_spin.gif" alt="Classic Trio bouquet spinning in the terminal" width="640">
</p>

<p align="center">
  <img src="some_previews/bouquet_1.png" alt="Classic Trio still: 4 light green tulips, 4 pink lilies, 4 white roses" width="640">
</p>

Spin speed (`0.6 rad/s`), camera distance (`4.0`), tilt (`0.30 rad`), shading ramps, paper wrap, baby's breath, sparkles, and floating hearts are unchanged from the original repository.

## Flowers used

Each flower is a standalone entity: you can run its file on its own, or combine them into a bouquet.

### Light green tulip — `tulip.py`

A cup-shaped tulip with **three pointed lips**, a pale throat in the notches between the lips, a darker green calyx at the base, and two upward-sweeping leaves on a single stem.

- **Color:** light spring / mint green (distinct from the darker leaf and stem greens)
- **Run it:** `python3 tulip.py`

<p align="center">
  <img src="some_previews/tulip.png" alt="Standalone light green tulip" width="420">
</p>

### Pink lily — `lily.py`

A six-petaled lily with **pointed, clearly separated petals**, a deep rose throat, golden stamens and anthers in the center, and a green calyx visible from the back.

- **Color:** vivid pink petals with a darker rose-magenta throat and gold stamens
- **Run it:** `python3 lily.py`

<p align="center">
  <img src="some_previews/lily.png" alt="Standalone pink lily" width="420">
</p>

### White rose — `rose.py`

A **layered spiral** rose with a ruffled five-lobed outer edge, cream-ivory bud heart, and green sepals at the base.

- **Color:** warm white / alabaster petals with a cream center
- **Run it:** `python3 rose.py`

<p align="center">
  <img src="some_previews/rose.png" alt="Standalone white rose" width="420">
</p>

### Yellow dandelion — `dandelion.py`
 
A dense head of **fine ray petals** in staggered layers with a jagged rim, a golden heart, and spiky green bracts visible from the back, on a long stem with toothed basal leaves.
 
- **Color:** sunny yellow through gold
- **Run it:** `python3 dandelion.py`
<p align="center">
  <img src="some_previews/dandelion.png" alt="Standalone yellow dandelion" width="420">
</p>

### Purple orchid — `orchid.py`
 
A moth-orchid with **two broad round petals**, three slim sepals (one on top, a pair pointing down), a dark magenta lip, and a pale column in the center.
 
- **Color:** orchid purple with a deep magenta lip
- **Run it:** `python3 orchid.py`
<p align="center">
  <img src="some_previews/orchid.png" alt="Standalone purple orchid" width="420">
</p>

### Cherry blossom — `cherry_blossom.py`
 
Five **rounded, notched petals** that meet in small V-gaps, deeper pink toward the center, with fine stamens tipped in red, on a brown twig with small leaves.
 
- **Color:** pale blush pink fading to white
- **Run it:** `python3 cherry_blossom.py`
<p align="center">
  <img src="some_previews/cherry_blossom.png" alt="Standalone cherry blossom" width="420">
</p>

### Red hibiscus — `hibiscus.py`
 
Five **broad, twisting, ruffle-edged petals** around a dark throat, with a long stamen column sweeping out of the center, pollen-dusted and tipped with a red stigma.
 
- **Color:** vivid red with a near-black throat and yellow pollen
- **Run it:** `python3 hibiscus.py`
<p align="center">
  <img src="some_previews/hibiscus.png" alt="Standalone red hibiscus" width="420">
</p>

### Orange dahlia — `dahlia.py`
 
**Concentric rings of pointed petals**, each ring interleaved with the one before it and shaded darker at its inner edge, around a golden heart.
 
- **Color:** sunset orange through gold
- **Run it:** `python3 dahlia.py`
<p align="center">
  <img src="some_previews/dahlia.png" alt="Standalone orange dahlia" width="420">
</p>

### Ocean-blue band and bow — `band.py`

A 3D ocean-blue **collar band** wrapped around the paper cone, with a center knot, sculpted bow loops, and two hanging tails. It is part of the bouquet, so it **rotates with the spin**. Flowers and stems stay above or below the band and do not pass through it.

- **Color:** deep navy through cerulean to sea-spray cyan
- **Run it:** `python3 band.py`

<p align="center">
  <img src="some_previews/band.png" alt="Standalone ocean-blue band and bow" width="420">
</p>

## The 11 bouquets

Each arrangement has **12 flowers**. Pick one with `--bouquet 1..11`, or cycle through all four with `--cycle`.

| # | Name | Mix | Preview |
| --- | --- | --- | --- |
| 1 | **Classic Trio** | 4 light green tulips, 4 pink lilies, 4 white roses | [bouquet_1.png](some_previews/bouquet_1.png) |
| 2 | **Spring Meadow** | 6 light green tulips, 3 pink lilies, 3 white roses | [bouquet_2.png](some_previews/bouquet_2.png) |
| 3 | **Blush & Ivory** | 6 pink lilies, 4 white roses, 2 light green tulips | [bouquet_3.png](some_previews/bouquet_3.png) |
| 4 | **Ivory Garden** | 6 white roses, 3 light green tulips, 3 pink lilies | [bouquet_4.png](some_previews/bouquet_4.png) |
| 5 | **Sakura Blush** | 5 cherry blossoms, 4 white roses, 3 light green tulips | [bouquet_5.png](some_previews/bouquet_5.png) |
| 6 | **Tropical Sunset** | 4 red hibiscus, 4 orange dahlias, 4 purple orchids | [bouquet_6.png](some_previews/bouquet_6.png) |
| 7 | **Sunny Meadow** | 5 yellow dandelions, 4 light green tulips, 3 cherry blossoms | [bouquet_7.png](some_previews/bouquet_7.png) |
| 8 | **Crimson Romance** | 5 red hibiscus, 4 white roses, 3 pink lilies | [bouquet_8.png](some_previews/bouquet_8.png) |
| 9 | **Orchid Elegance** | 5 purple orchids, 4 white roses, 3 pink lilies | [bouquet_9.png](some_previews/bouquet_9.png) |
| 10 | **Golden Hour** | 5 orange dahlias, 4 yellow dandelions, 3 white roses | [bouquet_10.png](some_previews/bouquet_10.png) |
| 11 | **Garden Party** | 2 each of cherry blossoms, hibiscus, dahlias and orchids; 1 each of dandelion, tulip, lily and rose | [bouquet_11.png](some_previews/bouquet_11.png) |

<p align="center">
  <img src="some_previews/bouquet_2.png" alt="Spring Meadow: 6 tulips, 3 lilies, 3 roses" width="320">
  <img src="some_previews/bouquet_3.png" alt="Blush and Ivory: 6 lilies, 4 roses, 2 tulips" width="320">
  <img src="some_previews/bouquet_4.png" alt="Ivory Garden: 6 roses, 3 tulips, 3 lilies" width="320">
</p>

The layouts and render engine live in `bouquets.py` and `engine.py`. `bouquet3d.py` is the main CLI.

## View in a browser

Open `index.html` locally to view the bouquet gallery. It uses responsive previews, 20 FPS spinning animations, and play/pause controls. It respects reduced-motion and data-saver preferences by starting with a still image. Click the image for fullscreen (close with × or Escape); use the PNG/GIF links beside the close button to save the still image or animated version. It needs no build step.

To deploy it on Vercel, import this repository and deploy it as a static site using the repository root. No framework or build command is required.

## Run it

You only need **Python 3**. No packages are required to run anything in the terminal.

```bash
# Bouquet 1 (Classic Trio)
python3 bouquet3d.py

# Choose a specific bouquet (1..4)
python3 bouquet3d.py --bouquet 2

# Cycle through all 4 bouquets automatically
python3 bouquet3d.py --cycle

# Run each flower, or the band, on its own
python3 tulip.py
python3 lily.py
python3 rose.py
python3 band.py
python3 dandelion.py
python3 orchid.py
python3 cherry_blossom.py
python3 hibiscus.py
python3 dahlia.py
```

Press `Ctrl+C` to stop.

### Optional flags

- `--frames N`: render `N` plain-text frames and exit
- `--save-frames DIR`: save plain-text frames to `DIR`
- `--cols N --rows N`: override terminal dimensions
- `--speed RAD`: override spin speed (default `0.6`)
- `--message TEXT`: customize the message under the bouquet
- `--preview` / `--all-previews`: write PNG and spinning GIF previews to `previews/` (requires [Pillow](https://pypi.org/project/pillow/), used only for image export)

## Tips

- Make the terminal window roomy, or zoom out slightly (`Ctrl -` / `Cmd -`), so the petals stay readable.
- Use a terminal that supports 256 colors (macOS Terminal, iTerm2, Windows Terminal, VS Code, or most Linux terminals).

## License & credit

MIT License — NOTICE `Umbrellaisnothere/Ascii-Flower-Bouquet`). See `LICENSE`. 

<3