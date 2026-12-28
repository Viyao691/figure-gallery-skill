"""N189 · 手写解码个性化的样本效应
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09255-w/figures/5

python N189.py --write-example demo.json
python N189.py --data demo.json --out result --format svg pdf png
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
ID = 'N189'
SEED = 189
PALETTE = ['#ed1120', '#a7c4e9', '#72a6ed', '#5788dd', '#33465e', '#151515']
SIZE = (12.36, 6.32)
PANELS = [
    ('a', 'learning', (0.067, 0.119, 0.906, 0.81)),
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


def sample_learning(rng):
    x = 25 * 2 ** np.arange(9)
    t = np.log2(x / x[0]) / np.log2(x[-1] / x[0])
    cost = np.array([(47 - 41 * t) * (1 - 0.099 * k * (1.0 - 0.839 * t ** 2.17)) for k in range(6)])
    data = []
    for j in range(8):
        field = rng.beta(0.927, 2.616, 85)
        data.append(dict(x=field * 100, y=field * 69 + rng.uniform(0, 10, len(field)) + rng.normal(0, 9.33, len(field))))
    return dict(a=dict(x=x, cost=cost, options=['Base', '1 min', '2 min', '5 min', '10 min', '20 min'], grid=rng.normal(-0.39, 0.31, (41, 48)), samples=data, titles=['Shared model', 'Individual model'], names=['Training', 'New sample', 'Update', 'Refined'], xlabel='Training set size', ylabel='Error rate (%)', test=['Case 01', 'Case 02'], signals=[['h o _ r', 's t _ p'], ['h o u r', 's t e p']]))


def log_bench(a,x,y,names1,show=False):
    a.set_xscale("log",base=2)
    for j,line in enumerate(y):
        t=color(j)
        a.plot(x,line,lw=.913,ls=":" if j else "-",marker="o",ms=3.88,color=t,mec=PAPER,mew=.453,label=names1[j])
    a.set_xticks(x[::1 if show else 2],list(map(str,x[::1 if show else 2])),fontsize=6.73)
    if show:a.legend(loc="upper right",fontsize=6.63,labelspacing=.19,handlelength=.95)


def draw_learning(ax,d,i):
    schematic(ax);x=np.asarray(d["x"]);v=np.asarray(d["cost"])
    for j,y in enumerate([.812,.559]):
        for p in [0,.008,.016][:3 if not j else 1]:
            ax.add_patch(patches.FancyBboxPatch((.013+p,y+.096-p),.044,.05,boxstyle="round,pad=.004",ec=INK,fc=PAPER,lw=.678))
            ax.add_patch(patches.Ellipse((.036+p,y+.128-p),.014,.027,ec=INK,fc=PAPER,lw=.713))
            ax.add_patch(patches.Arc((.036+p,y+.099-p),.025,.026,theta1=0,theta2=180,lw=.628))
        ax.text(.127,y+.128,d["names"][j],ha="center",fontsize=7.41)
        ax.add_patch(patches.Rectangle((.003,y-.027),.142,.087,ec=INK,fc=PAPER,lw=1.11))
        ax.text(.074,y+.016,d["titles"][j],ha="center",va="center",fontsize=7.81,weight="bold")
        arrow(ax,(.148,y+.017),(.196,y+.017),lw=.786)
        for k,t in enumerate(d["signals"][j]):
            a=.25+.166*k
            ax.text(a,y+.007,t,fontsize=8.84,color="#8a40a4" if j==0 else "#357e36",ha="center")
            if not j:
                ax.text(a,.962,d["test"][k],fontsize=8.1,ha="center")
                arrow(ax,(a,y-.022),(a,y-.207),INK,.945)
                ax.text(a,y-.116,d["names"][2],fontsize=7.55,ha="center",bbox=dict(fc=PAPER,lw=0))
    ax.plot([.333,.333],[.505,1],c=INK,ls="--",lw=.694)
    arrow(ax,(.112,.783),(.112,.638),lw=.893)
    p=subpanel(ax,[.555,.594,.438,.412],7.44)
    log_bench(p,x,v,d["options"],True);axis_names(p,d,8.29)
    if np.any(v[0]<=0):raise ValueError("基准误差须为正")
    for j in range(2):
        a=subpanel(ax,[j*.264,.021,.205,.387],7.04)
        values=(v[0]-v[1:])/v[0]*100 if j==0 else v[0]/np.maximum(v[1:],1.e-7)
        log_bench(a,x,values,d["options"][1:]);a.set_ylabel(["Improvement (%)","Error ratio"][j],fontsize=8.19)
        a.set_xlabel(d["xlabel"],fontsize=7.56,labelpad=2)
        if np.min(values)>0:a.set_yscale("log")
    q=subpanel(ax,[.54,.029,.185,.388],6.79,True,3)
    im=q.pcolormesh(d["grid"],cmap="PRGn",vmin=-1.57,vmax=1.57,lw=0)
    q.set_ylabel("Source",fontsize=7.53);q.set_xlabel("Target",fontsize=7.55,labelpad=1.72)
    inset_bar(q,im,[.071,-.267,.846,.041],6.38)
    e=subpanel(ax,[.792,.026,.21,.391],7.19,False,4)
    for j,g in enumerate(d["samples"]):
        u,z=paired(g)
        e.scatter(u,z,c=[colors.to_hex(blend("#581444","#ff7833",j/8))],s=4.64,lw=0,alpha=.711)
    u,z=np.hstack([paired(g) for g in d["samples"]])
    e.text(.892,.123,f"r = {np.corrcoef(u,z)[0,1]:.2f}",ha="right",transform=e.transAxes,fontsize=7.85)
    e.set_xlabel("Initial error",fontsize=7.89);e.set_ylabel("Improvement",fontsize=8.03)
    panel_letters(ax,[(-.05,1.027),(.493,1.043),(-.057,.47),(.209,.47),(.484,.47),(.742,.47)])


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'learning': draw_learning,
}
EXAMPLE = sample_learning
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
