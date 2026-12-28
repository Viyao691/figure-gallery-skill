"""N135 · 红树林幼苗定植时间窗
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-11089-z/figures/1

python N135.py --write-example demo.json
python N135.py --data demo.json --out result --format svg pdf png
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
ID = 'N135'
SEED = 135
PALETTE = ['#2774AA', '#3B7D23', '#D8F8FF', '#EB7334']
SIZE = (10.39, 3.81)
PANELS = [
    ('a', 'eventTape', (0.064, 0.199, 0.866, 0.541)),
]
MARKS = [[]]
DESIGN = {'font': 9.67}


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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


def sample_survivalCurve(rng):
    t = np.arange(535)
    signal = np.maximum(0, np.sin(t / 7) + np.sin(t / 19) + rng.normal(0, 0.56, len(t)) + 0.713)
    start = [0.049, 0.23, 0.563, 0.783]
    end = [0.167, 0.403, 0.682, 0.961]
    return dict(a=dict(x=t, wave=signal, episodes=[dict(start=t[int(a * len(t))], end=t[int(b * len(t))], retained=j in [2, 3], name=f'Case {j + 1}') for j, (a, b) in enumerate(zip(start, end))], xlabel='Time', ylabel='Effective wave height', response='Tolerance', saplings=True, labels=['Surviving seedling', 'Dislodged seedling', 'Start', 'Dislodgement']), **{})


def draw_eventTape(ax,d,i):
    x=vector(d["x"]);wave=vector(d["wave"]);n=d["labels"]
    if len(wave)!=len(x) or np.any(np.diff(x)<=0):raise ValueError("事件时间轴须递增")
    ax.plot(x,wave,color="#2378b7",lw=.83)
    ax.set_xlim(x.min(),x.max());ax.set_ylim(*tight_limits(wave,.048))
    ax.set_yticks([]);ax.set_xticks([])
    for j,e in enumerate(d["episodes"]):
        a,b=e['start'],e['end'];keep=e['retained']
        if not x[0]<=a<b<=x[-1]:raise ValueError('检查起止时刻')
        c="#47930c" if keep else "#f97436"
        t=np.linspace(0,1,75)
        v=.008+(.66 if keep else .596)*(1-np.exp(-t*3))
        tr=ax.get_xaxis_transform()
        ax.plot(a+t*(b-a),v,transform=tr,color=c,lw=1.68,ls="-" if keep else '--')
        ax.scatter(a,-.065,s=29,transform=tr,c="#27831f",edgecolor=INK,lw=.33,clip_on=False)
        ax.scatter(b,v[-1],transform=tr,s=88,marker="*" if not keep else "^",fc=c,ec=INK,lw=.36,zorder=5)
        ax.text(a,-.156,e["name"],fontsize=8.3,transform=tr,ha="center")
        if d.get("saplings") and keep:
            x0=(b-x[0])/(x[-1]-x[0])
            ax.plot([x0,x0],[v[-1]+.07,v[-1]+.225],transform=ax.transAxes,c="#874d18",lw=1.29)
            for sign in [-1,1]:
                ax.add_patch(patches.Ellipse((x0+sign*.008,v[-1]+.206+sign*.021),.021,.039,angle=sign*(-26),
                     transform=ax.transAxes,fc="#427c22",ec="#256822",lw=.54))
            ax.text(x0-.033,.939,e["name"],transform=ax.transAxes,ha="right",fontsize=8.72)
    axis_names(ax,d,9.63);ax.xaxis.set_label_coords(.5,-.227)
    arrow(ax,(1.026,.001),(1.026,.994),transform=ax.transAxes,clip_on=False,lw=1.03)
    ax.text(1.055,.5,d["response"],transform=ax.transAxes,rotation=90,va='center',fontsize=10.1)
    ax.legend(handles=[Line2D([],[],c=c,ls=ls,marker=m,label=t) for t,c,ls,m in zip(n,
        ["#47930c","#f97436","#27831f","#f97436"],["-","--","",""],[None,None,"o","*"])],
        ncols=2,bbox_to_anchor=(.44,1.049),loc="lower center",fontsize=9.68,handlelength=2.27)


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
    'eventTape': draw_eventTape,
}
EXAMPLE = sample_survivalCurve
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
