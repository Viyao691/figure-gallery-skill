"""S42 · 人机交互的几何标注规则
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13440412/figure/F3/

python S42.py --write-example demo.json
python S42.py --data demo.json --out result --format svg pdf png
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
ID = 'S42'
SEED = 1042
PALETTE = ['#A16624', '#EA6B65', '#016600', '#331D08']
SIZE = (7.643, 6.968)
PANELS = [
    ('a', 'distanceSketch', (0.012, 0.046, 0.976, 0.947)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def plate_rect(ax,box,label="",fc=PAPER,ec=INK,fs=8.23,lw=.71,r=.0,tc=INK,bold=False,z=2,rotation=0,pattern="-"):
    x,y,w,h=box
    style=dict(fc=fc,ec=ec,lw=lw,zorder=z,ls=pattern)
    if r<0:a=patches.Ellipse((x+w/2,y+h/2),w,h,**style)
    elif r==0:a=patches.Rectangle((x,y),w,h,**style)
    else:a=patches.FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",**style)
    ax.add_patch(a)
    if label:
        ax.text(x+.5*w,y+.5*h,label,fontsize=fs,color=tc,ha="center",va="center",rotation=rotation,
                weight="bold" if bold else "normal",zorder=z+.4,linespacing=1.16)
    return a


def wire(ax,pts,c=INK,lw=.851,head=6.53,ls="-",z=3,bend=0,alpha=1):
    v=np.asarray(pts,float)
    if len(v)>2 or not head:
        ax.plot(*(v[:-1] if head else v).T,color=c,lw=lw,ls=ls,zorder=z,alpha=alpha)
    if head:
        ax.add_patch(patches.FancyArrowPatch(v[-2],v[-1],connectionstyle=f"arc3,rad={bend}",arrowstyle="-|>",
                    mutation_scale=head,shrinkA=.0,shrinkB=.413,color=c,lw=lw,zorder=z,ls=ls,alpha=alpha))


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def drawing_board(ax,w,h):
    """制图坐标以左下为原点。矢量图元共享等比例坐标，字号另用点指定。"""
    schematic(ax)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.set_aspect("equal",adjustable="box")


def sample_distanceSketch(rng):
    return dict(a=dict(agent=[217, 237], velocity=[[0, 49], [0, -57], [43, 21], [51, -11]], positions=[[174, 163], [336, 332], [90, 222], [276, 178]], own=[40, -24], labels=['Agent', 'Robot', 'Human', 'Time', 'Gap'], role=[1, 1, 0, 0], dt=0.58, measure=1))


def draw_distanceSketch(ax,d,i):
    drawing_board(ax,445,391);t=d["labels"];c="#9f6323";ink="black"
    plate_rect(ax,[2,295,228,94],fc=PAPER,ec=ink,lw=2.329,r=14)
    sheet_note(ax,46,374,t[0],16.872)
    plate_rect(ax,[11,325,66,35],fc=c,ec=ink,lw=2.13,r=-1)
    for j,y in enumerate([358,316]):
        plate_rect(ax,[105,y-15,62 if not j else 31,31],fc=c,ec=ink,lw=2.052,r=-j)
        sheet_note(ax,169 if not j else 142,y,t[j+1],15.469,ha="left")
        wire(ax,[(77,343),(92,343),(92,y),(104,y)],ink,1.778,8.796)
    def agent(p):
        theta=np.rad2deg(np.arctan2(*v[::-1]))
        ax.add_patch(patches.Ellipse(p,68,33,angle=theta,fc=c,ec=ink,lw=1.835,zorder=2.835))
        sheet_note(ax,p[0]-9,p[1]-32,t[0],15.427,rot=theta)
        wire(ax,[p,p+1.416*v],ink,2.19,11.442,z=1.726)
    def point(a,k):
        plate_rect(ax,[*(a-20),40,40],fc=color(1 if d["role"][k] else 2),ec=ink,lw=1.929,r=-1,z=2.726)
        sheet_note(ax,a[0],a[1]+31*(1 if k==m else -1),"P"+str(k+1),15.285)
        wire(ax,[a,a+speed[k]],ink,2.387,12.482,z=1.62)
    p=np.array(d["agent"]);v=np.array(d["own"]);m=d["measure"];q=np.array(d["positions"]);speed=np.array(d["velocity"])
    for j,w in enumerate(q):point(w,j)
    agent(p);u=q[m];diff=p-u;r=np.linalg.norm(diff)
    if min(r,np.linalg.norm(speed[m]))<=1e-9:raise ValueError("角度要求两个方向均非零")
    a,b=np.arctan2(diff[1],diff[0]),np.arctan2(speed[m,1],speed[m,0]);b=a+(b-a+np.pi)%(2*np.pi)-np.pi
    w=np.linspace(a,b,60)
    wire(ax,np.c_[np.cos(w),np.sin(w)]*76+u,ink,1.734,0)
    sheet_note(ax,*(u+62*np.array([np.cos(w[30]),np.sin(w[30])])),"α",16.453)
    wire(ax,[u,p],ink,1.936,10.043,ls="--")
    wire(ax,[u,u+2.17*speed[m]],ink,1.924,9.775,ls="--")
    sheet_note(ax,*((u+p)/2+[-13,15]),"d",16.629,rot=np.rad2deg(a)+180,ital=True)
    wire(ax,[(2,107),(443,107)],ink,1.936,0,ls=(0,(9,10)))
    wire(ax,[(375,166),(375,80)],ink,1.765,9.722,ls=":")
    sheet_note(ax,388,163,"Tᵢ",15.932,ha="left",ital=True)
    sheet_note(ax,381,91,"Tᵢ + Δt",14.631,ha="left",ital=True)
    dt=d["dt"];a=p+dt*v;b=u+dt*speed[m]
    a[1]=b[1]=66  # 下排只比较横向净距离
    agent(a);point(b,m)
    wire(ax,[a+[30,0],b-[21,0]],ink,1.096,7.715,ls=":")
    sheet_note(ax,(a[0]+b[0])/2+5,85,t[4]+"  ·  x",12.042)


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


DRAW = {
    'distanceSketch': draw_distanceSketch,
}
EXAMPLE = sample_distanceSketch
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
