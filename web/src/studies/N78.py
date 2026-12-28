"""N78 · 陆海因素重要性的极坐标条形组图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-53241-1/figures/3

python N78.py --write-example demo.json
python N78.py --data demo.json --out result --format svg pdf png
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
ID = 'N78'
SEED = 78
PALETTE = ['#F5B7A0', '#66B9B9', '#AAD8D8', '#B2958B']
SIZE = (7.96, 7.55)
PANELS = [
    ('a', 'spokeTable', (0.043, 0.068, 0.914, 0.894)),
]
MARKS = [[]]
DESIGN = {'font': 7.83}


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


def radial_frame(ax,x=1.45,y=None):
    ax.set_aspect("equal")
    ax.set_xlim(-x,x);ax.set_ylim(-(y or x),y or x);ax.set_axis_off()


def orbit(degree,radius):
    t=np.deg2rad(degree)
    return np.cos(t)*radius,np.sin(t)*radius


def peripheral_label(ax,angle,r,text,fs,tilt=False,c=INK,**kwargs):
    x,y=orbit(angle,r)
    rotation=(angle+90)%180-90 if tilt else 0
    ha="center" if abs(x)<.071*r and not tilt else "left" if x>=0 else "right"
    ax.text(x,y,text,ha=ha,va="center",rotation=rotation,rotation_mode="anchor",color=c,fontsize=fs,**kwargs)


def sample_spokes(rng):
    fields = ['Area', 'Age', 'Cover', 'Rain', 'Water', 'Slope', 'Humidity', 'Forest', 'Climate', 'Land', 'Wealth', 'Income', 'Markets', 'Jobs', 'Sites', 'Roads', 'Growth', 'Density', 'Trade', 'Output']
    n = len(fields)
    return dict(a=dict(data=rng.uniform(0.019, 0.96, (4, n)), labels=fields, titles=['Terrestrial areas', 'Marine areas'], rows=['All groups', 'Group I'], legend=['Environmental', 'Socioeconomic']))


def draw_spokeTable(ax,d,i):
    schematic(ax);n=len(d["labels"])
    for k,values in enumerate(d["data"]):
        a=ax.inset_axes([.074+.471*(k%2),.489-.469*(k//2),.451,.463])
        radial_frame(a,1.368)
        if len(values)!=n or n%2 or min(values)<0 or max(values)>1:raise ValueError("两侧各占半圆，需偶数个归一化指标")
        if k<2:a.set_title(d["titles"][k],fontsize=9.49,pad=1.56)
        if k%2==0:ax.text(-.007,.723-.469*(k//2),d["rows"][k//2],fontsize=8.26,va="center")
        gap=360/n
        for j,v in enumerate(values):
            centre=90-(j+.5)*gap
            h=.298+.779*v
            a.add_patch(patches.Wedge((0,0),h,centre-gap*.487,centre+gap*.487,width=h-.298,
                        ec=PAPER,fc=color(int(j<n//2)),lw=.41))
            peripheral_label(a,centre,h+.053,d["labels"][j],7.23,True)
        for v in [.298,.57,.834,1.077]:
            a.add_patch(patches.Circle((0,0),v,ec="#bcbdbd",ls="--",fc="none",lw=.37))
        for j in range(4):
            a.add_patch(patches.Rectangle((-.174,-.19+.093*j),.172,.093,fc=blend(color(0),PAPER,j*.174),ec=PAPER,lw=.49))
            a.add_patch(patches.Rectangle((0,-.19+.093*j),.172,.093,fc=blend(color(1),PAPER,j*.174),ec=PAPER,lw=.49))
        a.text(-1.354,1.206,chr(97+k),fontsize=10.39,weight="bold")
    for j,s in enumerate(d["legend"]):
        p=.311+.248*j
        ax.add_patch(patches.Rectangle((p,-.024),.026,.022,fc=color(1-j),clip_on=False))
        ax.text(p+.031,-.024,s,fontsize=8.42)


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
    'spokeTable': draw_spokeTable,
}
EXAMPLE = sample_spokes
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
