"""N234 · 相对海平面变化与适应能力
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09928-6/figures/5

python N234.py --write-example demo.json
python N234.py --data demo.json --out result --format svg pdf png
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


ID = 'N234'
SEED = 234
PALETTE = ['#FFD394', '#8ACFFF', '#776245', '#BB9B6D']
SIZE = (7.933, 3.5)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'bubbles', (0.061769, 0.185714, 0.419323, 0.737143)),
    ('b', 'tracks', (0.549163, 0.145714, 0.436971, 0.794286)),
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


def sample_scatter(kind, rng, i):
    if kind in ('embed', 'features'):
        rng = np.random.default_rng(SEED)
    k = {'cloud': 1, 'embed': 6, 'features': 6, 'fit': 1, 'multiFit': 4, 'agree': 1, 'joint': 2, 'jointbox': 2, 'volcano': 1, 'piescatter': 1}.get(kind, 3)
    n = {'cloud': 650, 'fit': 58, 'bubbles': 12, 'dots': 10, 'volcano': 460, 'piescatter': 13}.get(kind, 70)
    if kind == 'volcano':
        n = 1200
    if kind in ('features', 'embed'):
        n = 265
    d = dict(series=[], xlabel='X', ylabel='Y')
    k, n = (1, 37)
    if kind == 'embed':
        k, n = (5, 520)
    d.update(tint=i)
    if kind == 'volcano':
        d.update(cut_x=1, cut_y=1.3, xlabel='Log ratio', ylabel='Score')
    if kind == 'policy':
        d.update(cut_x=0.5, cut_y=0.5)
    for j, label in enumerate(names(k)):
        x = rng.uniform(0, 1, n)
        y = 0.15 + 0.58 * x + 0.11 * j + rng.normal(0, 0.09, n)
        if kind in ('cloud', 'embed', 'features', 'ellipse'):
            a = j * 2 * np.pi / k
            x = rng.normal(0.5 + 0.26 * np.cos(a), 0.092, n)
            y = rng.normal(0.5 + 0.21 * np.sin(a), 0.075, n) + 0.55 * (x - x.mean())
        elif kind == 'volcano':
            x = rng.normal(0, 0.87, n)
            y = 0.46 * x ** 2 + rng.exponential(0.42, n)
        elif kind == 'agree':
            y = x + rng.normal(0, 0.08, n)
        elif kind == 'multiFit':
            y = 0.03 + j * 0.13 + (0.69 - 0.09 * j) * x + rng.normal(0, 0.047, n)
        elif kind == 'quadratic':
            y = 0.05 + 0.18 * j + 0.52 * x * x + rng.normal(0, 0.058, n)
        elif kind in ('bubbles', 'dots', 'policy', 'piescatter'):
            y = rng.uniform(0.08, 0.95, n)
        s = dict(name=label, x=x, y=y)
        if kind == 'bubbles':
            s['area'] = rng.uniform(8, 145, n)
        if kind == 'features':
            s['signal'] = x ** 2 + y ** 2
        if kind == 'piescatter':
            s['shares'] = rng.dirichlet([1, 2, 3], size=n)
        d['series'].append(s)
    return d


def plot_scatter(ax, d, kind):
    if kind in ('joint', 'jointbox'):
        xhist = ax.inset_axes([0, 0.82, 0.8, 0.18])
        yhist = ax.inset_axes([0.82, 0, 0.18, 0.8])
        xhist.set_axis_off()
        yhist.set_axis_off()
        ax.set_axis_off()
        ax = ax.inset_axes([0, 0, 0.8, 0.8])
        ax.spines[['right', 'top']].set_visible(False)
        ax.tick_params(labelsize=5.5)
        if d.get('xlabel'):
            ax.set_xlabel(d['xlabel'], fontsize=6)
        if d.get('ylabel'):
            ax.set_ylabel(d['ylabel'], fontsize=6)
    if kind in ('features', 'embed'):
        ax.set_axis_off()
    if kind == 'features':
        all_x = np.concatenate([s['x'] for s in d['series']])
        all_y = np.concatenate([s['y'] for s in d['series']])
        for j, s in enumerate(d['series']):
            sub = ax.inset_axes([j % 3 / 3, 0.5 if j < 3 else 0, 0.326, 0.49])
            sub.scatter(all_x, all_y, s=0.68, c='#b1cbe5', lw=0)
            sub.scatter(s['x'], s['y'], c=s['signal'], s=1.25, cmap='OrRd', lw=0)
            sub.text(0.02, 0.92, s['name'], transform=sub.transAxes, fontsize=5.4)
            sub.set_axis_off()
        return
    if kind in ('agree', 'policy', 'multiFit', 'dots', 'bubbles'):
        ax.grid(color=GRID, lw=0.4)
    if kind == 'policy':
        ax.axvline(d['cut_x'], ls='--', lw=0.7, color=INK)
        ax.axhline(d['cut_y'], ls='--', lw=0.7, color=INK)
    if kind == 'volcano':
        for val in (-d['cut_x'], d['cut_x']):
            ax.axvline(val, lw=0.6, color=GRID, ls='--')
        ax.axhline(d['cut_y'], lw=0.7, color=INK, ls=':')
    for j, s in enumerate(d['series']):
        x, y = (np.asarray(s['x'], float), np.asarray(s['y'], float))
        c = color(j)
        if kind == 'volcano':
            c = np.where((np.abs(x) >= d['cut_x']) & (y >= d['cut_y']), '#cc1f26', '#222222')
        c = ['#a53224', '#1b5282'][j % 2]
        for p, (u, v, area) in enumerate(zip(x, y, s['area'])):
            ax.scatter(u, v, s=area * 1.2, fc=c, alpha=0.72, ec=INK, lw=0.5)
            ax.annotate(str(p + 1), (u, v), xytext=(2, 3), textcoords='offset points', fontsize=4.8)
        ax.spines[:].set_visible(True)
        continue
        if kind == 'piescatter':
            for u, v, share in zip(x, y, s['shares']):
                ends = np.r_[0, np.cumsum(share)] * 360 / np.sum(share)
                for k, (a, b) in enumerate(zip(ends, ends[1:])):
                    ax.add_patch(patches.Wedge((u, v), 0.046, a, b, fc=color(k), ec=PAPER, lw=0.25))
            ax.set_aspect('equal', adjustable='datalim')
            ax.autoscale_view()
        else:
            thin = kind in ('cloud', 'embed', 'features', 'volcano')
            ax.scatter(x, y, s=s.get('area', 2.6 if thin else 10), color=c, label=s['name'], edgecolors='none' if thin else PAPER, linewidths=0.48, alpha=0.36 if kind == 'cloud' else 0.76)
        if kind in ('fit', 'multiFit', 'quadratic'):
            xx = np.linspace(x.min(), x.max(), 120)
            degree = 2 if kind == 'quadratic' else 1
            coef = np.polyfit(x, y, degree)
            fitted = np.polyval(coef, xx)
            ax.plot(xx, fitted, color=blend(c, INK, 0.32), lw=1.15)
            if kind in ('fit', 'multiFit') and len(x) > 2:
                sd = np.linalg.norm(y - np.polyval(coef, x)) / np.sqrt(len(x) - 2)
                se = sd * np.sqrt(1 / len(x) + (xx - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2))
                ax.fill_between(xx, fitted - 1.96 * se, fitted + 1.96 * se, color=c, alpha=0.15, lw=0)
        if kind == 'ellipse':
            vals, vec = np.linalg.eigh(np.cov(x, y))
            angle = np.degrees(np.arctan2(*vec[:, 1][::-1]))
            ax.add_patch(patches.Ellipse((x.mean(), y.mean()), 4 * np.sqrt(vals[1]), 4 * np.sqrt(vals[0]), angle=angle, ec=c, fc='none', lw=1))
        if kind == 'joint':
            xhist.hist(x, bins=18, color=c, alpha=0.52)
            yhist.hist(y, bins=18, color=c, alpha=0.52, orientation='horizontal')
        if kind == 'jointbox':
            kw = dict(positions=[j + 1], widths=0.5, patch_artist=True, boxprops={'facecolor': blend(c), 'edgecolor': INK}, medianprops={'color': INK})
            xhist.boxplot(x, orientation='horizontal', **kw)
            yhist.boxplot(y, **kw)
    if kind in ('joint', 'jointbox'):
        xhist.set_xlim(ax.get_xlim())
        yhist.set_ylim(ax.get_ylim())
    if kind == 'agree':
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        limits = [min(x0, y0), max(x1, y1)]
        ax.plot(limits, limits, ls='--', color=INK, lw=0.75)
        ax.set(xlim=limits, ylim=limits)
    if kind in ('multiFit', 'dots', 'bubbles', 'policy') and len(PANELS) < 4:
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
        pts = np.c_[t, 0.45 + 0.22 * np.cos(t * 7 + i) + 0.23 * t + 0.04 * j] + rng.normal(0, 0.025, (len(t), 2))
        paths.append(dict(xy=pts[::10]))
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
        for j, s in enumerate(d['paths']):
            q = np.asarray(s['xy'])
            c = ['#134878', '#c75046', '#27948a', '#5089b4', '#aa6cae', '#c18b42'][j % 6]
            ax.plot(*q.T, lw=0.55, color=c, alpha=0.66)
            take = 1
            ax.scatter(*q[::take].T, s=5, fc=c, ec=PAPER, lw=0.3, zorder=3)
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
    'bubbles': (sample_scatter, plot_scatter),
    'tracks': (sample_region, plot_region),
}


if __name__ == "__main__":
    main()
