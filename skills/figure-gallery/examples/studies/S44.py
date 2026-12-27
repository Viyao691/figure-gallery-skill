"""S44 · 速度变化分布与显著区域
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13440412/figure/F5/

python S44.py --write-example demo.json
python S44.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


ID = 'S44'
SEED = 1044
PALETTE = ['#5B8496', '#270001', '#770002', '#FC1501']
SIZE = (6.9, 4.294)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'hist', (0.071014, 0.604789, 0.24058, 0.332338)),
    ('b', 'hist', (0.404348, 0.604789, 0.24058, 0.332338)),
    ('c', 'hist', (0.737681, 0.604789, 0.24058, 0.332338)),
    ('d', 'darkfield', (0.071014, 0.151362, 0.24058, 0.285765)),
    ('e', 'darkfield', (0.404348, 0.151362, 0.24058, 0.285765)),
    ('f', 'darkfield', (0.737681, 0.151362, 0.24058, 0.285765)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def legend(ax, columns=2):
    if small(ax):
        return
    handles, labels = ax.get_legend_handles_labels()
    if handles and len(handles) <= 6:
        ax.legend(loc="best", ncol=columns, fontsize=5.8, handlelength=1.3,
                  borderaxespad=.3, labelspacing=.3, columnspacing=.8, handletextpad=.45)


def density(values, xs):
    y = np.asarray(values, float)
    spread = np.std(y)
    h = max(spread * len(y) ** (-.2), np.ptp(xs) / 100, 1e-9)
    counts, edges = np.histogram(y, bins=min(len(y), 250), density=False)
    centres = (edges[:-1] + edges[1:]) / 2
    return np.exp(-.5 * ((xs[:, None] - centres) / h) ** 2) @ counts / (len(y) * h * np.sqrt(2*np.pi))


def make_example():
    """仅示例模式调用。所有数据均为演示值。"""
    rng = np.random.default_rng(SEED)
    doc = {"_demo": True}
    for i, (key, kind, rect) in enumerate(PANELS):
        doc[key] = HANDLERS[kind][0](kind, rng, i)
    return doc


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def render(spec, root=Path(".")):
    """传入各面板的真实数据。缺少数据时报错，避免混入随机值。"""
    if type(spec.get("_demo")) is not bool:
        raise ValueError("请保留 _demo 布尔标记。示例数据用 true，确认替换全部数据后用 false")
    demo = spec["_demo"]
    expected = {key for key, _, _ in PANELS}
    missing = expected - spec.keys()
    if missing:
        raise ValueError("缺少面板 " + ", ".join(sorted(missing)))
    with rc_context(STYLE):
        fig = Figure(figsize=SIZE, facecolor=PAPER)
        for i, (key, kind, rect) in enumerate(PANELS):
            data = spec[key]
            mode = PROJECTION.get(kind)
            ax = fig.add_axes(rect, projection=mode)
            narrow = small(ax)
            fs = data.get("font", 5.6 if narrow else 7.1)
            if mode is None:
                ax.spines[["top", "right"]].set_visible(False)
                ax.xaxis.set_major_locator(MaxNLocator(4 if narrow else 6))
                ax.yaxis.set_major_locator(MaxNLocator(3 if rect[3]*SIZE[1]<1.6 else 5))
            ax.tick_params(labelsize=fs, pad=1.8)
            ax.set_axisbelow(True)
            if kind in IMAGE_PANELS:
                data = dict(data, _root=root, _demo=demo)
            HANDLERS[kind][1](ax, data, kind)
            if data.get("title") and kind!="leadbox":
                ax.set_title(data["title"], fontsize=data.get("title_size",fs+1), weight=data.get("weight","medium"), pad=4)
            if data.get("xlabel"):
                ax.set_xlabel(data["xlabel"], fontsize=fs, labelpad=2)
            if data.get("ylabel"):
                ax.set_ylabel(data["ylabel"], fontsize=fs, labelpad=2)
            for name in ("xlim", "ylim"):
                if name in data:
                    ax.set(**{name: data[name]})
            if MARKS is not None:
                if MARKS[i]:
                    x,y = MARKS[i]
                    tag=data.get("panel_label",key)
                    fig.text(x,1-y,tag.upper() if ID.startswith("S") or ID in ("N58","N59") else tag,
                             fontsize=data.get("letter_size",10),weight="bold",va="top",color="#161616")
            elif len(PANELS) > 1:
                x, y, w, h = rect
                fig.text(max(.006,x - .29/SIZE[0]), min(1-.19/SIZE[1],y + h + .055/SIZE[1]),
                         key.upper() if ID.startswith("S") else key,
                         fontsize=7.8 if narrow else 9, weight="bold", va="bottom")
        if demo:
            fig.text(.99, .04/SIZE[1], f"{ID}   /   DEMO DATA   ·   STYLE STUDY", ha="right",
                     va="bottom", color="#63768a", fontsize=6.5)
        return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write-example", type=Path, help="写出可编辑的 JSON 示例后退出")
    parser.add_argument("--data", type=Path, help="按示例结构替换数据，确认全部换好后将 _demo 设为 false")
    parser.add_argument("--out", type=Path, default=Path("figures"), help="输出目录")
    parser.add_argument("--format", choices=("svg", "pdf", "png"), nargs="+", default=["svg", "pdf"])
    args = parser.parse_args()
    if args.write_example:
        with args.write_example.open("x", encoding="utf-8") as handle:
            json.dump(make_example(), handle, ensure_ascii=False, default=normalise, indent=2)
        return
    spec = json.loads(args.data.read_text("utf-8-sig")) if args.data else make_example()
    root = args.data.parent if args.data else Path(".")
    args.out.mkdir(parents=True, exist_ok=True)
    stem = ID + ("_demo" if spec.get("_demo", False) else "")
    with rc_context(STYLE):
        fig = render(spec, root)
        for extension in args.format:
            target = args.out / (stem + "." + extension)
            meta = {"Creator": None, "Date": None} if extension == "svg" else (
                {"Creator": None, "Producer": None, "CreationDate": None} if extension == "pdf" else {"Software": None})
            fig.savefig(target, dpi=300, metadata=meta)
            print(target)


def sample_density(kind, rng, i):
    count = {'ridge': 8, 'marginal': 2, 'profile': 2}.get(kind, 3)
    if kind == 'ridge' and False:
        count = 3
    return dict(series=[dict(name='Sample', values=rng.normal(0.52, 0.173, 960))], tint=i)
    if kind == 'profile':
        return dict(y=np.linspace(-80, 80, 81), series=[dict(name=n, x=np.cumsum(rng.normal(0, 0.2, 81))) for n in names(count)])
    return dict(series=[dict(name=n, values=rng.normal(0.5 + 0.16 * j, 0.23 + 0.03 * np.cos(j + i), 120)) for j, n in enumerate(names(count))])


def plot_density(ax, d, kind):
    if kind == 'profile':
        for j, s in enumerate(d['series']):
            c = color(j)
            if j and False:
                break
            ax.plot(s['x'], d['y'], color=c, lw=1)
        ax.grid(axis='y', lw=0.45, color=GRID)
        return
    all_y = np.concatenate([s['values'] for s in d['series']])
    pad = np.ptp(all_y) * 0.08
    grid = np.linspace(all_y.min() - pad, all_y.max() + pad, 150)
    for j, s in enumerate(d['series']):
        c = color(j)
        if kind == 'hist':
            c = '#3a799a'
            ax.hist(s['values'], bins=51, color=c, ec=PAPER, lw=0.12, alpha=0.9)
            ax.axvline(np.median(s['values']), c='#ce7d2c', ls='--')
            continue
        if kind == 'hist':
            ax.hist(s['values'], bins=grid[::6], color=c, density=True, alpha=0.55, label=s['name'])
            continue
        height = density(s['values'], grid)
        if kind == 'marginal':
            ax.fill_betweenx(grid, 0, height, fc=c, alpha=0.42)
            ax.plot(height, grid, lw=0.85, c=c)
        elif kind == 'ridge':
            height = height / height.max() * 1.65
            c = blend(color(0), color(1), j / max(1, len(d['series']) - 1))
            z = len(d['series']) - j
            muted = False
            ax.fill_between(grid, j, j + height, fc=c, alpha=0.22 if muted else 0.88, lw=0, zorder=z)
            ax.plot(grid, j + height, lw=0.82, c=c if muted else PAPER, zorder=z + 0.1)
        else:
            ax.fill_between(grid, 0, height, fc=c, alpha=0.3, lw=0)
            ax.plot(grid, height, lw=1, c=c, label=s['name'])
    if kind == 'ridge':
        ax.set_yticks(range(len(d['series'])), [s['name'] for s in d['series']])
        ax.spines['left'].set_visible(False)
    if kind == 'density':
        legend(ax)


def sample_field(kind, rng, i):
    if kind == 'points3d':
        points = rng.normal(size=(58, 3))
        return dict(points=points, selected=[3, 10])
    if kind in ('field', 'lens', 'darkfield'):
        a, b = np.meshgrid(np.linspace(0, 1, 66), np.linspace(0, 1, 57))
        z = 0.38 * np.cos(11 * a - 7 * b + 0.5 * i) + 0.4 * np.sin(9 * b + 4 * a) + 0.18 * np.cos(19 * b - 13 * a + 2 * i) + rng.normal(0, 0.091, a.shape)
        z = np.exp(-(((a - 0.22) / 0.17) ** 2 + ((b - 0.39) / 0.09) ** 2)) + np.exp(-(((a - 0.59) / 0.09) ** 2 + ((b - 0.1) / 0.17) ** 2)) + 0.055 * z
        return dict(x=a[0], y=b[:, 0], z=z, tint=i)
    x = np.linspace(-3, 3, 36)
    y = np.linspace(-2.6, 2.6, 30)
    a, b = np.meshgrid(x, y)
    z = np.cos(0.92 * a + 0.3 * b + i) * np.sin(1.1 * b + i * 0.17) + 0.2 * np.cos(3 * a + b)
    if kind in ('darkfield', 'lens'):
        z = np.exp(-((a + 1.4) ** 2 + 2 * (b + 0.7) ** 2)) + 0.65 * np.exp(-((a - 1.1) ** 2 + (b - 1) ** 2))
    d = dict(x=x, y=y, z=z)
    if kind == 'feasible':
        d.update(boundary=0.2)
    return d


def plot_field(ax, d, kind):
    if kind == 'points3d':
        x, y, z = np.asarray(d['points']).T
        ax.scatter(x, y, z, s=19, fc=color(0), ec=INK, lw=0.7)
        take = d['selected']
        ax.scatter(x[take], y[take], z[take], color=color(1), s=34)
    else:
        a, b = np.meshgrid(d['x'], d['y'])
        z = np.asarray(d['z'], float)
        cmap = scale(z.min() < 0 < z.max(), kind in ('darkfield', 'lens'))
        if kind == 'surface':
            ax.plot_surface(a, b, z, cmap=cmap, linewidth=0.15, edgecolor=blend(INK), antialiased=True)
        elif kind == 'water3d':
            for j in range(0, len(z), 3):
                ax.plot(a[j], b[j], z[j], color=blend(color(0), color(1), j / len(z)), lw=1.3)
                ax.plot(a[j], b[j], np.full(z.shape[1], z.min()), color=GRID, lw=0.4)
        elif kind in ('contour', 'feasible'):
            ax.contourf(a, b, z, levels=12, cmap=cmap)
            cs = ax.contour(a, b, z, levels=5, colors=INK, linewidths=0.42)
            if not small(ax):
                ax.clabel(cs, fontsize=5.5, fmt='%g')
            if kind == 'feasible':
                ax.contour(a, b, z, levels=[d['boundary']], colors=[color(2)], linewidths=1.9)
        else:
            if 'tint' in d:
                cmap = 'hot'
            art = ax.pcolormesh(a, b, z, cmap=cmap, shading='auto')
            if kind == 'lens':
                patch = patches.Circle((0.5, 0.5), 0.485, transform=ax.transAxes, fc='none', ec=INK, lw=0.8)
                ax.add_patch(patch)
                art.set_clip_path(patch)
                ax.set_box_aspect(1)
                ax.set_axis_off()
    if kind in ('water3d', 'surface', 'points3d'):
        ax.view_init(elev=26, azim=-55)
        ax.tick_params(pad=-2, labelsize=5.3)
        ax.set_box_aspect((1.25, 1, 0.68))


HANDLERS = {
    'darkfield': (sample_field, plot_field),
    'hist': (sample_density, plot_density),
}


if __name__ == "__main__":
    main()
