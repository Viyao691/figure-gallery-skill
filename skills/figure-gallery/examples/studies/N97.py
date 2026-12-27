"""N97 · 相对环境阈值的极坐标分组柱
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41893-022-01054-9/figures/2

python N97.py --write-example demo.json
python N97.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, rc_context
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


INK = "#1c2024"
GRID = "#dee1e3"
STYLE.update({"font.family": ["Arial", "DejaVu Sans", "Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.74,"hatch.linewidth":.36})
ID = 'N97'
SEED = 97
PALETTE = ['#0097A2', '#F6A800', '#FF0000', '#FDE9BF']
SIZE = (6.9, 7.257)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'rose', (0.050725, 0.063387, 0.918841, 0.899408)),
]
MARKS = None
PROJECTION = {'rose': 'polar'}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def make_example():
    """仅示例模式调用。所有数据均为演示值。"""
    rng = np.random.default_rng(SEED)
    doc = {"_demo": True}
    for i, (key, kind, rect) in enumerate(PANELS):
        doc[key] = HANDLERS[kind][0](kind, rng, i)
    return study_example(doc)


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
        main_axes=[]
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
            check_panel(data,kind,key)
            main_axes.append(ax)
            HANDLERS[kind][1](ax, data, kind)
            panel_style(ax,data,kind,i)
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
        style_legend(fig,main_axes)
        if demo:
            fig.text(.99, .04/SIZE[1], f"{ID}   /   " + ("TRANSFER TEST" if spec.get("_case") else "DEMO DATA   ·   STYLE STUDY"), ha="right",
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
    stem = ID + ("_trial" if spec.get("_case") else "_demo" if spec.get("_demo", False) else "")
    with rc_context(STYLE):
        fig = render(spec, root)
        for extension in args.format:
            target = args.out / (stem + "." + extension)
            meta = {"Creator": None, "Date": None} if extension == "svg" else (
                {"Creator": None, "Producer": None, "CreationDate": None} if extension == "pdf" else {"Software": None})
            fig.savefig(target, dpi=300, metadata=meta)
            print(target)


def sample_polar(kind, rng, i):
    n = {'clock': 24, 'radar': 6, 'boundaryRose': 9, 'limits': 12}.get(kind, 10)
    n = 32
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
    ax.spines['polar'].set_visible(True)
    ax.bar(ang, v, width=width * 0.97, color=[['#5a5a5a', '#08a3ac', '#ef9b12', '#de1d1a'][k % 4] for k in range(n)], ec=INK, lw=0.34)
    ax.bar(ang, [0.14] * n, width=width, bottom=1.67, fc='#e6e6e6', ec='#555555', lw=0.32)
    ax.plot(np.linspace(0, 2 * np.pi, 120), np.ones(120), ls='--', lw=0.87, c='#db3049')
    step = 2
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


def study_example(doc):
    return doc


def check_panel(d, kind, key):
    for s in d.get('series', []):
        if not isinstance(s, dict):
            continue
        if 'low' in s and 'value' in s:
            values = np.array([s['low'], s['value'], s['high']], float)
            if not np.isfinite(values).all() or (np.diff(values, axis=0) < 0).any():
                raise ValueError(key + ' 区间必须覆盖点估计，且端点和估计均须有限')
        if 'y' in s:
            x = s['x'] if 'x' in s else d['x']
            if len(s['y']) != len(x):
                raise ValueError(key + ' 横纵数据长度不一致')
            if kind in ('fit', 'multiFit', 'quadratic') and len(set(x)) < (3 if kind == 'quadratic' else 2):
                raise ValueError(key + ' 拟合需要不同横坐标')
            if 'lower' in s or 'upper' in s:
                lo, hi = (np.asarray(s['lower']), np.asarray(s['upper']))
                if len(lo) != len(x) or len(hi) != len(x) or (not (lo <= hi).all()):
                    raise ValueError(key + ' 包络上下界或长度错误')
        if 'samples' in s and 'categories' in d:
            if len(s['samples']) != len(d['categories']) or not all((len(v) for v in s['samples'])):
                raise ValueError(key + ' 分组和样本数量不匹配或有空组')
    if kind == 'zoom':
        x0, x1, y0, y1 = d['zoom']
        if x0 >= x1 or y0 >= y1 or (not any((x0 <= v <= x1 for v in d['x']))):
            raise ValueError(key + ' 放大窗范围无效')
    if kind in ('matrix', 'table') and np.shape(d['values']) != (len(d['rows']), len(d['columns'])):
        raise ValueError(key + ' 矩阵形状须与行列标记相符')


def panel_style(ax, d, kind, i):
    labels = d['categories']
    step = 4
    ax.set_xticks(np.arange(0, len(labels), step) * 2 * np.pi / len(labels), labels[::step], fontsize=8.4)
    ax.tick_params(pad=2.1)
    ax.grid(alpha=0.43, lw=0.5)
    for a in np.arange(0, len(labels), step) * 2 * np.pi / len(labels):
        ax.plot([a - 0.5 * np.pi * 2 / len(labels)] * 2, [0, 1.81], c='#383838', lw=0.65)
    if 'guide' in d:
        for item in d['guide']:
            ax.annotate(item['label'], xy=item['xy'], xytext=item['at'], textcoords='axes fraction', fontsize=7, ha='center', va='center', arrowprops=dict(arrowstyle='->', lw=0.78, color=INK))


def style_legend(fig, axes):
    """为同一语义的系列共用底部图例。"""


HANDLERS = {
    'rose': (sample_polar, plot_polar),
}


if __name__ == "__main__":
    main()
