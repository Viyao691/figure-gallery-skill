"""N34 · 两种情景下的区域损失排行
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-07147-z/figures/2

python N34.py --write-example demo.json
python N34.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, rc_context
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


INK = "#1c2024"
GRID = "#dee1e3"
STYLE.update({"font.family": ["Arial", "DejaVu Sans", "Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.74,"hatch.linewidth":.36})
ID = 'N34'
SEED = 34
PALETTE = ['#D9614D', '#D1E7F3', '#F5A682', '#B21F2C']
SIZE = (9.6, 6.3958)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'rankerr', (0.144, 0.543, 0.203, 0.36)),
    ('b', 'rankerr', (0.469, 0.543, 0.203, 0.36)),
    ('c', 'rankerr', (0.788, 0.543, 0.203, 0.36)),
    ('d', 'rankerr', (0.144, 0.094, 0.203, 0.367)),
    ('e', 'rankerr', (0.469, 0.094, 0.203, 0.367)),
    ('f', 'rankerr', (0.788, 0.094, 0.203, 0.367)),
]
MARKS = [[0.034, 0.068], [0.365, 0.068], [0.685, 0.068], [0.034, 0.515], [0.365, 0.515], [0.685, 0.515]]
PROJECTION = {}
IMAGE_PANELS = []


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def make_example():
    """仅示例模式调用。所有数据均为演示值。"""
    rng = np.random.default_rng(SEED)
    doc = {"_demo": True}
    for i, (key, kind, rect) in enumerate(PANELS):
        doc[key] = HANDLERS[kind][0](kind, rng, i)
    return study_example(doc)


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def render(spec, root=Path(".")):
    """传入各面板的真实数据。缺少数据时报错，避免混入随机值。"""
    if type(spec.get("_demo")) is not bool:
        raise ValueError("请保留 _demo 布尔标记。示例数据用 true，确认替换全部数据后用 false")
    demo = spec["_demo"]
    expected = {key for key, _, _ in PANELS}
    missing = expected - spec.keys()
    if missing:
        raise ValueError("缺少面板 " + ", ".join(sorted(missing)))
    with rc_context(STYLE):
        fig = Figure(figsize=SIZE, facecolor=PAPER)
        main_axes=[]
        for i, (key, kind, rect) in enumerate(PANELS):
            data = spec[key]
            mode = PROJECTION.get(kind)
            ax = fig.add_axes(rect, projection=mode)
            narrow = small(ax)
            fs = data.get("font", 5.6 if narrow else 7.1)
            if mode is None:
                ax.spines[["top", "right"]].set_visible(False)
                ax.xaxis.set_major_locator(MaxNLocator(4 if narrow else 6))
                ax.yaxis.set_major_locator(MaxNLocator(3 if rect[3]*SIZE[1]<1.6 else 5))
            ax.tick_params(labelsize=fs, pad=1.8)
            ax.set_axisbelow(True)
            if kind in IMAGE_PANELS:
                data = dict(data, _root=root, _demo=demo)
            check_panel(data,kind,key)
            main_axes.append(ax)
            HANDLERS[kind][1](ax, data, kind)
            panel_style(ax,data,kind,i)
            if data.get("title") and kind!="leadbox":
                ax.set_title(data["title"], fontsize=data.get("title_size",fs+1), weight=data.get("weight","medium"), pad=4)
            if data.get("xlabel"):
                ax.set_xlabel(data["xlabel"], fontsize=fs, labelpad=2)
            if data.get("ylabel"):
                ax.set_ylabel(data["ylabel"], fontsize=fs, labelpad=2)
            for name in ("xlim", "ylim"):
                if name in data:
                    ax.set(**{name: data[name]})
            if MARKS is not None:
                if MARKS[i]:
                    x,y = MARKS[i]
                    tag=data.get("panel_label",key)
                    fig.text(x,1-y,tag.upper() if ID.startswith("S") or ID in ("N58","N59") else tag,
                             fontsize=data.get("letter_size",10),weight="bold",va="top",color="#161616")
            elif len(PANELS) > 1:
                x, y, w, h = rect
                fig.text(max(.006,x - .29/SIZE[0]), min(1-.19/SIZE[1],y + h + .055/SIZE[1]),
                         key.upper() if ID.startswith("S") else key,
                         fontsize=7.8 if narrow else 9, weight="bold", va="bottom")
        style_legend(fig,main_axes)
        if demo:
            fig.text(.99, .04/SIZE[1], f"{ID}   /   " + ("TRANSFER TEST" if spec.get("_case") else "DEMO DATA   ·   STYLE STUDY"), ha="right",
                     va="bottom", color="#63768a", fontsize=6.5)
        return fig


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
    stem = ID + ("_trial" if spec.get("_case") else "_demo" if spec.get("_demo", False) else "")
    with rc_context(STYLE):
        fig = render(spec, root)
        for extension in args.format:
            target = args.out / (stem + "." + extension)
            meta = {"Creator": None, "Date": None} if extension == "svg" else (
                {"Creator": None, "Producer": None, "CreationDate": None} if extension == "pdf" else {"Software": None})
            fig.savefig(target, dpi=300, metadata=meta)
            print(target)


def sample_economy(kind,rng,i):
    if kind=="lossbar":
        return dict(labels=["2060","2050","2040"],title=["Health","Labour","Indirect","Total"][i],
                    series=rng.uniform(.2,1.2,(3,3))*np.array([1,.75,.52]),hue=i,xlabel="Value added loss (%)")
    if kind=="rankerr":
        ordered=np.sort(rng.uniform(.08,.44 if i<3 else 1,10))[::-1]
        return dict(categories=names(10,"Region "),values=ordered,err=rng.uniform(.018,.094,10),
                    scores=rng.uniform(-1,1,10)+[0,.6,-.6][i%3],xlim=[0,1.17],
                    xlabel="Value added loss (%)" if i>2 else "",title=["Health","Labour","Indirect"][i%3] if i<3 else "")
    return dict(groups=["2040 / I","2060 / I","2040 / II","2060 / II"],value=rng.uniform(1,7,(4,2,5)),
                origin=[f"Source {i+1}" for i in range(20)],target=[f"Target {i+1}" for i in range(20)],
                level=np.tile(np.linspace(1,-1,5),(4,1)))


def plot_economy(ax,d,kind):
    from matplotlib import colormaps
    if kind=="lossbar":
        left=np.zeros(len(d["labels"]))
        y=np.arange(len(left))
        cmap=colormaps[["Blues","OrRd","Greens","RdPu"][d["hue"]]]
        for k,s in enumerate(d["series"]):
            ax.barh(y,s,height=.58,left=left,color=cmap(.22+.24*k),ec=INK,lw=.5)
            left+=s
        ax.set_yticks(y,d["labels"])
        ax.invert_yaxis()
        ax.set_xlim(0,max(left)*1.38)
        for a,b in zip(left,y):
            ax.text(a+.02,b,f"{a:.1f}%",va="center",fontsize=5.5)
    elif kind=="rankerr":
        y=np.arange(len(d["values"]))
        cm=colormaps["RdBu_r"]
        ax.barh(y,d["values"],xerr=d["err"],height=.72,color=cm((1+np.array(d["scores"]))/2),
                error_kw=dict(ecolor="#393939",capsize=1.7,lw=.46,capthick=.46))
        ax.set_yticks(y,d["categories"],fontsize=5.4)
        ax.invert_yaxis()
    else:
        schematic(ax)
        vals=np.asarray(d["value"])
        vmax=np.max(vals)*1.3
        for row,tag in enumerate(d["groups"]):
            for side in range(2):
                h=.93/len(vals)
                sub=ax.inset_axes([.286+.255*side,1-(row+1)/len(vals)+.04,.213,h])
                v=vals[row,side]
                y=np.arange(len(v))
                cols=colormaps["RdBu_r"]((1+np.array(d["level"][row]))/2*.88+.06)
                sub.barh(y,v,height=.73,color=cols)
                sub.set_ylim(len(y)-.5,-.5)
                sub.set_xlim((0,vmax) if side else (vmax,0))
                sub.set_yticks([])
                if row+1<len(vals):
                    sub.set_xticks([])
                sub.spines["top"].set_visible(False)
                sub.spines["left" if not side else "right"].set_visible(False)
                sub.tick_params(length=2,labelsize=6)
                for k,z in enumerate(v):
                    sub.text(z+vmax*.02,k,f"{z:.1f}%",ha="left" if side else "right",va="center",fontsize=5.6)
                    sub.text(1.035 if side else -.035,k,d["target" if side else "origin"][row*len(v)+k],
                             transform=sub.get_yaxis_transform(),ha="left" if side else "right",va="center",fontsize=6.55)
            ax.text(.032,1-(row+.5)/len(vals),tag,ha="left",va="center",fontsize=7)
        for x,label in [(.407,"Upstream"),(.662,"Downstream")]:
            ax.text(x,1.006,label,ha="center",fontsize=7.6)
        cb=ax.inset_axes([.921,.37,.025,.25])
        cb.pcolormesh(np.linspace(1,0,10)[:,None],cmap="RdBu")
        cb.set_xticks([])
        cb.set_yticks([0,10],["Low","High"],fontsize=6)
        cb.yaxis.tick_right()


def study_example(doc):
    return doc


def check_panel(d, kind, key):
    for s in d.get('series', []):
        if not isinstance(s, dict):
            continue
        if 'low' in s and 'value' in s:
            values = np.array([s['low'], s['value'], s['high']], float)
            if not np.isfinite(values).all() or (np.diff(values, axis=0) < 0).any():
                raise ValueError(key + ' 区间必须覆盖点估计，且端点和估计均须有限')
        if 'y' in s:
            x = s['x'] if 'x' in s else d['x']
            if len(s['y']) != len(x):
                raise ValueError(key + ' 横纵数据长度不一致')
            if kind in ('fit', 'multiFit', 'quadratic') and len(set(x)) < (3 if kind == 'quadratic' else 2):
                raise ValueError(key + ' 拟合需要不同横坐标')
            if 'lower' in s or 'upper' in s:
                lo, hi = (np.asarray(s['lower']), np.asarray(s['upper']))
                if len(lo) != len(x) or len(hi) != len(x) or (not (lo <= hi).all()):
                    raise ValueError(key + ' 包络上下界或长度错误')
        if 'samples' in s and 'categories' in d:
            if len(s['samples']) != len(d['categories']) or not all((len(v) for v in s['samples'])):
                raise ValueError(key + ' 分组和样本数量不匹配或有空组')
    if kind == 'zoom':
        x0, x1, y0, y1 = d['zoom']
        if x0 >= x1 or y0 >= y1 or (not any((x0 <= v <= x1 for v in d['x']))):
            raise ValueError(key + ' 放大窗范围无效')
    if kind in ('matrix', 'table') and np.shape(d['values']) != (len(d['rows']), len(d['columns'])):
        raise ValueError(key + ' 矩阵形状须与行列标记相符')


def panel_style(ax, d, kind, i):
    if kind in ('residual', 'fit', 'cloud', 'transition', 'table', 'clock', 'rankerr', 'variance', 'lag', 'citydensity'):
        ax.tick_params(direction='in', length=2.8)
    if 'guide' in d:
        for item in d['guide']:
            ax.annotate(item['label'], xy=item['xy'], xytext=item['at'], textcoords='axes fraction', fontsize=7, ha='center', va='center', arrowprops=dict(arrowstyle='->', lw=0.78, color=INK))


def style_legend(fig, axes):
    """为同一语义的系列共用底部图例。"""


HANDLERS = {
    'rankerr': (sample_economy, plot_economy),
}


if __name__ == "__main__":
    main()
