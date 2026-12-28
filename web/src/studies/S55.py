"""S55 · 不同目标函数的形态比较
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC12175900/figure/F3/

python S55.py --write-example demo.json
python S55.py --data demo.json --out result --format svg pdf png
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
ID = 'S55'
SEED = 1055
PALETTE = ['#5167ca', '#fe8731', '#41a94f', '#dd0615']
SIZE = (10.41, 5.47)
PANELS = [
    ('a', 'responses', (0.073, 0.134, 0.392, 0.724)),
    ('b', 'actions', (0.589, 0.138, 0.382, 0.775)),
]
MARKS = [[0.009, 0.98], [0.522, 0.98]]
DESIGN = {'font': 8.97}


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


def sample_functions(rng):
    x = np.linspace(-1, 1, 111)
    lines = [dict(name='Linear', y=-x, ls='--')]
    for p in [1, 3, 5]:
        v = -np.sin(x * np.pi / 2)
        lines.append(dict(name=f'Power {p}', y=np.sign(v) * abs(v) ** p, width=1.25))
    values = np.array([[1, 1], [0, 1], [1, 0], [0.5, 0.5], [0.46, 1], [1, 0.46], [0, 0], [0, 0.46], [0.46, 0]])
    return dict(a=dict(series=lines, x=x, xlabel='Opinion', ylabel='Reward', interval=[-0.43, 0.43]), b=dict(y=values, range=[-1, 1], ylabel='Credibility', xlabel='Opinion', labels=['Action ' + str(k + 1) for k in range(9)]))


def draw_responses(ax,d,i):
    draw_series(ax,d,i)
    ax.set(xlim=(-1,1),ylim=(-1,1))
    ax.set_xticks([-1,0,1]);ax.set_yticks([-1,0,1]);ax.spines[:].set_visible(True)
    ax.minorticks_on();ax.grid(which='both',c="#cccccc",ls="--",lw=.65)
    ax.legend(loc="upper right",fontsize=8.86,frameon=True)
    for k,(x,t) in enumerate([(-1,"Left"),(1,"Right")]):
        c=color(k*3)
        ax.annotate("",xy=(x,1.076),xytext=(0,1.076),arrowprops=dict(arrowstyle='-|>',color=c,lw=1.71),annotation_clip=False)
        ax.text(x*.69,1.131,t,c=c,ha="center",fontsize=9.19)
    a,b=d["interval"]
    ax.annotate("",xy=(a,-.82),xytext=(b,-.82),arrowprops=dict(arrowstyle='<->',color="#9c2381",lw=1.13))
    ax.text((a+b)/2,-.947,"Variable",fontsize=8.45,c="#9b2283",ha="center")


def draw_actions(ax,d,i):
    from matplotlib.collections import LineCollection
    schematic(ax)
    x=np.linspace(*d['range'],60)
    shade=colors.LinearSegmentedColormap.from_list("direction",["#2321ce","#8f137a","#dd0919"])
    for k,(v,name) in enumerate(zip(d["y"],d["labels"],strict=True)):
        row,col=divmod(k,3)
        q=ax.inset_axes([.018+col*.36,.017+(2-row)*.392,.247,.233])
        y=np.linspace(*v,60)
        pairs=np.c_[x,y]
        q.add_collection(LineCollection(np.stack([pairs[:-1],pairs[1:]],axis=1),color=shade(np.linspace(0,1,len(x)-1)),lw=3.37,capstyle="round"))
        q.set_title(name,fontsize=7.81,pad=1.95)
        q.grid(c="#d4d4d4",ls="--",lw=.37)
        q.set_xlim(*d["range"]);q.set_ylim(-.075,1.075)
        q.set_xticks([x[0],0,x[-1]]);q.set_yticks([0,.5,1])
        q.tick_params(labelsize=6.64,pad=1.13,length=1.82)
        if col==0:q.set_ylabel(d["ylabel"],fontsize=7.68,labelpad=2)
        if row==2:q.set_xlabel(d["xlabel"],fontsize=7.08,labelpad=1.45)


def draw_series(ax,d,i):
    for k,s in enumerate(d["series"]):
        x=vector(s.get("x",d.get("x")))
        y=vector(s["y"])
        tone=s.get('color',color(s.get('key',k)))
        if len(x)!=len(y):raise ValueError("横纵坐标数量不同")
        if 'low' in s:
            lo=vector(s["low"]);hi=vector(s["high"])
            if not len(lo)==len(x)==len(hi) or np.any(lo>hi):raise ValueError('区间端点与横坐标不一致')
            ax.fill_between(x,lo,hi,color=tone,alpha=s.get("fill",.214),lw=0,zorder=s.get("z",2)-.5)
        ax.plot(x,y,c=tone,label=s.get('name'),lw=s.get('width',1.16),ls=s.get('ls','-'),marker=s.get('marker'),
                ms=s.get("ms",3.1),mec=s.get('mec',tone),mfc=s.get('mfc',tone),mew=s.get('mew',.48),
                alpha=s.get("alpha",1),zorder=s.get("z",2),drawstyle=s.get("draw","default"))
    ax.margins(x=d.get("padx",.022))
    axis_names(ax,d,d.get("size",8.39))
    if "legend" in d:ax.legend(**d["legend"])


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


DRAW = {
    'actions': draw_actions,
    'responses': draw_responses,
}
EXAMPLE = sample_functions
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
