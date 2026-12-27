"""N25 · 分段峰值扫描与相关矩阵
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10992-9/figures/1

python N25.py --write-example demo.json
python N25.py --data demo.json --out result --format svg pdf png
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


ID = 'N25'
SEED = 25
PALETTE = ['#C9273E', '#6B1823', '#FB9E4F', '#9DD893', '#236FAC', '#7B5CF8']
SIZE = (8.3, 7.3605)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'scan', (0.058, 0.728, 0.407, 0.224)),
    ('b', 'scan', (0.552, 0.728, 0.417, 0.224)),
    ('c', 'scan', (0.058, 0.402, 0.407, 0.224)),
    ('d', 'scan', (0.552, 0.402, 0.417, 0.224)),
    ('e', 'scan', (0.058, 0.074, 0.407, 0.224)),
    ('f', 'corrscan', (0.644, 0.069, 0.24, 0.198)),
]
MARKS = [[0.01, 0.006], [0.502, 0.006], [0.01, 0.33], [0.502, 0.33], [0.01, 0.653], [0.603, 0.649]]
PROJECTION = {}
IMAGE_PANELS = []


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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


def sample_scan(kind,rng,i):
    labels=["A","B","C","D","E"]
    if kind=="corrscan":
        a=rng.normal(size=(5,7))
        return dict(labels=labels,values=np.corrcoef(a),title="Pairwise correlation")
    n=23
    y=rng.exponential(1.93,(n,290))
    ys=np.arange(3,23,4)
    for k in ys:
        y[k,33:76]=np.linspace(rng.uniform(16,23),4,43)+rng.normal(0,.38,43)
    return dict(groups=[str(k+1) for k in range(n)],values=y,threshold=7.5,
                title="Trait "+labels[i]+"  (demonstration)",xlabel="Group",ylabel=r"$-\log_{10}(p)$",
                shade=["#c9263e","#f6a04f","#99cc89","#2874ac","#8060ff"][i],
                notes=[dict(group=int(k),index=33,label="L"+str(k+1)) for k in ys])


def plot_scan(ax,d,kind):
    if kind=="corrscan":
        z=np.array(d["values"])
        labels=d["labels"]
        n=len(labels)
        ax.pcolormesh(np.ma.array(z,mask=np.eye(n,dtype=bool)),cmap="RdBu",vmin=-1,vmax=1,
                      edgecolors=PAPER,lw=.7)
        for (a,b),v in np.ndenumerate(z):
            if a!=b:
                ax.text(b+.5,a+.5,f"{v:.2f}",ha="center",va="center",fontsize=6.5,
                        color=INK if abs(v)<.62 else PAPER)
        ax.set_xticks(np.arange(n)+.5,labels)
        ax.set_yticks(np.arange(n)+.5,labels)
        ax.tick_params(top=False,labeltop=True,bottom=False,labelbottom=False,length=0)
        ax.spines[:].set_visible(False)
        ax.set_aspect("equal")
        ax.invert_yaxis()
        return
    n=len(d["groups"])
    for j,y in enumerate(d["values"]):
        x=j+(np.arange(len(y))+.5)/len(y)
        c=d["shade"] if not j%2 else blend(d["shade"],"#101010",.43)
        ax.vlines(x,0,np.minimum(y,d["threshold"]),colors=c,lw=.54)
        ax.scatter(x,y,s=3.25,lw=0,fc=c)
    ax.axhline(d["threshold"],color="#c34b4e",lw=.55)
    for k,note in enumerate(d["notes"]):
        j,u=note["group"],note["index"]
        y=d["values"][j]
        off=1 if j<n-4 else -1
        ax.annotate(note["label"],(j+(u+.5)/len(y),y[u]),xytext=(off*8,9),textcoords="offset points",
                    style="italic",ha="left" if off==1 else "right",fontsize=6,
                    arrowprops=dict(arrowstyle="-",lw=.57,color=INK))
    ax.set_xticks(np.arange(0,n,2)+.5,d["groups"][::2])
    ax.set_xlim(0,n)
    ax.set_ylim(0,max(max(y) for y in d["values"])*1.24)
    ax.tick_params(axis="x",length=2,labelsize=5.9)


HANDLERS = {
    'corrscan': (sample_scan, plot_scan),
    'scan': (sample_scan, plot_scan),
}


if __name__ == "__main__":
    main()
