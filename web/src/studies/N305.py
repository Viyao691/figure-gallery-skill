"""N305 · 红树林消浪的岸带分区
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s43247-025-02178-4/figures/1

python N305.py --write-example demo.json
python N305.py --data demo.json --out result --format svg pdf png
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
ID = 'N305'
SEED = 305
PALETTE = ['#B99353', '#C8DAF2', '#74B966', '#6A8CBB']
SIZE = (11.334, 8.763)
PANELS = [
    ('a', 'breakSlope', (0.01, 0.028, 0.98, 0.96)),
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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def sample_breakSlope(rng):
    return dict(a=dict(profiles=[[0.064, 0.031], [0.24, 0.28], [0.347, 0.391]], width=6, density=23, amplitude=0.05, labels=['Water level and wave data', 'Foreshore slope', 'Vegetation', 'Offshore wave\npropagation', 'Nearshore wave\npropagation', 'Propagation through\nthe forest'], notes=['Water level and period\nWave characteristics\nReturn periods', 'Foreshore depth\nThree assumed slopes', 'Vegetation density\nCover classes\nField survey', 'Bed friction off', 'Bed friction and breaking', 'Dissipation through vegetation'], source='Depth classes\n\nForest density\n\nDrag coefficient', bottom=['Nearshore wave height', 'Wave propagation in the forest']))


def draw_breakSlope(ax,d,i):
    drawing_board(ax,689,509);u=339;t=range(3);labels=d["labels"]
    lo=193;hi=289;shore=78;breakx=331;right=681
    x=np.linspace(shore,breakx,181);wave=hi+np.sin(x*.174)*d["amplitude"]*99
    shape_fill(ax,[*zip(x,wave),(breakx,lo),(shore,lo)],"#95b4da",z=1)
    wire(ax,list(zip(x,wave)),INK,.825,0,z=1.27)
    pp=np.asarray(d["profiles"],float)
    if pp.ndim!=2 or pp.shape[1]!=2 or np.any((pp<0)|(pp>=1)):raise ValueError("坡脚和坡折点以区段宽度的比例填写")
    for j,(a,b) in enumerate(pp):
        v=[(shore+44+a*216,lo),(shore+104+b*157,hi-39),(breakx,hi-7)]
        if not j:shape_fill(ax,[*v,(right,hi-7),(right,lo)],"#b99453")
        wire(ax,v,INK,.685,0)
    plate_rect(ax,[breakx,hi-9,right-breakx,63],fc="#dce8bf",ec="#a8c590",lw=.43)
    for j,x in enumerate(np.linspace(breakx+13,right-12,int(d["density"]))):
        for s in [-1,1]:
            wire(ax,[(x,hi+8),(x+s*6,hi-6)],"#6a6632",.637,0,z=2.86)
        wire(ax,[(x,hi-4),(x,hi+19)],"#6a6632",1.409,0,z=2.542)
        for s in [-1,1,0]:
            light_orb(ax,x+s*5,hi+25+4*np.cos(j*5)-abs(s)*3,6.23,"#5b9f42" if j%2 else "#468343",ry=13.7,steps=3)
    ax.add_patch(patches.FancyArrowPatch((breakx,259),(right,259),arrowstyle="<->",mutation_scale=12,ec=INK,lw=1.18,zorder=4))
    sheet_note(ax,(breakx+right)*.5,247,f"{d['width']:g} km",10.76)
    for k,y in enumerate([hi+6,hi-11,hi-31,lo]):
        wire(ax,[(45,y),(breakx if k else 87,y)],"#666666",.642,0,":",z=3.97)
        sheet_note(ax,39,y,["Veg","MSL","Bed","Base"][k],8.01,ha="right")
    for j,(x,y,w,h,c) in enumerate([(118,263,78,56,"#58769b"),(218,279,85,31,"#b09b6c"),(335,279,0,64,"#608542")]):
        if w:
            plate_rect(ax,[x,y,w,h],fc=colors.to_rgba(c,.441),ec=c,lw=.426)
        left=[14,224,411][j];top=[387,362,421][j];x1=[172,225,519][j]
        wire(ax,[(x1,y+h),(x1,top),([14,358,408][j],top)],c,1.07,0)
        sheet_note(ax,left,top+13,labels[j],10.88,b=True,ha="left")
        sheet_note(ax,left+9,top+28,d["notes"][j],9.104,ha="left",va="bottom")
        plate_rect(ax,[11+170*j,43,163,103],fc=["#cadcf0","#e7eef8","#e2efd1"][j],ec=c)
        sheet_note(ax,92+170*j,121,labels[j+3],10.194,b=True)
        sheet_note(ax,92+170*j,80,d["notes"][3+j],8.101)
        wire(ax,[(178+170*j,9),(178+170*j,158)],INK,.786,0,"--")
        if j:
            sheet_note(ax,90+170*j,27,d["bottom"][j-1],7.93)
            wire(ax,[(50+170*j,13),(129+170*j,13)],INK,.991,8.3)
    sheet_note(ax,546,95,d["source"],9.448,ha="left")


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
    'breakSlope': draw_breakSlope,
}
EXAMPLE = sample_breakSlope
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
