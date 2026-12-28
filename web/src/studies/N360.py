"""N360 · 城市活动记录与群体嵌入
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s44284-026-00477-1/figures/4

python N360.py --write-example demo.json
python N360.py --data demo.json --out result --format svg pdf png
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
ID = 'N360'
SEED = 360
PALETTE = ['#D53D96', '#F4DEE2', '#7B4D9D', '#FFCF00']
SIZE = (13.67, 4.867)
PANELS = [
    ('a', 'placeEmbedding', (0.006, 0.06, 0.351, 0.925)),
    ('b', 'zoneProfiles', (0.371, 0.059, 0.304, 0.928)),
    ('c', 'codecZone', (0.691, 0.06, 0.307, 0.925)),
]
MARKS = [[0.016, 0.995], [0.367, 0.995], [0.682, 0.995]]
DESIGN = {'letter': 12.615}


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


def sample_zoneCodec(rng):
    p = np.array([[14, 155], [37, 121], [51, 158], [40, 141], [68, 125]])
    a = dict(title='Construct place embeddings', nodes=['Services', 'Health', 'Food', 'Shop', 'School'], distance='Within 15 min\nby walking', points=p, paths=[[0, 1], [1, 3], [2, 3], [3, 4]], tensor=rng.random((9, 9)), tags=['Place matrix\nin 5 cities', 'GNN', 'Place'])
    b = dict(title='Feature embeddings', labels=['Home', 'Activity', 'Socioeconomic data', 'Income\nAge\nWork status\nHome location', 'Encode'], points=[rng.normal([44, 163], [10, 11], (312, 2)), rng.normal([77, 132], [9, 8], (260, 2))], vectors=rng.random((3, 6)))
    c = dict(title='Autoencoder', labels=['Decode', 'People', 'Time budget\nper trip', 'Exposure', 'Cell'], points=[rng.normal([a, b], [9, 13], (225, 2)) for a, b in [(107, 85), (125, 87), (161, 62), (176, 78)]], vectors=rng.random((9, 1)), offsets=[0, 7, 12, 17])
    return dict(a=a, b=b, c=c)


def draw_placeEmbedding(ax,d,i):
    drawing_board(ax,250,230)
    sheet_note(ax,123,221,d["title"],10.87)
    points=np.array(d["points"])
    for a,b in d["paths"]:wire(ax,[points[a],points[b]],INK,.953,0)
    tones=["#dc3528","#e2971a","#a43151","#118967","#76a9df"]
    for j,(x,y) in enumerate(points):
        c=tones[j%len(tones)]
        plate_rect(ax,[x-6,y-6,12,12],fc=blend(c,PAPER,.786),ec=c,lw=1.372,r=-1,z=3.35)
        sheet_note(ax,x,y+(11 if j in (0,2,3) else -12),d["nodes"][j],7.515,ha="left" if not j else "center")
    sheet_note(ax,42,85,d["distance"],8.415)
    wire(ax,[(71,136),(116,136)],INK,.81,6.334)
    sheet_note(ax,94,145,d["tags"][1],9.77)
    sheet_note(ax,109,196,d["tags"][0],9.161)
    for k in reversed(range(5)):plate_rect(ax,[141+5*k,100+6*k,80,73],ec=INK,lw=.774)
    a=d["tensor"]
    for j,row in enumerate(a):
        for k,v in enumerate(row):
            if k in (4,5) or j in (4,5):continue
            w=77/len(row);h=70/len(a);cs=["#ce1b88","#6b68b5","#f8c316","#119243","#fa5f4e"]
            plate_rect(ax,[142+k*w,101+h*j,w,h],fc=blend(cs[(j+k//3)%5],PAPER,1-v),ec=PAPER,lw=.129,z=3)
        if j%2==0:sheet_note(ax,139,101+h*(j+.5),d["tags"][2]+str(len(a)-j),6.546,ha="right")
    sheet_note(ax,182,134,"…",8.371)
    wire(ax,[(134,196),(150,196),(165,198)],INK,.696,0)


def zonal_clusters(ax,groups,regions=False):
    for j,v in enumerate(groups):
        a=np.asarray(v);p=a.mean(axis=0)
        ax.scatter(*a.T,c=[["#d01572","#0078ca","#57ac0c","#e8ba1a","#8c2784"][k%5] for k in range(len(a))],s=1.907,lw=0,zorder=3.043,alpha=.87)
        if regions or not j:
            v=axis_poly(ax,*p,1,8,27)
            shape_fill(ax,(v-p)*np.std(a,axis=0)*[1.437,1.386]+p,"none",INK,1.348,3.179)


def draw_zoneProfiles(ax,d,i):
    drawing_board(ax,215,230)
    t=d["labels"];sheet_note(ax,87,221,d["title"],10.641)
    a=np.array([[20,182],[40,191],[68,168],[111,126],[102,113],[36,118],[18,135]])
    shape_fill(ax,a,"none",INK,.894,ls="--")
    zonal_clusters(ax,d["points"])
    for j,y in enumerate([176,103,33]):
        plate_rect(ax,[158,y-30,37,61],fc=PAPER,ec=INK,lw=.823,r=6)
        c=["#d62672","#db4119","#565457"][j]
        tint_array(ax,177,y-22,9,45,np.array(d["vectors"][j])[:,None],c,lw=.233,z=2.34)
        sheet_note(ax,166,y+19,"h"+str(j+1),7.271)
        sheet_note(ax,205,y,"z"+str(j+1),7.318)
        left=[36,84,97][j];v=[192,89,43][j]
        wire(ax,[(left,[165,123,43][j]),(left,v),(151,v)],INK,.708,6.468)
        sheet_note(ax,(left+151)*.5,v+8,t[j] if j!=2 else "",8.373)
    sheet_note(ax,59,71,t[2],9.561)
    plate_rect(ax,[8,12,89,50],t[3],PAPER,INK,8.176,r=6)
    sheet_note(ax,168,215,t[4],8.152)


def draw_codecZone(ax,d,i):
    drawing_board(ax,218,230);l=d["labels"]
    sheet_note(ax,61,221,d["title"],10.341)
    wire(ax,[(3,175),(12,175),(12,29),(3,29)],INK,.786,0)
    wire(ax,[(18,110),(50,110)],INK,.944,7.483)
    sheet_note(ax,34,120,l[0],8.315)
    tint_array(ax,53,64,9,85,d["vectors"],["#70aa53","#e6ac16","#0d87c6","#be3092"],lw=.25)
    sheet_note(ax,57,155,"Y",8.731)
    sheet_note(ax,57,56,"N",8.578)
    for j,step in enumerate(d["offsets"]):
        p=np.array([[82,135],[93,156],[113,167],[153,132],[199,87],[201,63],[184,39],[140,40],[100,54],[84,69],[81,105]])+[step*.596,step]
        shape_fill(ax,p,"none",INK,.794,ls="--",z=1.23)
    zonal_clusters(ax,d["points"],True)
    sheet_note(ax,98,199,l[1],8.837)
    sheet_note(ax,175,201,l[2],8.671)
    sheet_note(ax,176,136,l[3],8.186,bbox=dict(fc=PAPER,ec="none",pad=1))
    sheet_note(ax,130,31,l[4],8.186)
    for p,q in [((115,199),(100,164)),((165,192),(135,110)),((81,106),(65,106))]:
        wire(ax,[p,q],INK,.744,5.916)


def tint_array(ax,x,y,w,h,values,c,lf=PAPER,lw=.63,z=2):
    from matplotlib.collections import PolyCollection
    a=np.asarray(values,float)
    if a.ndim!=2 or not np.isfinite(a).all():raise ValueError("需给出完整二维色块")
    rows,cols=a.shape
    fac=np.array([w/cols,h/rows])
    e=np.indices(a.shape)[::-1].reshape(2,-1).T
    xy=(e[:,None,:]+np.array([[0,0],[1,0],[1,1],[0,1]]))*fac+[x,y]
    t=np.clip(a[::-1,:].ravel(),0,1)[:,None]
    if isinstance(c,list):
        cm=colors.LinearSegmentedColormap.from_list("series",c)
        fc=cm(t.ravel())
    else:fc=t*np.asarray(colors.to_rgb(c))+(1-t)*np.asarray(colors.to_rgb(PAPER))
    ax.add_collection(PolyCollection(xy,fc=fc,ec=lf,lw=lw,zorder=z))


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
    'codecZone': draw_codecZone,
    'placeEmbedding': draw_placeEmbedding,
    'zoneProfiles': draw_zoneProfiles,
}
EXAMPLE = sample_zoneCodec
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
