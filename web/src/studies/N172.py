"""N172 · 全球氢使用与排放情景带
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09806-1/figures/5

python N172.py --write-example demo.json
python N172.py --data demo.json --out result --format svg pdf png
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
ID = 'N172'
SEED = 172
PALETTE = ['#1f70bd', '#ff8f0b', '#c28cd6', '#589e30', '#f44933', '#ac3031']
SIZE = (10.56, 5.9)
PANELS = [
    ('a', 'smallBand', (0.068, 0.094, 0.918, 0.841)),
]
MARKS = [[]]
DESIGN = {'font': 7.2}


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


def sample_confidence(rng):
    if ID in ('N168', 'N172'):
        cells = []
        scenario = ID == 'N172'
        if scenario:
            x = np.arange(2000, 2102, 2)
            titles = ['Energy', 'Costs', 'Losses', 'Water', 'Change', 'Allocation', 'Shift', 'Ratio']
        else:
            x = np.arange(1960, 2022, 2)
            titles = ['Signal', 'Noise', 'Baseline', 'Range', 'Annual', 'Average', 'Spread', 'Intensity', 'Control', 'Response', 'Level', 'Difference']
        for j, title in enumerate(titles):
            series = []
            for k in range(6 if scenario else 1):
                t = np.linspace(0, 1, len(x))
                if scenario:
                    y = np.array([t ** (1.2 + k * 0.64) * (k + 1), 1 / (0.22 + np.exp(-9 * (t - 0.54))) * (k + 1), 2 + (1 - t) ** 1.4 * (k + 1), np.sin(6 * t + 0.081 * k) * t * (k - 0.72), (k - 2.5) * t ** 1.3, (2.5 - k) * np.sin(2.4 * t), np.sin(t * 6 + k) * t + t ** 4, (1 + k * 0.2) * t ** (k + 1)])[j]
                    err = np.abs(y) * (0.06 if j < 2 else 0.21) + t * 0.16
                else:
                    y = [np.sin(t * 3), 0.1 * t, t * 0.31, np.cos(8 * t), t * -0.32, t * -1.3, -t * 1.6, t * 0.23, t * 0.53, t ** 1.5, t, 0.27 - t * 0.34][j]
                    y = y + rng.normal(0, 0.43 if j in [1, 3, 4, 8] else 0.05, len(x))
                    err = 0.35 + t * 0.5
                lo, hi = (y - err, y + err)
                s = dict(y=y, name=f'Plan {k + 1}', width=0.81 if scenario else 1.22)
                if not scenario:
                    s['color'] = ['#e14243', '#00a287', '#159e91', '#57ccb7', '#f25834', '#c23e47', '#a755b9', '#00a18a', '#78bdea', '#a18067', '#3a5cd3', '#3373e4'][j]
                s.update(low=lo, high=hi, fill=0.187 if scenario else 0.187)
                series.append(s)
            cells.append(dict(x=x, series=series, title=title, size=7.12, pad=1.67, ylabel=title if scenario else 'Value'))
        doc = dict(a=dict(cells=cells, xlabel='Year'))
        return doc
    if ID == 'N184':
        x = np.arange(12)
        t = x / 12
        base = -210 * np.cos(2 * np.pi * t) + 90 * t
        members = np.array([base * (1.0 + rng.uniform(-0.41, 0.52)) + rng.normal(0, 70, 12) for k in range(17)])
        series = []
        for k in range(3):
            y = base * (1.16 + 0.527 * k)
            err = (98 + 58 * k) * (1 + 0.33 * np.cos(t * 3))
            lo = y - err
            hi = y + err
            series.append(dict(name=f'Model {k + 1}', y=y, low=lo, high=hi, fill=0.119, width=1.26))
        delta = 111
        labels = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
        return dict(a=dict(x=x, series=series, ref=base, labels=labels, uncertainty=delta, ylabel='Anomaly'), b=dict(x=x, ref=base, labels=labels, uncertainty=delta, members=members, ylabel='Anomaly'), **{})
    ret = {}
    for j, key in enumerate('abc'):
        x = np.arange(1950, 2021)
        y = rng.normal(0, 0.74, len(x)) + np.sin(np.arange(len(x)) * 0.41) * 0.41
        err = rng.uniform(0.33, 1.4, len(x))
        if j == 2:
            y = np.cumsum(y + 0.57)
            err = np.sqrt(np.cumsum(err ** 2))
        ret[key] = dict(x=x, series=[dict(y=y, low=y - err, high=y + err, key=j, width=1.56, fill=0.5)], xlabel='Year', title=['Driver', 'Load', 'Cumulative'][j], ylabel='Index' if j < 2 else 'Cumulative index')
    return ret


def draw_smallBand(ax,d,i):
    schematic(ax)
    scenario=ID=="N172"
    cols=4 if scenario else 2;rows=2 if scenario else 6
    for k,s in enumerate(d["cells"]):
        r,c=divmod(k,cols)
        a=ax.inset_axes([.016+c*1.004/cols,.056+(rows-r-1)*1.009/rows,.813/cols,(.722 if scenario else .611)/rows])
        draw_series(a,s,k)
        a.spines[["right","top"]].set_visible(False)
        a.tick_params(labelsize=6.56,length=1.89,pad=1.19)
        a.set_title(s["title"] if not scenario else "",fontsize=7.1,pad=2.1)
        a.xaxis.set_major_locator(MaxNLocator(4 if scenario else 5))
        a.yaxis.set_major_locator(MaxNLocator(4))
        a.margins(x=.008)
        a.text(-.241 if scenario else -.143,1.062,chr(97+k),weight="bold",fontsize=8.63,transform=a.transAxes)
        if r==rows-1 or scenario:a.set_xlabel(d["xlabel"],fontsize=7.25,labelpad=1.05)
        if scenario and k==0:
            a.legend(loc="upper left",fontsize=5.92,labelspacing=.22,handlelength=1.53,frameon=True,framealpha=.84,borderpad=.24)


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
    'smallBand': draw_smallBand,
}
EXAMPLE = sample_confidence
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
