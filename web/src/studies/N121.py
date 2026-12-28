"""N121 · 不同稀疏度下的节点行为
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://doi.org/10.1371/journal.pcbi.1007557.g004

python N121.py --write-example demo.json
python N121.py --data demo.json --out result --format svg pdf png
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
ID = 'N121'
SEED = 121
PALETTE = ['#ffffff', '#c5dee1', '#708596', '#3f3e59']
SIZE = (10.89, 4.39)
PANELS = [
    ('a', 'networkPeople', (0.023, 0.245, 0.291, 0.667)),
    ('b', 'networkPeople', (0.355, 0.245, 0.284, 0.667)),
    ('c', 'networkPeople', (0.687, 0.245, 0.285, 0.667)),
]
MARKS = [[], [], []]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_cooperators(rng):
    if ID == 'N118':
        p = [[0.096, 0.881], [0.26, 0.724], [0.504, 0.608], [0.334, 0.329], [0.602, 0.325], [0.798, 0.132], [0.147, 0.15], [0.39, 0.081], [0.683, 0.81]]
        edges = [[0, 1], [1, 2], [2, 8], [2, 3], [2, 4], [3, 4], [3, 6], [3, 7], [4, 5]]
        names = ['Alice', 'Bob', 'Colm', 'Diane', 'Edgar', 'Felicity', '', '', '']
        return dict(a=dict(points=p, edges=edges, names=names, status=[0] * 9, highlight=[2, 4, 5], labels=['Defect', 'Cooperate']), b=dict(geometry_from='a', names=names, status=[0, 0, 1, 0, 1, 1, 0, 0, 0], labels=['Defect', 'Cooperate']))
    data = {}
    for j, key in enumerate('abc'):
        n = 32 + j * 4
        t = np.arange(n) * np.pi * 2 / n
        p = 0.5 + 0.455 * np.column_stack([np.cos(t), np.sin(t)]) if j == 2 else rng.uniform(0.043, 0.957, (n, 2))
        if j < 2:
            cand = rng.uniform(0.044, 0.95, (720, 2))
            chosen = [cand[0]]
            for _ in range(n - 1):
                dist = np.min(np.linalg.norm(cand[:, None] - np.array(chosen)[None, :], axis=2), axis=1)
                chosen.append(cand[np.argmax(dist * rng.uniform(0.45, 1, len(dist)))])
            p = np.array(chosen)
        links = k_nearest(p, 2 + j)
        if j:
            for a, b in rng.integers(0, n, (j * 17, 2)):
                if a != b:
                    links.append((a, b))
        data[key] = dict(points=p, edges=links, status=rng.uniform(0, 1, n), label='Cooperation (%)')
    return data


def draw_networkPeople(ax,d,i):
    from matplotlib.collections import LineCollection
    from matplotlib.cm import ScalarMappable
    schematic(ax)
    p=np.asarray(d["points"]);e=mesh_lines(p,d["edges"]);v=vector(d['status'])
    if len(p)!=len(v) or min(v)<0 or max(v)>1:raise ValueError("每个站点需要一个介于 0 和 1 之间的状态")
    binary=ID=="N118"
    ax.add_collection(LineCollection(e,colors=INK if binary else "#999999",lw=1.16 if binary else .572,alpha=1 if binary else .67))
    ax.text(.007,1.014,chr(65+i),transform=ax.transAxes,fontsize=13.5 if binary else 10.24,color=PAPER,
            bbox=dict(fc=INK,ec="none",pad=2),ha="left",va="top")
    if binary:
        if not np.isin(v,[0,1]).all():raise ValueError("二态图只可取 0 或 1")
        for j,((x,y),text) in enumerate(zip(p,d["names"],strict=True)):
            if text:ax.annotate(text,xy=(x,y),xytext=(-13 if j==3 else 13,11 if j!=2 else -3),textcoords="offset points",
                fontsize=11.79,fontstyle='italic',ha="right" if j==3 else "left")
        if "highlight" in d:
            a=p[d["highlight"]]
            b=a[-1]-a[0]
            ang=np.degrees(np.arctan2(b[1],b[0]))
            ax.add_patch(patches.Ellipse(a.mean(0),np.linalg.norm(b)+.208,.184,angle=ang,fc='none',ec=INK,ls="--",lw=.93))
        ax.scatter(*p.T,s=472,c=[color(int(k)) for k in v],ec=INK,lw=1.22,zorder=6)
        if i:ax.legend(handles=[Line2D([],[],marker='o',lw=0,mfc=color(k),mec=INK,ms=9,label=t) for k,t in enumerate(d["labels"])],
                         loc="upper right",bbox_to_anchor=(.95,-.037),ncols=2,fontsize=9.63)
    else:
        cmap=colors.LinearSegmentedColormap.from_list("cooperation",PALETTE)
        sc=ScalarMappable(colors.Normalize(0,100),cmap)
        ax.scatter(*p.T,s=52 if i<2 else 18,c=v*100,cmap=cmap,norm=sc.norm,lw=.53,ec=INK,zorder=4)
        if i==2:
            cb=inset_bar(ax,sc,[-.184,-.195,1.133,.058],7.53)
            cb.set_label(d["label"],fontsize=8.35,labelpad=.74)
    if i:ax.plot([-1.142 if binary else -2.309,1],[-.034,-.034],lw=.77,c=INK,clip_on=False)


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
    if geo:=d.get("geometry_from"):
        for field in ("points","edges","borders","zones","routes","stage","topology","towns","trees","channels","times","time_windows"):
            if field in spec[geo]:d[field]=spec[geo][field]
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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


def k_nearest(xy,n):
    a=np.asarray(xy,float)
    if a.ndim!=2 or a.shape[1]!=2 or len(a)<=n:raise ValueError("邻接点数量不足")
    pairs=set()
    for k,p in enumerate(a):
        for j in np.argsort(np.linalg.norm(a-p,axis=1))[1:n+1]:
            if j!=k:pairs.add(tuple(sorted([k,int(j)])))
    return sorted(pairs)


def mesh_lines(points,edges):
    xy=np.asarray(points,float);e=np.asarray(edges)
    if xy.ndim!=2 or xy.shape[1]!=2 or e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in "iu" or e.min()<0 or e.max()>=len(xy):
        raise ValueError("边表需按点位行号从 0 开始，以整数索引配对")
    return xy[e]


DRAW = {
    'networkPeople': draw_networkPeople,
}
EXAMPLE = sample_cooperators
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
