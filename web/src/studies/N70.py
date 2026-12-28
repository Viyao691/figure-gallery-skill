"""N70 · 食物网选取策略与可行域
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-64179-3/figures/1

python N70.py --write-example demo.json
python N70.py --data demo.json --out result --format svg pdf png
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
ID = 'N70'
SEED = 70
PALETTE = ['#F7F4CD', '#47C55A', '#DBA22A', '#3C7EB6']
SIZE = (10.13, 8.55)
PANELS = [
    ('a', 'strategies', (0.008, 0.035, 0.984, 0.955)),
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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def sample_strategies(rng):
    verts = [[0.45, 0.97], [0.29, 0.79], [0.74, 0.68], [0.91, 0.82], [0.17, 0.558], [0.44, 0.556], [0.609, 0.477], [0.78, 0.434], [0.315, 0.384], [0.457, 0.302], [0.192, 0.222], [0.621, 0.224], [0.816, 0.212]]
    edges = [[0, 1], [0, 2], [2, 3], [1, 4], [1, 5], [2, 5], [2, 6], [2, 7], [5, 8], [5, 9], [4, 10], [8, 10], [6, 11], [7, 12]]
    for j, x in enumerate(np.linspace(0.045, 0.965, 8)):
        verts.append([x, 0.063])
        edges.append([[10, 10, 9, 9, 11, 11, 12, 12][j], 13 + j])
    return dict(a=dict(points=verts, edges=edges, terminals=list(range(13, 21)), selections=[4, 5, 6, 0, 5, 11, 10, 3, 11], trace=[10, 8, 5, 2, 3], scatter=[[0.153, 0.49, 0.337, 0.948, 0.0], [0.591, 0.368, 0.673, 0.405, 37], [0.774, 0.566, 0.342, 0.659, 0]], conditions=['Random', 'Productivity', 'Price', 'Network'], options=['Similar', 'Balanced', 'Distanced'], axis=['Trophic level spread', 'Average trophic level'], title='Variations in harvested\ntrophic levels', keys=['Fishery 1', 'Fishery 2', 'Fishery 3'], dice=[1, 2, 4]))


def trophic_tree(ax,p,e,terminals,selected,col,trace=()):
    for a,b in e:
        wire(ax,[p[b],p[a]],"#333",.598,0,z=1.453)
    if len(trace):
        for k in range(3):wire(ax,p[list(trace)]+[k-1,0],col[k],1.17,0,z=1.774)
    for pos,j in enumerate(selected):
        x,y=p[j]
        plate_rect(ax,[x-8.6,y-8.6,17.2,17.2],fc=col[pos],ec=INK,lw=.829,r=2.732,z=2.287)
    for j,(x,y) in enumerate(p):
        plate_rect(ax,[x-6.01,y-6.01,12.02,12.02],fc=PAPER,ec="#939393",lw=.516,r=-1,z=2.462)
        if j in terminals:
            wire(ax,[(x,y-3.5),(x,y+.48),(x-2.58,y+3)],"#31aa42",.924,0)
            wire(ax,[(x,y-1),(x+2.53,y+2.31)],"#31aa42",.812,0)


def draw_strategies(ax,d,i):
    drawing_board(ax,684,558)
    tints=["#ede4f1","#e3dbcf","#d9f4d4"];colors1=["#daa42f","#43aa7c","#4180b4"]
    plate_rect(ax,[1,1,682,556],fc="#fffefd",ec=INK,lw=1.196,z=.22)
    for j,x in enumerate([16,201,438]):sheet_note(ax,x,540,"ABC"[j],16.212,b=True)
    for box,c in [([45,221,113,309],color(0)),([45,39,113,182],PAPER)]:plate_rect(ax,box,fc=c,lw=1.187,z=.684)
    for j,y in enumerate([515,411,307,204]):sheet_note(ax,101,y,d["conditions"][j],11.132,b=True)
    for j,(x,y,r) in enumerate([(82,465,17),(107,480,0),(122,455,-26)]):
        angle=np.deg2rad(r);rot=np.array([[np.cos(angle),np.sin(angle)],[-np.sin(angle),np.cos(angle)]])
        p=np.array([x,y])
        shape_fill(ax,np.array([[-16,-16],[16,-16],[16,16],[-16,16]]) @ rot+p,PAPER,INK,1.411,2.15+j*.31)
        for s in ([[0,0]] if d["dice"][j]%2 else [])+[[8,8],[-8,-8],[8,-8],[-8,8]][:2*(d["dice"][j]//2)]:
            light_orb(ax,*(s @ rot+p),3.21,INK,z=2.268+j*.32,steps=1)
    shape_fill(ax,[(94,335),(109,335),(109,379),(118,379),(101,395),(86,379),(94,379)],"#55c25a",INK,.923)
    sheet_note(ax,100,276,"€",24.73)
    shape_fill(ax,[(88,365),(75,375),(75,355)],"#999797",INK,.738)
    plate_rect(ax,[84,357,36,16],fc="#b1b1b1",ec=INK,r=-1)
    light_orb(ax,112,368,1.71,INK)
    p=np.array(d["points"])
    mesh_lines(p,d["edges"])
    trophic_tree(ax,p*[106,133]+[48,57],d["edges"],d["terminals"],[],colors1)
    wire(ax,[[230,546],[218,546],[218,9],[230,9]],INK,2.316,0)
    wire(ax,[[193,134],[218,134]],INK,2.38,0)
    for j in range(3):
        y=370-j*181
        plate_rect(ax,[240,y,156,181],fc=tints[j],ec=INK,lw=1.19,z=.68)
        sheet_note(ax,319,y+170,d["options"][j],10.841,b=True)
        sheet_note(ax,253,y+170,"i"*(j+1),10.24,b=True)
        trophic_tree(ax,p*[130,151]+[251,y+6],d["edges"],d["terminals"],d["selections"][3*j:3*j+3],colors1,d["trace"] if j==2 else [])
        plate_rect(ax,[418,75-j*28,20,20],fc=colors1[j],ec=INK,r=3.4)
        sheet_note(ax,449,85-j*28,d["keys"][j],11.58,ha="left")
    sheet_note(ax,420,110,"Legend",12.541,ha="left")
    plate_rect(ax,[459,382,213,38],d["title"],PAPER,INK,11.616)
    plate_rect(ax,[511,178,149,178],fc=color(0),ec=INK,lw=.872,r=22,pattern="-.")
    for j,(x,y,w,h,theta) in enumerate(d["scatter"]):ax.add_patch(patches.Ellipse((511+x*149,178+y*178),w*149,h*178,
                     angle=theta,fc=tints[j],ec=INK,lw=.78,alpha=.722,zorder=2.4+j*.091))
    wire(ax,[[497,171],[676,171]],INK,1.413,9.84)
    wire(ax,[[497,171],[497,363]],INK,1.413,9.84)
    shape_fill(ax,[(497,131),(652,131),(652,122),(673,141),(652,161),(652,152),(497,152)],PAPER,INK,1.361)
    shape_fill(ax,[(454,164),(478,164),(478,334),(489,334),(466,356),(442,334),(454,334)],PAPER,INK,1.361)
    sheet_note(ax,572,141,d["axis"][0],10.347,b=True)
    sheet_note(ax,466,252,d["axis"][1],10.657,b=True,rot=90)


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


def mesh_lines(points,edges):
    xy=np.asarray(points,float);e=np.asarray(edges)
    if xy.ndim!=2 or xy.shape[1]!=2 or e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in "iu" or e.min()<0 or e.max()>=len(xy):
        raise ValueError("边表需按点位行号从 0 开始，以整数索引配对")
    return xy[e]


DRAW = {
    'strategies': draw_strategies,
}
EXAMPLE = sample_strategies
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
