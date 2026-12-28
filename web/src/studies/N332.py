"""N332 · 地下扰动的五种作用机制
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-022-30903-6/figures/1

python N332.py --write-example demo.json
python N332.py --data demo.json --out result --format svg pdf png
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
ID = 'N332'
SEED = 332
PALETTE = ['#FCD5B5', '#984807', '#1F497D', '#C00000']
SIZE = (11.92, 7.958)
PANELS = [
    ('a', 'faultInsets', (0.015, 0.039, 0.972, 0.945)),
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


def sample_faultInsets(rng):
    return dict(a=dict(angle=67, spread=16, names=['Triggering mechanisms', 'Pressure buildup', 'Buoyancy', 'Cooling stress', 'Shear transfer', 'Poromechanical effects', 'Fault'], radius=[[15, 31], [18, 36]], status=['Initial state', 'Local loading', 'Local unloading', 'Parallel planes', 'Pressure\nchange', 'Delayed\nresponse']))


def stress_petal(ax,x,y,angle,spread,small=False):
    for k,c in enumerate(["#bf3826","#266294"]):
        for s in [-1,1]:
            t=np.deg2rad(angle+90*k)
            u=np.array([np.cos(t),np.sin(t)])
            center=np.array([x,y])+s*spread*u
            ax.add_patch(patches.Ellipse(center,2*spread,spread*.893,angle=angle+90*k,fc=colors.to_rgba(c,.445),ec=c,lw=.763,zorder=3.017))
    if not small:wire(ax,[(x-14,y-24),(x+14,y+24)],"#80431c",1.647,0,z=3.12)


def draw_faultInsets(ax,d,i):
    drawing_board(ax,630,411);cols=["#25467d","#5d5d5d","#c90b04","#326322","#19576d"];rust="#914000";t=d["names"];u=d["status"]
    def slope(x,y,length,lw=2.028):
        a=np.deg2rad(d["angle"]);q=np.array([np.cos(a),np.sin(a)])*length*.5
        wire(ax,[[x,y]-q,[x,y]+q],rust,lw,0,z=3.259)
    shape_fill(ax,[(1,410),(627,410),(627,202),(313,250),(192,3),(0,2)],"#eeeeee",z=.241)
    slope(274,205,419,3.176)
    sheet_note(ax,248+173/np.tan(np.deg2rad(d["angle"])),378,t[-1],10.621,rust,rot=d["angle"])
    sheet_note(ax,141,399,t[0],12.103,b=True)
    for j,(x,y,w,h,coord) in enumerate([(38,279,192,104,[288,259]),(405,296,196,107,[289,269]),
                       (446,165,173,93,[296,257]),(6,91,173,151,[247,212]),(274,10,197,141,[223,114])]):
        col=cols[j]
        coord=[261.5+(coord[1]+8-205)/np.tan(np.deg2rad(d["angle"])),coord[1]]
        plate_rect(ax,[x,y,w,h],fc=PAPER,ec=col,lw=1.376)
        sheet_note(ax,x+12,y+h-12,"abcde"[j],11.377,b=True)
        sheet_note(ax,x+.533*w,y+h-12,t[j+1],10.611,col,True,ital=True)
        a=x if x>232 else x+w
        for b,q in [(y,coord),(y+h,[coord[0]+25,coord[1]+10])]:wire(ax,[(a,b),q],col,.757,0,z=1.359)
        plate_rect(ax,[coord[0],coord[1],25,16],fc="none",ec=col,lw=.774,z=2.44)
        if j in (0,2):
            slope(x+45,y+43,73)
            for a in (1,-1):
                end=np.array([x+45,y+43])+a*np.array([6,-3])
                wire(ax,[end+[a*25,-a*13],end],col,1.128,6.193)
            p=np.array([x+w-85,y+13])
            for a in [(0,55),(75,0),(67,39)]:wire(ax,[p,p+a],INK,.971,5.165)
            for k,r in enumerate(d["radius"][int(j==2)]):
                ax.add_patch(patches.Arc(p+[r,0],2*r,r*1.16,theta1=0,theta2=180,ec=col if not k else INK,lw=1.037,zorder=3.116))
            sheet_note(ax,*(p+[54,22]),u[0],7.314,rot=22)
        elif j==1:
            plate_rect(ax,[x+7,y+8,w-14,h-30],fc="#f9d5b5",ec=INK,lw=.489,z=2.116)
            slope(x+77,y+46,74)
            for k,c in enumerate(["#c72717","#135ca2"]):
                sheet_note(ax,x+140,y+64-43*k,u[1+k],8.431,c)
                wire(ax,[(x+97,y+41),(x+97,y+70-56*k)],c,1.14,7.71)
            for v in range(4):ax.add_patch(patches.Arc([x+34,y+27],30+7*v,19+6*v,theta1=0,theta2=180,ec=cols[v%3],zorder=3.11))
        elif j==3:
            for q in [0,1]:
                stress_petal(ax,x+51+39*q,y+45+42*q,d["angle"],d["spread"])
            sheet_note(ax,x+126,y+37,u[3],8.43)
        else:
            slope(x+117,y+65,98)
            for k in range(4):
                c="#c4d6ed" if k in (0,3) else "#edb2b2"
                for r in (1,.75,.45):ax.add_patch(patches.Ellipse((x+96+47*(k%2),y+38+57*(k//2)),53*r,28*r,
                           angle=d["angle"],ec=blend(c,INK,.343),lw=.685,fc=c,zorder=3.22))
            for k in (0,1):sheet_note(ax,x+41,y+46+53*k,u[4+k],8.738)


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
    'faultInsets': draw_faultInsets,
}
EXAMPLE = sample_faultInsets
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
