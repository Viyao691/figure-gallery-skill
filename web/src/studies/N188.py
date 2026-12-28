"""N188 · 解码网络的逐层嵌入
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09255-w/figures/4

python N188.py --write-example demo.json
python N188.py --data demo.json --out result --format svg pdf png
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
ID = 'N188'
SEED = 188
PALETTE = ['#003054', '#fcebdc', '#b0c4de', '#ff0cf3']
SIZE = (8.14, 10.72)
PANELS = [
    ('a', 'latentGrid', (0.029, 0.063, 0.942, 0.894)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


def labelbox(ax, xy, text, tint, w=.21, h=.15, fs=6.6):
    x, y = xy
    ax.add_patch(patches.FancyBboxPatch((x-w/2, y-h/2), w, h, boxstyle="round,pad=.006,rounding_size=.025",
                 fc=blend(tint, PAPER, .84), ec=tint, lw=.85, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=4)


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


def panel_letters(ax,coords,fs=10.16,start=0):
    for j,row in enumerate(coords):
        x,y,*tag=row
        ax.text(x,y,tag[0] if tag else chr((65 if ID.startswith("S") else 97)+j+start),fontsize=fs,weight="bold",va="top")


def sample_latentGrid(rng):
    layers = []
    n = 2840
    categories = rng.integers(0, 7, n)
    sites = rng.integers(0, 4, n)
    signal = rng.exponential(1, n)
    for j in range(3):
        t = categories * 0.898 + rng.normal(0, 0.97 - 0.319 * j, n)
        r = 1.0 - 0.376 * np.sin(3 * t + j) + rng.normal(0, 0.233, n)
        xy = np.c_[r * np.cos(t), r * np.sin(t)]
        xy[:, 0] += (sites - 1.5) * (0.227 - j * 0.079)
        features = [categories, sites, 0.141 * xy[:, 0] + signal]
        layers.append(dict(points=xy, features=features, stage=['Input', 'Encoder', 'Output'][j]))
    coeff = rng.normal(0, 0.037, (2, 6, 9, 13))
    coeff[:, :, 3:6, 4:7] += rng.normal(0, 0.281, (2, 6, 3, 3))
    return dict(a=dict(levels=layers, coeff=coeff, keys=['Class', 'Region', 'Signal'], traces=[np.array([0.47, 0.64, 0.84]), [0.62, 0.76, 0.65], [0.681, 0.63, 0.59]], spectra=[rng.gamma(1, 0.012, (3, 44)) + np.exp(-((np.arange(44)[None, :] - np.array([6, 7, 9])[:, None]) / 3) ** 2), rng.gamma(1, 0.061, (3, 44)) + np.exp(-((np.arange(44)[None, :] - np.array([24, 26, 22])[:, None]) / 4) ** 2)]))


def draw_latentGrid(ax,d,i):
    schematic(ax)
    x=.071
    for j,layer in enumerate(d["levels"]):
        y=.703-j*.232
        if j<2:arrow(ax,(x,y-.025),(x,y-.21),c=color(0),lw=1.42)
        labelbox(ax,(x,y),layer["stage"],color(0),.112,.039,7.89)
        ax.plot([.156,.147,.147,.156],[y+.055,y+.055,y-.144,y-.144],color=INK,lw=.661)
        xy=np.array(layer["points"])
        for k,data in enumerate(layer["features"]):
            tone=colors.ListedColormap(["#ff1545","#27d13c","#256bf7","#ff00de","#ffa100","#17c8fe","#9e20cd"]) if k<2 else "spring"
            a=ax.inset_axes([.201+k*.275,y-.145,.223,.208])
            a.scatter(*xy.T,c=data,cmap=tone,lw=0,s=2.57,alpha=.82)
            a.set_axis_off()
            if j==0:a.set_title(d["keys"][k],fontsize=7.78,pad=.77)
            if not k:
                a.plot([.096,.096,.272],[.223,.046,.046],lw=.68,c=INK,transform=a.transAxes)
                a.text(.11,-.02,"Dim 1",transform=a.transAxes,fontsize=6.26)
                a.text(.015,.043,"Dim 2",rotation=90,transform=a.transAxes,fontsize=6.26)
            if k==1 and j==0:a.legend(handles=[Line2D([],[],marker="o",ms=2.91,lw=0,c=c,label=str(z+1)) for z,c in enumerate(tone.colors[:4])],
                      loc="upper right",fontsize=5.91,handletextpad=.036,labelspacing=.098,handlelength=.75)
    for j,table in enumerate(d["coeff"]):
        for k,v in enumerate(table):
            q=ax.inset_axes([.21+.271*j+.113*(k%2),.947-.053*(k//2),.09,.044])
            m=q.pcolormesh(v,cmap="RdBu_r",vmin=-1,vmax=1);q.set_axis_off()
        inset_bar(ax,m,[.425+.27*j,.924,.008,.073],5.68,"vertical",[-1,0,1])
    for j,data in enumerate(d["spectra"]):
        a=subpanel(ax,[.792,.938-.089*j,.203,.064],6.27,False,3)
        for k,y in enumerate(data):a.plot(y,color=["#f79224","#2085ed",INK][k],ls="--" if k==2 else "-",lw=.717)
    for j,v in enumerate(d["traces"]):
        a=subpanel(ax,[.215+.277*j,.009,.177,.074],6.37,False,3)
        a.plot([1,2,3],v,marker=".",color=["#f18308","#3366ed","#fa0aac"][j],lw=1)
        a.set_xticks([1,2,3]);a.set_xlabel("Layer",fontsize=6.93,labelpad=1.38)
        a.set_ylim(0,1);a.set_title(d["keys"][j],fontsize=7.31,pad=1.18)
    ax.text(x,.98,"Samples",ha="center",fontsize=8.38);arrow(ax,(x,.958),(x,.752),color(0),1.56)
    panel_letters(ax,[(.001,1.038),(.177,1.038),(.451,1.038),(.739,1.038),(.739,.922),
                        (.165,.807),(.449,.807),(.713,.807),(.176,.104)])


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'latentGrid': draw_latentGrid,
}
EXAMPLE = sample_latentGrid
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
