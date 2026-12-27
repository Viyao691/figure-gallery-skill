"""N22 · 误差模型与逐步过滤
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-021-03436-z/figures/7

python N22.py --write-example demo.json
python N22.py --data demo.json --out result --format svg pdf png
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
ID = 'N22'
SEED = 22
PALETTE = ['#DBE7F5', '#75B3D8', '#386987', '#8584FF', '#D32831']
SIZE = (8.2, 6.7454)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'variance', (0.083, 0.567, 0.409, 0.415)),
    ('b', 'lag', (0.083, 0.105, 0.409, 0.38)),
    ('c', 'bounds', (0.586, 0.746, 0.4, 0.237)),
    ('d', 'multiband', (0.586, 0.421, 0.4, 0.235)),
    ('e', 'filtered', (0.586, 0.103, 0.4, 0.234)),
]
MARKS = [[0.093, 0.033], [0.093, 0.531], [0.593, 0.031], [0.593, 0.351], [0.593, 0.678]]
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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


def sample_filtering(kind,rng,i):
    d=dict(font=6.3,letter_size=10)
    if kind=="variance":
        x=np.arange(5,46,10)
        d.update(x=x,series=[],xlabel="Slope (degrees)",ylabel="Variance of differences (m²)")
        for j,c in enumerate(["#df8729","#3176a0","#b3b93a","#43b6bd","#c9233a"]):
            y=(.1+.17*(4-j))**2*(800+105*np.exp(.068*x))+j*8+3.3*x
            d["series"].append(dict(name=f"Quality group {j+1}",y=y,model=y*rng.uniform(.93,1.09,5),color=c))
    elif kind=="lag":
        t=np.linspace(0,12,161)
        model=43+64+1.2*t*t+37*np.abs(np.sin(np.pi*t))
        d.update(x=t,xlabel="Temporal lag (years)",ylabel="Variance of differences (m²)",series=[
            dict(y=model+rng.normal(0,7,len(t)),name="Observed",color="#3c7892"),
            dict(y=model,name="Combined model",color="#181818"),
            dict(y=64+0*t,name="Constant",color="#26a29b"),
            dict(y=43+0*t,name="Noise",color="#b44a62"),
            dict(y=37*np.abs(np.sin(np.pi*t)),name="Periodic",color="#666666"),
            dict(y=1.2*t*t,name="Long term",color="#be965f")])
    else:
        t=np.linspace(2000,2020,121)
        z=440-6*(t-2000)-108/(1+np.exp(1.3*(2009-t)))+15*np.sin((t-2000)*.35)
        take=np.sort(rng.choice(len(t),40,False))
        y=z[take]+rng.normal(0,12,len(take))
        err=rng.uniform(8,26,len(y))
        if i<4:
            y[[6,15,24,37]]+=[-450,1210,990,450] if i==2 else [90,184,128,86]
        d.update(x=t,curve=z,t=t[take],observations=y,uncertainty=err,flagged=[6,15,24,37] if i<4 else [],
                 xlabel="Year",ylabel="Elevation (m)",subtitle=["Initial thresholds","Iterative filtering","Filtered series"][i-2])
        if i==2:
            d.update(low=np.maximum(-160,410-36*(t-2000)),high=np.minimum(890,410+36*(2020-t)))
        else:
            d.update(spread=(41-.91*(t-2000))*rng.uniform(.65,1.22,len(t)) if i==3 else 9+np.sin(t),
                     levels=[4,3,2,1] if i==3 else [1])
    return d


def plot_filtering(ax,d,kind):
    x=np.asarray(d["x"])
    ax.spines[:].set_visible(True)
    ax.grid(color="#d3d3d3",lw=.51)
    if kind in ("variance","lag"):
        for j,s in enumerate(d["series"]):
            ax.plot(x,s["y"],marker="o" if kind=="variance" else None,ms=3.5,c=s["color"],
                    lw=.81,ls="--" if j and kind=="lag" else "-",label=s["name"])
            if "model" in s:
                ax.plot(x,s["model"],c="#333333",lw=.55,ls="--",label="Fitted" if not j else "")
        ax.set_ylim(bottom=0,top=max(max(s["y"]) for s in d["series"])*1.23)
    else:
        t=np.asarray(d["t"])
        y=np.asarray(d["observations"])
        z=np.asarray(d["curve"])
        flags=np.isin(np.arange(len(t)),d["flagged"])
        if kind=="bounds":
            ax.fill_between(x,d["low"],d["high"],fc="#b5b5b5",alpha=.7)
            for field in ("low","high"):
                ax.plot(x,d[field],color="#417794",lw=.8)
            ax.axhline(max(d["high"]),color="#d89239",lw=.73,label="Threshold")
            ax.axhline(min(d["low"]),color="#d89239",lw=.73)
            ax.set_ylim(-500,max(y)*2)
        else:
            for k in d["levels"]:
                a=k*np.asarray(d["spread"])
                ax.fill_between(x,z-a,z+a,fc=color(1 if kind=="multiband" else 3),alpha=.37,lw=0)
            ax.plot(x,z,lw=1.12,c=color(2) if kind=="multiband" else "#3837b6",label="Centre")
            ax.set_ylim(min(z)-100,max(y)+125)
        for mask,c,label in [(~flags,"#202020","Included"),(flags,"#ba2e30","Flagged")]:
            if np.any(mask):
                ax.errorbar(t[mask],y[mask],yerr=np.array(d["uncertainty"])[mask],fmt="o",ms=2.8,
                            elinewidth=.54,color=c,label=label)
    ax.legend(loc="upper right" if "subtitle" in d else "upper center",
              fontsize=5.66,frameon=True,fancybox=False,framealpha=.89,title=d.get("subtitle"),
              title_fontsize=6,ncol=2 if "subtitle" in d else 1,handlelength=1.56,labelspacing=.18)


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
    'bounds': (sample_filtering, plot_filtering),
    'filtered': (sample_filtering, plot_filtering),
    'lag': (sample_filtering, plot_filtering),
    'multiband': (sample_filtering, plot_filtering),
    'variance': (sample_filtering, plot_filtering),
}


if __name__ == "__main__":
    main()
