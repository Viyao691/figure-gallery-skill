"""N82 · 从几何构造到依赖图再到样本
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06747-5/figures/3

python N82.py --write-example demo.json
python N82.py --data demo.json --out result --format svg pdf png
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
ID = 'N82'
SEED = 82
PALETTE = ['#93C47D', '#1072BA', '#CAEAF8', '#2E368F']
SIZE = (11.47, 5.602)
PANELS = [
    ('a', 'altitudes', (0.009, 0.036, 0.982, 0.951)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def sample_altitudes(rng):
    return dict(a=dict(abc=[[43, 145], [4, 0], [186, -4]], headers=['Sample\nrandom premises', 'Symbolic deduction\nand traceback', 'Synthetic\nproblems and proofs'], names=['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'], focus=[3, 4, 7], node_offsets=[0, 4, 0, 2, 0, 0]))


def triangle_model(abc):
    a,b,c=np.asarray(abc,float)
    def foot(u,p,q):
        d=q-p
        if d @ d<1.e-10:raise ValueError("三角形顶点不能重合")
        return p+((u-p) @ d)/(d @ d)*d
    d,e,f=foot(b,a,c),foot(c,a,b),foot(a,b,c)
    v=np.array([b-a,c-a])
    if abs(np.linalg.det(v))<1.e-7:raise ValueError("三点共线")
    h=np.linalg.solve(v,[(b-a) @ c,(c-a) @ b])
    g=(a+h)*.5
    return np.array([a,b,c,d,e,f,g,h])


def plane_triangle(ax,points,labels,x,y,w,h,highlight,alpha,z):
    arr=np.asarray(points)
    ratio=min(w/(np.ptp(arr[:,0])+1e-10),h/(np.ptp(arr[:,1])+1e-10))
    q=(arr-.5*(arr.max(axis=0)+arr.min(axis=0)))*ratio+[x+.5*w,y+.5*h]
    red="#ff5211"
    c=blend(PAPER,INK,alpha)
    for u,v in [(0,1),(1,2),(2,0),(0,5),(1,3),(2,4)]:
        wire(ax,[q[u],q[v]],c,1.32 if u<3 and v<3 else 1.166,0,z=z+.21)
    for j,k,l in [(3,0,1),(4,2,0),(5,0,2)]:
        p=q[j]
        a=(q[k]-p)/max(np.linalg.norm(q[k]-p),.0001)
        b=(q[l]-p)/max(np.linalg.norm(q[l]-p),.0001)
        u=min(w/18,9.51)
        shape_fill(ax,[p,p+u*a,p+u*(a+b),p+u*b],"#f2f2f2",c,.815,z+.27)
    if highlight:
        wire(ax,[q[3],q[4]],red,1.184,0,"--",z=z+.47,alpha=alpha)
        wire(ax,[q[7],q[5]],red,1.426,0,"--",z=z+.47,alpha=alpha)
    for k,p in enumerate(q):
        tint=blend(PAPER,red,alpha) if k in highlight else c
        r=3.817 if w>130 else 2.984
        plate_rect(ax,[p[0]-r,p[1]-r,2*r,2*r],fc=tint,ec=c,r=-1,lw=.698,z=z+.569)
        dx,dy=[(-8,5),(-1,-11),(0,-11),(6,9),(-9,6),(1,-11),(-11,7),(10,-4)][k]
        if alpha>.25 or k<3:sheet_note(ax,p[0]+dx,p[1]+dy,labels[k],7.979,tint,z=z+.72)


def draw_altitudes(ax,d,i):
    drawing_board(ax,688,322)
    for j,x in enumerate([80,309,599]):sheet_note(ax,x,305,d["headers"][j],10.536)
    names=d["names"]
    a,b,c,u,v,w,g,h=names
    raw=triangle_model(d["abc"])
    plane_triangle(ax,raw,names,8,36,183,160,[],1,1.116)
    labels=[f"cyclic({v},{a},{u},{h})",f"∠{v}{a}{h} = ∠{v}{u}{h}",f"∠{v}{u}{h} = ∠{v}{c}{b}",
            f"cyclic({v},{b},{c},{u})",f"{v}{c} ⊥ {v}{a}",f"{h}{a} ⊥ {b}{c}"]
    centers=[]
    for j,(x,y,r,t) in enumerate([(266,220,108,25),(330,178,88,16),(266,133,104,26),(248,89,86,14),(279,54,71,16),(436,76,83,34)]):
        x+=d["node_offsets"][j]
        centers.append([x,y,r,t])
        plate_rect(ax,[x-r*.5,y-t*.5,r,t],labels[j],color(0) if j!=5 else "#68a952","none",9.086 if j<3 else 8.294,r=3.66,z=3)
    for j,s in enumerate([0,2,3,4]):
        x,y,r,t=centers[s]
        wire(ax,[[127+68,133],[x-r*.5,y]],INK,.555,6.42,z=2.76,bend=[-.22,0,.176,.152][j])
    for s,t,k in [(0,1,.254),(3,2,.236),(2,5,-.312),(1,5,-.271),(4,5,.15)]:
        x,y,r,w=centers[s];u,v,m,h=centers[t]
        wire(ax,[[x+r*.5,y],[u-m*.5,v] if t!=1 else [u,v+h*.5]],INK,.667,6.353,z=2.693,bend=k)
    for x,y,j in [(374,261,0),(245,177,2),(354,20,4)]:
        plate_rect(ax,[x-18,y-7,36,14],"⋯","#dddddd","none",8.327,r=2)
        wire(ax,[centers[j][:2],[x-18,y]],"#a5a5a5",.669,5.28,"--",z=2.43,bend=-.22)
    for j,(x,y,alpha) in enumerate([(478,160,.137),(502,88,.257),(528,5,1)]):
        c=blend(PAPER,color(1),alpha);z=2.236+j*1.311
        plate_rect(ax,[x,y,152,125],fc=PAPER,ec=c,lw=.921,r=7,z=z)
        plane_triangle(ax,raw,names,x+11,y+20,130,92,d["focus"],alpha,z)
        for k in range(3):plate_rect(ax,[x+95+k%2*16,y+111-k*7,23,4],fc=blend(PAPER,color(0),alpha),ec="none",z=z+.84)
        a,b,w,h=centers[[0,2,5][j]]
        wire(ax,[[a+w*.5,b],[x-3,b]],["#0ebabf","#086dc4","#322694"][j],2.047,8.822)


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
    'altitudes': draw_altitudes,
}
EXAMPLE = sample_altitudes
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
