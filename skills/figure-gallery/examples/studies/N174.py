"""N174 · 全球雨量站密度的环形比较
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10300-5/figures/2

python N174.py --write-example demo.json
python N174.py --data demo.json --out result --format svg pdf png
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


ID = 'N174'
SEED = 174
PALETTE = ['#448092', '#F68C4D', '#8693B5', '#4EBCD6']
SIZE = (6.9, 5.645)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'rose', (0.050725, 0.500607, 0.418841, 0.451559)),
    ('b', 'rose', (0.550725, 0.500607, 0.418841, 0.451559)),
    ('c', 'strip', (0.071014, 0.115155, 0.24058, 0.291557)),
    ('d', 'strip', (0.404348, 0.115155, 0.24058, 0.291557)),
    ('e', 'strip', (0.737681, 0.115155, 0.24058, 0.291557)),
]
MARKS = None
PROJECTION = {'rose': 'polar'}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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


def sample_polar(kind, rng, i):
    n = {'clock': 24, 'radar': 6, 'boundaryRose': 9, 'limits': 12}.get(kind, 10)
    n = 52
    series = [dict(name=label, values=rng.uniform(0.35, 1.5, n)) for label in names(3 if kind in ('radar', 'rose') else 1)]
    d = dict(categories=names(n) if kind != 'clock' else list(map(str, range(24))), series=series)
    if kind == 'clock' and False:
        d.update(hours=rng.uniform(0, 2 * np.pi, 7), size=rng.uniform(0.24, 0.8, 7))
    d.update(series=series[:1], group=i)
    if kind == 'boundaryRose':
        d['boundary'] = 0.54
        d['series'][0]['values'] = rng.uniform(0.26, 0.72, n)
        d['series'][0]['values'][[0, 3, 4, 7]] = [0.94 + 0.1 * i, 1.24, 0.89, 0.92]
        d['levels'] = [0.45, 0.69, 0.91]
        return d
    if kind == 'limits':
        d['series'][0]['values'] = rng.uniform(0.01, 0.26, n)
        d['series'][0]['values'][[0, 4, 6, 8, 10]] = [[0.01, 0.48, 1.75][i], 0.59, 0.76, 0.43, 0.65]
        d['inside'] = rng.uniform(0.1, 0.75, n)
    if kind in ('limits', 'rose', 'boundaryRose'):
        d['boundary'] = 1.0
    return d


def plot_polar(ax, d, kind):
    labels = d['categories']
    n = len(labels)
    ang = np.arange(n) * 2 * np.pi / n
    width = 2 * np.pi / n
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.spines['polar'].set_visible(False)
    ax.grid(color=GRID, lw=0.55)
    ax.set_yticklabels([])
    step = 3 if kind == 'clock' else 1
    ax.set_xticks(ang[::step], labels[::step])
    ax.tick_params(labelsize=5.8, pad=0)
    series = d['series']
    v = np.asarray(series[0]['values'])
    ax.bar(ang, v, width=width * 0.91, bottom=0.48, color='#33728a', ec=PAPER, lw=0.24)
    ax.bar(ang, 0.25 * v, width=width * 0.91, bottom=0.48 + v, color='#ed8650', lw=0)
    step = 4
    ax.set_xticks(ang[::step], labels[::step])
    return
    if kind == 'boundaryRose':
        ax.set(ylim=(0, 1.45))
        for j, (low, high) in enumerate(zip([0] + list(d['levels']), list(d['levels']) + [np.inf])):
            vals = np.asarray(series[0]['values'])
            ax.bar(ang, np.clip(vals - low, 0, high - low), width=width * 0.99, bottom=low, fc=['#669b48', '#f1d421', '#f3a326', '#d7681d'][j], ec='none')
        theta = np.linspace(0, 2 * np.pi, 150)
        for a in ang - width * 0.5:
            ax.plot([a, a], [0, 1.37], c=INK, lw=0.82)
        for r in d['levels']:
            ax.plot(theta, [r] * 150, c=INK, lw=0.48)
        ax.grid(False)
        return
    if kind == 'limits':
        ax.set_ylim(0, 2.04)
        ax.grid(False)
    for j, s in enumerate(series):
        y = np.asarray(s['values'])
        if kind == 'radar':
            a = np.r_[ang, ang[0]]
            vals = np.r_[y, y[0]]
            ax.fill(a, vals, color=color(j), alpha=0.12)
            ax.plot(a, vals, 'o-', lw=0.98, ms=2.5, c=color(j), label=s['name'])
        elif kind == 'limits':
            edge = d['boundary']
            inner = np.asarray(d['inside'])
            ax.bar(ang, [0.28] * n, bottom=edge - 0.28, width=width, color='#7cab54', lw=0)
            ax.bar(ang, y, bottom=edge, width=width * 0.97, color='#c0003b', lw=0)
            ax.bar(ang, inner * 0.55, bottom=edge - 0.28 - inner * 0.55, width=width * 0.94, color='#bc1545', lw=0)
            for radius, c in ((0.76, '#276f42'), (0.98, '#285c2c'), (0.69, '#24643c')):
                ax.plot(np.linspace(0, 2 * np.pi, 125), [radius] * 125, c=c, lw=1.15)
        else:
            dx = width / len(series)
            pos = ang + dx * (j - (len(series) - 1) / 2)
            ax.bar(pos, y, width=dx * 0.92, fc=color(j), ec=PAPER, lw=0.35, alpha=0.9, label=s['name'])
    if 'boundary' in d:
        ax.plot(np.linspace(0, 2 * np.pi, 150), [d['boundary']] * 150, color=INK, lw=0.7, ls='--')
    if len(PANELS) == 1 and len(series) > 1:
        ax.legend(loc='upper left', bbox_to_anchor=(0.85, 0.99), fontsize=6)


HANDLERS = {
    'rose': (sample_polar, plot_polar),
    'strip': (sample_distribution, plot_distribution),
}


if __name__ == "__main__":
    main()
