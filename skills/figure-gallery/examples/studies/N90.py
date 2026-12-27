"""N90 · 天气场连续快照与局部放大
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-07744-y/figures/3

python N90.py --write-example demo.json
python N90.py --data demo.json --out result --format svg pdf png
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


ID = 'N90'
SEED = 90
PALETTE = ['#37A8AC', '#3B5799', '#342447', '#97B6E1']
SIZE = (10.0, 5.7602)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'darkfield', (0.027, 0.74, 0.186, 0.21)),
    ('b', 'darkfield', (0.218, 0.74, 0.186, 0.21)),
    ('c', 'darkfield', (0.409, 0.74, 0.186, 0.21)),
    ('d', 'darkfield', (0.6, 0.74, 0.186, 0.21)),
    ('e', 'darkfield', (0.791, 0.74, 0.186, 0.21)),
    ('f', 'darkfield', (0.027, 0.511, 0.186, 0.21)),
    ('g', 'darkfield', (0.218, 0.511, 0.186, 0.21)),
    ('h', 'darkfield', (0.409, 0.511, 0.186, 0.21)),
    ('i', 'darkfield', (0.6, 0.511, 0.186, 0.21)),
    ('j', 'darkfield', (0.791, 0.511, 0.186, 0.21)),
    ('k', 'field', (0.027, 0.282, 0.186, 0.21)),
    ('l', 'field', (0.218, 0.282, 0.186, 0.21)),
    ('m', 'field', (0.409, 0.282, 0.186, 0.21)),
    ('n', 'field', (0.6, 0.282, 0.186, 0.21)),
    ('o', 'field', (0.791, 0.282, 0.186, 0.21)),
    ('p', 'field', (0.027, 0.053, 0.186, 0.21)),
    ('q', 'field', (0.218, 0.053, 0.186, 0.21)),
    ('r', 'field', (0.409, 0.053, 0.186, 0.21)),
    ('s', 'field', (0.6, 0.053, 0.186, 0.21)),
    ('t', 'field', (0.791, 0.053, 0.186, 0.21)),
]
MARKS = [[], [], [], [], [], [], [], [], [], [], [], [], [], [], [], [], [], [], [], []]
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


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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


def sample_field(kind, rng, i):
    if kind == 'points3d':
        points = rng.normal(size=(58, 3))
        return dict(points=points, selected=[3, 10])
    x = np.linspace(0, 1, 74)
    y = np.linspace(0, 1, 57)
    a, b = np.meshgrid(x, y)
    z = np.cos(15 * b + 3 * np.sin(5 * a + i * 0.11) + np.cos(b * 9 - a * 7)) + np.sin(24 * a + 12 * b) * 0.25
    z += 0.32 * np.cos(29 * b + 30 * a) + rng.normal(0, 0.26, a.shape)
    return dict(x=x, y=y, z=z)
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
        family = 'mako'
        family = colors.LinearSegmentedColormap.from_list('front', ['#07040f', '#231b50', '#19607c', '#25b7b8', '#a3f3c4'])
        art = ax.pcolormesh(a, b, z, cmap=family, shading='auto')
        ax.set(xticks=[], yticks=[])
        return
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
                cmap = {'S08': 'BrBG_r' if d['tint'] % 11 < 6 else 'PuOr', 'S19': 'YlOrRd', 'S44': 'hot', 'S56': 'magma', 'N200': 'RdBu_r' if kind == 'field' else 'Reds', 'N202': 'RdBu_r', 'N203': 'RdBu_r', 'N214': 'Blues', 'N130': 'turbo', 'N269': 'jet', 'N271': 'Reds'}[ID]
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
    'field': (sample_field, plot_field),
}


if __name__ == "__main__":
    main()
