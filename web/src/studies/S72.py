"""S72 · 沉积剖面与示踪预测
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC9159699/figure/F1/

python S72.py --write-example demo.json
python S72.py --data demo.json --out result --format svg pdf png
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
ID = 'S72'
SEED = 1072
PALETTE = ['#9A8A68', '#CA4678', '#E5D5B4', '#6700A9']
SIZE = (11.11, 3.58)
PANELS = [
    ('a', 'pairedFault', (0.023, 0.099, 0.961, 0.772)),
]
MARKS = [[]]
DESIGN = {'font': 9.52}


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


def sample_strata(rng):
    x = np.linspace(0, 1, 191)
    base = 0.361 + 0.071 * x + 0.394 / (1 + np.exp(-17 * (x - 0.547)))
    depth = 0.089 + 0.024 * np.sin(6 * x) + 0.217 * np.exp(-((x - 0.506) / 0.18) ** 2)
    return dict(a=dict(x=x, surface=base, depth=depth, fault=0.517, trace=rng.uniform(0.044, 0.932, 28), signal=[1, 0.65, 0.29, 0.09, 0], names=['Geological section', 'Intensity prediction'], labels=['Cover', 'Sediment', 'Rock', 'Buried soil', 'Eroded surface'], scale='Index'))


def draw_pairedFault(ax,d,i):
    from matplotlib.cm import ScalarMappable
    schematic(ax)
    x=vector(d["x"]);y=vector(d["surface"]);h=vector(d["depth"])
    if len(x)!=len(y) or len(x)!=len(h) or any(h<0) or np.any(np.diff(x)<=0):raise ValueError("地层剖面须有一致的横坐标和非负厚度")
    s=(x-x.min())/np.ptp(x);offset=d["fault"];px=offset-.067
    floor=np.minimum(y-.037,y-h)
    for j,name in enumerate(d["names"]):
        q=ax.inset_axes([.009+.533*j,.014,.458,.96]);q.set_xticks([]);q.set_yticks([])
        q.set_xlim(0,1);q.set_ylim(0,y.max()+.043)
        q.fill_between(s,0,y,fc="#e8e8e8",ec=INK,lw=.612)
        q.plot([px,offset,offset+.07],[0,.276,np.interp(offset+.07,s,y)],c="#da3335",lw=1.53)
        if not j:
            for k,c in enumerate(["#b5b5b5","#e7d7ac","#aa926e","#786a50"]):
                z=floor+(y-floor)*k/4;sel=(abs(s-offset)<.208) if k else np.ones_like(s,bool)
                q.fill_between(s,z,z+(y-floor)/4,where=sel,fc=c,ec="#503e33",lw=.574)
            for k,v in enumerate(d["trace"]):
                u=offset-.168+.29*v;z=np.interp(u,s,floor)+(.21+.59*(k%7)/7)*np.interp(u,s,h)
                q.add_patch(patches.Ellipse((u,z),.024,.019,angle=k*21,fc="#dbc8a0",ec="#745d48",lw=.43))
            q.text(.11,.116,d["labels"][1],fontsize=9.32)
            q.text(.781,.136,d["labels"][2],fontsize=9.48)
            q.text(.797,.769,d["labels"][0],fontsize=9.47)
            q.annotate(d["labels"][3],(.24,np.interp(.24,s,floor)+.02),(.11,.227),fontsize=8.58,
                    arrowprops=dict(arrowstyle="-",lw=.716))
            q.annotate(d["labels"][4],(.414,np.interp(.414,s,y)-.022),(.074,.664),fontsize=8.58,
                    arrowprops=dict(arrowstyle="-",lw=.716))
        else:
            cm=colors.LinearSegmentedColormap.from_list("glow",["#1b0448","#5e00bd","#ce345d","#ff9c17","#fdf736"])
            signal=vector(d["signal"],minimum=2)
            if min(signal)<0 or max(signal)>1:raise ValueError("色标要求归一化信号")
            for k in range(36):
                f=k/36
                intensity=np.interp(f,np.linspace(0,1,len(signal)),signal)
                q.fill_between(s,floor+(y-floor)*f,floor+(y-floor)*min(f+.031,1),fc=cm(intensity),lw=0)
            for f in [.28,.67,.86]:
                q.plot(s,floor+(y-floor)*f,lw=.381,c="#512830")
            q.plot([px,offset,offset+.07],[0,.276,np.interp(offset+.07,s,y)],c="#cd3428",lw=1.04,zorder=4)
            q.text(.055,.106,"Depth-dependent signal",fontsize=8.42)
            q.annotate("Change at surface",(.415,np.interp(.415,s,y)),(.082,.713),fontsize=8.95,
                       arrowprops=dict(arrowstyle="-",lw=.66))
            q.text(.765,.31,"Modelled\nlayer",fontsize=8.92,ha="center")
            cb=inset_bar(q,ScalarMappable(colors.Normalize(0,1),cm),[.919,.071,.032,.612],6.71,"vertical",[0,1])
            cb.ax.set_title(d["scale"],fontsize=7.48)
        q.plot(s,y,c=INK,lw=1.32)
        q.spines[["top","left","right"]].set_visible(False)
        ax.text(.009+j*.533,1.021,chr(65+j)+"    "+name,weight="bold",fontsize=11.39)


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'pairedFault': draw_pairedFault,
}
EXAMPLE = sample_strata
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
