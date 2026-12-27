"""S40 · 跨区域出行特征与概率差异
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13850554/figure/F4/

python S40.py --write-example demo.json
python S40.py --data demo.json --out result --format svg pdf png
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


ID = 'S40'
SEED = 1040
PALETTE = ['#D4EBF8', '#D3B3A7', '#CA4917', '#FAB465']
SIZE = (7.275, 3.856)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'routes', (0.053608, 0.580399, 0.397938, 0.365136)),
    ('b', 'density', (0.067354, 0.168579, 0.378694, 0.261395)),
    ('c', 'forest', (0.534021, 0.168579, 0.178694, 0.761395)),
    ('d', 'forest', (0.800687, 0.168579, 0.178694, 0.761395)),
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


def sample_intervals(kind, rng, i):
    horizontal = kind == 'forest'
    n = 9 if horizontal else 6
    m = 1 if horizontal else 2
    d = dict(categories=names(n), series=[], reference=0)
    for j, name in enumerate(names(m, 'Method ')):
        estimate = rng.normal(0.03, 0.19, n)
        half = rng.uniform(0.035, 0.17, n)
        d['series'].append(dict(name=name, value=estimate, low=estimate - half, high=estimate + half))
    return d


def plot_intervals(ax, d, kind):
    horizontal = kind == 'forest'
    series, labels = (d['series'], d['categories'])
    x = np.arange(len(labels))
    m = len(series)
    if d.get('headings') and horizontal:
        if len(d['headings']) != len(labels):
            raise ValueError('headings 与分组数量须一致，延续上一模型时填写空字符串')
        ticks, positions, headings = ([], [], [])
        for head, name in zip(d['headings'], labels):
            if head:
                headings.append(len(ticks))
                ticks.append(head)
            positions.append(len(ticks))
            ticks.append(name)
        ax.set_yticks(range(len(ticks)), ticks)
        ax.set_ylim(len(ticks) - 0.45, -0.55)
        for k in headings:
            ax.get_yticklabels()[k].set_weight('bold')
        ax.grid(color='#e2e2e2', lw=0.56)
        ax.spines[:].set_visible(True)
        ax.tick_params(length=0, pad=4, labelcolor='#444444')
        ax.axvline(d['reference'], color='#333333', lw=0.62)
        for j, s in enumerate(series):
            y = np.asarray(positions) + (j - (m - 1) / 2) * 0.65 / m
            ax.hlines(y, s['low'], s['high'], lw=5, color=color(2 * j), alpha=0.87)
            ax.scatter(s['value'], y, s=19, fc=color(2 * j + 1), ec='none', zorder=3, label=s['name'])
        ax.xaxis.set_major_locator(MaxNLocator(5, steps=[1, 2, 5, 10]))
        ax.margins(x=0.065)
        if m > 1:
            legend(ax)
        return
    if d.get('shade'):
        for k in x[::2]:
            ax.axvspan(k - 0.5, k + 0.5, fc='#eff1f1', lw=0)
    (ax.axvline if horizontal else ax.axhline)(d['reference'], color=INK, lw=0.65, ls='--')
    ax.grid(axis='x' if horizontal else 'y', color=GRID, lw=0.5, alpha=0.62)
    for j, s in enumerate(series):
        z = np.asarray(s['value'], float)
        bounds = np.array([z - s['low'], s['high'] - z])
        pos = x + (j - (m - 1) / 2) * 0.8 / m
        kw = dict(fmt=['o', 's', '^', 'D', 'v'][j % 5], label=s['name'], color=color(j), ms=3.5, markeredgewidth=0.45, markeredgecolor=PAPER, elinewidth=0.9, capsize=2)
        if horizontal:
            if m == 1 and False:
                for k, (lo, hi) in enumerate(zip(s['low'], s['high'])):
                    c = color(k // 5)
                    ax.plot([lo, hi], [k, k], color=blend(c), lw=2.3)
                    ax.scatter([z[k]], [k], s=15, fc=c, ec=PAPER, lw=0.5, zorder=3)
            else:
                ax.errorbar(z, pos, xerr=bounds, **kw)
        else:
            ax.errorbar(pos, z, yerr=bounds, **kw)
    if horizontal:
        ax.set_yticks(x, labels)
        ax.set_ylim(len(labels) - 0.5, -0.5)
    else:
        ax.set_xticks(x, labels)
        ax.set_xlim(-0.5, len(labels) - 0.5)
    if m > 1:
        legend(ax, columns=2)


def sample_density(kind, rng, i):
    count = {'ridge': 8, 'marginal': 2, 'profile': 2}.get(kind, 3)
    if kind == 'ridge' and False:
        count = 3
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
        if kind == 'hist' and False:
            c = ['#97ccf4', '#f6d06f', '#ee99bb', '#64a990'][d['tint'] // 2 % 4]
            ax.hist(s['values'], bins=51, color=c, ec=PAPER, lw=0.12, alpha=0.9)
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


def sample_region(kind, rng, i):
    if kind == 'region':
        a = np.linspace(0, 2 * np.pi, 151)
        shift = 0.0
        r = 0.388 + 0.052 * np.sin(7 * a + shift) + 0.036 * np.cos(4 * a + shift) + 0.021 * np.sin(17 * a) + 0.013 * np.cos(44 * a)
        outline = np.c_[0.5 + r * np.cos(a), 0.5 + r * np.sin(a)]
        count = 43
        gx, gy = np.meshgrid(np.linspace(-0.1, 1.1, count), np.linspace(-0.1, 1.1, count))
        grid = np.stack([gx, gy], -1) + np.random.default_rng(SEED).uniform(-0.38 / count, 0.38 / count, (count, count, 2))
        polys = np.stack([grid[:-1, :-1], grid[1:, :-1], grid[1:, 1:], grid[:-1, 1:]], axis=2).reshape(-1, 4, 2)
        poly = polys[Shape(outline).contains_points(polys.mean(axis=1), radius=0.15)]
        u, v = poly.mean(axis=1).T
        values = 0.42 * np.sin(u * 6 + i * 0.23) + 0.39 * np.cos(v * 7 - i * 0.33) + rng.normal(0, 0.2, len(poly))
        cmap = 'RdBu_r'
        return dict(polygons=poly, outline=outline, values=values, vmin=-1, vmax=1, colors=cmap)
    if kind == 'gridnet':
        count = 18
        nodes = np.random.default_rng(SEED).uniform(0.1, 1, (count, 2))
        dist = np.linalg.norm(nodes[None, :, :] - nodes[:, None, :], axis=2)
        edges = sorted({tuple(sorted((a, int(b)))) for a, v in enumerate(dist) for b in np.argsort(v)[1:4]})
        return dict(xy=nodes, edges=edges, capacity=rng.uniform(0.011, 0.043, len(nodes)), shares=rng.dirichlet([1, 2, 1], size=len(nodes)))
    paths = []
    count = 8
    for j in range(count):
        t = np.linspace(0, 1, 65)
        ang = j * 2 * np.pi / count
        pts = np.c_[0.5 + 0.42 * t * np.cos(ang), 0.55 + 0.43 * t * np.sin(ang)] + np.cumsum(rng.normal(0, 0.009, (len(t), 2)), axis=0)
        paths.append(dict(xy=pts))
    return dict(paths=paths)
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
    if kind in ('tracks', 'routes'):
        ax.set_facecolor('#edf1f4')
        for k in range(20):
            ax.axline((k * 0.06, -0.02), slope=2.25, c='#fefefe', lw=0.65)
        ax.set(xlim=(0, 1), ylim=(0, 1))
        for j, s in enumerate(d['paths']):
            q = np.asarray(s['xy'])
            c = ['#134878', '#c75046', '#27948a', '#5089b4', '#aa6cae', '#c18b42'][j % 6]
            ax.plot(*q.T, lw=0.55, color=c, alpha=0.66)
            take = 10
            ax.scatter(*q[::take].T, s=29, fc=c, ec=PAPER, lw=0.3, zorder=3)
        ax.set(xticks=[], yticks=[])
        ax.spines[:].set_visible(False)
        return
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


HANDLERS = {
    'density': (sample_density, plot_density),
    'forest': (sample_intervals, plot_intervals),
    'routes': (sample_region, plot_region),
}


if __name__ == "__main__":
    main()
