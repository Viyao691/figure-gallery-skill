"""N209 · 多条发展路径的边界对读
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-08928-w/figures/3

python N209.py --write-example demo.json
python N209.py --data demo.json --out result --format svg pdf png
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
ID = 'N209'
SEED = 209
PALETTE = ['#F07204', '#86A851', '#00AEEF', '#B6036C']
SIZE = (11.27, 8.51)
PANELS = [
    ('a', 'sectorLimits', (0.009, 0.55, 0.312, 0.421)),
    ('b', 'sectorLimits', (0.343, 0.55, 0.315, 0.421)),
    ('c', 'sectorLimits', (0.676, 0.55, 0.312, 0.421)),
    ('d', 'limitsKey', (0.024, 0.082, 0.277, 0.33)),
    ('e', 'sectorLimits', (0.343, 0.071, 0.315, 0.421)),
    ('f', 'sectorLimits', (0.676, 0.071, 0.312, 0.421)),
]
MARKS = [[0.011, 0.988], [0.342, 0.988], [0.676, 0.988], [], [0.342, 0.51], [0.676, 0.51]]
DESIGN = {'font': 6.88}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def sample_limitsSuite(rng):
    labels = ['Climate\nchange', 'Ozone', 'Aerosols', 'Ocean\nacidification', 'Nitrogen', 'Phosphorus', 'Fresh\nwater', 'Land use', 'Biosphere\nintegrity']
    nameset = {'N207': ['1970', '2015', 'Scenario I, 2100', 'Scenario II, 2100'], 'N208': [''], 'N209': ['A, 2030', 'A, 2050', 'A, 2100', 'B, 2050', 'B, 2100']}[ID]
    scale = [0.57, 0.87, 1.31, 0.968] if ID == 'N207' else [1.28] if ID == 'N208' else [1.01, 1.21, 1.49, 0.924, 0.74]
    colorset = ['#030303', '#8e8e8e', '#666666'] if ID == 'N208' else ['#af0564', '#049cd7', '#72399b', '#444444']
    styles = ['-', '-', '--'] if ID == 'N208' else ['-', '-', '-', '--']
    compare = [] if ID == 'N207' else [dict(label='Reference ' + str(j + 1), color=c, style=styles[j]) for j, c in enumerate(colorset)]
    doc = {}
    k = 0
    for key, kind, rect in PANELS:
        if kind == 'limitsKey':
            doc[key] = dict(captions=['Below threshold', 'Within uncertainty band', 'Beyond the band'], compare=compare)
            continue
        level = np.array([1.82, 0.79, 0.74, 1.52, 2.42, 1.89, 1.13, 1.23, 2.47]) * scale[k]
        if ID == 'N209' and k == 2:
            level[0] = 3.6
        if ID == 'N208':
            level[[0, 4, 5, 8]] = [3.11, 3.24, 2.19, 2.69]
        doc[key] = dict(labels=labels, caption=nameset[k], values=level, safe=1, warning=1.82, maximum={'N208': 3.37, 'N207': 3.31, 'N209': 3.72}[ID], compare=[dict(meta, values=level * rng.uniform(0.38, 1, len(level))) for meta in compare])
        k += 1
    return doc


def draw_sectorLimits(ax,d,i):
    small=ID=="N209";radial_frame(ax,1.321,1.136)
    limit=d["maximum"];lo=d["safe"];mid=d["warning"]
    n=len(d['labels']);step=360/n
    if not 0<lo<mid<limit:raise ValueError("两道界限应在显示范围内并按顺序提供")
    tones=["#86a750","#ffb900","#f67300"]
    for r in [.25,.5,.75,1.]:
        ax.add_patch(patches.Circle((0,0),r,fc="#f7f7f7" if r==.25 else "none",ec="#d2d2d2",lw=.54))
    if len(d["values"])!=n or any(len(c["values"])!=n for c in d.get("compare",[])):raise ValueError("每个比较组需含全部指标")
    for j,(name,v) in enumerate(zip(d['labels'],d["values"])):
        if v<0 or v>limit:raise ValueError("超出标尺，请修改全图上限")
        a=90+step*.5-j*step+23
        stop=a-step
        for k,(b,t) in enumerate([(0,lo),(lo,mid),(mid,limit)]):
            r=min(t,v)/limit
            if v>b:ax.add_patch(patches.Wedge((0,0),r,stop,a,width=r-b/limit,fc=tones[k],ec="none"))
        for row in d.get("compare",[]):
            r=row["values"][j]/limit
            if not 0<=r<=1:raise ValueError("对照超出范围")
            ax.add_patch(patches.Arc((0,0),r*2,r*2,theta1=stop,theta2=a,lw=1.99 if not small else 1.32,
                         color=row["color"],ls=row['style'],zorder=4))
        for val,c in [(lo,"#49502c"),(mid,"#a47819")]:
            ax.add_patch(patches.Arc((0,0),2*val/limit,2*val/limit,theta1=stop,theta2=a,lw=.68,
                         color=c,ls=":" if val==mid else "-",zorder=3))
        x,y=orbit(a,1.07);ax.plot([0,x],[0,y],lw=2.55 if ID=="N208" else 1.38,c=INK)
        peripheral_label(ax,a-step*.5,.985,name,DESIGN["font"]*1.115)
    ax.text(-1.235,1.113,d["caption"],fontsize=DESIGN["font"]+.72)


def draw_limitsKey(ax,d,i):
    schematic(ax)
    ax.add_patch(patches.Rectangle((.005,.015),.99,.97,fc="#f4f4f4",ec="none"))
    for j,name in enumerate(d["captions"]):
        x=.046+.329*j if ID=="N207" else .046
        y=.453 if ID=="N207" else .77-j*(.304 if ID=="N208" else .107)
        s=9.63 if ID=="N208" else 7.82
        ax.plot(x,y,"s",ms=s,mec="none",mfc=["#86a750","#ffb900","#f67300"][j])
        ax.text(x+(.026 if ID=="N207" else .046),y,name,va="center",fontsize=s)
    for j,r in enumerate(d["compare"]):
        x,y=(.73,.77-j*.304) if ID=="N208" else (.031,.429-.111*j)
        ax.plot([x,x+.081],[y,y],lw=1.73,c=r["color"],ls=r["style"])
        ax.text(x+.099,y,r["label"],va="center",fontsize=9.61 if ID=="N208" else 7.94)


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
    'limitsKey': draw_limitsKey,
    'sectorLimits': draw_sectorLimits,
}
EXAMPLE = sample_limitsSuite
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
