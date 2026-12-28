"""S54 · 媒体网络中的传播中心
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC12175900/figure/F1/

python S54.py --write-example demo.json
python S54.py --data demo.json --out result --format svg pdf png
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
ID = 'S54'
SEED = 1054
PALETTE = ['#1c8cb2', '#cd1110', '#21386c', '#39a049', '#e3d60b']
SIZE = (11.29, 6.53)
PANELS = [
    ('a', 'attitude', (0.074, 0.633, 0.253, 0.321)),
    ('b', 'mediaIntensity', (0.089, 0.104, 0.211, 0.369)),
    ('c', 'influenceWheel', (0.422, 0.562, 0.249, 0.397)),
    ('d', 'influenceWheel', (0.748, 0.562, 0.249, 0.397)),
    ('e', 'influenceWheel', (0.422, 0.092, 0.249, 0.397)),
    ('f', 'influenceWheel', (0.748, 0.092, 0.249, 0.397)),
]
MARKS = [[0.011, 0.987], [0.011, 0.503], [0.402, 0.988], [], [], []]
DESIGN = {'font': 9.58, 'letter': 14.52}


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


def sample_credibility(rng):
    x = rng.uniform(-0.56, 0.71, 212)
    y = 0.805 - abs(x) * 0.89 + rng.normal(0, 0.058, len(x))
    v = np.linspace(0, 1, 44)
    z = np.hypot(v[:, None] ** 1.35, v[None, :] ** 1.32)
    order = ['Credibility', 'Opinion', 'Susceptibility', 'Influence']
    doc = dict(a=dict(x=x, y=y, ylabel=order[0], xlabel=order[1]), b=dict(values=z / z.max(), x=v, y=v, ylabel=order[0], xlabel=order[2], title=order[3] + ' intensity'))
    t = np.radians([270, 330, 20, 80, 127, 185, 227])
    xy = np.c_[0.516 + 0.371 * np.cos(t), 0.514 + 0.397 * np.sin(t)]
    edges = [[j, (j + 1) % len(t)] for j in range(7)] + [[0, 5], [6, 3], [5, 3], [1, 3], [1, 4], [6, 1], [2, 0], [3, 5]]
    for k, key in enumerate('cdef'):
        sizes = [0.48, 0.761, 0.345, 0.13, 0.87, 0.115, 0.835]
        doc[key] = dict(nodes=xy, edges=edges, sizes=sizes, values=[0.32, 0.82, 0.96, 0.9, 0.79, 0.114, 0.08], strength=[0.97, 0.71, 0.25, 0.46, 0.5, 0.91, 0.88] if k in (0, 3) else [0.2, 0.58, 0.9, 0.94, 0.27, 0.4, 0.14], source='S', level=k // 2, title=['High', 'Low'][k // 2] + ' ' + order[0].lower(), subtitle=['Case I', 'Case II'][k % 2], notes=['Resistant', 'Susceptible'])
    return doc


def draw_attitude(ax,d,i):
    x,y=paired(d)
    ax.scatter(x,y,c=x,cmap="coolwarm",lw=0,s=16.12)
    ax.spines[:].set_visible(True);axis_names(ax,d,10.19)


def draw_mediaIntensity(ax,d,i):
    art=ax.pcolormesh(d["x"],d["y"],np.array(d["values"]),cmap="cividis",shading="auto")
    inset_bar(ax,art,[1.06,0,.045,1],8.74,"vertical")
    ax.spines[:].set_visible(True);axis_names(ax,d,9.88)


def draw_influenceWheel(ax,d,i):
    schematic(ax)
    pos=np.asarray(d["nodes"],float);r=vector(d["sizes"]);sizes=110+617*r
    centre=np.mean(pos,0);ci=color(d["level"])
    cmap=colors.LinearSegmentedColormap.from_list("response",[color(4),"#09aa4f"])
    def direct(p,t,a,b,tone,w,alpha):
        ax.add_patch(patches.FancyArrowPatch(p,t,shrinkA=a,shrinkB=b,arrowstyle="-|>",mutation_scale=8.14,
                     lw=w,ec=tone,fc=tone,alpha=alpha,zorder=1))
    for s,t in d["edges"]:direct(pos[s],pos[t],np.sqrt(sizes[s])/2,np.sqrt(sizes[t])/2,"#535353",.719,.677)
    ax.scatter(*pos.T,s=sizes,c=d["values"],cmap=cmap,lw=.96,ec=PAPER,zorder=4)
    for j,u in enumerate(d["strength"]):
        direct(centre,pos[j],19.25,np.sqrt(sizes[j])/2,ci,.56+1.04*u,.23+.77*u)
    ax.scatter(*centre,c=ci,ec=PAPER,s=1587,zorder=5)
    ax.text(*centre,d["source"],va="center",ha="center",color=PAPER,fontsize=11.51,zorder=6)
    ax.text(.5,-.018,d["title"],va="top",ha="center",weight="bold",fontsize=10.42)
    ax.text(.5,-.141,d["subtitle"],va="top",ha="center",fontsize=10.21)
    if i==2:
        for j,k in enumerate([3,5]):
            ax.annotate(d["notes"][j],pos[k],xytext=(17 if not j else -11,0 if not j else -23),textcoords="offset points",
                        fontsize=9.35,ha="left" if not j else "center",color=color(3+j),zorder=5)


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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'attitude': draw_attitude,
    'influenceWheel': draw_influenceWheel,
    'mediaIntensity': draw_mediaIntensity,
}
EXAMPLE = sample_credibility
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
