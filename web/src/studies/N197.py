"""N197 · 两栖动物系统树与分类覆盖
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-08665-0/figures/2

python N197.py --write-example demo.json
python N197.py --data demo.json --out result --format svg pdf png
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
ID = 'N197'
SEED = 197
PALETTE = ['#37A896', '#E96738', '#A83968', '#D697B8']
SIZE = (9.61, 8.16)
PANELS = [
    ('a', 'fanTree', (0.018, 0.055, 0.853, 0.909)),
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


def sample_fanTree(rng):

    def split(start, end):
        if end - start == 1:
            return dict(leaf=start)
        mid = start + (end - start) // 2
        if end - start >= 7:
            mid += int(rng.integers(-1, 2))
        return dict(height=rng.uniform(0.64, 0.964), children=[split(start, mid), split(mid, end)])
    count = 477
    layers = []
    for j, (label, cmap, thick) in enumerate([('Type', 'Greys', 0.044), ('Class', 'RdPu', 0.047), ('Measure', 'viridis', 0.121), ('Index', 'inferno', 0.138)]):
        v = rng.choice([0.16, 0.57, 0.839], count) if not j else rng.uniform(0, 0.28, count) if j == 1 else 0.51 + 0.091 * np.sin(np.arange(count) / 6) + rng.normal(0, 0.053, count) if j == 2 else rng.uniform(0.46, 0.829, count)
        layers.append(dict(label=label, colors=cmap, values=v, width=thick, limits=[0, 1]))
    return dict(a=dict(tree=split(0, count), layers=layers, bars=rng.exponential(0.035, count), names=[f'Group {q + 1}' for q in range(13)], ring_label='Rank', selected=np.linspace(2, count - 1, 13, dtype=int)))


def draw_fanTree(ax,d,i):
    from matplotlib.cm import ScalarMappable
    from matplotlib.collections import PolyCollection
    bars=vector(d['bars']);n=len(bars)
    if min(bars)<0:raise ValueError("外层数值须非负")
    ax.set_xlim(-1.27,1.27);ax.set_ylim(-1.27,1.27);ax.set_aspect('equal');ax.set_axis_off()
    step=2*np.pi/n
    def point(r,t):return np.array([r*np.cos(t),r*np.sin(t)])
    seq=[];positions={}
    def branch(node,r,depth):
        if depth>66:raise ValueError("树深过大，请检查层级输入")
        if 'leaf' in node:
            angle=len(seq)*step+.5*step
            positions[node['leaf']]=angle;seq.append(node['leaf'])
            return angle,.612
        h=r+(.612-r)*(1-node["height"])
        if not r<h<.612:raise ValueError("分支相对高度在零至一之间")
        children=[branch(c,h,depth+1) for c in node['children']]
        angles=[a for a,b in children]
        if len(angles)<2:raise ValueError("非叶节点至少要有两个分支")
        t=np.linspace(min(angles),max(angles),min(69,max(5,int(np.ptp(angles)*51))))
        ax.plot(*point(h,t),c="#303030",lw=.312 if depth<4 else .424)
        for a,b in children:ax.plot(*point(np.array([h,b]),a),c=INK,lw=.436 if b<.61 else .747)
        return (angles[0]+angles[-1])*.5,h
    branch(d['tree'],.03,0)
    if sorted(seq)!=list(range(n)):raise ValueError("每个叶节点必须且只能出现一次，序号从零开始")
    r=.625
    for j,s in enumerate(d['layers']):
        v=vector(s['values']);w=s["width"]
        if len(v)!=n:raise ValueError("各圈长度需与叶节点数相同")
        scale=ScalarMappable(colors.Normalize(*s["limits"]),s["colors"])
        faces=[];tones=[]
        for k in seq:
            a=positions[k]
            faces.append(point(np.array([r,r+w,r+w,r]),a+step*np.array([-.5,-.5,.5,.5])).T)
            tones.append(scale.to_rgba(v[k]))
        ax.add_collection(PolyCollection(faces,fc=tones,ec='none',antialiased=False))
        cb=inset_bar(ax,scale,[1.018,.798-j*.192,.025,.114],6.67,'vertical',np.linspace(*s["limits"],3))
        cb.ax.set_title(s['label'],fontsize=7.97,pad=2.76)
        r+=w+.004
    top=max(max(bars),1.e-12)
    for j,v in enumerate(bars):
        ax.plot(*point(np.array([r,r+.097*v/top]),positions[j]),c="#f4a225",lw=.853)
    for k,(idx,name) in enumerate(zip(d["selected"],d["names"],strict=True)):
        t=positions[idx]
        ax.scatter(*point(1.13,t),s=68,marker=["o","s","^","h","D"][k%5],fc="#9d8460",ec=INK,lw=.57)
        ax.text(*point(1.224,t),name,rotation=np.degrees(t)%180-90,ha="center",va="center",fontsize=6.57)
    ax.legend(handles=[Line2D([],[],c="#f4a225",label=f"{d['ring_label']}  0–{top:.2g}",lw=2.3)],
             loc="center left",bbox_to_anchor=(.982,.112),fontsize=7.54,handlelength=1.41)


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'fanTree': draw_fanTree,
}
EXAMPLE = sample_fanTree
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
