"""N315 · 吸附材料的状态变化
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-07449-2/figures/1

python N315.py --write-example demo.json
python N315.py --data demo.json --out result --format svg pdf png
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
ID = 'N315'
SEED = 315
PALETTE = ['#D8EFF2', '#A6BCBF', '#79C043', '#0872B9']
SIZE = (13.541, 4.326)
PANELS = [
    ('a', 'poreSteps', (0.012, 0.063, 0.976, 0.919)),
]
MARKS = [[]]
DESIGN = {}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def prism_house(ax,x,y,w,h,c,roof=None,z=3,windows=False):
    v=.346*w;g=.224*w
    plate_rect(ax,[x-w/2,y,w,h],fc=c,ec="none",z=z)
    shape_fill(ax,[(x+w/2,y),(x+w/2+v,y+g),(x+w/2+v,y+h+g),(x+w/2,y+h)],blend(c,INK,.31),z=z+.033)
    shape_fill(ax,[(x-w/2,y+h),(x-w/2+v,y+h+g),(x+w/2+v,y+h+g),(x+w/2,y+h)],roof or blend(c,PAPER,.62),z=z+.056)
    if windows:
        for k in np.arange(.4,h/w,.38):
            for j in [-.29,0,.29]:
                plate_rect(ax,[x+(j-.09)*w,y+k*w-.17*w,.157*w,.194*w],fc=blend(c,INK,.42),ec="none",z=z+.031)


def sample_poreSteps(rng):
    xyz = np.array([[14, 21], [25, 67], [64, 31], [52, 56], [75, 72], [12, 46], [73, 14], [33, 42], [47, 16], [54, 76], [34, 23], [11, 76]])
    groups = []
    for j in range(3):
        keep = np.arange(12) if j < 2 else [1, 3, 6, 10]
        p = xyz[keep] + rng.uniform(-2, 2, (len(keep), 2))
        a = np.array([2, 0, 2, 2, 0, 2, 1, 0, 2, 2, 0, 2])[keep] if not j else np.array([2, 1, 2, 1, 1, 2, 1, 2, 2, 2, 1, 2])[keep]
        groups.append(np.c_[p, a].tolist())
    return dict(a=dict(sites=groups, ions=[0, 1, 0, 1], tag=['Counter\nelectrode', 'Porous\nelectrode', 'Electrolyte', 'Cation', 'Anion', 'Solvent', 'Charge', 'Release', 'Site', 'Final state'], stages=['Step 1', 'Step 2'], drift=rng.uniform(-1.911, 1.911, (9, 11, 2))))


def small_ion(ax,x,y,r,j,z=3):
    c=["#e681ad","#86c6f6","#75c649"][j]
    plate_rect(ax,[x-r,y-r,2*r,2*r],"+" if j==0 else "−" if j==1 else "",blend(c,PAPER,.36),c if j!=2 else INK,
               max(6.66,r*1.27),.941,-1,INK,True,z=z)


def pore_tile(ax,x,y,items,drift,z=2):
    mask=plate_rect(ax,[x,y,90,83],fc=PAPER,ec="#525252",r=9,z=z)
    for a,row in enumerate(drift):
        for b,(dx,dy) in enumerate(row):
            p=axis_poly(ax,x+b*8.7+dx,y+a*10.3+dy,5.834,6,30)
            p[:,1]=y+(p[:,1]-y)*.926
            q=shape_fill(ax,p,"none","#525252",.424,z=z+.13)
            q.set_clip_path(mask)
    for px,py,t in items:small_ion(ax,x+px,y+py,4.277 if int(t)==2 else 6.817,int(t),z+.75)


def draw_poreSteps(ax,d,i):
    drawing_board(ax,698,204);labels=d["tag"]
    for j,x in enumerate([11,273,549]):
        if j<2:
            plate_rect(ax,[x+7,36,60,114],fc="#d2eef4",ec="#bbe1ee")
            for k,u in enumerate([x+4,x+59]):
                prism_house(ax,u,32,17,124,"#29282d",roof="#555459")
                if not j:
                    sheet_note(ax,u+7,188,labels[k],8.521)
                    wire(ax,[(u+7,175),(u+7,161)],INK,.86,6.7)
                else:
                    for yy in (51,85,121):sheet_note(ax,u,yy,"+" if k else "−",7.11,PAPER)
            if j:wire(ax,[(x+4,154),(x+4,176),(x+58,182),(x+58,154)],INK,.954,0)
            for k,charge in enumerate(d["ions"]):
                xx=x+33+6.78*(-1)**k;y=48+k*29
                small_ion(ax,xx,y,7.34,charge)
                if j:wire(ax,[(xx+7*(2*charge-1),y),(x+3+56*charge,y)],["#df4872","#1687c8"][charge],1.137,6.685)
            if not j:sheet_note(ax,40,14,labels[2],9.11)
        else:prism_house(ax,x,33,17,125,"#27282c")
        u=x+86 if j<2 else x+28
        for h in (56,135):wire(ax,[(x+(71 if j<2 else 11),96),(u,h)],"#565656",.772,0,"--")
        pore_tile(ax,u,55,d["sites"][j],d["drift"])
        if j<2:
            a=226+269*j
            plate_rect(ax,[a-26,160,52,22],d["stages"][j],"#f0f0f0","none",9.241)
            wire(ax,[(a-24,97),(a+24,97)],INK,1.356,8.214)
            sheet_note(ax,a,112,labels[6+j],9.12)
        else:
            sheet_note(ax,u+45,161,labels[8],9.45)
            wire(ax,[(u+28,151),(u+25,120)],INK,.981,6.11)
            sheet_note(ax,u+45,39,labels[9],8.75)
    for j in range(3):
        small_ion(ax,124,41-15*j,6 if j<2 else 3.79,j)
        sheet_note(ax,137,41-15*j,labels[j+3],8.992,ha="left")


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
    'poreSteps': draw_poreSteps,
}
EXAMPLE = sample_poreSteps
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
