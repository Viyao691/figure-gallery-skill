"""N246 · 区域成本分布与局部差异
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-024-01542-6/figures/3

python N246.py --write-example demo.json
python N246.py --data demo.json --out result --format svg pdf png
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


ID = 'N246'
SEED = 246
PALETTE = ['#69A4CC', '#B0D0E5', '#FEC3C3', '#1F78B4']
SIZE = (6.9, 7.176)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'violin', (0.071014, 0.678092, 0.907246, 0.284283)),
    ('b', 'region', (0.044928, 0.044592, 0.272464, 0.541529)),
    ('c', 'region', (0.378261, 0.044592, 0.272464, 0.541529)),
    ('d', 'region', (0.711594, 0.324414, 0.272464, 0.261707)),
    ('e', 'region', (0.711594, 0.044592, 0.272464, 0.233837)),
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


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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


def sample_distribution(kind, rng, i):
    m = 2 if kind in ('boxpairs', 'split', 'paired', 'pair') else 1
    count = 4 if kind in ('split', 'pair', 'paired') else 5
    count = 12
    categories = names(count)
    d = dict(categories=categories, series=[], ylabel='Response')
    for j in range(m):
        groups = []
        for k in range(len(d['categories'])):
            n = max(18, 50 - k * 4) if kind not in ('pair', 'paired') else 12
            mu = 0.39 + 0.21 * np.sin(0.82 * k + 0.34 * i) + 0.09 * j
            mu = 0.14
            if kind in ('pair', 'paired') and j:
                values = d['series'][0]['samples'][k] + rng.normal(0.09, 0.04, n)
            else:
                values = rng.normal(mu, 0.095, n).clip(0, 1)
            values = rng.exponential(0.19, 690)
            groups.append(values)
        d['series'].append(dict(name=names(m)[j], samples=groups))
    return d


def plot_distribution(ax, d, kind):
    horizontal = kind == 'rain'
    categories, series = (d['categories'], d['series'])
    n, m = (len(categories), len(series))
    ax.grid(axis='x' if horizontal else 'y', lw=0.45, color=GRID, alpha=0.8)
    if 'benchmark' in d:
        ax.axhline(d['benchmark'], ls='--', lw=0.8, color=color(0))
    if kind in ('pair', 'paired'):
        for j in range(n):
            vals = np.array([s['samples'][j] for s in series], dtype=float)
            pos = j + (np.arange(m) - (m - 1) * 0.5) * 0.76 / m
            ax.plot(pos, vals, color='#858c90', lw=0.55, zorder=1)
    handles = []
    for j, s in enumerate(series):
        if len(s['samples']) != n:
            raise ValueError('每组的样本列数须与 categories 一致')
        base = color(j)
        handles.append(patches.Patch(facecolor=blend(base, PAPER, 0.45), edgecolor=base, label=s['name']))
        for k, values in enumerate(s['samples']):
            y = np.asarray(values, float)
            c = base if m > 1 else color(k)
            pos = k + (j - (m - 1) * 0.5) * 0.76 / m
            if kind in ('pair', 'paired'):
                ax.scatter(np.full(len(y), pos), y, s=11, fc=c, ec=PAPER, lw=0.3, zorder=2)
            if kind in ('violin', 'split', 'rain'):
                low, mid, high = np.percentile(y, [25, 50, 75])
                axis = np.linspace(y.min(), y.max(), 110)
                curve = density(y, axis)
                width = 0.39 * curve / max(curve.max(), 1e-10)
                if horizontal:
                    ax.fill_between(axis, k + 0.07, k + 0.07 + width, color=c, alpha=0.66, lw=0)
                    ax.plot([low, high], [k, k], lw=2.8, color=c)
                    ax.scatter([mid], [k], color=INK, s=10, zorder=3)
                else:
                    left, right = (k - width, k + width) if kind == 'violin' else (k - width, k) if j == 0 else (k, k + width)
                    ax.fill_betweenx(axis, left, right, facecolor=blend(c, PAPER, 0.31), ec=c, lw=0.65)
                    off = k if kind == 'violin' else k + (-0.09 if j == 0 else 0.09)
                    ax.plot([off, off], [low, high], color=INK, lw=1.45)
                    ax.plot(off, mid, 'o', mfc=PAPER, mec=INK, ms=2.7, mew=0.5)
            if kind in ('box', 'boxes', 'boxpairs', 'boxdots'):
                ax.boxplot([y], positions=[pos], widths=0.51 / m, manage_ticks=False, patch_artist=True, boxprops={'fc': blend(c, PAPER, 0.4), 'ec': c, 'lw': 0.85}, medianprops={'color': INK, 'lw': 1}, capprops={'color': c, 'lw': 0.75}, whiskerprops={'color': c, 'lw': 0.75}, flierprops={'marker': 'o', 'markersize': 1.9, 'markeredgewidth': 0.4, 'markeredgecolor': c, 'markerfacecolor': 'none'})
                if d.get('show_n'):
                    ax.text(pos, 0.03, str(len(y)), transform=ax.get_xaxis_transform(), ha='center', fontsize=5.8)
            if kind in ('strip', 'bees', 'boxdots', 'rain'):
                y = np.sort(y)
                offsets = np.sin(np.arange(len(y)) * 2.39996)
                if kind == 'bees':
                    intensity = density(y, y)
                    offsets *= intensity / max(intensity.max(), 1e-10)
                jitter = 0.23 * offsets if kind in ('strip', 'bees') else 0.09 * offsets
                if horizontal:
                    xvals, yvals = (y, k - 0.16 + jitter)
                else:
                    xvals, yvals = (pos + jitter - 0, y)
                ax.scatter(xvals, yvals, s=4.6, facecolor=color(k), edgecolor=PAPER, lw=0.22, alpha=0.75, zorder=3)
                if kind in ('bees', 'strip'):
                    ax.plot([pos - 0.22, pos + 0.22], [np.median(y)] * 2, lw=1, color=INK)
    if horizontal:
        ax.set_yticks(range(n), categories)
        ax.set_ylim(-0.52, n - 0.45)
    else:
        ax.set_xticks(range(n), categories)
        ax.set_xlim(-0.56, n - 0.44)
    if m > 1 and (not small(ax)) and (PANELS[0][1] == kind):
        ax.legend(handles=handles, fontsize=6, loc='upper right', ncol=m, handlelength=1.25)


def sample_region(kind, rng, i):
    if kind == 'region':
        rings = list(REGIONS.values())[(i - 1) % len(REGIONS)]
        pts = np.array(max(rings, key=len))
        outline = (pts - pts.min(axis=0)) / np.ptp(pts, axis=0)
        count = 43
        gx, gy = np.meshgrid(np.linspace(-0.1, 1.1, count), np.linspace(-0.1, 1.1, count))
        grid = np.stack([gx, gy], -1) + np.random.default_rng(SEED).uniform(-0.38 / count, 0.38 / count, (count, count, 2))
        polys = np.stack([grid[:-1, :-1], grid[1:, :-1], grid[1:, 1:], grid[:-1, 1:]], axis=2).reshape(-1, 4, 2)
        poly = polys[Shape(outline).contains_points(polys.mean(axis=1), radius=0.15)]
        u, v = poly.mean(axis=1).T
        values = 0.42 * np.sin(u * 6 + i * 0.23) + 0.39 * np.cos(v * 7 - i * 0.33) + rng.normal(0, 0.2, len(poly))
        cmap = 'Blues' if i < 4 else 'Reds'
        return dict(polygons=poly, outline=outline, values=values, vmin=-1, vmax=1, colors=cmap)
    if kind == 'gridnet':
        count = 18
        nodes = np.random.default_rng(SEED).uniform(0.1, 1, (count, 2))
        dist = np.linalg.norm(nodes[None, :, :] - nodes[:, None, :], axis=2)
        edges = sorted({tuple(sorted((a, int(b)))) for a, v in enumerate(dist) for b in np.argsort(v)[1:4]})
        return dict(xy=nodes, edges=edges, capacity=rng.uniform(0.011, 0.043, len(nodes)), shares=rng.dirichlet([1, 2, 1], size=len(nodes)))
    paths = []
    count = 11 if kind == 'cyclone' else 5
    for j in range(count):
        t = np.linspace(0, 1, 34)
        if kind == 'orbit':
            t = 2 * np.pi * t
            pts = np.column_stack([np.cos(t + j * 0.25), np.sin(t) * (0.3 + j * 0.14)])
        elif kind == 'cyclone':
            pts = np.column_stack([t + 0.28 * np.sin(4 * t), t * 0.74 + 0.05 * j]) + rng.normal(0, 0.011, (len(t), 2))
        else:
            pts = np.cumsum(rng.normal(0.015, 0.064, (18, 2)), axis=0)
        paths.append(dict(name=names(count)[j], xy=pts))
    return dict(paths=paths)


def plot_region(ax, d, kind):
    from matplotlib.collections import PolyCollection
    ax.set_aspect('equal', adjustable='datalim')
    if kind == 'region':
        if len(d['values']) != len(d['polygons']):
            raise ValueError('分区数量与数值数量不一致')
        art = PolyCollection(d['polygons'], array=np.asarray(d['values']), edgecolors='face' if 'outline' in d else PAPER, lw=0.22, cmap=d.get('colors', scale(True)), norm=colors.Normalize(d['vmin'], d['vmax']))
        ax.add_collection(art)
        if 'outline' in d:
            shape = patches.Polygon(d['outline'], fc='none', ec=INK, lw=0.6, zorder=3)
            ax.add_patch(shape)
            art.set_clip_path(shape)
            xx, yy = np.asarray(d['outline']).T
            ax.set(xlim=(xx.min() - 0.02, xx.max() + 0.02), ylim=(yy.min() - 0.02, yy.max() + 0.02))
            ax.set_aspect('equal', adjustable='box')
        else:
            ax.autoscale_view()
        ax.set_axis_off()
    elif kind == 'gridnet':
        pts = np.asarray(d['xy'])
        for a, b in d['edges']:
            ax.plot(*pts[[a, b]].T, color='#8d9d9d', lw=0.78, zorder=0)
        for pt, r, vals in zip(pts, d['capacity'], d['shares']):
            ang = np.r_[0, np.cumsum(vals)] * 360 / np.sum(vals)
            for j, (a, b) in enumerate(zip(ang, ang[1:])):
                ax.add_patch(patches.Wedge(pt, r, a, b, fc=color(j), ec=PAPER, lw=0.32))
        ax.autoscale_view()
        ax.set_axis_off()
    else:
        for j, s in enumerate(d['paths']):
            xy = np.asarray(s['xy'])
            ax.plot(*xy.T, lw=0.92, color=color(j), alpha=0.86)
            ax.scatter(*xy[[0, -1]].T, s=[5, 13], c=color(j), ec=PAPER, lw=0.4, zorder=2)
            if kind == 'routes':
                arrow(ax, xy[-2], xy[-1], color(j))
        if kind == 'orbit':
            ax.set_axis_off()
        else:
            ax.grid(color=GRID, lw=0.4)


# Natural Earth 1:110m · 仅为示例外环，请用项目边界数据替换。
REGIONS = {'GBR': [[[-6.2, 53.87], [-6.95, 54.07], [-7.57, 54.06], [-7.37, 54.6], [-7.57, 55.13], [-6.73, 55.17], [-5.66, 54.55], [-6.2, 53.87]], [[-3.09, 53.4], [-3.09, 53.4], [-2.95, 53.98], [-3.61, 54.6], [-3.63, 54.62], [-4.84, 54.79], [-5.08, 55.06], [-4.72, 55.51], [-5.05, 55.78], [-5.59, 55.31], [-5.64, 56.28], [-6.15, 56.79], [-5.79, 57.82], [-5.01, 58.63], [-4.21, 58.55], [-3.01, 58.63], [-4.07, 57.55], [-3.06, 57.69], [-1.96, 57.68], [-2.22, 56.87], [-3.12, 55.97], [-2.09, 55.91], [-2.01, 55.8], [-1.11, 54.62], [-0.43, 54.46], [0.18, 53.33], [0.47, 52.93], [1.68, 52.74], [1.56, 52.1], [1.05, 51.81], [1.45, 51.29], [0.55, 50.77], [-0.79, 50.77], [-2.49, 50.5], [-2.96, 50.7], [-3.62, 50.23], [-4.54, 50.34], [-5.25, 49.96], [-5.78, 50.16], [-4.31, 51.21], [-3.41, 51.43], [-3.42, 51.43], [-4.98, 51.59], [-5.27, 51.99], [-4.22, 52.3], [-4.77, 52.84], [-4.58, 53.5], [-3.09, 53.4]]], 'FRA': [[[-51.66, 4.16], [-52.25, 3.24], [-52.56, 2.5], [-52.94, 2.12], [-53.42, 2.05], [-53.55, 2.33], [-53.78, 2.38], [-54.09, 2.11], [-54.52, 2.31], [-54.27, 2.73], [-54.18, 3.19], [-54.01, 3.62], [-54.4, 4.21], [-54.48, 4.9], [-53.96, 5.76], [-53.62, 5.65], [-52.88, 5.41], [-51.82, 4.57], [-51.66, 4.16]], [[6.19, 49.46], [6.66, 49.2], [8.1, 49.02], [7.59, 48.33], [7.47, 47.62], [7.19, 47.45], [6.74, 47.54], [6.77, 47.29], [6.04, 46.73], [6.02, 46.27], [6.5, 46.43], [6.84, 45.99], [6.8, 45.71], [7.1, 45.33], [6.75, 45.03], [7.01, 44.25], [7.55, 44.13], [7.44, 43.69], [6.53, 43.13], [4.56, 43.4], [3.1, 43.08], [2.99, 42.47], [1.83, 42.34], [0.7, 42.8], [0.34, 42.58], [-1.5, 43.03], [-1.9, 43.42], [-1.38, 44.02], [-1.19, 46.01], [-2.23, 47.06], [-2.96, 47.57], [-4.49, 47.95], [-4.59, 48.68], [-3.3, 48.9], [-1.62, 48.64], [-1.93, 49.78], [-0.99, 49.35], [1.34, 50.13], [1.64, 50.95], [2.51, 51.15], [2.66, 50.8], [3.12, 50.78], [3.59, 50.38], [4.29, 49.91], [4.8, 49.99], [5.67, 49.53], [5.9, 49.44], [6.19, 49.46]], [[8.75, 42.63], [9.39, 43.01], [9.56, 42.15], [9.23, 41.38], [8.78, 41.58], [8.54, 42.26], [8.75, 42.63]]], 'DEU': [[[14.12, 53.76], [14.35, 53.25], [14.07, 52.98], [14.44, 52.62], [14.69, 52.09], [14.61, 51.75], [15.02, 51.11], [14.57, 51], [14.31, 51.12], [14.06, 50.93], [13.34, 50.73], [12.97, 50.48], [12.24, 50.27], [12.42, 49.97], [12.52, 49.55], [13.03, 49.31], [13.6, 48.88], [13.24, 48.42], [12.88, 48.29], [13.03, 47.64], [12.93, 47.47], [12.62, 47.67], [12.14, 47.7], [11.43, 47.52], [10.54, 47.57], [10.4, 47.3], [9.9, 47.58], [9.59, 47.53], [8.52, 47.83], [8.32, 47.61], [7.47, 47.62], [7.59, 48.33], [8.1, 49.02], [6.66, 49.2], [6.19, 49.46], [6.24, 49.9], [6.04, 50.13], [6.16, 50.8], [5.99, 51.85], [6.59, 51.85], [6.84, 52.23], [7.09, 53.14], [6.91, 53.48], [7.1, 53.69], [7.94, 53.75], [8.12, 53.53], [8.8, 54.02], [8.57, 54.4], [8.53, 54.96], [9.28, 54.83], [9.92, 54.98], [9.94, 54.6], [10.95, 54.36], [10.94, 54.01], [11.96, 54.2], [12.52, 54.47], [13.65, 54.08], [14.12, 53.76]]], 'POL': [[[23.48, 53.91], [23.53, 53.47], [23.8, 53.09], [23.8, 52.69], [23.2, 52.49], [23.51, 52.02], [23.53, 51.58], [24.03, 50.71], [23.92, 50.42], [23.43, 50.31], [22.52, 49.48], [22.78, 49.03], [22.56, 49.09], [21.61, 49.47], [20.89, 49.33], [20.42, 49.43], [19.83, 49.22], [19.32, 49.57], [18.91, 49.44], [18.85, 49.5], [18.39, 49.99], [17.65, 50.05], [17.55, 50.36], [16.87, 50.47], [16.72, 50.22], [16.18, 50.42], [16.24, 50.7], [15.49, 50.78], [15.02, 51.11], [14.61, 51.75], [14.69, 52.09], [14.44, 52.62], [14.07, 52.98], [14.35, 53.25], [14.12, 53.76], [14.8, 54.05], [16.36, 54.51], [17.62, 54.85], [18.62, 54.68], [18.7, 54.44], [19.66, 54.43], [20.89, 54.31], [22.73, 54.33], [23.24, 54.22], [23.48, 53.91]]]}
HANDLERS = {
    'region': (sample_region, plot_region),
    'violin': (sample_distribution, plot_distribution),
}


if __name__ == "__main__":
    main()
