"""N316 · 太阳能驱动的分区转换
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-56314-x/figures/1

python N316.py --write-example demo.json
python N316.py --data demo.json --out result --format svg pdf png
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
ID = 'N316'
SEED = 316
PALETTE = ['#D9F6F8', '#DDDB85', '#566879', '#88A8FA']
SIZE = (10.21, 8.981)
PANELS = [
    ('a', 'pairedBath', (0.009, 0.032, 0.979, 0.954)),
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


def sampled_particles(rng,n,r):
    t=rng.uniform(0,2*np.pi,n);v=r*np.sqrt(rng.random(n))
    return [np.cos(t)*v,np.sin(t)*v,rng.uniform(.79,2.06,n),rng.integers(0,4,n)]


def grain_cluster(ax,x,y,grains,tones,edge=INK,lw=.412,z=3.146):
    px,py,size,tags=grains
    tags=np.asarray(tags,int)
    for j,c in enumerate(tones):
        keep=tags==j
        ax.scatter(x+np.asarray(px)[keep],y+np.asarray(py)[keep],s=4.926*np.asarray(size)[keep]**2,
                   c=c,edgecolor=edge,lw=lw,marker=["o","s","D","^"][j%4],zorder=z+.121*j)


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


def sample_pairedBath(rng):
    return dict(a=dict(labels=['Left stream', 'Gate', 'Right stream', 'Input A', 'Input B', 'Transfer', 'Separation', 'Detail'], titles=['A + B    →    C', 'C    →    D + E', 'Overall     A + B    →    D + E'], keys=['Class A', 'Class B', 'Class C'], cloud=sampled_particles(rng, 93, 46), ions=rng.uniform([143, 76], [200, 213], (17, 2)), right=rng.uniform([344, 87], [423, 182], (12, 2)), amplitude=1.371))


def draw_pairedBath(ax,d,i):
    drawing_board(ax,565,481);labels=d["labels"]
    plate_rect(ax,[1,1,563,479],fc="none",ec="#9c9c9c",lw=.62,pattern="--")
    tinted_poly(ax,[(2,1),(2,232),(563,232),(563,1)],"#dbfff6","#bbddff",True,z=.58)
    for j in range(11):
        t=np.linspace(2,563,291)
        ax.plot(t,224+j*1.62+d["amplitude"]*np.sin(t*.093+j)+1.29*np.sin(t*.31+3.31*j),
                color=["#92c9ca","#bce6f5","#f7fdff","#638eac"][j%4],lw=.923,alpha=.65,zorder=1.372)
    for j,(x,y) in enumerate([(110,414),(453,414),(288,351)]):sheet_note(ax,x,y,d["titles"][j],12.87)
    for x,sgn in [(277,1),(307,-1)]:
        wire(ax,[(x,423+34*sgn),(x,423-34*sgn)],INK,1.624,10.998,bend=.628)
    for j,k in enumerate(d["keys"]):
        light_orb(ax,20,336-22*j,5.356,["#2270c5","#ec6a32","#8150ef"][j])
        sheet_note(ax,33,336-22*j,k,9.81,ha="left")
    for j,p in enumerate([[(88,213),(88,299),(282,299),(282,62)],[(212,220),(212,29)]]):
        wire(ax,p,"#3c546b" if not j else "#708ab5",3.439 if not j else 6.981,0,z=2.345)
        wire(ax,p,"#bbd4eb",1.17,0,z=2.566)
    for x in [129,201]:
        plate_rect(ax,[x,291,16,16],"−","#83cb93","none",9.419,r=-1,z=3.087)
        wire(ax,[(x+20,308),(x+54,308)],INK,1.129,8.425)
    plate_rect(ax,[72,53,27,154],fc="#b5af2a",ec="#6a7727")
    for j in range(18):light_orb(ax,91+6*np.sin(6.671*j),67+7.417*j,11.146,"#909425",steps=3)
    for j,pts in enumerate([d["ions"],d["right"]]):
        for k,(x,y) in enumerate(pts):
            light_orb(ax,x,y,5.056,"#7040ce" if j else "#e98138" if k%3 else "#1972ca")
    for j,x in enumerate([133,327,415]):
        s=1 if j<2 else -1
        wire(ax,[(x,128-38*s),(x,128+38*s)],["#e97463","#9e9efa","#9696fa"][j],3.684,13.417,bend=-.316)
    grains=[*d["cloud"][:2],np.asarray(d["cloud"][2])*3.16,d["cloud"][3]]
    grain_cluster(ax,470,124,grains,["#deac61","#d88f3d","#ecc285","#f8d76e"],"#a47745",.424)
    plate_rect(ax,[386,178,142,142],fc="#dbeaf966",ec=INK,r=-1,pattern="--",z=3.351)
    grain_cluster(ax,454,247,grains,["#389ccc","#de9b3b","#7ec4ed","#f8d76e"],"#386f88",.24,z=3.671)
    for a,b in [((386,219),(433,158)),((515,207),(488,167))]:wire(ax,[a,b],INK,.722,0,"--",z=3.58)
    for x,s in [(0,1),(563,-1)]:wire(ax,[(x+5*s,131),(x+60*s,131)],"#ffdd34",7.431,15.73)
    for j,(x,y) in enumerate([(85,17),(211,17),(467,17),(51,218),(520,66),(266,38),(367,37),(452,330)]):
        sheet_note(ax,x,y,labels[j],10.112,z=4.321)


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
    'pairedBath': draw_pairedBath,
}
EXAMPLE = sample_pairedBath
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
