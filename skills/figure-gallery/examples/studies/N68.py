"""N68 · 从物种出现矩阵到多样性指标
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-08814-5/figures/1

python N68.py --write-example demo.json
python N68.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
from matplotlib.figure import Figure
from matplotlib.path import Path as Shape
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


ID = 'N68'
SEED = 68
PALETTE = ['#88CCEE', '#DDCC77', '#6659A5', '#4D9D4F']
SIZE = (7.806, 7.153)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'heat', (0.04484, 0.766076, 0.928256, 0.196179)),
    ('b', 'heat', (0.04484, 0.495806, 0.928256, 0.196179)),
    ('c', 'ribbons', (0.039715, 0.232992, 0.946192, 0.197111)),
    ('d', 'pie', (0.04484, 0.064306, 0.428256, 0.114166)),
    ('e', 'pie', (0.54484, 0.064306, 0.428256, 0.114166)),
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


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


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


def sample_matrix(kind, rng, i):
    if kind == 'matmul':
        return dict(left=rng.integers(1, 5, (4, 5)), right=rng.integers(1, 4, (5, 3)))
    m, n = {'table': (5, 4), 'tokens': (2, 7), 'matrix': (6, 6), 'tiles': (7, 12), 'corr': (9, 9), 'triangle': (8, 8), 'timediff': (14, 30)}.get(kind, (6, 10))
    m, n = (24, 110)
    z = rng.random((m, n))
    if i == 0:
        z = np.where(z > 0.94, 1.0, np.where(np.arange(n) < 22, 0.05, 0.28))
    else:
        z = rng.random((m, n)) * 0.84 + 0.22 * np.cos(np.arange(n))
    return dict(values=z, rows=names(m), columns=names(n), annotate=False, strip=True)
    if kind in ('corr', 'triangle'):
        z = np.corrcoef(z)
    elif kind == 'matrix':
        z = 0.22 * z + np.eye(n) * 0.8
        z = z / z.sum(axis=1, keepdims=True)
    elif kind == 'timediff':
        z = np.sin(np.linspace(0, 8, n)) + z - 0.5
    if kind in ('table', 'tokens'):
        z = [[f'{v:.2f}' for v in row] for row in z] if kind == 'table' else [names(n), [str(int(u * 10)) for u in z[0]]]
    return dict(values=z, columns=names(n), rows=names(m), annotate=kind in ('corr', 'matrix', 'triangle'))


def plot_matrix(ax, d, kind):
    if kind == 'matmul':
        schematic(ax)
        left, right = (np.asarray(d['left']), np.asarray(d['right']))
        for k, z in enumerate((left, right, left @ right)):
            inner = ax.inset_axes([k * 0.355, 0.12, 0.276, 0.77])
            inner.pcolormesh(z, edgecolor=PAPER, lw=0.7, cmap=scale())
            inner.invert_yaxis()
            inner.set_axis_off()
            for (r, c), v in np.ndenumerate(z):
                inner.text(c + 0.5, r + 0.5, f'{v:g}', ha='center', va='center', fontsize=6, color=INK if v < np.mean(z) else PAPER)
        for u, t in ((0.317, '×'), (0.675, '=')):
            ax.text(u, 0.5, t, fontsize=12, ha='center', va='center')
        return
    if kind in ('table', 'tokens'):
        schematic(ax)
        cells = ax.table(cellText=d['values'], colLabels=d['columns'] if kind == 'table' else None, bbox=[0, 0.02, 1, 0.96], cellLoc='center')
        cells.auto_set_font_size(False)
        cells.set_fontsize(5.2 if small(ax) else 7)
        for (r, c), cell in cells.get_celld().items():
            cell.set_edgecolor(PAPER)
            cell.set_facecolor(blend(color(c if kind == 'tokens' else 0), PAPER, 0.52 if r == 0 else 0.87 + 0.07 * (r % 2)))
        return
    z = np.asarray(d['values'], float)
    m, n = z.shape
    if kind == 'triangle':
        z = np.ma.array(z, mask=np.triu(np.ones_like(z), 1))
    div = kind in ('corr', 'triangle', 'timediff') or z.min() < 0 < z.max()
    limit = float(np.max(np.abs(z)))
    stops = ['#d3e8d4', '#d8edf7', '#b3d1e3', '#525d97'] if z.min() >= 0 else ['#443269', '#887bb6', '#ebda91']
    cmap = colors.LinearSegmentedColormap.from_list('values', stops)
    div = False
    im = ax.pcolormesh(z, cmap=cmap, edgecolors='none' if kind == 'timediff' or n > 16 else PAPER, linewidth=0.35, vmin=d.get('min', -limit if div else 0), vmax=d.get('max', limit))
    ax.invert_yaxis()
    if kind != 'timediff':
        sx = max(1, int(np.ceil(n / (9 if small(ax) else 16))))
        sy = max(1, int(np.ceil(m / (10 if small(ax) else 17))))
        ax.set_xticks(np.arange(n)[::sx] + 0.5, d['columns'][::sx])
        ax.set_yticks(np.arange(m)[::sy] + 0.5, d['rows'][::sy])
        ax.tick_params(length=0, labelsize=5.5 if small(ax) else 6.5)
    if d.get('strip'):
        ax.set_axis_off()
    if d.get('bar'):
        bar = ax.inset_axes([1.025, 0, 0.027, 1])
        cb = ax.figure.colorbar(im, cax=bar)
        cb.solids.set_rasterized(False)
        cb.ax.tick_params(labelsize=4.6, length=1, pad=1)
    if d.get('bottomscale'):
        bar = ax.inset_axes([0, -0.15, 1, 0.042])
        cb = ax.figure.colorbar(im, cax=bar, orientation='horizontal')
        cb.solids.set_rasterized(False)
        cb.ax.tick_params(labelsize=5.2, length=1, pad=1)
    if d['annotate']:
        fs = min(7, ax.get_position().width * ax.figure.get_figwidth() * 22 / n)
        for r in range(m):
            for c in range(n):
                if np.ma.is_masked(z[r, c]):
                    continue
                rgba = im.cmap(im.norm(z[r, c]))
                ink = INK if np.dot(rgba[:3], [0.299, 0.587, 0.114]) > 0.56 else PAPER
                ax.text(c + 0.5, r + 0.5, format(z[r, c], d.get('fmt', '.2f')), color=ink, ha='center', va='center', fontsize=fs)
    ax.spines[:].set_visible(False)


def sample_ribbon(kind, rng, i):
    amounts = rng.integers(3, 20, size=(4, 5))
    paths = []
    for a, b in np.ndindex(amounts.shape):
        route = [f'A{a + 1}', f'D{b + 1}']
        if kind == 'alluvial':
            route[1:1] = [f'B{1 + (a + b) % 2}', f'C{1 + b % 3}']
        elif kind == 'sankey':
            route.insert(1, f'B{1 + (a + b) % 3}')
        paths.append(dict(nodes=route, weight=int(amounts[a, b])))
    return dict(paths=paths)


def plot_ribbon(ax, d, kind):
    schematic(ax)
    paths = d['paths']
    m = len(paths[0]['nodes'])
    layers = [list(dict.fromkeys((v['nodes'][j] for v in paths))) for j in range(m)]
    span = sum((p['weight'] for p in paths))
    if span <= 0 or any((p['weight'] < 0 or len(p['nodes']) != m for p in paths)):
        raise ValueError('路径列数须相同，权重非负且总量大于零')
    bypath = False
    scale_y = (0.86 if bypath else 0.76) / span
    xx = np.linspace(0.085, 0.915, m)
    positions = []
    for k, labels in enumerate(layers):
        y = 0.97 if len(labels) > 1 else 0.93 if bypath else 0.88
        level = {}
        for j, label in enumerate(labels):
            size = sum((v['weight'] for v in paths if v['nodes'][k] == label)) * scale_y
            level[label] = y
            if bypath:
                ax.add_patch(patches.Rectangle((xx[k] - 0.011, y - size), 0.022, size, fc=PAPER, ec=INK, lw=0.55, zorder=3))
                ax.text(xx[k], y - size / 2, label, ha='center', va='center', fontsize=5, bbox=dict(fc=PAPER, ec=INK, lw=0.42, pad=0.7), zorder=4)
                y -= size + 0.08 / max(1, len(labels) - 1)
                continue
            ax.add_patch(patches.Rectangle((xx[k] - 0.008, y - size), 0.016, size, fc=color(j), lw=0, zorder=3))
            align = 'right' if k == 0 else 'left'
            offset = -0.014 if k == 0 else 0.014
            ax.text(xx[k] + offset, y - size / 2, label, ha=align, va='center', fontsize=5.7 if small(ax) else 7, bbox=dict(fc=PAPER, alpha=0.75, ec='none', pad=0.35), zorder=4)
            y -= size + 0.18 / max(1, len(labels) - 1)
        positions.append(level)
    for k in range(m - 1):
        left, right = (positions[k].copy(), positions[k + 1].copy())
        x0, x1 = (xx[k], xx[k + 1])
        xm = (x0 + x1) / 2
        totals = {}
        for path in paths:
            pair = tuple(path['nodes'][k:k + 2])
            totals[pair] = totals.get(pair, 0) + path['weight']
        pairs = sorted(totals.items(), key=lambda item: (layers[k].index(item[0][0]), layers[k + 1].index(item[0][1])))
        if bypath:
            pairs = [(p['nodes'][k:k + 2], p['weight']) for p in paths]
            domain = max((p['weight'] for p in paths))
        for (a, b), weight in pairs:
            h = weight * scale_y
            y0, y1 = (left[a], right[b])
            left[a] -= h
            right[b] -= h
            curve = Shape([(x0, y0), (xm, y0), (xm, y1), (x1, y1), (x1, y1 - h), (xm, y1 - h), (xm, y0 - h), (x0, y0 - h), (x0, y0)], [Shape.MOVETO] + [Shape.CURVE4] * 3 + [Shape.LINETO] + [Shape.CURVE4] * 3 + [Shape.CLOSEPOLY])
            c = blend(color(layers[k].index(a)), color(layers[k + 1].index(b)), 0.42)
            ax.add_patch(patches.PathPatch(curve, fc=c, alpha=0.5 if bypath else 0.56, ec=INK if bypath else PAPER, lw=0.33 if bypath else 0.22))


def sample_pie(kind,rng,i):
    n=6 if kind=="segment" else 4
    return dict(values=rng.uniform(.05,1,n),labels=names(n))


def plot_pie(ax, d, kind):
    vals = d['values']
    width = {'ring': 0.37, 'segment': 0.58, 'pie': 1.0}[kind]
    ax.pie(vals, labels=d['labels'], labeldistance=0.76 if kind == 'pie' else 1.12, colors=[color(j) for j in range(len(vals))], startangle=90, counterclock=False, autopct='%1.0f%%' if not small(ax) and kind == 'pie' else None, pctdistance=0.45, textprops={'fontsize': 6}, wedgeprops=dict(width=width, ec=PAPER, lw=0.8))


HANDLERS = {
    'heat': (sample_matrix, plot_matrix),
    'pie': (sample_pie, plot_pie),
    'ribbons': (sample_ribbon, plot_ribbon),
}


if __name__ == "__main__":
    main()
