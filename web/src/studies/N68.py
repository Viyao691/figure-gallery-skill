"""N68 · 从物种出现矩阵到多样性指标
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-08814-5/figures/1

python N68.py --write-example demo.json
python N68.py --data demo.json --out result --format svg pdf png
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
ID = 'N68'
SEED = 68
PALETTE = ['#88CCEE', '#DDCC77', '#6659A5', '#4D9D4F']
SIZE = (8.96, 8.74)
PANELS = [
    ('a', 'memberFlow', (0.026, 0.047, 0.955, 0.942)),
]
MARKS = [[]]
DESIGN = {'font': 7.85}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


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


def sample_membership(rng):
    n = 166
    observed = np.arange(n) < 31
    occ = rng.random((32, n)) < rng.beta(1, 8, n)
    heat = rng.uniform(-1, 1, (25, n - observed.sum()))
    return dict(a=dict(observed=observed, occurrence=occ, relations=heat, weight=rng.uniform(0.03, 0.83, n - observed.sum()), titles=['Observed at\nsite', 'Regional records without local observations', 'Other\nsites', 'Indicator\nscores', 'Membership\nprobability'], names=['Observed', 'Potential', 'Unsuitable', 'Candidate pool', 'Full set']))


def draw_memberFlow(ax,d,i):
    schematic(ax)
    local=np.asarray(d["observed"],bool);k=sum(local);n=len(local);indices=np.argsort(~local,kind="stable")
    values=np.asarray(d["occurrence"]);scores=np.asarray(d["relations"]);p=vector(d["weight"])
    if k==0 or k>=n or values.shape[1]!=n or scores.shape[1]!=n-k or len(p)!=n-k or min(p)<0 or max(p)>1:
        raise ValueError("上表含全部列，下表及概率仅给未在当地观测的列")
    left=.109;w=.881;m=left+w*k/n;span=w*(1-k/n)
    a=ax.inset_axes([left,.773,w,.168])
    a.pcolormesh(values[:,indices].astype(int)+np.r_[np.full(k,2),np.zeros(n-k)],cmap=colors.ListedColormap(["#e4f3fa",color(0),"#dff1e2","#73b090"]),vmin=0,vmax=3)
    a.set_axis_off()
    a=ax.inset_axes([m,.58,span,.18])
    a.pcolormesh(scores,cmap=colors.ListedColormap([color(1),color(2)]),vmin=-1,vmax=1)
    a.set_axis_off()
    arrow(ax,(left+.085,.761),(m-.002,.64),color(3),1.19,.29)
    a=ax.inset_axes([m,.493,span,.066]);a.set_facecolor("#f8ecc1")
    a.bar(np.arange(len(p)),p,width=1,fc=color(2));a.set_xlim(-.5,len(p)-.5);a.set_ylim(0,1)
    a.set_xticks([]);a.set_yticks([])
    for j,(x,y) in enumerate([((left+m)*.5,.961),((m+left+w)*.5,.959),(.056,.845),(.134,.662),(.136,.513)]):
        ax.text(x,y,d["titles"][j],ha="center",va="center",fontsize=8.22)
    partition=m+w*np.sum(p)/n
    weights=np.r_[0,np.cumsum(p)]
    for j,v in enumerate(p):
        x=m+span*j/len(p)
        ax.add_patch(patches.Polygon([[x,.483],[x+span*v/len(p),.483],[m+w*weights[j+1]/n,.433],[m+w*weights[j]/n,.433]],
                      fc=color(2),ec=color(2),lw=.238,alpha=.67))
        a0=partition+(j-weights[j])*w/n
        ax.add_patch(patches.Polygon([[x+span*v/len(p),.483],[x+span/len(p),.483],[a0+w*(1-v)/n,.433],[a0,.433]],
                      fc=color(1),ec=color(1),lw=.137,alpha=.655))
    for j,(l,r,c,name) in enumerate([(left,m,3,0),(m,partition,2,1),(partition,left+w,1,2),(left,partition,3,3),(partition,left+w,1,2),(left,left+w,0,4)]):
        y=.355-.08*(0 if j<3 else 1 if j<5 else 2)
        rect_text(ax,l,y,r-l,.067,color(c),d["names"][name] if r-l>.106 else str(round((r-l)/w*n)),8.27,PAPER if c in (2,3) else INK)
        ax.add_patch(patches.Rectangle((l,y),r-l,.067,ec=INK,fc="none",lw=.591))
    for j,portion in enumerate([k/(k+sum(p)),(k+sum(p))/n]):
        q=ax.inset_axes([.246+.387*j,.005,.161,.139])
        q.pie([portion,1-portion],colors=[color(3),color(2-j)],startangle=90,wedgeprops=dict(ec=INK,lw=.53))
        rect_text(ax,.158+.397*j,.146,.327,.039,["#8b589f","#ce5876"][j],
             f"{d['names'][[0,3][j]]}   {100*portion:.1f}%",7.69,PAPER)


def rect_text(ax,x,y,w,h,tone,text,fs=6.46,c=INK,left=False,bold=False):
    ax.add_patch(patches.Rectangle((x,y),w,h,fc=tone,ec=PAPER,lw=.453))
    ax.text(x+(.007 if left else w*.5),y+.492*h,text,ha="left" if left else "center",va="center",
            color=c,fontsize=fs,weight="bold" if bold else "normal")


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
    if sources:=d.get("pool"):
        if any(spec[s]['categories']!=d["categories"] for s in sources):
            raise ValueError("合并面板前，先按同一类别顺序编码")
        for name in ("x","y","group"):
            d[name]=np.concatenate([spec[s][name] for s in sources])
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


DRAW = {
    'memberFlow': draw_memberFlow,
}
EXAMPLE = sample_membership
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
