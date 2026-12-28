"""N162 · 人机对赛评估与落点分布
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10338-5/figures/3

python N162.py --write-example demo.json
python N162.py --data demo.json --out result --format svg pdf png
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
ID = 'N162'
SEED = 162
PALETTE = ['#5379e7', '#ed8aed', '#f9494d', '#32fcf2', '#af35f9', '#b7ff24']
SIZE = (10.43, 8.24)
PANELS = [
    ('a', 'matchScore', (0.079, 0.088, 0.891, 0.854)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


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


def panel_letters(ax,coords,fs=10.16,start=0):
    for j,row in enumerate(coords):
        x,y,*tag=row
        ax.text(x,y,tag[0] if tag else chr((65 if ID.startswith("S") else 97)+j+start),fontsize=fs,weight="bold",va="top")


def dot_quartiles(ax,items,styles,labels=None,edge=.857,show=True,fs=7.4,mean=False,spread=.21):
    """每个列表画一列原始点。横向用固定低差异偏移，数据变化时点序不动。"""
    for j,raw in enumerate(items):
        y=vector(raw);tone=styles[j%len(styles)]
        if show:
            dx=(np.mod(np.arange(len(y))*.61803398875,1)-.5)*spread*2
            ax.scatter(j+dx,y,c=tone,s=3.42 if len(y)>80 else 7.17,lw=0,alpha=.68,zorder=1)
        if mean:
            m=y.mean();se=np.std(y,ddof=1)/np.sqrt(len(y)) if len(y)>1 else 0.
            ax.errorbar(j,m,yerr=se,fmt="_",color=INK,ms=12.3,capsize=3.05,elinewidth=.89,mew=1.12,zorder=4)
        else:
            line=dict(color=tone,lw=edge)
            ax.boxplot([y],positions=[j],widths=.646,whis=1.5,showfliers=not show,manage_ticks=False,patch_artist=True,
                boxprops=dict(fc=colors.to_rgba(tone,.17 if show else .0),ec=tone,lw=edge),medianprops=line,capprops=line,whiskerprops=line,
                flierprops=dict(marker="o",markerfacecolor="none",markersize=2.19,markeredgewidth=.567,markeredgecolor=tone))
    ax.set_xlim(-.566,len(items)-.434)
    ax.set_xticks(range(len(items)),labels or [str(k+1) for k in range(len(items))],fontsize=fs)


def sample_matchScore(rng):
    n = 1066
    xy = np.vstack([rng.normal([-1.033, 0], [0.291, 0.467], (n // 2, 2)), rng.normal([0.992, 0], [0.246, 0.249], (n - n // 2, 2))])
    xy = np.clip(xy, [-1.39, -0.765], [1.39, 0.765])
    speed = rng.gamma(3, 2.38, n).clip(1, 18)
    spin = rng.normal(0.15, 1.21, n)
    vel = rng.uniform(4, 603, n)
    side = (xy[:, 0] > 0).astype(int)
    score = rng.random(n) < 0.99 - 0.00199 * speed ** 2 - 0.15 * side
    action = np.where(score, np.where(np.abs(spin) > 0.976, 1, 2), 0)
    return dict(a=dict(xy=xy, spin=spin, velocity=vel, speed=speed, side=side, result=score, outcome=action, keys=['Player', 'Opponent'], height=rng.gamma(3, 0.068, n), scores=rng.integers(3, 12, (7, 4, 2)), participants=names(7, 'Match '), titles=['Missed', 'Returned', 'Won'], bins=[[0, 2, 4, 6, 8, 10, 12, 14, 16, 19], [0, 100, 200, 300, 400, 500, 610]]))


def draw_matchScore(ax,d,i):
    schematic(ax)
    scores=np.asarray(d["scores"])
    for y in [.991,.892,.645]:ax.plot([0,.477],[y]*2,c=INK,lw=.673)
    ax.plot([.341,.341],[.646,.94],c=INK,lw=.61)
    ax.text(.24,.967," / ".join(d["keys"]),ha="center",fontsize=8.03)
    for j,(t,record) in enumerate(zip(d["participants"],scores,strict=True)):
        u=.034+j*.068
        ax.text(u,.914,t,ha="center",fontsize=7.25)
        for k,(a,b) in enumerate(record):ax.text(u,.846-k*.054,f"{a} – {b}",ha="center",fontsize=7.68,weight="bold" if a>b else "normal")
    q=subpanel(ax,[.566,.643,.325,.351],7.13,False,3)
    xy=np.asarray(d["xy"]);spin=vector(d["spin"]);g=np.asarray(d["side"]);out=np.asarray(d["outcome"]);v=np.asarray(d["result"])
    spin_map=colors.LinearSegmentedColormap.from_list("rotation",list(PALETTE[2:])+[color(2)])
    col=spin_map(np.mod(spin/(2*np.pi),1))
    q.scatter(*xy.T,c=col,s=4.13,lw=0,alpha=.695)
    q.add_patch(patches.Rectangle((-1.4,-.78),2.8,1.56,fc="none",ec=INK,lw=.807))
    q.plot([0,0],[-.873,.873],color=INK,lw=1.12)
    q.set_xlim(-1.57,1.57);q.set_ylim(-1.012,1.11)
    for j,name in enumerate(d["keys"]):q.text(-.73+j*1.391,.879,name,ha="center",fontsize=7.45)
    q.set(xlabel="x (m)",ylabel="y (m)")
    r=ax.inset_axes([.918,.748,.107,.117],projection="polar")
    angle=np.linspace(0,2*np.pi,91);radius=np.linspace(0,1,13)
    a,h=np.meshgrid(angle,radius)
    r.pcolormesh(a,h,a,cmap=spin_map,shading="auto",edgecolor="none")
    r.set_axis_off();r.set_title("Spin angle",fontsize=7.49)
    for k,t in enumerate(["0°","90°","180°","270°"]):
        angle=k*np.pi/2
        r.text(.5+.652*np.cos(angle),.5+.638*np.sin(angle),t,ha="center",va="center",fontsize=5.95,transform=r.transAxes)
    for j,(values,bins) in enumerate(zip([d["speed"],d["velocity"]],d["bins"])):
        p=subpanel(ax,[.013+.533*j,.336,.442,.207],7.1,False,4)
        group=np.digitize(values,bins)-1
        for k in range(2):
            for m in range(len(bins)-1):
                keep=(group==m)&(g==k);n=keep.sum()
                if not n:continue
                frac=v[keep].mean();u=m-.176+.352*k
                p.bar(u,frac,width=.345,fc=color(k),alpha=.874,label=d["keys"][k] if not m else None)
                p.errorbar(u,frac,yerr=np.sqrt(frac*(1-frac)/n),fmt="none",elinewidth=.96,c=INK)
                if j:
                    weight=np.bincount((np.mod(spin[keep],2*np.pi)/(.5*np.pi)).astype(int),minlength=4)/n
                    for l,w in enumerate(weight):p.bar(u-.11,frac*w,bottom=frac*sum(weight[:l]),width=.072,lw=0,color=color(l+2))
        p.set_xticks(range(len(bins)-1),[f"{l}–{r}" for l,r in zip(bins,bins[1:])],fontsize=6.48)
        p.set_ylim(0,1.056);p.set_ylabel("Return rate",fontsize=8.21)
        p.set_xlabel(["Ball speed (m/s)","Angular speed (rad/s)"][j],fontsize=8.37)
        if j==0:p.legend(loc="upper right",fontsize=6.97)
        else:p.legend(handles=[patches.Patch(fc=color(k+2),label=str(k*90)+"–"+str(k*90+90)+"°") for k in range(4)],
                   loc="lower center",bbox_to_anchor=(.5,.983),fontsize=6.63,ncols=4,columnspacing=1.13,handlelength=1.04)
    for j,key in enumerate(["speed","velocity","height"]):
        a=subpanel(ax,[.007+.351*j,.016,.266,.19],6.89)
        pts=np.asarray(d[key])
        sets=[pts[(out==k)&(g==l)] for k in range(3) for l in range(2)]
        dot_quartiles(a,sets,PALETTE[:2],show=True,edge=.762,spread=.285)
        a.set_xticks([.5,2.5,4.5],d["titles"]);a.set_ylabel(["Speed","Angular speed","Height"][j],fontsize=7.97)
    panel_letters(ax,[(-.071,1.027),(.493,1.027),(-.071,.569),(.471,.569),(-.071,.247),(.281,.247),(.623,.247)])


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'matchScore': draw_matchScore,
}
EXAMPLE = sample_matchScore
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
