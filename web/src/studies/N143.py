"""N143 · 树种组成与土壤食物网
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10455-1/figures/2

python N143.py --write-example demo.json
python N143.py --data demo.json --out result --format svg pdf png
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
ID = 'N143'
SEED = 143
PALETTE = ['#0070c0', '#ff0303', '#7c2290', '#ff5c09', '#56a747', '#727272']
SIZE = (8.47, 7.92)
PANELS = [
    ('a', 'cycleNodes', (0.053, 0.57, 0.418, 0.369)),
    ('b', 'cycleNodes', (0.552, 0.57, 0.402, 0.369)),
    ('c', 'cycleNodes', (0.053, 0.128, 0.418, 0.346)),
    ('d', 'cycleNodes', (0.552, 0.128, 0.402, 0.346)),
]
MARKS = [[0.004, 0.988], [0.509, 0.988], [0.004, 0.526], [0.509, 0.526]]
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


def sample_cycleNodes(rng):
    base = np.array([[0.109, 0.091], [0.249, 0.091], [0.403, 0.091], [0.589, 0.091], [0.109, 0.446], [0.245, 0.35], [0.358, 0.604], [0.493, 0.466], [0.651, 0.474], [0.809, 0.373], [0.922, 0.47], [0.469, 0.787], [0.612, 0.926], [0.802, 0.73]])
    e = [[0, 4], [0, 6], [1, 5], [1, 11], [2, 8], [2, 9], [2, 11], [2, 6], [3, 7], [3, 4], [4, 12], [4, 10], [5, 11], [5, 7], [6, 11], [6, 8], [7, 11], [8, 11], [9, 12], [10, 12], [11, 12], [13, 12], [12, 6], [4, 11], [9, 10], [0, 8]]
    ret = {}
    for j, k in enumerate('abcd'):
        size = rng.gamma(1.6, 1.7, len(base))
        if j == 0:
            size[0:4] = [1, 2, 9, 19]
        if j == 1:
            size[0:3] = [12, 10, 8]
        if j == 3:
            size[6] = 29
        shade = np.array([4, 2, 3, 3, 1, 4, 0, 0, 1, 1, 1, 1, 1, 1]) if not j else rng.choice([0, 1, 5], len(base), p=[0.33 + 0.13 * j, 0.38 - 0.09 * j, 0.29 - 0.04 * j])
        ret[k] = dict(size=size, values=rng.gamma(0.97, 0.61 + 0.333 * j, len(e)), group=shade, names=[chr(65 + i) for i in range(len(base))], title=['Input', 'Short term', 'Long term', 'Revised'][j])
        if j:
            ret[k]['geometry_from'] = 'a'
        else:
            ret[k].update(points=base, edges=e)
    return ret


def draw_cycleNodes(ax,d,i):
    schematic(ax)
    xy=np.asarray(d["points"]);height=vector(d['size']);groups=d['group'];weights=vector(d['values'])
    if min(height)<0 or min(weights)<0 or len(groups)!=len(xy) or len(height)!=len(xy):raise ValueError("请核对节点数、分组及非负权重")
    areas=32+31*height
    for j,(pair,v) in enumerate(zip(mesh_lines(xy,d["edges"]),weights,strict=True)):
        a,b=d["edges"][j];p,q=pair
        clr=color(groups[a])
        bend=(.37 if p[1]>.34 and q[1]>.34 else -.127)*np.sign(p[0]-q[0] or 1)
        if j%3==0:bend*=-.74
        arrow(ax,p,q,clr,lw=.47+.718*v,bend=bend,shrinkA=np.sqrt(areas[a])*.51+1,shrinkB=np.sqrt(areas[b])*.51+1,
              alpha=.98 if v>.67 else .71)
    ax.scatter(*xy.T,s=areas,fc=[color(k) for k in groups],ec=INK,lw=.57,zorder=5)
    for j,(p,name) in enumerate(zip(xy,d["names"],strict=True)):
        ax.annotate(name,p,xytext=(0,-np.sqrt(areas[j])*.5-5.17),textcoords="offset points",color=color(groups[j]),ha="center",va="center",fontsize=6.75,zorder=6,
                    bbox=dict(fc=PAPER,alpha=.88,ec='none',pad=.315))
    ax.text(.014,.971,d["title"],fontsize=7.96,va="top",weight='bold')
    if i%2==0:
        ax.legend(handles=[Line2D([],[],marker="o",ms=np.sqrt(24+21*v),lw=0,mfc=INK,mec=INK,label=str(v)) for v in [3,7,13]],
          loc="lower right",bbox_to_anchor=(1.056,-.056),fontsize=6.72,labelspacing=1.347,borderpad=.3)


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


def mesh_lines(points,edges):
    xy=np.asarray(points,float);e=np.asarray(edges)
    if xy.ndim!=2 or xy.shape[1]!=2 or e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in "iu" or e.min()<0 or e.max()>=len(xy):
        raise ValueError("边表需按点位行号从 0 开始，以整数索引配对")
    return xy[e]


DRAW = {
    'cycleNodes': draw_cycleNodes,
}
EXAMPLE = sample_cycleNodes
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
