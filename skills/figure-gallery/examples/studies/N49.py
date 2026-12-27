"""N49 · 逐小时电力调度的多情景堆叠图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-020-16184-x/figures/3

python N49.py --write-example demo.json
python N49.py --data demo.json --out result --format svg pdf png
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
ID = 'N49'
SEED = 49
PALETTE = ['#FFFF04', '#35D535', '#FF0204', '#FFAA05']
SIZE = (6.9, 9.987)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'dispatch', (0.071014, 0.803568, 0.907246, 0.169397)),
    ('b', 'dispatch', (0.071014, 0.562079, 0.907246, 0.169397)),
    ('c', 'dispatch', (0.071014, 0.32059, 0.907246, 0.169397)),
    ('d', 'dispatch', (0.071014, 0.099127, 0.907246, 0.149372)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_area(kind, rng, i):
    x = np.arange(168)
    sun = np.maximum(0, np.sin((x % 24 - 6) * np.pi / 12))
    load = 0.32 + 0.3 * np.sin(0.3 * x + i) ** 2
    v = load * 1.34 + 0.06 * np.sin(0.9 * x) - 0.3 * sun
    return dict(x=x, series=[dict(name=tag, values=y) for tag, y in zip(['Base', 'Peaking', 'Solar', 'Supply', 'Storage', 'Balance'], [0.32 + 0 * x, 0.34 * load, 0.28 * sun, 0.15 + v * 0.11, -0.28 + 0 * x, -0.22 * sun])], line=dict(name='Load', values=load + 0.35))
    x = np.linspace(0, 24, 49)
    series = []
    for j, label in enumerate(names(4)):
        v = np.maximum(0, 0.5 + np.sin(x * (0.22 + 0.02 * j) + j + i * 0.28) + rng.normal(0, 0.061, len(x)))
        if kind == 'dispatch' and j == 3:
            v = -v
        series.append(dict(name=label, values=v))
    d = dict(x=x, series=series)
    if kind == 'dispatch':
        d['line'] = dict(name='Demand', values=1.6 + 0.62 * np.cos(0.35 * x))
    return d


def plot_area(ax, d, kind):
    x = np.asarray(d['x'], float)
    series = d['series']
    y = np.asarray([s['values'] for s in series], float)
    styles = d.get('styles', [color(i) for i in range(len(series))])
    styles = ['#181818', '#55a931', '#ffeb09', '#95ce35', '#111111', '#cd3434']
    ax.set_xticks(np.arange(0, 169, 24))
    ax.grid(axis='x', color=GRID, lw=0.52)
    ax.stackplot(x, np.maximum(0, y), colors=styles, labels=[s['name'] for s in series], alpha=0.88, linewidth=0)
    if np.min(y) < 0:
        ax.stackplot(x, np.minimum(0, y), colors=styles, alpha=0.88, linewidth=0)
        ax.axhline(0, lw=0.6, color=INK)
    if 'line' in d:
        ax.plot(x, d['line']['values'], color=INK, lw=0.92, label=d['line']['name'])
    ax.margins(x=0, y=0.025)
    if len(PANELS) > 24:
        ax.set_xticks([])
        ax.set_yticks([])
    if len(PANELS) <= 3:
        legend(ax)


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
    if kind in ('bars', 'stack', 'stackline', 'diverge', 'waterfall', 'rank', 'hstack', 'dotbar', 'dispatch'):
        ax.grid(False)
        ax.set_xticks(np.linspace(min(d['x']), max(d['x']), 8))
        ax.grid(axis='x', lw=0.46, color='#aeaeae', ls='--')
    if 'guide' in d:
        for item in d['guide']:
            ax.annotate(item['label'], xy=item['xy'], xytext=item['at'], textcoords='axes fraction', fontsize=7, ha='center', va='center', arrowprops=dict(arrowstyle='->', lw=0.78, color=INK))


def style_legend(fig, axes):
    """为同一语义的系列共用底部图例。"""
    pairs = {}
    for ax in axes:
        h, s = ax.get_legend_handles_labels()
        for obj, key in zip(h, s):
            if key and key not in pairs:
                pairs[key] = obj
    if len(pairs) > 10:
        raise ValueError('共享图例超过 10 项，请统一各面板的系列名称或单独设置图例')
    if pairs:
        fig.legend(pairs.values(), pairs, loc='lower center', bbox_to_anchor=(0.5, 0.105 / SIZE[1]), fontsize=6.6, ncol=min(10, len(pairs)), handlelength=1.74, columnspacing=1.3, handletextpad=0.45, borderaxespad=0.25, frameon=False)


HANDLERS = {
    'dispatch': (sample_area, plot_area),
}


if __name__ == "__main__":
    main()
