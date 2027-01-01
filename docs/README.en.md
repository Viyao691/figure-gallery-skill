# Figure Gallery

[中文](../README.md) · [Browse figures](https://gallery.viyao.cn/#repro) · [Source index](../repro/INDEX.md) · [Download ZIP](https://github.com/Viyao691/figure-gallery-skill/releases/download/repro-v4.0.0/figure-gallery-repro-v4-public.zip)

Explore **516 Python examples** for scientific visualization and mathematical modeling. Each example includes two Chinese prompts, one for the data and computations and one for the visual design.

| [City distributions](../repro/files/N47/) | [Response surface](../repro/files/M09116/) | [Passing networks](../repro/files/N58/) |
| :---: | :---: | :---: |
| ![Map and raincloud plots](N47.png) | ![Filled contours](M09116.png) | ![Networks and adjacency matrix](N58.png) |

## Draw your first figure

Use Python 3.11 or later in the extracted ZIP or the repository’s [`repro/`](../repro/) directory.

```sh
python -m pip install -r requirements.txt
python run.py M09116 --save-input demo.json
```

Open `figures/M09116/` for the SVG, PDF and 300 dpi PNG. Change `threshold` in `demo.json` from `0.78` to `0.6`, then run `python run.py M09116 --data demo.json --out redraw` to see the dashed contour move.

Of the 516 examples, 459 generate their own demo inputs. Another 55 require competition attachments and two require values read from the reference figures. See the [input guide](../repro/README.md) and [source notes](../NOTICE.md). The examples illustrate plotting methods. Synthetic values do not reproduce published findings.

## Local tools

The [Codex skill](../skills/figure-gallery/) includes 617 examples. From the repository root, run `python skills/figure-gallery/scripts/gallery.py serve` to search offline, compare up to four figures and export their source files with a design brief. The interface and prompts are in Chinese.

[Offline website (v3)](../web/) · [Local guide](local.md) · [MIT license](../LICENSE)
