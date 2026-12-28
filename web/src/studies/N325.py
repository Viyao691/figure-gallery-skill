"""N325 · 芯片元件的三种空间布置
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-77493-1/figures/1

python N325.py --write-example demo.json
python N325.py --data demo.json --out result --format svg pdf png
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
ID = 'N325'
SEED = 325
PALETTE = ['#C9C38D', '#E47B38', '#8B84A3', '#4C656B']
SIZE = (11.412, 9.584)
PANELS = [
    ('a', 'chipLayers', (0.012, 0.038, 0.975, 0.949)),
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


def sample_chipLayers(rng):
    return dict(a=dict(pin_count=10, turns=[3, 4], modules=['Logic', 'I/O', 'Control', 'Analog', 'Drive', 'Loop A', 'Loop B'], headings=['Planar footprint', 'On-chip components', 'Package components'], percent=[14, 46]))


def chip_diamond(ax,x,y,r,n,loops,labels,mode=0,leads=False):
    gold="#c4b980";copper="#ed8633";navy="#565b7b"
    proj=np.array([[.556,-.321],[.444,.263]])*r
    def p(u,v):return np.array([u,v]) @ proj+[x,y]
    def tile(u,v,w,h,c,z=2.266):
        shape_fill(ax,[p(u,v),p(u+w,v),p(u+w,v+h),p(u,v+h)],c,blend(c,INK,.23),.351,z)
    corners=[p(-1,-1),p(1,-1),p(1,1),p(-1,1)]
    if leads:
        base=np.asarray(corners)*1.85-[.85*x,.85*y]
        shape_fill(ax,base,"#3c5057",z=1.123)
    for j in range(4):
        a,b=corners[j],corners[(j+1)%4]
        shape_fill(ax,[a,b,b-[0,6],a-[0,6]],"#5e5e63",z=1.721)
        if leads:
            for k in range(n):
                q=a+(b-a)*(k+.5)/n
                outer=(q-[x,y])*1.883+[x,y]
                wire(ax,[q,outer],gold,max(2.8,r/n*.936),0,z=1.513)
                wire(ax,[q,outer],blend(gold,INK,.18),.28,0,z=1.551)
                if j in (0,1):wire(ax,[outer,outer-[0,20]],gold,4.594,0,z=1.603)
    tile(-1,-1,2,2,"#878787",2.075)
    for k in np.linspace(-.823,.823,n):
        for u,v in [(k,-.915),(k,.915),(-.915,k),(.915,k)]:tile(u-.051,v-.049,.102,.098,gold)
    for j,(u,v,w,h) in enumerate([(-.78,.454,.741,.293),(.191,.58,.56,.167),(-.78,.034,.741,.336),(.051,.215,.691,.296),(.051,-.118,.691,.248)]):
        tile(u,v,w,h,"#555555")
        if r>81:sheet_note(ax,*p(u+w*.5,v+h*.5),labels[j],6.198*r/141,PAPER,rot=-29)
    for j,L in enumerate(loops):
        if mode==0:
            u=-.428+.839*j;v=-.471
            tile(u-.377,v-.306,.756,.62,navy)
            path=[]
            for k in range(int(4*L)):
                s=.309-.275*k/max(1,4*L-1)
                path.append(p(u+s*[-1,-1,1,1][k%4],v+s*.91*[-1,1,1,-1][k%4]))
            wire(ax,path,"#9a92b1",max(1.3,r/44),0,z=2.611)
            if r>81:sheet_note(ax,*p(u,v-.249),labels[5+j],6.713,INK,b=True,rot=-29)
        else:
            u=-.575+1.013*j;cx,cy=p(u,-.771)
            t=np.linspace(0,(L+2)*2*np.pi,311)
            wire(ax,np.c_[cx+4.38*np.cos(t),cy+.796*t+1.433*np.sin(t)],copper,1.448,0)
            wire(ax,[(cx+4.38,cy+.796*t[-1]),(cx+18,cy+.796*t[-1]-6),(cx+18,cy-6)],copper,.945,0)


def draw_chipLayers(ax,d,i):
    drawing_board(ax,612,514);t=d["headings"];oc="#e87827"
    for j,(x,y,r,mode,leads) in enumerate([(118,387,59,0,True),(421,393,177,0,False),(151,100,141,1,False),(469,102,79,1,True)]):
        chip_diamond(ax,x,y,r,int(d["pin_count"]),d["turns"],d["modules"],mode,leads)
    for a,b,c,bend in [((157,397),(285,451),"#706e70",-.352),((364,307),(211,224),oc,.221),((435,293),(489,225),oc,-.314)]:
        ax.add_patch(patches.FancyArrowPatch(a,b,connectionstyle=f"arc3,rad={bend}",arrowstyle="simple,head_length=24,head_width=41,tail_width=16",
                           fc=c,ec="none",mutation_scale=1.1,zorder=5))
    for j,(x,y) in enumerate([(14,491),(29,212),(343,212)]):sheet_note(ax,x,y,"abc"[j]+")",11.312)
    lo,hi=d["percent"]
    sheet_note(ax,277,488,t[0]+f"\n{lo:g}–{hi:g}%",13.62,"#1e31db")
    for j,x in enumerate([153,468]):sheet_note(ax,x,200,t[j+1],13.606)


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
    'chipLayers': draw_chipLayers,
}
EXAMPLE = sample_chipLayers
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
