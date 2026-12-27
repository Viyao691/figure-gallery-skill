"""S65 · 群体活动的多尺度关联
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC7616439/figure/F2/

python S65.py --write-example demo.json
python S65.py --data demo.json --out result --format svg pdf png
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


ID = 'S65'
SEED = 1065
PALETTE = ['#272974', '#FBD7D9', '#E91E24', '#A569A5']
SIZE = (13.58, 20.676)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'cloud', (0.036082, 0.896765, 0.095729, 0.090176)),
    ('b', 'cloud', (0.036082, 0.771765, 0.095729, 0.090176)),
    ('c', 'cloud', (0.17894, 0.896765, 0.095729, 0.090176)),
    ('d', 'cloud', (0.17894, 0.771765, 0.095729, 0.090176)),
    ('e', 'cloud', (0.321797, 0.896765, 0.095729, 0.090176)),
    ('f', 'cloud', (0.321797, 0.771765, 0.095729, 0.090176)),
    ('g', 'cloud', (0.464654, 0.896765, 0.095729, 0.090176)),
    ('h', 'cloud', (0.464654, 0.771765, 0.095729, 0.090176)),
    ('i', 'cloud', (0.607511, 0.896765, 0.095729, 0.090176)),
    ('j', 'cloud', (0.607511, 0.771765, 0.095729, 0.090176)),
    ('k', 'cloud', (0.750368, 0.896765, 0.095729, 0.090176)),
    ('l', 'cloud', (0.750368, 0.771765, 0.095729, 0.090176)),
    ('m', 'boxdots', (0.893225, 0.771765, 0.095729, 0.215176)),
    ('n', 'line', (0.036082, 0.521765, 0.286205, 0.215176)),
    ('o', 'step', (0.369416, 0.521765, 0.286205, 0.215176)),
    ('p', 'heat', (0.69244, 0.512575, 0.292096, 0.224366)),
    ('q', 'embed', (0.036082, 0.271765, 0.452872, 0.215176)),
    ('r', 'corr', (0.525773, 0.262575, 0.208763, 0.224366)),
    ('s', 'corr', (0.775773, 0.262575, 0.208763, 0.224366)),
    ('t', 'split', (0.036082, 0.031438, 0.286205, 0.205503)),
    ('u', 'split', (0.369416, 0.031438, 0.286205, 0.205503)),
    ('v', 'split', (0.702749, 0.031438, 0.286205, 0.205503)),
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


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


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


def sample_distribution(kind, rng, i):
    m = 2 if kind in ('boxpairs', 'split', 'paired', 'pair') else 1
    count = 4 if kind in ('split', 'pair', 'paired') else 5
    count = count
    categories = names(count)
    d = dict(categories=categories, series=[], ylabel='Response')
    for j in range(m):
        groups = []
        for k in range(len(d['categories'])):
            n = max(18, 50 - k * 4) if kind not in ('pair', 'paired') else 12
            mu = 0.39 + 0.21 * np.sin(0.82 * k + 0.34 * i) + 0.09 * j
            if kind in ('pair', 'paired') and j:
                values = d['series'][0]['samples'][k] + rng.normal(0.09, 0.04, n)
            else:
                values = rng.normal(mu, 0.095, n).clip(0, 1)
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
    k, n = (1, 570)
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
        if kind == 'cloud':
            x = rng.uniform(0, 1, n)
            y = 0.23 + 0.53 * x + rng.normal(0, 0.098, n)
            y = rng.uniform(0, 1, n)
            y = 0.05 + 0.94 * y * (0.6 + 0.33 * np.sin(4 * x)) + 0.24 * x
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
        if kind == 'cloud':
            c = '#363636' if ID.startswith('N') else '#262674'
            ax.scatter(x, y, s=4.2 if ID.startswith('N') or True else 3.4, lw=0, color=c, alpha=0.66)
            if ID.startswith('N') or True:
                ax.axhline(np.mean(y), lw=0.48, color=INK)
                ax.axvline(np.median(x), lw=0.48, color=INK)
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


HANDLERS = {
    'boxdots': (sample_distribution, plot_distribution),
    'cloud': (sample_scatter, plot_scatter),
    'corr': (sample_matrix, plot_matrix),
    'embed': (sample_scatter, plot_scatter),
    'heat': (sample_matrix, plot_matrix),
    'line': (sample_lines, plot_lines),
    'split': (sample_distribution, plot_distribution),
    'step': (sample_lines, plot_lines),
}


if __name__ == "__main__":
    main()
