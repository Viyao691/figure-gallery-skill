"""N27 · 二维响应表与三维交互曲面
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-65441-4/figures/2

python N27.py --write-example demo.json
python N27.py --data demo.json --out result --format svg pdf png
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


ID = 'N27'
SEED = 27
PALETTE = ['#AC2427', '#4389BF', '#F3D8D9', '#E56465']
SIZE = (7.76, 10.948)
STEPS = ['Inputs', 'Axis A', 'Axis B', 'Surface']
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'heat', (0.045103, 0.770584, 0.177835, 0.204754)),
    ('b', 'surface', (0.284794, 0.785198, 0.166237, 0.185573)),
    ('c', 'heat', (0.545103, 0.770584, 0.177835, 0.204754)),
    ('d', 'surface', (0.784794, 0.785198, 0.166237, 0.185573)),
    ('e', 'heat', (0.045103, 0.517419, 0.177835, 0.204754)),
    ('f', 'surface', (0.284794, 0.532034, 0.166237, 0.185573)),
    ('g', 'heat', (0.545103, 0.517419, 0.177835, 0.204754)),
    ('h', 'surface', (0.784794, 0.532034, 0.166237, 0.185573)),
    ('i', 'fork', (0.039948, 0.264125, 0.195876, 0.210364)),
    ('j', 'scatter', (0.313144, 0.294268, 0.167526, 0.174741)),
    ('k', 'scatter', (0.563144, 0.294268, 0.167526, 0.174741)),
    ('l', 'bars', (0.813144, 0.294268, 0.167526, 0.174741)),
    ('m', 'peaks', (0.063144, 0.059371, 0.167526, 0.169132)),
    ('n', 'peaks', (0.313144, 0.059371, 0.167526, 0.169132)),
    ('o', 'bars', (0.563144, 0.059371, 0.167526, 0.169132)),
    ('p', 'bars', (0.813144, 0.059371, 0.167526, 0.169132)),
]
MARKS = None
PROJECTION = {'surface': '3d'}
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


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


def labelbox(ax, xy, text, tint, w=.21, h=.15, fs=6.6):
    x, y = xy
    ax.add_patch(patches.FancyBboxPatch((x-w/2, y-h/2), w, h, boxstyle="round,pad=.006,rounding_size=.025",
                 fc=blend(tint, PAPER, .84), ec=tint, lw=.85, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=4)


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


def sample_lines(kind, rng, i):
    n = 110 if kind in ('events', 'signal', 'ensemble', 'band', 'windows') else 38
    t = np.linspace(0, 1, n)
    k = {'signal': 5, 'step': 3, 'sigmoid': 6, 'residual': 2, 'fan': 4, 'ensemble': 13, 'tail': 1, 'events': 1, 'peak': 1, 'band': 1, 'error': 1, 'windows': 2}.get(kind, 3)
    k = k
    k = k
    d = dict(x=t, series=[], xlabel='Time', ylabel='Value')
    if kind in ('events', 'intervene'):
        d['events'] = [0.2, 0.43, 0.72, 0.82] if kind == 'events' else [0.44]
    if kind in ('windows', 'phases'):
        d['spans'] = [[0.08, 0.21], [0.42, 0.56], [0.75, 0.89]]
    if kind == 'tail':
        d.update(x=t * n + 1, xlabel='Rank', ylabel='Frequency', marks=[3, 14, 28])
    if kind == 'fan':
        d['split'] = 0.46
    for j, label in enumerate(names(k)):
        noise = rng.normal(0, 0.033, n)
        z = 0.42 + 0.1 * j + 0.16 * np.sin(10 * t + 0.6 * j) + noise
        if kind == 'trend':
            z = (0.3 + j * 0.15) * t + 0.15 + np.cumsum(noise) * 0.25
        elif kind == 'band':
            z = 0.25 + 0.35 * t + 0.12 * np.sin(7 * t + i) + noise * 0.65
        elif kind in ('peak', 'peaks', 'error'):
            z = 0.02 + 0.5 * np.exp(-((t - 0.33 - 0.12 * j) / 0.055) ** 2) + np.abs(noise) * 2
        elif kind == 'signal':
            z = np.sin(t * 29 + 0.6 * j) * 0.14 + noise + j + 0.5 * np.exp(-((t - 0.58) / 0.016) ** 2)
        elif kind == 'cum':
            z = np.cumsum(np.abs(noise) + 0.01 * j)
        elif kind == 'step':
            z = np.cumprod(1 - rng.choice([0.0, 0.035 + j * 0.02], n, p=[0.55, 0.45]))
        elif kind == 'intervene':
            z = j * 0.17 + np.where(t < 0.44, 0.32, 0.32 + (0.33 - 0.16 * j) * np.exp(-4 * (t - 0.44))) + noise
        elif kind == 'residual':
            z = np.exp(-t * 2) * np.sin(11 * t + j) * 0.15 + noise
        elif kind == 'windows':
            z = 0.52 + 0.32 * np.sin(6 * np.pi * t + j * np.pi)
        elif kind == 'sigmoid':
            z = 1 / (1 + np.exp(-(6 + 2 * j if i else 10) * (t - (0.5 if i else 0.35 + 0.06 * j))))
        elif kind == 'fan':
            z = 0.18 + 0.19 * t + 0.04 * np.sin(10 * t) + np.maximum(0, t - 0.46) * (0.55 * j - 0.3)
        elif kind == 'ensemble':
            z = 0.2 + 0.53 * (1 - np.exp(-4 * t)) + 0.28 * np.cumsum(noise) * np.exp(-t) + 0.4 * noise
        elif kind == 'decay':
            z = 0.1 + (0.85 - j * 0.08) * np.exp(-(2 + j * 1.9) * t)
        elif kind == 'tail':
            z = 1 / (1 + t * n) ** 1.08
        elif kind == 'response':
            z = 0.09 + (0.75 - 0.11 * j) * (1 - np.exp(-6 * t)) - 0.2 * t ** 2
        s = dict(name=label, y=z)
        if kind in ('band', 'intervene', 'fan', 'error'):
            err = 0.07 + 0.025 * np.cos(12 * t) if kind != 'fan' else 0.25 * np.maximum(0, t - 0.46)
            s.update(lower=z - err, upper=z + err)
        d['series'].append(s)
    return d


def plot_lines(ax, d, kind):
    x = np.asarray(d['x'], float)
    series = d['series']
    ax.grid(axis='y', lw=0.42, color=GRID, alpha=0.85)
    for start, end in d.get('spans', []):
        ax.axvspan(start, end, fc=color(0), alpha=0.28, lw=0)
    for k, pos in enumerate(d.get('events', [])):
        ax.axvline(pos, color=INK, ls='--', lw=0.7)
    if kind == 'residual':
        ax.axhline(0, color=INK, lw=0.7)
    if kind == 'fan':
        ax.axvline(d['split'], ls=':', lw=0.8, color=INK)
    for j, s in enumerate(series):
        y = np.asarray(s['y'], float)
        c = color(j)
        if kind == 'sigmoid':
            c = blend(color(0), PAPER, min(0.82, j / len(series)))
        if 'lower' in s:
            ax.fill_between(x, s['lower'], s['upper'], facecolor=c, alpha=0.19, lw=0)
        if kind == 'ensemble':
            ax.plot(x, y, color=blend(c, INK, 0.4), lw=0.55, alpha=0.29)
        elif kind in ('peak', 'peaks', 'error'):
            ax.vlines(x, 0, y, color=c, lw=0.6, alpha=0.8)
            ax.plot(x, y, color=c, label=s['name'], lw=0.9)
        elif kind == 'step':
            ax.step(x, y, where='post', color=c, label=s['name'], lw=1.25)
            if 'censored' in s:
                idx = np.asarray(s['censored'], int)
                ax.plot(x[idx], y[idx], '+', ms=3.2, color=c)
        else:
            ax.plot(x, y, color=c, label=s['name'], lw=0.9 if kind == 'signal' else 1.25, ls='--' if kind == 'windows' and j else '-', marker='o' if kind in ('residual', 'tail') else None, ms=2.4)
    if kind == 'tail':
        for pos in d['marks']:
            ax.axvline(pos, color=color(1), ls=':', lw=0.8)
    if kind == 'ensemble':
        ax.plot(x, np.mean([s['y'] for s in series], axis=0), color=INK, lw=1.4)
    if kind not in ('ensemble', 'sigmoid', 'windows', 'signal') and len(series) > 1:
        legend(ax)
    ax.margins(x=0.015)


def sample_columns(kind, rng, i):
    n = 5 if kind in ('dotbar', 'bars', 'stack', 'hshare') else 10 if kind == 'waterfall' else 15
    count = 2 if kind in ('bars', 'mirror', 'pyramid') else 3
    categories = names(n)
    if kind == 'waterfall' and False:
        return dict(categories=names(14), changes=np.r_[0.14, np.linspace(0.18, 0.42, 11), -0.56, 0.28], total_name='Net')
    if kind == 'waterfall' and False:
        return dict(categories=names(24), series=[dict(name=c, values=rng.normal(0, 0.22, 24) * np.repeat([0.45, 0.19, 0.37, 0.68, 2.5, 1.3], 4)) for c in names(7)])
    if kind == 'waterfall':
        return dict(categories=categories, changes=[9, -2, 3, -5, 2, 1, -1, -2, 0.4, -0.4], total_name='Net')
    if kind == 'rank':
        count = 1
    if kind == 'diverge':
        count = 1
    if kind == 'limitsBar':
        count = 2
    d = dict(categories=categories, series=[])
    for j, label in enumerate(names(count)):
        v = 0.16 + rng.random(n) * 0.57 + j * 0.045
        if kind == 'diverge':
            v -= 0.44
        if kind in ('balance', 'limitsBar') and j == 1:
            v *= -1
        if kind == 'rank':
            v = np.sort(v)[::-1]
        if kind == 'pyramid':
            v *= np.linspace(0.2, 1, n)
        if kind == 'dotbar':
            d['series'].append(dict(name=label, samples=rng.normal(v[:, None], 0.102, (n, 7))))
        elif d.get('replicates'):
            d['series'].append(dict(name=label, samples=rng.normal(v[:, None], 0.042, (n, 6))))
        else:
            d['series'].append(dict(name=label, values=v))
    if kind == 'stackline':
        d['line'] = dict(name='Target', values=1.35 + 0.34 * np.sin(np.linspace(0, 4, n)))
    return d


def plot_columns(ax, d, kind):
    labels = list(d['categories'])
    x = np.arange(len(labels))
    horiz = kind in ('pyramid', 'mirror', 'rank', 'hshare', 'hstack')
    ax.grid(axis='x' if horiz else 'y', color=GRID, lw=0.42, alpha=0.75)
    if kind == 'waterfall':
        delta = np.asarray(d['changes'], float)
        levels = np.r_[0, np.cumsum(delta)]
        width = 0.74
        if 'yerror' in d:
            scheme = ['#999999', '#ed8434', '#99ca58', '#d90e1b', '#335296', '#e56744', '#718892', '#00a8d4']
            ax.bar(x, delta, bottom=levels[:-1], width=0.83, color=scheme, yerr=d['yerror'], error_kw={'capsize': 2, 'ecolor': INK, 'lw': 0.86})
            ax.hlines(levels[1:-1], x[:-1] + 0.39, x[:-1] + 0.61, color=INK, lw=0.63, ls='--')
            ax.set_xticks(x, labels, rotation=35)
            return
        ax.bar(x, delta, bottom=levels[:-1], width=width, color=[color(0 if a >= 0 else 1) for a in delta], ec=PAPER, lw=0.45)
        ax.hlines(levels[1:], x + 0.5 * width, x + 1 - 0.5 * width, color=INK, lw=0.68, ls='--')
        ax.bar(len(x), levels[-1], width=width, color=INK)
        ax.axhline(0, color=INK, lw=0.65)
        ax.set_xticks(np.arange(len(x) + 1), labels + [d['total_name']])
        return
    series = d['series']
    m = len(series)
    positive = np.zeros(len(x))
    negative = np.zeros(len(x))
    if kind == 'hshare':
        total = np.sum([s['values'] for s in series], axis=0)
    for j, s in enumerate(series):
        c, name = (color(j), s['name'])
        hues = {'N51': ['#131313', '#49387c', '#af1404', '#1e9d9d', '#ffed00', '#75a64c', '#ee9400'], 'N65': ['#fc8153', '#a5eeae', '#a267c4', '#369bd5', '#777777', '#a02cb2', '#dc9edf'], 'N98': ['#f2ac1c', '#59a628', '#b5ce98', '#c1c6c5', '#00a7b9', '#c93c42'], 'N100': ['#159775', '#3eceb9', '#1e7c96', '#fa9020']}
        if ID in hues:
            c = hues[ID][j % len(hues[ID])]
        if kind in ('dotbar', 'bars', 'diverge'):
            pos = x + (j - (m - 1) * 0.5) * 0.81 / m
            kwargs = dict(color=c, label=name, width=0.74 / m, edgecolor=PAPER, linewidth=0.35)
            if kind == 'dotbar' or d.get('replicates'):
                groups = [np.asarray(vals, float) for vals in s['samples']]
                mean = [v.mean() for v in groups]
                sd = [v.std() for v in groups]
                ax.bar(pos, mean, yerr=sd, alpha=0.68, error_kw={'lw': 0.65, 'capsize': 1.7, 'capthick': 0.65, 'ecolor': INK}, **kwargs)
                for a, v in zip(pos, groups):
                    ax.scatter(a + 0.21 / m * np.sin(2.4 * np.arange(len(v))), v, s=6, alpha=0.85, ec=PAPER, lw=0.32, fc=INK, zorder=3)
            else:
                ax.bar(pos, s['values'], **kwargs)
            continue
        values = np.asarray(s['values'], float)
        if kind == 'hshare':
            values = np.divide(values, total, out=np.zeros_like(values), where=total != 0)
        if kind in ('pyramid', 'mirror') and j == 0:
            values = -values
        start = np.where(values >= 0, positive, negative)
        if horiz:
            ax.barh(x, values, left=start, height=0.74, color=c, label=name, edgecolor=PAPER, linewidth=0.33)
        else:
            ax.bar(x, values, bottom=start, width=0.84, color=c, label=name, edgecolor=PAPER, linewidth=0.28)
        positive += np.maximum(values, 0)
        negative += np.minimum(values, 0)
    if 'line' in d:
        trace = d['line']
        ax.plot(x, trace['values'], 'o-', lw=1, ms=2.5, color=INK, label=trace['name'])
    if horiz:
        ax.set_yticks(x, labels)
        ax.invert_yaxis()
        ax.axvline(0, color=INK, lw=0.6)
        if kind in ('pyramid', 'mirror'):
            ax.xaxis.set_major_formatter(lambda z, _: f'{abs(z):g}')
    else:
        step = max(1, len(x) // (4 if small(ax) else 8))
        ax.set_xticks(x[::step], labels[::step])
        ax.axhline(0, color=INK, lw=0.6)
    if m > 1 and d.get('legend', kind in ('bars', 'dotbar', 'stack') and len(PANELS) <= 3):
        legend(ax, columns=min(4, m))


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


def sample_matrix(kind, rng, i):
    if kind == 'matmul':
        return dict(left=rng.integers(1, 5, (4, 5)), right=rng.integers(1, 4, (5, 3)))
    m, n = {'table': (5, 4), 'tokens': (2, 7), 'matrix': (6, 6), 'tiles': (7, 12), 'corr': (9, 9), 'triangle': (8, 8), 'timediff': (14, 30)}.get(kind, (6, 10))
    z = rng.random((m, n))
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
    cmap = scale(div)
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


def sample_field(kind, rng, i):
    if kind == 'points3d':
        points = rng.normal(size=(58, 3))
        return dict(points=points, selected=[3, 10])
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


def sample_scheme(kind,rng,i):
    # 所有节点、文字、坐标和有向连接都在 JSON 中，可改成自己研究的关系。
    labels=STEPS
    if kind in ("fork","join","feedback","pathmodel","exchange","hourglass"):
        labels=labels[:4]
    n=len(labels)
    groups=list(range(n))
    links=[(j,j+1) for j in range(n-1)]
    if kind=="column":
        pos=[(.5,b) for b in np.linspace(.87,.13,n)]
    elif kind in ("cycle","recycle","wheel","hub","flux"):
        centre=kind in ("wheel","hub","flux")
        m=n-int(centre)
        angle=np.pi/2-np.arange(m)*2*np.pi/m
        pos=list(zip(.5+.353*np.cos(angle),.5+.37*np.sin(angle)))
        if centre:
            pos.insert(0,(.5,.5))
            links=[(0,j) if kind=="wheel" or j>m/2 else (j,0) for j in range(1,n)]
        else:
            links.append((n-1,0))
    elif kind in ("fork","join","pathmodel","feedback"):
        pos=[(.14,.5),(.5,.81),(.5,.19),(.86,.5)]
        links=[(0,1),(0,2),(1,3),(2,3)]
        if kind=="join":
            pos=[(.14,.75),(.14,.25),(.51,.5),(.86,.5)]
            links=[(0,2),(1,2),(2,3)]
        if kind=="feedback":
            links.append((3,0))
    elif kind=="hourglass":
        pos=[(.15,.82),(.15,.18),(.53,.5),(.85,.5)]
        links=[(0,2),(1,2),(2,3)]
    elif kind=="lattice":
        labels=labels+["I","II","III"]
        pos=[(x,.78) for x in np.linspace(.14,.86,n)]+[(x,.21) for x in (.23,.5,.77)]
        links=[(j,n+k) for j in range(n) for k in range(3) if k!=j%3]
        groups=groups+[1,2,3]
    elif kind=="exchange":
        pos=[(.22,.75),(.78,.75),(.78,.25),(.22,.25)]
        links.append((3,0))
    else:
        pos=[(x,.52) for x in np.linspace(.12,.88,n)]
    return dict(nodes=[dict(label=s,x=x,y=y,group=g) for s,(x,y),g in zip(labels,pos,groups)],
                links=links)


def plot_scheme(ax,d,kind):
    schematic(ax)
    nodes=d["nodes"]
    width,height=ax.figure.get_size_inches()*np.array([ax.get_position().width,ax.get_position().height])
    vertical=kind=="column"
    bw=.74 if vertical else min(.216,.83/len(nodes)) if kind in ("sequence","pipeline","timeline","process","stages","scheme","boundary","icons") else .223
    bh=min(.158,.63/len(nodes)) if vertical else (.14 if kind in ("wheel","hub","flux","cycle","recycle","lattice") else .225)
    bw=d.get("box_width",bw)
    bh=d.get("box_height",bh)
    pts=np.array([(p["x"],p["y"]) for p in nodes],float)
    if kind=="boundary":
        ax.add_patch(patches.FancyBboxPatch((.23,.18),.54,.68,boxstyle="round,pad=.01,rounding_size=.04",
                     ec=color(1),fc=blend(color(1),PAPER,.92),ls="--",lw=1))
    if kind in ("feedback","cycle","recycle","wheel","flux","hub"):
        ax.add_patch(patches.Ellipse((.5,.5),.73,.76,ec=blend(color(0)),fc=blend(color(0),PAPER,.96),lw=.8))
    if kind=="timeline":
        ax.plot([.07,.93],[.29,.29],lw=.9,c=color(0))
        ax.scatter(pts[:,0],np.full(len(pts),.29),s=16,c=[color(p["group"]) for p in nodes],ec=PAPER,lw=.5)
    if kind=="hourglass":
        for x in [.16,.85]:
            ax.fill([x,.52,x],[.87,.5,.13],fc=blend(color(1)),alpha=.46,lw=0)
    for a,b in d["links"]:
        vec=pts[b]-pts[a]
        ratio=max(abs(vec[0])/bw,abs(vec[1])/bh)
        if ratio<=1:
            continue
        shift=vec*.51/ratio
        bend=.13 if kind in ("cycle","recycle") else (.09 if kind=="lattice" else 0)
        arrow(ax,pts[a]+shift,pts[b]-shift,blend(color(nodes[a]["group"]),INK,.32),.85,bend)
    for j,(p,xy) in enumerate(zip(nodes,pts)):
        x,y=xy
        c=color(p["group"])
        name=p["label"]
        fs=min(9,max(3.6,min(110*bw*width/max(1,len(name)),bh*height*37)))
        if kind=="icons":
            ax.add_patch(patches.Circle((x,.63),min(.069,bw/2),ec=c,fc=blend(c,PAPER,.7),lw=.8))
            ax.text(x,.28,name,ha="center",va="center",fontsize=fs)
        elif kind in ("pipeline","stages"):
            points=[(x-bw/2,y-bh/2),(x+.37*bw,y-bh/2),(x+bw/2,y),(x+.37*bw,y+bh/2),
                    (x-bw/2,y+bh/2),(x-.4*bw,y)]
            ax.add_patch(patches.Polygon(points,fc=blend(c,PAPER,.76),ec=c,lw=.86))
            ax.text(x,y,name,fontsize=fs,ha="center",va="center")
        else:
            labelbox(ax,xy,name,c,bw,bh,fs)


HANDLERS = {
    'bars': (sample_columns, plot_columns),
    'fork': (sample_scheme, plot_scheme),
    'heat': (sample_matrix, plot_matrix),
    'peaks': (sample_lines, plot_lines),
    'scatter': (sample_scatter, plot_scatter),
    'surface': (sample_field, plot_field),
}


if __name__ == "__main__":
    main()
