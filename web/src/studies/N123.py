"""N123 · 真实地铁线路与抽象子网并排
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://doi.org/10.1371/journal.pone.0277577.g004

python N123.py --write-example demo.json
python N123.py --data demo.json --out result --format svg pdf png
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
ID = 'N123'
SEED = 123
PALETTE = ['#dfa832', '#087557', '#e50935', '#8974a6', '#11accd', '#cc8ba1']
SIZE = (9.26, 6.54)
PANELS = [
    ('a', 'subway', (0.034, 0.084, 0.553, 0.881)),
    ('b', 'branchMap', (0.626, 0.105, 0.357, 0.851)),
]
MARKS = [[], []]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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


def sample_subway(rng):
    pts = [[0.52, y] for y in np.linspace(0.938, 0.089, 7)] + [[0.297, 0.661], [0.754, 0.661], [0.102, 0.793], [0.102, 0.18]]
    branch = dict(points=pts, lines=['Line 1', 'Line 2'], stops=[str(k) for k in range(11, 4, -1)], routes=[[9, k] for k in (0, 1, 2)] + [[10, k] for k in [5, 6]], names=['North', 'South'])
    if ID == 'N124':
        branch['paths'] = [dict(pair=[k, k + step], bend=(-1) ** j * (0.56 + 0.079 * ((j + k) % 3)), route=(k + j) % 6, distance=round(float(rng.uniform(1.0, 9.0)), 1)) for j, step in enumerate([1, 2, 3]) for k in range(7 - step)]
        branch['labels'] = [f'Route {k + 1}' for k in range(6)]
        return dict(a=branch)
    paths = [[[0.19, 0.951], [0.543, 0.951], [0.715, 0.951], [0.923, 0.951]], [[0.174, 0.93], [0.318, 0.683], [0.318, 0.256], [0.379, 0.17], [0.379, 0.027]], [[0.741, 0.839], [0.581, 0.69], [0.307, 0.69], [0.181, 0.501], [0.224, 0.361], [0.423, 0.251], [0.721, 0.251], [0.865, 0.122]], [[0.109, 0.704], [0.601, 0.704], [0.852, 0.816], [0.852, 0.914]], [[0.365, 0.812], [0.365, 0.543], [0.311, 0.51], [0.311, 0.351], [0.579, 0.313], [0.713, 0.245]], [[0.212, 0.018], [0.212, 0.256], [0.163, 0.277], [0.17, 0.499], [0.012, 0.499], [0.012, 0.352]]]
    return dict(a=dict(lines=[dict(points=p, name=f'L{j + 1}') for j, p in enumerate(paths)], disrupted=[2, 5], label='Disrupted section'), b=branch)


def draw_subway(ax,d,i):
    schematic(ax)
    for k,s in enumerate(d["lines"]):
        p=np.asarray(s['points'])
        ax.plot(*p.T,lw=2.39,c=color(k),zorder=2)
        n=0
        for a,b in zip(p,p[1:]):
            r=max(1,int(np.linalg.norm(b-a)/.066))
            for t in np.arange(r)/r:
                v=a+t*(b-a);n+=1
                ax.scatter(*v,s=16,fc=PAPER,ec=color(k),lw=.81,zorder=4)
                if n%2:ax.annotate(str(n),v,xytext=(1,4.81),textcoords="offset points",fontsize=5.92)
        ax.text(*p[-1],s['name'],color=INK,fontsize=6.88,bbox=dict(fc=PAPER,ec=color(k),lw=.5,pad=1.14))
    k,j=d["disrupted"]
    v=np.asarray(d['lines'][k]['points'][j:j+2])
    ax.add_patch(patches.Rectangle(v.min(0)-.019,*np.maximum(.041,np.ptp(v,axis=0)+.038),fc='none',ec="#e11316",lw=1.04,ls='--'))
    ax.annotate(d["label"],xy=v.mean(0),xytext=(.627,.054),textcoords="axes fraction",arrowprops=dict(arrowstyle='->',lw=.62),fontsize=7.46)


def draw_branchMap(ax,d,i):
    schematic(ax);p=np.asarray(d['points'])
    if ID=="N124":p=p*np.array([.746,1.])
    ax.plot(*p[:7].T,c=INK,lw=1.14)
    ax.plot(*p[[7,2,8]].T,c=INK,lw=1.17)
    for v in (p[:6]+p[1:7])/2:ax.scatter(*v,c=INK,marker="x",s=29,lw=.86)
    for a,b in mesh_lines(p,d["routes"]):
        arrow(ax,a,b,"#a60000",lw=.84,ls="--",shrinkA=8,shrinkB=7)
    styles=["--","-.",":",(0,(3,1)),(0,(4,1,1,1)),(0,(2,1,2,1))]
    for k,r in enumerate(d.get("paths",[])):
        j=r["route"];a,b=p[r["pair"]]
        arrow(ax,a,b,color(j),lw=.92,bend=r["bend"],ls=styles[j],shrinkA=9,shrinkB=9)
        if k<6:
            ax.annotate(f"{r['distance']:.1f}",(a+b)/2,xytext=(19*(1 if r["bend"]<0 else -1),1),textcoords="offset points",
                      fontsize=8.18,ha="center",va="center",rotation=90,color=color(j),bbox=dict(fc=PAPER,ec="none",pad=.24))
    for j,v in enumerate(p):
        fc=INK if j in (0,6) else "#880000" if j>=9 else PAPER
        ax.scatter(*v,fc=fc,ec=INK if j<9 else fc,s=240 if j<9 else 279,lw=1.13,zorder=6)
        if j<7:ax.text(*v,d['stops'][j],ha="center",va="center",c=INK if fc==PAPER else PAPER,fontsize=7.77,zorder=7)
        if j>=9:ax.annotate(d["names"][j-9],v,xytext=(0,13),textcoords='offset points',ha='center',fontsize=8.01)
    ax.text(p[0,0],.986,d["lines"][0],ha="center",fontsize=8.71)
    ax.text(*p[8]+[.038,.026],d["lines"][1],fontsize=8.71)
    if d.get('paths'):
        ax.legend(handles=[Line2D([],[],ls=styles[j],c=color(j),lw=1.12,label=n) for j,n in enumerate(d["labels"]) if j in {r["route"] for r in d["paths"]}],
                  loc="lower right",bbox_to_anchor=(1.052,.043),fontsize=9.13,frameon=True,fancybox=False,edgecolor=INK,labelspacing=.88)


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
    'branchMap': draw_branchMap,
    'subway': draw_subway,
}
EXAMPLE = sample_subway
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
