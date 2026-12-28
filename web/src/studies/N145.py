"""N145 · 树种效应的机制路径与验证
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10455-1/figures/4

python N145.py --write-example demo.json
python N145.py --data demo.json --out result --format svg pdf png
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
ID = 'N145'
SEED = 145
PALETTE = ['#0070c0', '#ef1309', '#271210', '#dde7ac', '#9dc9d4', '#cdb9d0', '#f6c491']
SIZE = (9.456, 10.852)
PANELS = [
    ('a', 'signedRoutes', (0.011, 0.368, 0.978, 0.626)),
    ('b', 'effectIntervals', (0.447, 0.082, 0.281, 0.271)),
]
MARKS = [[0.006, 0.996], [0.009, 0.361]]
DESIGN = {'font': 9.86, 'letter': 13.02}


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


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def sample_netEffects(rng):
    edges = [(0, 2, None), (0, 3, None), (1, 4, 0.95), (2, 5, 0.55), (2, 9, 0.25), (3, 7, 0.27), (3, 9, 0.6), (4, 6, 0.11), (4, 7, 0.15), (4, 8, -0.29), (4, 9, -0.26), (7, 6, 0.27), (7, 8, -0.34), (5, 10, 0.44), (6, 10, -0.31), (7, 10, 0.4), (8, 10, 0.28), (9, 10, 0.39), (7, 11, -0.44), (8, 11, -0.23), (11, 10, 0.37)]
    y = np.array([-0.117, -0.138, 0.059, -0.056, -0.112, -0.13, 0.002, 0.662, 0.104, 0.235, 0.221, 0.032])
    delta = rng.uniform(0.046, 0.161, len(y))
    name = ['Species\ncomposition', 'Species\nmixing', 'Functional\ncomposition I', 'Functional\ncomposition II', 'Functional\ndiversity', 'Litter\nquality', 'Below-ground\nlitterfall', 'Above-ground\nbiomass', 'Root\nbiomass', 'Microclimate', 'Soil web\nfunctioning', 'Understory production']
    labels = ['Species mixing', 'Functional diversity', 'Via above-ground biomass', 'Via litterfall', 'Via roots', 'Via microclimate', 'Other paths', 'Functional composition', 'Via climate', 'Via quality', 'Via biomass', 'Other effects']
    return dict(a=dict(names=name, r2=np.r_[0, 0, rng.uniform(0.07, 0.69, 10)], edges=edges, titles=['Taxonomic\napproach', 'Functional\napproach', 'Tree vegetation', 'Microenvironment', 'Soil web', 'Understory'], legend=['Positive path', 'Negative path', 'Context path']), b=dict(labels=labels, series=[dict(low=y - delta, value=y, high=y + delta)], groups=[0] * 7 + [1] * 5, style=rng.integers(0, 3, len(y)), legend=['Set A', 'Set B', 'Set C', 'Diversity', 'Composition'], xlabel='Effect size (standardized slope)'))


def routed_arrow(ax,p,q,w,tone,s,where=.5,offset=0,fs=8.919):
    a,b=np.asarray(p,float),np.asarray(q,float);e=b-a
    if not np.linalg.norm(e)>1.e-10:raise ValueError("箭头两端重合")
    d=e/np.linalg.norm(e);n=np.array([-d[1],d[0]])
    a0=b-d*min(7+1.4*w,np.linalg.norm(e)*.5)
    wire(ax,[p,a0+1.1*d],tone,w,0,z=1.445)
    shape_fill(ax,[b,a0+(3+w*.662)*n,a0+1.78*d,a0-(3+w*.662)*n],tone,z=1.889)
    if s:
        angle=np.degrees(np.arctan2(e[1],e[0]))
        if angle>90:angle-=180
        if angle<-90:angle+=180
        sheet_note(ax,*(a+where*e+offset*n),s,fs,b=True,rot=angle,z=3.7,
                   bbox=dict(fc="#ffffffdb",ec="none",pad=.128))


def draw_signedRoutes(ax,d,i):
    drawing_board(ax,511,369)
    for k,(x,y,w,h,t,c) in enumerate([(119,305,345,62,"#eff2df","#506124"),(1,218,464,59,"#c7da9e","#4d5c2e"),
            (8,107,393,81,"#93cedd","#234659"),(402,113,108,67,"#cab7da","#4f3d68"),
            (182,7,132,70,"#eabab9","#6d3834"),(348,2,156,80,"#ffca92","#944f16")]):
        plate_rect(ax,[x,y,w,h],fc=t,ec=c,lw=2.448,z=.657)
        sheet_note(ax,x+(.168 if k<2 else .5)*w if k!=1 else x+54,y+h*.5 if k<2 else y+8,
                   d["titles"][k],9.124,b=k<2)
    box=[[270,336,78,46],[401,336,81,46],[161,246,102,43],[273,246,96,43],[399,246,80,43],
         [49,152,65,51],[130,152,78,51],[248,152,76,51],[363,152,66,45],[453,152,84,44],[248,45,95,43],[425,46,119,48]]
    for j,(x,y,w,h) in enumerate(box):
        label=d["names"][j]+(f"\nR² = {d['r2'][j]:.2f}" if j>1 else "")
        plate_rect(ax,[x-w/2,y-h/2,w,h],label,PAPER,INK,8.886 if j<10 else 9.241,1.153,8.083,z=2.598)
    tips=[((237,313),(197,268)),((273,313),(273,268)),((401,313),(401,268)),
            ((139,224),(60,178)),((186,224),(422,175)),((269,224),(250,178)),((300,224),(445,175)),
            ((363,231),(160,178)),((384,224),(271,178)),((399,224),(366,175)),((424,224),(456,174)),
            ((210,152),(169,152)),((286,152),(330,152)),((50,126),(204,63)),((131,126),(219,66)),
            ((248,126),(248,67)),((333,132),(283,66)),((417,130),(291,61)),((280,126),(399,70)),
            ((370,129),(427,70)),((365,43),(296,43))]
    for k,(a,b,v) in enumerate(d["edges"]):
        u,w=tips[k]
        if [a,b]!=[[0,2],[0,3],[1,4],[2,5],[2,9],[3,7],[3,9],[4,6],[4,7],[4,8],[4,9],[7,6],[7,8],[5,10],
                    [6,10],[7,10],[8,10],[9,10],[7,11],[8,11],[11,10]][k]:raise ValueError("改变路径端点时需要同步编辑端口位置")
        strength=.299 if v is None else abs(v)
        c=color(2 if v is None else int(v<0)) if v!=0 else "#858585"
        offset=[0,0,19,8,-11,11,11,-6,5,-10,8,-8,8,10,7,-10,11,8,-9,6,-8][k]
        f=[.5,.5,.54,.54,.122,.54,.686,.797,.45,.36,.495,.5,.5,.56,.45,.47,.58,.429,.675,.24,.432][k]
        routed_arrow(ax,u,w,1.6+5.04*strength,c,"" if v is None else f"{v:.2f}",f,offset,8.149)
    for j,s in enumerate(d["legend"]):
        y=66-j*18
        routed_arrow(ax,[24,y],[76,y],3.863,color(j),"")
        sheet_note(ax,83,y,s,8.539,ha="left")


def draw_effectIntervals(ax,d,i):
    a=d["series"][0];v=vector(a["value"]);lo=vector(a["low"]);hi=vector(a["high"])
    if (v<lo).any() or (v>hi).any():raise ValueError("区间需包含点估计")
    ax.set_yticks(np.arange(len(v)),d["labels"])
    ax.tick_params(axis="y",length=0,labelsize=9.267,pad=7.152)
    ax.set_ylim(len(v)-.5,-.5);ax.set_xlim(*tight_limits(np.r_[lo,hi,0],.046))
    ax.spines[:].set_visible(True)
    ax.axvline(0,c=INK,ls="--",lw=1.15)
    for j,t in enumerate(v):
        if j and d["groups"][j-1]!=d["groups"][j]:ax.axhline(j-.5,c=INK,ls=":",lw=.783)
        ax.plot([lo[j],hi[j]],[j,j],c=INK,lw=.928,zorder=2)
        ax.plot(t,j,"o",ms=6.564,markerfacecolor=PAPER if d["groups"][j]==0 else "#737373",
                mec=INK,mew=[1.92,1.18,.538][d["style"][j]],zorder=3)
    for j,s in enumerate(d["legend"]):
        y=.85-.106*j-.067*(j>=3)
        ax.plot(1.111,y,"o",ms=6.58,markerfacecolor="#767676" if j==4 else PAPER,
            mec=INK,mew=[1.916,1.172,.536,.875,.876][j],transform=ax.transAxes,clip_on=False)
        ax.text(1.182,y,s,transform=ax.transAxes,ha="left",va="center",fontsize=9.687)
    ax.set_xlabel(d["xlabel"],fontsize=10.252)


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


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


DRAW = {
    'effectIntervals': draw_effectIntervals,
    'signedRoutes': draw_signedRoutes,
}
EXAMPLE = sample_netEffects
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
