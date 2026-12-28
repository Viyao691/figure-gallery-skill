"""N290 · 导航干预前后的路径选择
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s44284-026-00443-x/figures/1

python N290.py --write-example demo.json
python N290.py --data demo.json --out result --format svg pdf png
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
ID = 'N290'
SEED = 290
PALETTE = ['#A4D8EC', '#F6F0E0', '#4E54EE', '#8798B8']
SIZE = (11.83, 5.41)
PANELS = [
    ('a', 'screenRoute', (0.013, 0.094, 0.973, 0.826)),
]
MARKS = [[]]
DESIGN = {'font': 8.4}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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


def earth(lon,lat,curved=True):
    """Natural Earth I。正算系数见 https://proj.org/en/stable/operations/projections/natearth.html 。"""
    x,y=np.broadcast_arrays(np.asarray(lon,float),np.asarray(lat,float))
    if x.size==0:return x,y
    if np.max(abs(x))>180.000001 or np.max(abs(y))>90.000001:
        raise ValueError("坐标越界，请先转为经纬度并检查经纬顺序")
    if not curved:return x,y
    q=np.deg2rad(y)**2
    u=.8707-.131979*q-.013791*q**2+.003971*q**5-.001529*q**6
    v=1.007226+.015085*q-.044475*q**3+.028874*q**4-.005916*q**5
    return x*u,y*v


def add_callout(ax,lonlat,at,curved=True,stroke=INK,lw=.47):
    from matplotlib.patches import ConnectionPatch
    ref,xy=at
    p=ConnectionPatch(xyA=earth(*lonlat,curved),coordsA=ax.transData,xyB=xy,coordsB=ref.transAxes,
                      color=stroke,lw=lw,zorder=2,clip_on=True)
    ax.figure.add_artist(p)


def sample_detour(rng):
    route = [[0.54, 0.221], [0.563, 0.261], [0.592, 0.282], [0.634, 0.34], [0.637, 0.426], [0.638, 0.541], [0.662, 0.592], [0.698, 0.616], [0.752, 0.683]]
    alt = route[:3] + [[0.596, 0.352], [0.594, 0.431], [0.677, 0.547], [0.66, 0.609]] + route[-2:]
    streets = []
    for k in range(28):
        x = np.linspace(0, 1, 19)
        y = np.full_like(x, 0.039 * k) + rng.normal(0, 0.004, len(x)) + 0.052 * np.sin(5 * x + k * 0.11)
        streets.extend([np.c_[x, y], np.c_[y[::-1], x]])
    return dict(a=dict(before=route, after=alt, streets=streets, extent=[0, 1, 0, 1], zoom=[0.481, 0.797, 0.188, 0.707], steps=['Request a route', 'Generate paths', 'Add attributes', 'Estimate cost', 'Rank options', 'Present options'], labels=['Before intervention', 'After intervention'], heading='Targeted segments', districts=[[0.156, 0.746, 'North'], [0.333, 0.527, 'Center'], [0.185, 0.154, 'South'], [0.659, 0.796, 'East']], parks=[np.clip(p + rng.normal(0, 0.026, (21, 2)), 0, 1) for p in [[0.187, 0.41], [0.444, 0.206], [0.397, 0.772], [0.693, 0.355], [0.311, 0.959]]], water=[[[0, 1], [0.352, 1], [0.281, 0.918], [0.17, 0.8], [0, 0.711]], [[1, 0.106], [1, 1], [0.451, 1], [0.681, 0.885], [0.795, 0.716], [0.871, 0.459]]]))


