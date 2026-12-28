"""N318 · 光热分离的腔体与传递过程
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s44221-026-00700-2/figures/1

python N318.py --write-example demo.json
python N318.py --data demo.json --out result --format svg pdf png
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
ID = 'N318'
SEED = 318
PALETTE = ['#F8CBAD', '#C55A11', '#6E8097', '#FF0000']
SIZE = (13.92, 4.971)
PANELS = [
    ('a', 'transferRack', (0.009, 0.054, 0.984, 0.913)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def tinted_poly(ax,v,c1,c2,horiz=False,edge="none",lw=.46,z=1.04,steps=61):
    """以矢量色带沿坐标方向填充自定义轮廓，保留可编辑的外缘。"""
    from matplotlib.collections import PolyCollection
    p=np.array(v);mask=shape_fill(ax,p,c1,edge,lw,z)
    low=p.min(axis=0);high=p.max(axis=0);scale=high-low
    xx=np.linspace(.0,1.,steps+1)
    out=np.array([[[0,s],[1,s],[1,t+.013],[0,t+.013]] for s,t in zip(xx,xx[1:])])
    if horiz:out=out[:,:,::-1]
    f=PolyCollection(out*scale+low,fc=[blend(c1,c2,t) for t in xx[:-1]],ec="none",lw=0,zorder=z+.011)
    f.set_clip_path(mask);ax.add_collection(f)
    if edge!="none":shape_fill(ax,p,"none",edge,lw,z+.02)
    return mask


def sample_transferRack(rng):
    p = np.linspace(-2, 3, 72)
    y = [np.exp(-0.81 * p * p), 0.473 * np.exp(-1.152 * (p + 0.168) ** 2)]
    return dict(a=dict(curves=y, x=p, steps=[6, 5, 4], points=rng.uniform([0.12, 0.12], [0.88, 0.88], (8, 2)), delta=13.032, labels=['Solar input', 'PV panel', 'Wick', 'Vapour', 'Condenser', 'Electricity', 'Collected\nproduct', 'Freshwater', 'Coupled transport', 'Temperature', 'Concentration', 'Flow', 'Energy profile', 'Diffusion gradient', 'Local transfer']))


def draw_transferRack(ax,d,i):
    drawing_board(ax,778,262);tags=d["labels"]
    orange="#d96319";blue="#738cb4";green="#6ca637";gold="#f6c621"
    for j,x in enumerate([10,372]):sheet_note(ax,x,250,"ab"[j],13.294,b=True)
    wire(ax,[(57,261),(57,229)],orange,3.591,13.3)
    sheet_note(ax,72,248,tags[0],10.429,orange,ha="left")
    plate_rect(ax,[43,213,174,16],tags[1],"#f0c8af","none",9.113)
    for j,n in enumerate(d["steps"]):
        y=196-53*j
        plate_rect(ax,[43,y,174,17],tags[2] if not j else "","#595959","none",8.77,tc=PAPER)
        wire(ax,[(45,y+8),(70,y+8)],"#70aeed",1.538,9.961)
        if j:
            for x in np.linspace(92,188,int(n)):light_orb(ax,x,y+8,3.827,green if j==1 else gold)
        for k,x in enumerate(np.linspace(61,201,int(n))):
            if k<4:
                t=np.linspace(0,21,45);q=x+1.616*np.sin(t*.521)
                wire(ax,list(zip(q,y-28+t)),"#509ad8",.868,4.67)
            light_orb(ax,x,y-32,4.158,"#a2c4ff",ry=2.819)
    plate_rect(ax,[43,23,174,19],tags[4],"#b7b7b7","none",9.48)
    sheet_note(ax,161,65,tags[3],9.811,bbox=dict(fc=PAPER,ec="none",pad=.68))
    wire(ax,[(29,211),(29,41)],INK,1.172,8.652,":")
    wire(ax,[(29,41),(29,211)],INK,.72,8.652,":")
    sheet_note(ax,15,125,"Stage coupling",9.384,orange,rot=90)
    for j,(x,y,c) in enumerate([(257,221,green),(270,141,orange),(270,35,blue)]):
        wire(ax,[(218,y),(253,y)],c,1.121,6.733)
        sheet_note(ax,263,y,tags[5+j],9.437,c,ha="left")
    for j in range(2):
        x=224+11*j;wire(ax,[(217,196-52*j),(x,196-52*j),(x,91-56*j),(217,91-56*j)],[blue,orange][j],1.062,0)
    sheet_note(ax,581,242,tags[8],11.192,"#d83427")
    wire(ax,[(428,211),(428,217),(718,217),(718,211)],INK,.822,0)
    for j,x in enumerate([426,585,711]):
        sheet_note(ax,x,199,tags[j+9],10.145,[orange,blue,"#81a3d8"][j])
        sheet_note(ax,x,55,tags[j+12],9.468,[orange,blue,"#5685c1"][j])
    q=subpanel(ax,[.493,.289,.142,.343]);q.set_xticks([]);q.set_yticks([])
    for k,(y,c) in enumerate(zip(d["curves"],[INK,orange])):q.plot(d["x"],y,c=c,lw=1.017)
    q.set_ylim(0,max(np.ravel(d["curves"]))*1.192)
    q.set_ylabel("Relative level",fontsize=8.35,labelpad=2)
    for k,line in enumerate(d["curves"]):
        idx=int(np.argmax(line));q.annotate(str(k+1),(d["x"][idx],line[idx]),xytext=(6,3),textcoords="offset points",fontsize=8.216)
    for x in (566,679):
        wire(ax,[(x,128),(x+24,136)],INK,.94,6.2,bend=-.3,z=3.83)
        wire(ax,[(x+24,89),(x,103)],INK,.84,6.2,"--",z=3.83)
    tinted_poly(ax,[(536,77),(644,77),(644,151),(536,151)],"#fcfcfc","#8295b6",True,z=1.23)
    for j in range(6):
        for k in range(4):plate_rect(ax,[539+j*17,78+k*18,13,13],fc=PAPER,ec="none",r=-1)
    for p in (0,1):
        for j,(a,b) in enumerate(d["points"]):
            light_orb(ax,533+p*115+104*a,75+81*b,3.514,green if j%2 else gold,z=3.436)
    for j in range(5):
        x=np.linspace(661,765,64);y=83+20*j+4.027*np.sin(x*.149+j)+d["delta"]*(x-x.mean())/109
        wire(ax,list(zip(x,y)),"#adc5df",.931,5.772)
    for x,c,n in [(49,gold,"I"),(108,green,"II"),(396,gold,"I"),(454,green,"II")]:
        light_orb(ax,x,9.4,4.416,c);sheet_note(ax,x+12,9.4,n,8.936)
    for x,c,t in [(521,INK,"Particle"),(658,blue,"Solution")]:
        wire(ax,[(x,10),(x+23,10)],c,1,6.13)
        sheet_note(ax,x+29,10,t,9.366,c,ha="left")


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'transferRack': draw_transferRack,
}
EXAMPLE = sample_transferRack
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
