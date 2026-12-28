"""N119 · 合作水平的双参数等值面板
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://doi.org/10.1371/journal.pcbi.1007557.g002

python N119.py --write-example demo.json
python N119.py --data demo.json --out result --format svg pdf png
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
ID = 'N119'
SEED = 119
PALETTE = ['#ffffff', '#dce9e8', '#a4b7b9', '#7a8b99', '#44445d']
SIZE = (9.19, 6.46)
PANELS = [
    ('a', 'thresholdFaces', (0.097, 0.169, 0.877, 0.76)),
]
MARKS = [[]]
DESIGN = {}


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


def sample_phasePlots(rng):
    x = np.linspace(0, 0.9, 66)
    y = np.linspace(0.05, 0.4, 52)
    u, v = np.meshgrid(x, y)
    fields = []
    for j in range(6):
        shift = [0.705, 0.739, 0.756, 0.684, 0.823, 0.8][j]
        knee = np.maximum(u - 0.036, 0) ** (0.82 + 0.064 * j)
        t = knee * np.exp(-(v - 0.05) * (20 - j * 3)) + 0.275 / (1 + np.exp(-(u - shift) * 36))
        if j == 0:
            t = 0.39 * knee * np.exp(-(v - 0.05) * 22) + 0.143 / (1 + np.exp(-(u - shift) * 34))
        if j == 3:
            t = 0.224 * knee * np.exp(-(v - 0.05) * 26) + 0.021 / (1 + np.exp(-(u - shift) * 35))
        if j == 4:
            t = 0.664 * knee * np.exp(-(v - 0.05) * 12) + 0.182 / (1 + np.exp(-(u - shift) * 37))
        if j == 5:
            t = 0.79 * np.exp(-0.035 / (u + 0.001)) + 0.073 * np.cos(6 * v)
        fields.append(np.clip(t, 0, 0.999))
    return dict(a=dict(x=x, y=y, fields=fields, levels=[0, 0.1, 0.3, 0.5, 0.7, 1], captions=['b = 2\nc = 3', 'b = 3\nc = 4', 'b = 4\nc = 5', 'b = 1.01\nc = 2.01', 'Baseline', 'b = 32\nc = 33'], xlabel='Coalitional updating parameter, p', ylabel='Edge density, e', point=[1, 0.49, 0.197]))


def draw_thresholdFaces(ax,d,i):
    schematic(ax)
    x,y=vector(d["x"]),vector(d["y"])
    vals=d["fields"];levels=vector(d["levels"],minimum=3)
    if len(vals)!=len(d["captions"]) or np.any(np.diff(levels)<=0):
        raise ValueError("每个场须有标题，分级界限须升序")
    m=int(np.ceil(len(vals)/3))
    for j,(s,title) in enumerate(zip(vals,d['captions'])):
        a=ax.inset_axes([j%3*.343,(m-1-j//3)/m,.313,1/m-.059])
        a.spines[:].set_linewidth(.57)
        art=a.contourf(x,y,s,levels=levels,colors=PALETTE,extend="both")
        cs=a.contour(x,y,s,levels=levels[1:-1],linewidths=1.33,colors="#111111")
        for p in a.clabel(cs,fmt="%g",fontsize=7.56,inline=True,inline_spacing=2):
            p.set_bbox(dict(fc=PAPER,ec='none',alpha=.7,pad=.33))
        a.tick_params(length=0,labelsize=8.45,labelbottom=j//3==m-1,labelleft=j%3==0)
        a.xaxis.set_major_locator(MaxNLocator(3));a.yaxis.set_major_locator(MaxNLocator(3))
        a.text(.025,.973,chr(65+j),transform=a.transAxes,color=PAPER,weight="bold",va="top",
               bbox=dict(fc=INK,pad=1.56,ec='none'),fontsize=10.5)
        a.text(.024,.846,title,fontsize=8.56,va="top",transform=a.transAxes,
               bbox=dict(fc=PAPER,ec='none',pad=.66,alpha=.78))
        if d.get("point") and j==d["point"][0]:
            u,v=d["point"][1:]
            a.axvline(u,ls=":",lw=.42,c=INK)
            a.plot(u,v,"*",color=INK,ms=6.2)
    ax.text(.5,-.138,d["xlabel"],ha="center",fontsize=10)
    ax.text(-.078,.476,d["ylabel"],ha="center",rotation=90,fontsize=10)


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


DRAW = {
    'thresholdFaces': draw_thresholdFaces,
}
EXAMPLE = sample_phasePlots
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