def draw_screenRoute(ax,d,i):
    schematic(ax)
    def city(q,region):
        left,right,low,high=region
        q.set_xlim(left,right);q.set_ylim(low,high);q.set_facecolor("#f6f4ed");q.set_xticks([]);q.set_yticks([])
        for ring in d.get("parks",[]):q.add_patch(patches.Polygon(ring,color="#c1e7c6",lw=0))
        for k,p in enumerate(d["streets"]+[d["before"],d["after"]]):
            q.plot(*np.array(p).T,color="#b5b5ba",lw=1.93,alpha=.79)
            q.plot(*np.array(p).T,color=PAPER if k%7 else "#ffe1ae",lw=1.01)
            if k%4==1:
                v=np.asarray(p)
                q.scatter(*v[::3].T,fc="#928bbc" if k%3 else "#eaa367",ec=PAPER,lw=.39,s=13,zorder=3)
        for u,v,text in d.get("districts",[]):q.text(u,v,text,fontsize=6.82,color="#86858d",clip_on=True)
        for ring in d.get("water",[]):q.add_patch(patches.Polygon(ring,fc="#a4d8ec",ec="#8cbed3",lw=.43,zorder=3.5))
        q.spines[:].set_visible(False)
    items=d["steps"]
    for j,s in enumerate(items):
        y=.946-.1715*j;h=.108 if j not in (0,5) else .127
        ax.add_patch(patches.Rectangle((.004,y-h/2),.16,h,ec="#555555",fc="#b0d9b5" if j==3 else "#d4d4d4",lw=.833))
        ax.text(.084,y,s,ha="center",va="center",fontsize=8.97)
        if j<len(items)-1:arrow(ax,(.084,y-h/2),(.084,y-.122),lw=1.06)
    z=d["zoom"];l,r,b,t=z
    a=ax.inset_axes([.181,.012,.397,.99]);city(a,d["extent"])
    a.add_patch(patches.Rectangle((l,b),r-l,t-b,ec=INK,lw=1.11,fc="none",zorder=4))
    a.spines[:].set_visible(True)
    routes=[np.asarray(d[k]) for k in ("before","after")]
    if not np.allclose(routes[0][[0,-1]],routes[1][[0,-1]]):raise ValueError("前后两张路径的起点和终点必须相同")
    a.text(.029,.955,"●   "+d["heading"],transform=a.transAxes,fontsize=8.21,bbox=dict(fc="#9dc2c8",ec="none",pad=3.19))
    for k,p in enumerate(routes):
        if any((p[:,0]<l)|(p[:,0]>r)|(p[:,1]<b)|(p[:,1]>t)):raise ValueError("放大范围没有覆盖完整路线")
        a.plot(*p.T,lw=1.34,color=["#4e54ee","#495657"][k],zorder=4)
        x=.621+k*.193
        ax.text(x+.084,.94,d["labels"][k],ha="center",fontsize=9.14)
        ax.add_patch(patches.FancyBboxPatch((x,.014),.167,.873,boxstyle="round,pad=.003,rounding_size=.031",ec=INK,lw=1.45,fc="#fafafa"))
        ax.plot([x+.055,x+.113],[.042]*2,lw=2.06,c=INK)
        ax.plot(x+.083,.851,"o",ms=4.46,c=INK)
        for j,c in enumerate([color(2),"#d73737"]):
            ax.plot(x+.017,.797-.063*j,marker="o",c=c,ms=4.2,mfc=PAPER,mew=1.28)
            ax.add_patch(patches.FancyBboxPatch((x+.036,.784-.063*j),.111,.024,boxstyle="round,pad=.002,rounding_size=.007",ec="#93969b",fc=PAPER,lw=.457))
        q=ax.inset_axes([x+.002,.108,.164,.588]);city(q,z)
        q.plot(*p.T,c=color(2),lw=2.12,zorder=4)
        for h,c in [(0,color(2)),(-1,"#d73737")]:
            q.scatter(*p[h],s=54,c=c,ec=PAPER,lw=.71,zorder=6)
            a.scatter(*p[h],s=37,c="#307328",ec=INK,lw=.55,zorder=6)
        if k==0:
            for v in (0,1):add_callout(a,(r,t if v else b),(q,(0,v)),False,INK,.69)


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
    'screenRoute': draw_screenRoute,
}
EXAMPLE = sample_detour
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
