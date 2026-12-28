"""N54 · 不同阶段的分裂小提琴误差矩阵
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-66819-0/figures/5

python N54.py --write-example demo.json
python N54.py --data demo.json --out result --format svg pdf png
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
ID = 'N54'
SEED = 54
PALETTE = ['#ebc8c1', '#6771b2', '#011658', '#ca6772']
SIZE = (6.37, 7.48)
PANELS = [
    ('a', 'halfViolin', (0.113, 0.679, 0.275, 0.263)),
    ('b', 'halfViolin', (0.399, 0.679, 0.275, 0.263)),
    ('c', 'halfViolin', (0.685, 0.679, 0.275, 0.263)),
    ('d', 'halfViolin', (0.113, 0.39, 0.275, 0.261)),
    ('e', 'halfViolin', (0.399, 0.39, 0.275, 0.261)),
    ('f', 'halfViolin', (0.685, 0.39, 0.275, 0.261)),
    ('g', 'halfViolin', (0.113, 0.106, 0.275, 0.25)),
    ('h', 'halfViolin', (0.399, 0.106, 0.275, 0.25)),
    ('i', 'halfViolin', (0.685, 0.106, 0.275, 0.25)),
]
MARKS = [[], [], [], [], [], [], [], [], []]
DESIGN = {'font': 7.6}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def density(values, xs):
    y = np.asarray(values, float)
    spread = np.std(y)
    h = max(spread * len(y) ** (-.2), np.ptp(xs) / 100, 1e-9)
    counts, edges = np.histogram(y, bins=min(len(y), 250), density=False)
    centres = (edges[:-1] + edges[1:]) / 2
    return np.exp(-.5 * ((xs[:, None] - centres) / h) ** 2) @ counts / (len(y) * h * np.sqrt(2*np.pi))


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


def sample_splitMatrix(rng):
    doc = {}
    labels = ['Early', 'Middle', 'Late']
    for i, key in enumerate('abcdefghi'):
        r, c = divmod(i, 3)
        series = []
        for j in range(2):
            vals = []
            for k in range(2):
                data = rng.laplace([0, -150, 60][r] + (95 * j - 26 * k) * r, [21, 65, 115][r] + 24 * j, 520)
                if r == 0:
                    data[:73] += rng.normal(170 + 118 * k, 39, 73)
                data = np.clip(data, -540, 540)
                vals.append(data)
            series.append(dict(name=['Baseline', 'Model'][j], samples=vals))
        doc[key] = dict(title=labels[c] if r == 0 else '', categories=['A', 'B'], ylabel=['ΔT (°C)', 'ΔI (mA)', 'ΔV (mV)'][r] if not c else '', series=series)
    for keys in ('abc', 'def', 'ghi'):
        bounds = tight_limits(np.concatenate([v for k in keys for s in doc[k]['series'] for v in s['samples']]))
        for k in keys:
            doc[k]['ylim'] = bounds
    return doc


def half_shape(ax,s,x,side,width,tint,med=True):
    v=vector(s,"分布样本",2)
    if v.min()==v.max():
        ax.plot([x,x+side*width],[v[0]]*2,c=INK,lw=1.4)
        return
    y=np.linspace(v.min(),v.max(),151)
    pdf=density(v,y)
    edge=x+side*width*pdf/pdf.max()
    ax.fill_betweenx(y,x,edge,color=tint,lw=.69,ec=INK,alpha=.94)
    if med:
        for q,lc in zip(np.quantile(v,[.25,.5,.75]),["#d24d4d",INK,"#d24d4d"]):
            ax.plot([x,np.interp(q,y,edge)],[q,q],c=lc,lw=1.01 if lc==INK else .59)


def draw_halfViolin(ax,d,i):
    ax.spines[:].set_visible(True)
    groups=d["series"]
    if len(groups)!=2:raise ValueError("分裂小提琴两侧各需一组数据")
    for j,g in enumerate(groups):
        if len(g["samples"])!=len(d["categories"]):raise ValueError("类别与样本不符")
        for k,v in enumerate(g["samples"]):half_shape(ax,v,k,(-1,1)[j],.385,color(j))
    ax.set_xlim(-.52,len(d["categories"])-.48)
    ax.set_xticks(range(len(d["categories"])),d["categories"])
    ax.tick_params(length=0,pad=1.2,labelbottom=True,labelleft=i%3==0)
    ax.tick_params(axis="x",labelsize=6.45)
    axis_names(ax,d,8.4)
    if i==7:
        hs=[patches.Patch(fc=color(j),ec=INK,lw=.52,label=s["name"]) for j,s in enumerate(groups)]
        hs.extend([Line2D([],[],color=INK,lw=1.52,label="Median"),Line2D([],[],color="#d24d4d",label="Quartiles")])
        ax.legend(handles=hs,bbox_to_anchor=(.5,-.129),loc="upper center",ncol=4,frameon=True,
                  edgecolor=INK,fancybox=False,fontsize=7.9,columnspacing=1.75)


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


DRAW = {
    'halfViolin': draw_halfViolin,
}
EXAMPLE = sample_splitMatrix
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
