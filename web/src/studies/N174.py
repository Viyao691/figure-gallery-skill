"""N174 · 全球雨量站密度的环形比较
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10300-5/figures/2

python N174.py --write-example demo.json
python N174.py --data demo.json --out result --format svg pdf png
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
ID = 'N174'
SEED = 174
PALETTE = ['#448092', '#F68C4D', '#8693B5', '#4EBCD6']
SIZE = (10.44, 8.69)
PANELS = [
    ('a', 'zoneRing', (0.034, 0.573, 0.448, 0.401)),
    ('b', 'zoneRing', (0.521, 0.573, 0.448, 0.401)),
    ('c', 'zoneStrips', (0.066, 0.081, 0.906, 0.397)),
]
MARKS = [[0.009, 0.994], [0.502, 0.994], [0.009, 0.514]]
DESIGN = {'font': 7.39}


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


def circular_note(ax,angle,r,text,fs,c=INK,bold=False):
    x,y=orbit(angle,r)
    ax.text(x,y,text,rotation=angle%180-90,rotation_mode="anchor",va="center",ha="center",
            fontsize=fs,color=c,weight="bold" if bold else "normal")


def sample_zones(rng):
    areas = ['North', 'South', 'East', 'West', 'Central', 'Urban', 'Rural']
    doc = {}
    for k, key in enumerate('ab'):
        parts = []
        for j, title in enumerate(areas):
            n = 9 + (j * 3 + k) % 4
            z = rng.beta(3.0, 0.67 if k else 1.34, (n, 4))
            parts.append(dict(title=title, labels=names(n, chr(65 + j)), samples=z))
        doc[key] = dict(statistics=parts, legend=['Basic services', 'Other'])
    blocks = []
    for j, name in enumerate(['Plains', 'Hilly', 'Mountain', 'Coast', 'Islands', 'Urban', 'Protected']):
        m = 6 if j < 3 else 4
        blocks.append(dict(name=name, samples=[[rng.normal(-0.188 + 0.495 * (k == 0) + 0.096 * np.sin(a) + 0.367 * np.cos(j * 2.5), 0.178 + 0.129 * (j == 5), 24) for k in range(3)] for a in range(m)]))
    doc['c'] = dict(blocks=blocks, key=['Indicator I', 'Indicator II', 'Indicator III'], ylabel='Change in coverage')
    return doc


def draw_zoneRing(ax,d,i):
    radial_frame(ax,1.352)
    n=sum(len(m["labels"])+1.12 for m in d["statistics"])
    w=360/n;angle=90
    for j,m in enumerate(d["statistics"]):
        values=np.asarray(m["samples"],float)
        if values.shape[0]!=len(m["labels"]) or np.any((values<0)|(values>1)):raise ValueError("请按每个类别给出同一组比例")
        stop=angle-w*values.shape[0]
        for k,(label,vec) in enumerate(zip(m["labels"],values)):
            a=angle-w*k;r=.4+.65*np.mean(vec)
            for b,t,c in [(.4,r,color(0)),(r,1.05,color(1))]:
                if t>b:ax.add_patch(patches.Wedge((0,0),t,a-.952*w,a,width=t-b,ec=PAPER,lw=.289,fc=c))
            peripheral_label(ax,a-.47*w,1.09,label,6.05,True)
        ax.add_patch(patches.Arc((0,0),.738,.738,theta1=stop,theta2=angle,lw=.77,color="#67686c"))
        circular_note(ax,.5*(angle+stop),.285,m["title"],5.43)
        angle=stop-w*1.12
    for r in [.55,.7,.85,1.]:ax.add_patch(patches.Circle((0,0),r,fc="none",ec=PAPER,lw=.566,ls=":"))
    if i:
        for k,name in enumerate(d["legend"]):
            ax.plot(1.081,.974-.164*k,"s",ms=7.49,c=color(k))
            ax.text(1.152,.947-.164*k,name,fontsize=6.34)


def draw_zoneStrips(ax,d,i):
    tones=["#ff6241","#078c9c","#524f72"]
    p=0;xs=[];labels=[]
    hi=max(np.max(m["samples"]) for m in d["blocks"]);low=min(np.min(m["samples"]) for m in d["blocks"])
    for j,m in enumerate(d["blocks"]):
        n=len(m["samples"])
        ax.axvspan(p-.46,p+n-.54,fc="#e3eee4" if j%2==0 else "#f1f6f0",zorder=0)
        ax.text(p+(n-1)*.5,hi+.064*(hi-low),m["name"],ha="center",fontsize=7.12,weight="bold")
        for r,group in enumerate(m["samples"]):
            xs.append(p+r);labels.append(str(r+1))
            for k,v in enumerate(group):
                x=p+r+(k-1)*.218
                ax.scatter(x+.076*np.cos(2.4*np.arange(len(v))),v,fc="none",ec=tones[k],s=8.89,lw=.52,alpha=.87,
                          label=d['key'][k] if not j and not r else None)
                ax.plot(x,np.mean(v),marker="D",ms=3.51,mew=.65,mec=INK,mfc=tones[k],lw=0)
        p+=n
    ax.set_xlim(-.6,p-.4);ax.set_ylim(low-.052*(hi-low),hi+.143*(hi-low))
    ax.set_xticks(xs,labels,fontsize=6.35);ax.axhline(0,ls="--",color=INK,lw=.72)
    ax.set_ylabel(d["ylabel"],fontsize=8.54)
    ax.legend(ncols=3,loc="lower center",bbox_to_anchor=(.5,.991),fontsize=6.86,handlelength=.99)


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
    'zoneRing': draw_zoneRing,
    'zoneStrips': draw_zoneStrips,
}
EXAMPLE = sample_zones
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
