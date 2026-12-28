"""N74 · 固定坐标的多指标响应散点组图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-64179-3/figures/5

python N74.py --write-example demo.json
python N74.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
from matplotlib.figure import Figure
from matplotlib.image import imread
from matplotlib.lines import Line2D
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


INK = "#181b1e"
GRID = "#dfe1e4"
STYLE.update({"font.family": ["Arial","DejaVu Sans","Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.73,"hatch.linewidth":.36,"savefig.facecolor":"white"})
ID = 'N74'
SEED = 74
PALETTE = ['#28359d', '#76cade', '#a6fae7', '#e9e884', '#7c190a']
SIZE = (8.05, 7.64)
PANELS = [
    ('a', 'metricCloud', (0.091, 0.581, 0.202, 0.306)),
    ('b', 'metricCloud', (0.34, 0.581, 0.202, 0.306)),
    ('c', 'metricCloud', (0.091, 0.114, 0.202, 0.309)),
    ('d', 'metricCloud', (0.34, 0.114, 0.202, 0.309)),
    ('e', 'metricCloud', (0.6, 0.114, 0.379, 0.773)),
]
MARKS = [[0.013, 0.987, 'A'], [0.292, 0.987, 'B'], [0.013, 0.53, 'C'], [0.292, 0.53, 'D'], [0.55, 0.987, 'E']]
DESIGN = {'font': 7.6}


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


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


def trial_cloud(rng, i, n):
    """演示多峰点云。每个样本有横、纵坐标和类别，汇总面板使用全部行。"""
    if None is not None:
        x = rng.beta(1.1 + 0.4 * i, 1.8, n)
        y = np.sin(x * np.pi) * 0.37 + 0.25 * x + 0.036 * i + rng.normal(0, 0.067, n)
        group = np.clip(np.floor((y + 0.2) * 3.2), 0, 3).astype(int)
        return (x, y, group)
    p = [(0.08, 0.26, 0.4, 0.26), (0.96, 0.04, 0, 0), (0.92, 0.08, 0, 0), (0.04, 0.08, 0.31, 0.57), (0.19, 0.07, 0.63, 0.11), (0.4, 0.085, 0.48, 0.035)][i]
    group = rng.choice(4, n, p=p)
    x = 2.2 * rng.beta(1.38, 2.13, n)
    y = 2.38 + 0.98 * x + rng.normal(0.64, 0.51, n)
    if i in (1, 2):
        x = 0.62 * rng.beta(0.74, 3.8, n)
        y = rng.normal(5.31, 0.35, n) - 0.67 * x
    if i == 3:
        x = 0.4 * rng.beta(0.85, 3, n)
        y = rng.normal(4.39, 0.41, n)
    if i == 4:
        x += 0.3
        y = 2.19 + 0.8 * x + rng.normal(0.5, 0.32, n)
    if i == 5:
        y = 2 + 0.57 * x + rng.exponential(0.21, n)
    return (x, y, group)


def sample_responses(rng):
    sample = [trial_cloud(rng, i, 730) for i in range(6)]
    x, y = [np.concatenate(v) for v in zip(*sample)][:2]
    a = (x - x.min()) / np.ptp(x)
    b = (y - y.min()) / np.ptp(y)
    scores = [1 - b + 0.44 * a, 0.78 - b + np.sin(6 * b) * 0.27, (0.73 - b) * np.sin(a * 6.4 - 1.3), (0.71 - b) * np.cos(b * 8 + 2)]
    scores = [v + rng.normal(0, 0.062, len(x)) for v in scores]
    overall = np.mean([(s - s.min()) / np.ptp(s) for s in scores], axis=0)
    labels = ['Persistence', 'Relative change', 'Total yield', 'Revenue', 'Mean score']
    doc = {}
    for i, v in enumerate(scores + [overall]):
        d = dict(x=x, y=y, value=v, title=labels[i], tail=0.05, cut=0.64, xlim=tight_limits(x), ylim=tight_limits(y))
        if i:
            d.update(position_source='a')
            del d['x'], d['y']
        if i == 2:
            d['ylabel'] = 'Group mean'
        if i == 4:
            d['xlabel'] = 'Within-group standard deviation'
        doc[chr(97 + i)] = d
    return doc


def draw_metricCloud(ax,d,i):
    x,y=paired(d)
    z=vector(d["value"],"着色指标")
    q=d.get("tail",0)
    if len(z)!=len(x) or not 0<=q<.5:raise ValueError("逐点颜色或尾部分位点有误")
    a,b=np.quantile(z,[q,1-q])
    cmap=colors.LinearSegmentedColormap.from_list("tails",PALETTE)
    mid=(z>=a)&(z<=b)
    if "cut" in d:ax.axvline(d["cut"],color="#333",lw=.7,ls="--",zorder=0)
    ax.scatter(x[~mid],y[~mid],s=12.3,c=np.where(z[~mid]<a,PALETTE[0],PALETTE[-1]),alpha=.79,lw=0)
    obj=ax.scatter(x[mid],y[mid],c=z[mid],s=10.6,lw=0,cmap=cmap,norm=colors.Normalize(a,b),alpha=.86)
    ax.set(xlim=d["xlim"],ylim=d["ylim"])
    ax.xaxis.set_major_locator(MaxNLocator(4))
    ax.yaxis.set_major_locator(MaxNLocator(5))
    ax.tick_params(labelsize=7.1,pad=1.5,length=2.1)
    if d.get("ylabel"):ax.set_ylabel(d["ylabel"],fontsize=10,weight="bold",y=1.23)
    if d.get("xlabel"):ax.set_xlabel(d["xlabel"],fontsize=9.5,weight="bold",x=-.25,labelpad=7)
    tall=i==4
    sub=ax.inset_axes([.464,1.067 if tall else 1.163,.5,.039 if tall else .102])
    from matplotlib.cm import ScalarMappable
    sm=ScalarMappable(norm=obj.norm,cmap=cmap)
    cb=ax.figure.colorbar(sm,cax=sub,orientation="horizontal",ticks=np.linspace(a,b,4),format="%.2g")
    cb.outline.set_visible(False)
    cb.solids.set_rasterized(False)
    sub.tick_params(labelsize=5.3,length=1.6,pad=.3,labelrotation=30)
    ax.text(.418,1.085 if tall else 1.211,d['title'],fontsize=6.7,va="center",ha="right",transform=ax.transAxes)


def page_sample():
    """生成固定随机种子的可编辑演示值。"""
    doc = EXAMPLE(np.random.default_rng(SEED))
    doc["_demo"] = True
    return doc


def page_check(spec):
    if not isinstance(spec,dict):
        raise ValueError("需要按面板组织的 JSON 输入")
    if type(spec.get("_demo")) is not bool:
        raise ValueError("_demo 需为布尔值")
    for key,kind,rect in PANELS:
        if not isinstance(spec.get(key),dict):
            raise ValueError("缺少面板 "+key)
    json.dumps(spec,default=normalise,allow_nan=False)


def page_paint(ax,data,index=0):
    """在指定轴内画一个组件。面板定位和字母标注由调用方设置。"""
    key,kind,rect=PANELS[index]
    with rc_context(STYLE):
        fs=data.get('font',DESIGN.get('font',7.7))
        if getattr(ax,"name","rectilinear")=="rectilinear":
            ax.spines[["top","right"]].set_visible(False)
            ax.xaxis.set_major_locator(MaxNLocator(5))
            ax.yaxis.set_major_locator(MaxNLocator(5))
        ax.tick_params(labelsize=fs,pad=2)
        ax.set_axisbelow(True)
        DRAW[kind](ax,data,index)
        return ax


def page_data(spec,index,root=Path(".")):
    """读取本面板和它引用的同页字段。演示标记与素材目录统一取自整页。"""
    key,kind,rect=PANELS[index]
    d=dict(spec[key])
    if loc:=d.get("position_source"):
        d.update(x=spec[loc]["x"],y=spec[loc]["y"])
    d.update(_demo=spec.get("_demo",False),_root=root)
    return d


def page_render(spec,root=Path(".")):
    """只按给出的数据绘制。相对素材路径以输入文件所在目录为准。"""
    page_check(spec)
    demo=spec["_demo"]
    with rc_context(STYLE):
        fig=Figure(figsize=SIZE,facecolor=PAPER)
        for i,(key,kind,rect) in enumerate(PANELS):
            d=page_data(spec,i,root)
            ax=fig.add_axes(rect,projection=DESIGN.get("proj",{}).get(kind))
            page_paint(ax,d,i)
            if MARKS[i]:
                x,y,*label=MARKS[i]
                default=label[0] if label else key.upper() if ID.startswith("S") else key
                fig.text(x,y,d.get("panel_label",default),fontsize=d.get("letter_size",DESIGN.get('letter',10)),
                         va="top",weight="bold",color=DESIGN.get('letter_color',INK))
        if DESIGN.get("same_y"):
            limits=np.array([ax.get_ylim() for ax in fig.axes]);lo,hi=limits.min(),limits.max()
            for a in fig.axes:a.set_ylim(lo,hi)
        if demo:
            fig.text(.99,.036/SIZE[1],ID+"   /   "+"DEMO DATA",
                     ha="right",va="bottom",color="#596b77",fontsize=DESIGN.get("foot",6.2))
        return fig


def vector(values,label='数据',minimum=1):
    arr=np.asarray(values,float)
    if arr.ndim!=1 or len(arr)<minimum or not np.isfinite(arr).all():
        raise ValueError(label+" 应是一维有限数值，长度至少为 "+str(minimum))
    return arr


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


DRAW = {
    'metricCloud': draw_metricCloud,
}
EXAMPLE = sample_responses
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
