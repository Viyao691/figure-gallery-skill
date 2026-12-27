"""N141 · 循环计算单元展开图
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09430-z/figures/3

python N141.py --write-example demo.json
python N141.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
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


ID = 'N141'
SEED = 141
PALETTE = ['#F38B31', '#6EB859', '#3C7BBC', '#37482F']
SIZE = (19.561, 3.5)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'equation', (0.02505, 0.185714, 0.967282, 0.737143)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


def make_example():
    """仅示例模式调用。所有数据均为演示值。"""
    rng = np.random.default_rng(SEED)
    doc = {"_demo": True}
    for i, (key, kind, rect) in enumerate(PANELS):
        doc[key] = HANDLERS[kind][0](kind, rng, i)
    return doc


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
            HANDLERS[kind][1](ax, data, kind)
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
        if demo:
            fig.text(.99, .04/SIZE[1], f"{ID}   /   DEMO DATA   ·   STYLE STUDY", ha="right",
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
    stem = ID + ("_demo" if spec.get("_demo", False) else "")
    with rc_context(STYLE):
        fig = render(spec, root)
        for extension in args.format:
            target = args.out / (stem + "." + extension)
            meta = {"Creator": None, "Date": None} if extension == "svg" else (
                {"Creator": None, "Producer": None, "CreationDate": None} if extension == "pdf" else {"Software": None})
            fig.savefig(target, dpi=300, metadata=meta)
            print(target)


def sample_glyphs(kind,rng,i):
    if kind=="species":
        return dict(categories=["Group "+str(j+1) for j in range(6)],strength=rng.random((5,6)))
    if kind=="transition":
        pts=[]
        for j in range(-14,15):
            for k in range(-13,14):
                if abs(k-9*np.sin(j/7))<max(1,8-.37*abs(j)):
                    pts.append([j,k,float(rng.uniform(.5,1)*(k-j*.47))])
        return dict(points=pts,xlabel="Transition rank",ylabel="Change")
    if kind=="equation":
        return dict(coefficients=[.8,.45,.29],filters=[1.,.6,.3],labels=["A","B","C"])
    points=np.array([(u,v) for v in range(4) for u in range(11)])
    return dict(xy=points,edges=rng.integers(0,len(points),(21,2)),group=i-2)


def plot_glyphs(ax,d,kind):
    if kind=="transition":
        x,y,v=np.asarray(d["points"]).T
        im=ax.scatter(x,y,c=v,cmap="turbo",s=13,lw=0,alpha=.8)
        ax.axhline(0,c=INK,lw=.62)
        cb=ax.figure.colorbar(im,cax=ax.inset_axes([1.025,0,.038,1]))
        cb.solids.set_rasterized(False)
        cb.ax.tick_params(labelsize=5)
        return
    schematic(ax)
    if kind=="equation":
        m=len(d["coefficients"])
        for col in range(3):
            for j,(label,w,f) in enumerate(zip(d["labels"],d["coefficients"],d["filters"])):
                x=.018+.346*col+.27*j/m
                y=.48 if col==0 else .38+j*.09
                ax.add_patch(patches.Rectangle((x,y),.068,.24*w*(f if col==2 else 1),fc=["#db8233","#78b645","#4782bb"][j%3],ec=INK,lw=.52))
                ax.text(x+.034,y-.052,label,ha="center",fontsize=7)
                if col:
                    ax.plot([x,x+.06,x+.06],[y+.26,y+.26,y+.19],c=INK,lw=.8)
            if col<2: ax.text(.31+.34*col,.5,"=",fontsize=15,weight="bold")
        return
    if kind=="layersnet":
        p=np.array(d["xy"])*[.089,.22]+[.05,.18]
        c=["#3978b5","#c5395b","#6c9762"][d["group"]%3]
        for j,(a,b) in enumerate(d["edges"]):
            arrow(ax,p[a],p[b],c,.63,.14,alpha=.56)
        ax.scatter(*p.T,s=11,c=c,lw=.26,ec=PAPER,zorder=4)
        return
    from matplotlib.transforms import Affine2D
    for j,label in enumerate(d["categories"]):
        ax.text((j+.5)/6,.978,label,fontsize=7.4,ha="center",va="top")
    for (r,j),intensity in np.ndenumerate(np.asarray(d["strength"])):
        x,y=(j+.5)/6,.826-r*.178
        tone="#c61d25" if intensity>.21 else "#2c86bf"
        tr=Affine2D().scale(.119,.123).translate(x,y)+ax.transData
        def blob(u,v,w,h,rot=0):
            ax.add_patch(patches.Ellipse((u,v),w,h,angle=rot,fc=tone,ec=INK,lw=.59,transform=tr))
        def path(points):
            ax.add_patch(patches.Polygon(points,fc=tone,ec=INK,lw=.59,transform=tr))
        if r==0:
            blob(-.06,0,.65,.49); blob(.21,.15,.41,.39)
            for k in (-1,1): blob(.08*k,-.21,.38,.13,21*k)
        elif r==1:
            path([(-.47,-.3),(-.08,.14),(.15,.18),(.39,.29),(.28,.08),(-.05,-.19)])
            blob(.22,.19,.25,.21)
        elif r==2:
            for k in (-.23,.18): path([(k,.04),(k+.047,-.39),(k+.121,.04)])
            blob(-.03,.03,.74,.34);blob(.3,.18,.26,.23)
        elif r==3:
            for k in (-1,1): blob(k*.18,.07,.31,.38,-32*k);blob(k*.14,-.16,.25,.25)
            blob(0,0,.08,.62)
        else:
            path([(-.05,-.47),(.05,-.47),(.05,-.25),(.39,-.25),(.2,.03),(.32,.03),
                  (0,.47),(-.32,.03),(-.2,.03),(-.39,-.25),(-.05,-.25)])
        ax.text(x,y-.074,f"{intensity:.2f}",ha="center",fontsize=6.2)


HANDLERS = {
    'equation': (sample_glyphs, plot_glyphs),
}


if __name__ == "__main__":
    main()
