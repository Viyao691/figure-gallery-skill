"""N153 · 光伏收益与离散度的阈值比较
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10905-w/figures/4

python N153.py --write-example demo.json
python N153.py --data demo.json --out result --format svg pdf png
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
ID = 'N153'
SEED = 153
PALETTE = ['#263880', '#df120d', '#ffc100', '#39a8de']
SIZE = (8.9, 6.32)
PANELS = [
    ('a', 'quadrants', (0.084, 0.59, 0.258, 0.355)),
    ('b', 'quadrants', (0.398, 0.59, 0.258, 0.355)),
    ('c', 'quadrants', (0.713, 0.59, 0.258, 0.355)),
    ('d', 'quadrants', (0.084, 0.178, 0.258, 0.355)),
    ('e', 'quadrants', (0.398, 0.178, 0.258, 0.355)),
    ('f', 'quadrants', (0.713, 0.178, 0.258, 0.355)),
]
MARKS = [[0.018, 0.993], [0.348, 0.993], [0.661, 0.993], [0.018, 0.567], [0.348, 0.567], [0.661, 0.567]]
DESIGN = {'font': 7.9}


def color(i):
    return PALETTE[i % len(PALETTE)]


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def sample_quadrants(rng):
    names = ['Local reuse', 'Producer', 'Trade', 'Regional']
    doc = {}
    for i in range(6):
        groups = []
        for j in range(4):
            x = np.linspace(0.07, [0.45, 0.9, 0.36, 0.38][j] * (0.3 if i % 3 == 0 else 1), [21, 24, 22, 18][j])
            y = np.clip((x + [0.04, 0.045, 0.114, 0.102][j]) * [1.59, 1.16, 2.02, 1.94][j] + 0.07 + np.sqrt(x) * 0.16 + rng.normal(0, 0.02, len(x)), 0, 1.065)
            if i % 3 == 0:
                y *= 0.77
            groups.append(dict(x=x, y=y, name=names[j]))
        doc[chr(97 + i)] = dict(series=groups, cut=[[0.14, 0.13], [0.21, 0.36], [0.36, 0.59], [0.24, 0.66]][i % 3 + (i >= 3)], cut_group=i % 3 + 1, extras=[[0, 0.08, 0.14], [1, 0.18, 0.24], [2, 0.11, 0.66], [3, 0.13, 0.55]] if i % 3 == 0 else [], marker='o' if i >= 3 else '^', xlabel='Normalized variability' if i > 2 else '', ylabel='Response index' if i % 3 == 0 else '', legends=['Low-cost', 'High-cost'])
    return doc


def draw_quadrants(ax,d,i):
    ax.spines[:].set_visible(True)
    for j,r in enumerate(d["series"]):
        x,y=paired(r)
        ax.scatter(x,y,s=24 if i>=3 else 30,marker=d['marker'],fc=color(j) if d["marker"]=="o" else "none",ec=color(j),lw=.55)
    for group,ux,uy in d.get("extras",[]):
        ax.axvline(ux,c=color(group),lw=1.,ls=(0,(2,2)))
        ax.axhline(uy,c=color(group),lw=1.,ls=(0,(2,2)))
    if "cut" in d and not d.get("extras"):
        c=color(d["cut_group"])
        ax.axvline(d["cut"][0],c=c,lw=1.03,ls=(0,(2,2)))
        ax.axhline(d["cut"][1],c=c,lw=1.03,ls=(0,(2,2)))
    ax.set(xlim=d.get("xlim",(-.04,1.04)),ylim=d.get("ylim",(-.052,1.12)))
    axis_names(ax,d,8.3)
    if i==4:
        handles=[]
        for j,r in enumerate(d["series"]):
            for m,name in zip(("o","^"),d["legends"]):
                handles.append(Line2D([],[],marker=m,ms=5,lw=0,mec=color(j),mfc=color(j) if m=="o" else 'none',
                               label=name+' · '+r['name']))
        ax.legend(handles=handles,ncols=4,loc="upper center",bbox_to_anchor=(.5,-.33),fontsize=7.8,
                  columnspacing=.84,handlelength=1.14,handletextpad=.32,borderpad=0)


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


DRAW = {
    'quadrants': draw_quadrants,
}
EXAMPLE = sample_quadrants
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
