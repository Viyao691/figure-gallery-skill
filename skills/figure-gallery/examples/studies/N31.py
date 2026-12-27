"""N31 · 精确率与召回率的双层箱线图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-07145-1/figures/2

python N31.py --write-example demo.json
python N31.py --data demo.json --out result --format svg pdf png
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


INK = "#1c2024"
GRID = "#dee1e3"
STYLE.update({"font.family": ["Arial", "DejaVu Sans", "Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.74,"hatch.linewidth":.36})
ID = 'N31'
SEED = 31
PALETTE = ['#DF7F26', '#467DA9', '#814F23', '#354E65']
SIZE = (6.9, 6.388)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'returnbox', (0.125, 0.606, 0.842, 0.333)),
    ('b', 'returnbox', (0.125, 0.129, 0.842, 0.328)),
]
MARKS = [[0.002, 0.033], [0.002, 0.517]]
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_reliability(kind,rng,i):
    leads = kind=="leadbox"
    labels = ["0 (Ref)"]+[str(x) for x in range(8)] if leads else ["1","2","5","10"]
    legend = ["Baseline","Model"] if leads else ["Model","Baseline"]
    d=dict(categories=labels, xlabel="Lead time (days)" if leads else "Return period",
           ylabel="F1 score" if leads else ["Precision","Recall"][i], font=7.1 if leads else 10.2,
           letter_size=9 if leads else 14, ylim=[-.05,1.05], series=[], legend=i==0,
           reference_series=0 if leads else 1, reference_group=0, whisker_iqr=1.5)
    if leads:
        d["title"]=["1-year events","2-year events","5-year events","10-year events"][i]
    for j,method in enumerate(["Score"] if leads else legend):
        samples=[]
        for k in range(len(labels)):
            size=[862,704,428,189][i] if leads else 840-27*i-36*k
            if leads:
                mu = [.33,.31,.29,.04][i] if k==0 else .41-.017*k-.023*i
                sigma = [.27,.32,.44,.64][i] if k==0 else [.16,.21,.35,.49][i]+.004*k
            else:
                mu=([.41,.4,.36,.35] if j==0 else [.35,.32,.22,.17])[k]-.04*i
                sigma=.265+.023*k+.016*i
            samples.append(rng.normal(mu,sigma,size).clip(0,1))
        d["series"].append(dict(name=method,samples=samples))
    return d


def plot_reliability(ax,d,kind):
    leads=kind=="leadbox"
    n=len(d["categories"])
    groups=d["series"]
    ink="#171717"
    ax.set_xlim(-.55 if leads else -.68,n-.45 if leads else n-.32)
    ax.set_yticks([0,.5,1],["0","0.5","1.0"])
    ax.tick_params(length=4 if leads else 6,pad=4 if leads else 7,colors=ink)
    for j,group in enumerate(groups):
        if len(group["samples"])!=n:
            raise ValueError("categories 与 samples 的分组数须一致")
        for k,values in enumerate(group["samples"]):
            c=color(int(k==0) if leads else j)
            pos=k if leads else k+(j-(len(groups)-1)/2)*.8/len(groups)
            ax.boxplot([values],positions=[pos],widths=.8/len(groups),patch_artist=True,
                       manage_ticks=False,showfliers=False,whis=d.get("whisker_iqr",1.5),
                       boxprops=dict(facecolor=c,edgecolor=ink,lw=.78),
                       whiskerprops=dict(lw=.74,color=ink),capprops=dict(lw=.74,color=ink),
                       medianprops=dict(lw=.92,color=ink))
    # 原图蓝线跨全部分组，取基线序列在指定分组的中位数。
    j=d.get("reference_series",0 if leads else 1)
    if j is not None:
        ref=groups[j]["samples"][d.get("reference_group",0)]
        ax.axhline(np.median(ref),.05,.95,color=color(1),ls=(0,(7,3)),lw=1.1,zorder=4)
    ticks=list(d["categories"])
    if not leads:
        for k,label in enumerate(ticks):
            counts=[len(g["samples"][k]) for g in groups]
            sample_size="/".join(map(str,counts)) if len(set(counts))>1 else str(counts[0])
            ticks[k]=f"{label} ($N$ = {sample_size})"
    elif "title" in d:
        sizes={len(v) for v in groups[0]["samples"]}
        suffix=f" ($N$ = {sizes.pop():,})" if len(sizes)==1 else ""
        ax.set_title(d["title"]+suffix,fontsize=7.3,pad=5)
    ax.set_xticks(range(n),ticks)
    if d["legend"]:
        order=[1,0] if leads else range(len(groups))
        handles=[patches.Patch(fc=color(j),ec=ink,lw=.68,label=name)
                 for j,name in zip(order, d["model_names"] if leads else [g["name"] for g in groups])]
        ax.figure.legend(handles=handles,loc="upper center",bbox_to_anchor=(.56,.998),
                         ncol=len(handles),fontsize=7.2 if leads else 10.6,borderaxespad=0,
                         handlelength=2.2,columnspacing=4,handletextpad=.7)


def study_example(doc):
    return doc


def check_panel(d, kind, key):
    if not d["series"] or not d["categories"]:
        raise ValueError(key + " 请提供序列和分组")
    for group in d["series"]:
        for sample in group["samples"]:
            values = np.asarray(sample, float)
            if values.ndim != 1 or not np.isfinite(values).all() or ((values < 0) | (values > 1)).any():
                raise ValueError(key + " 精确率和召回率须为 0 到 1 的有限数值")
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
    ax.grid(False)
    for line in ax.lines:
        line.set_linewidth(max(line.get_linewidth(), 0.83))
    if 'guide' in d:
        for item in d['guide']:
            ax.annotate(item['label'], xy=item['xy'], xytext=item['at'], textcoords='axes fraction', fontsize=7, ha='center', va='center', arrowprops=dict(arrowstyle='->', lw=0.78, color=INK))


def style_legend(fig, axes):
    """为同一语义的系列共用底部图例。"""


HANDLERS = {
    'returnbox': (sample_reliability, plot_reliability),
}


if __name__ == "__main__":
    main()
