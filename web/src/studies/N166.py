"""N166 · 农业用地长期演化与未来分支
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10775-2/figures/4

python N166.py --write-example demo.json
python N166.py --data demo.json --out result --format svg pdf png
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
ID = 'N166'
SEED = 166
PALETTE = ['#66cdaa', '#8397ad', '#f2b3af']
SIZE = (10.55, 6.12)
PANELS = [
    ('a', 'history', (0.06, 0.111, 0.91, 0.851)),
]
MARKS = [[]]
DESIGN = {}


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


def sample_history(rng):
    year = np.arange(0, 2025, 4)
    t = year / year[-1]
    top = 1.19 * t + 2.58 * t ** 5 + 6.74 * t ** 18
    levels = [top * 0.69, top * 0.27, top * 0.04]
    stages = [dict(start=l, end=r, text=name, color=c) for l, r, c, name in [(239, 397, '#ffcfcd', 'Early phase'), (632, 966, '#dedede', 'Expansion'), (1073, 1230, '#ffcfcd', 'Change'), (1230, 1612, '#ededed', 'Transition'), (1612, 1833, '#dedede', 'Later phase')]]
    trends = []
    for k, name in enumerate(['Food', 'Industry', 'Services']):
        x = np.arange(1950, 2101)
        cut = 72
        y = np.cumsum(rng.normal(0, 0.04, len(x))) + (x - 1950) * 0.018 + 0.1 * k
        q = (x[cut:] - x[cut]) / 78
        trends.append(dict(x=x[:cut + 1], y=y[:cut + 1], horizon=x[cut:], paths=[y[cut] + q * v for v in [1.31 + k, -1.24 + 0.37 * k]], width=0.49 * q, name=name))
    return dict(a=dict(x=year, levels=levels, categories=['Core', 'Secondary', 'Other'], stages=stages, details=trends, ylabel='Output'))


def draw_history(ax,d,i):
    schematic(ax)
    a=ax.inset_axes([.024,.448,.896,.545]);t=vector(d["x"])
    totals=np.asarray(d["levels"])
    if totals.shape!=(len(d["categories"]),len(t)) or np.any(totals<0):raise ValueError("分项须为非负序列")
    top=totals.sum(0)
    for r in d['stages']:
        a.axvspan(r['start'],r['end'],fc=r['color'],lw=0,zorder=0)
        chg=np.interp(r['end'],t,top)-np.interp(r['start'],t,top)
        a.text((r['start']+r['end'])/2,.957,r['text']+f"\nΔ {chg:+.2f}",bbox=dict(fc=PAPER,alpha=.58,pad=.32,ec="none"),rotation=90 if r["end"]-r["start"]<240 else 0,
               va="top",ha="center",transform=a.get_xaxis_transform(),fontsize=7.41)
    a.stackplot(t,*totals,colors=PALETTE,labels=d["categories"],ec=INK,lw=.7)
    a.legend(loc="center left",fontsize=7.3)
    a.margins(x=0,y=.017);a.tick_params(labelsize=7.38)
    a.set_ylabel(d["ylabel"],fontsize=8.62);a.set_xlabel("Year",fontsize=7.53)
    a.spines[["top","right"]].set_visible(False)
    for k,(y,n) in enumerate(zip(totals[:,-1],d["categories"])):
        a.text(1.015,.154+k*.357,f"{n}\n{y:.1f}",fontsize=6.9,transform=a.transAxes)
    ax.text(-.036,1.006,"a",weight="bold",fontsize=10)
    ax.text(-.036,.333,"b",weight="bold",fontsize=10)
    for j,p in enumerate(d['details']):
        b=ax.inset_axes([.027+.338*j,.004,.287,.266])
        xx,yy=paired(p);z=vector(p["horizon"]);m=vector(p["width"])
        if z[0]!=xx[-1] or min(m)<0:raise ValueError("分叉日期和区间半宽无效")
        b.plot(xx,yy,c=INK,lw=1.24)
        b.axvline(xx[-1],c="#afafaf",ls=":",lw=.59)
        b.text(.051,.93,f"{xx[0]:.0f} to {xx[-1]:.0f}\nΔ {yy[-1]-yy[0]:+.2f}",va="top",transform=b.transAxes,fontsize=6.5)
        for q,seq in enumerate(p['paths']):
            col=["#fc3737","#3433ce"][q]
            if not np.isclose(seq[0],yy[-1]):raise ValueError("分支需从历史末值开始")
            b.plot(z,seq,lw=1.23,c=col)
            b.fill_between(z,seq-m,seq+m,fc=col,alpha=.21)
        b.tick_params(labelsize=6.6,pad=1.41)
        b.set_title(p["name"],fontsize=7.6,pad=1.6)
        b.set_xlabel("Year",fontsize=7.13,labelpad=1.6)
        b.spines[["top","right"]].set_visible(False)
        b.xaxis.set_major_locator(MaxNLocator(4))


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


DRAW = {
    'history': draw_history,
}
EXAMPLE = sample_history
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
