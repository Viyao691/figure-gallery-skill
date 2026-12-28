"""N276 · 电池结构与性能的跨尺度验证
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-74015-x/figures/2

python N276.py --write-example demo.json
python N276.py --data demo.json --out result --format svg pdf png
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
ID = 'N276'
SEED = 276
PALETTE = ['#ff1313', '#1515fe', '#141414', '#cd2294', '#80c9ec', '#aed59f']
SIZE = (11.82, 9.56)
PANELS = [
    ('a', 'shells', (0.023, 0.729, 0.306, 0.247)),
    ('b', 'cellSection', (0.376, 0.719, 0.279, 0.255)),
    ('c', 'potentialSteps', (0.741, 0.737, 0.239, 0.224)),
    ('d', 'potentialGroups', (0.081, 0.403, 0.237, 0.229)),
    ('e', 'potentialFit', (0.413, 0.403, 0.235, 0.229)),
    ('f', 'potentialFit', (0.741, 0.403, 0.239, 0.229)),
    ('g', 'cycleTrace', (0.081, 0.088, 0.565, 0.222)),
    ('h', 'voltageTurn', (0.741, 0.088, 0.239, 0.222)),
]
MARKS = [[0.008, 0.995], [0.347, 0.994], [0.692, 0.991], [0.012, 0.673], [0.345, 0.673], [0.69, 0.673], [0.012, 0.347], [0.699, 0.347]]
DESIGN = {'letter': 14.46, 'font': 8.76}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def gloss_ball(ax,x,y,r,tone,detail=13):
    for j in range(detail):
        a=j/detail
        ax.add_patch(patches.Circle((x-a*r*.31,y+a*r*.428),r*(1-.871*a),
                fc=blend(tone,PAPER,.78*a**1.84),ec=blend(tone,INK,.37) if not j else "none",lw=.357))


def draw_shells(ax,d,i):
    schematic(ax);ax.set_aspect("equal",adjustable="box");ax.set(xlim=(-1.12,1.64),ylim=(-1.02,1.02))
    for k,a in enumerate(d["layers"][::-1]):
        r=a["radius"];tone=a["tint"]
        gloss_ball(ax,0,0,r,blend(tone,PAPER,.526),21)
        for j,t in enumerate(a["angles"]):
            theta=np.deg2rad(t)
            u,v=np.cos(theta),np.sin(theta);x,y=a["offset"]*u,a["offset"]*v
            if k==2:ax.plot([0,x],[0,y],color="#6b6c83",lw=1.57,zorder=.99)
            if j%3!=2:
                gloss_ball(ax,x,y,.044,"#f42d24")
                for p in [-.99,.99]:
                    x1=x+.094*np.cos(theta+p);y1=y+.094*np.sin(theta+p)
                    ax.plot([x,x1],[y,y1],lw=.96,c="#ec2829")
                    gloss_ball(ax,x1,y1,.029,PAPER,4)
            else:gloss_ball(ax,x,y,.041,"#7af837")
    gloss_ball(ax,0,0,.095,"#4a4448",19)
    for k,(item,x,y) in enumerate(zip(d["layers"],[.991,1.277,1.156],[.817,.254,-.709])):
        tone=blend(item["tint"],INK,.301)
        t=[.84,.22,-.611][k]
        r=item["radius"]
        ax.annotate(item["label"],(.88*r*np.cos(t),.88*r*np.sin(t)),xytext=(x,y),color=INK,
                     va="center",ha="center",fontsize=7.84,bbox=dict(boxstyle="round,pad=.49",ec=tone,fc=PAPER,lw=.92),
                     arrowprops=dict(arrowstyle="->",color=tone,lw=.843),zorder=5)


def gloss_tube(ax,x,y,w,h,tone,ratio=.217):
    e=h*ratio
    ax.add_patch(patches.Ellipse((x,y),e,h,fc=blend(tone,PAPER,.192),ec="#697786",lw=.45))
    for j in range(42):
        z=j/42
        ax.add_patch(patches.Rectangle((x+w*z,y-h/2),w/41.73,h,lw=0,fc=blend(tone,PAPER,.612*np.sin(z*np.pi)**2)))
    ax.add_patch(patches.Ellipse((x+w,y),e,h,fc=blend(tone,INK,.141),ec="#697786",lw=.471))
    for z in [-.5,.5]:ax.plot([x,x+w],[y+z*h]*2,c="#697786",lw=.45,zorder=.99)


def draw_cellSection(ax,d,i):
    schematic(ax)
    for j in range(22):
        ax.add_patch(patches.Rectangle((.342,.423+j*.0117),.31,.0121,fc=blend(color(4),PAPER,j/22),lw=0))
    for w,lo,hi,c in [(.033,.638,.912,"#bfc9ce"),(.012,.919,.975,"#fda32b"),(.018,.601,.723,"#b5d584")]:
        ax.add_patch(patches.Rectangle((.5-w/2,lo),w,hi-lo,ec=c,fc=blend(c,PAPER,.71),lw=.517))
    for layer in d["layers"]:gloss_tube(ax,*layer)
    for x,y,c in [(0,.016,0),(.666,.016,1),(.575,.741,2)]:ax.text(x,y,d["labels"][c],fontsize=8.13)
    for x in [.38,.628]:ax.text(x,.293,d["marker"],weight="bold",fontsize=10,ha="center")


def sample_cellReadings(rng):
    layers = [dict(radius=r, offset=r - 0.111, tint=c, label=['Inner', 'Middle', 'Outer'][j] + '\nregion', angles=np.linspace(0, 360, n, endpoint=False) + 4) for j, (r, c, n) in enumerate([(0.391, '#62b6ec', 5), (0.681, '#fbcb3f', 5), (0.98, '#9fcf80', 8)])]
    parts = [[0.05, 0.31, 0.9, 0.135, '#c4c4c6'], [0.177, 0.311, 0.61, 0.337, '#6dc9f3'], [0.28, 0.313, 0.45, 0.311, '#8fbe80'], [0.446, 0.321, 0.123, 0.19, '#272831'], [0.475, 0.321, 0.064, 0.19, '#aaa8a7']]
    rate = 1
    n = 306
    x = np.arange(1, n + 1)
    p = np.linspace(0, 1.49, 170)

    def curve(start, col):
        a = np.linspace(start, 30 + start, 6)
        return dict(x=a, y=-0.563 + (0.119 + col * 0.019) * (1 - np.exp(-(a - start + 2) * rate / 7.2)) + rng.normal(0, 0.0046, len(a)))

    def fit(z, labels):
        return dict(series=[curve(start, k) for k, start in enumerate(z)], labels=labels, xlabel='Concentration (a.u.)', ylabel='Potential (V)')
    potential = 'Potential (V)'
    return dict(a=dict(layers=layers), b=dict(layers=parts, marker='M', labels=['Working contact', 'Counter contact', 'Reference\ncontact']), c=dict(time=[0, 3, 6, 9, 12], levels=[-0.82, -0.66, -0.82, -0.66], xlabel='Time (h)', ylabel=potential), d=dict(x=names(5), y=rng.normal(-0.76, 0.019, 5), xlabel='Species', ylabel=potential), e=fit([0, 0, 0], ['Group A', 'Group B', 'Group C']), f=fit([24, 0], ['Group A', 'Group B']), g=dict(series=[dict(x=x, y=99.76 - 0.8 * np.exp(-x / 3.3) + rng.normal(0, 0.052, n)), dict(x=x[:n // 2], y=99.74 - 0.91 * np.exp(-x[:n // 2] / 5.6) + rng.normal(0, 0.091, n // 2))], xlabel='Cycle number', ylabel='Efficiency (%)', labels=['Mix 1', 'Mix 2']), h=dict(x=p, signals=[0.023 * np.exp((p - 1.37) * 6), 0.0129 * np.exp((p - 1.07) * 6)], xlabel=potential, ylabel='Current (mA)', level=0.031, labels=['Mix 1', 'Mix 2']))


def draw_potentialSteps(ax,d,i):
    x=vector(d["time"]);y=vector(d["levels"])
    if len(x)!=len(y)+1:raise ValueError("给出每一段的起点和最后一段的终点")
    avg=np.average(y,weights=np.diff(x))
    ax.stairs(y,x,baseline=None,lw=1.28,color=INK)
    ax.axhline(avg,color=color(0),lw=1,ls="--",xmax=.513)
    ax.set(xlim=(x[0],x[-1]),ylim=tight_limits(y,1.69),xticks=[],yticks=[])
    ax.spines[:].set_visible(True)
    ax.text(.06,.132,"Time mean   %.3f"%avg,color=color(0),transform=ax.transAxes,fontsize=9.16)
    for j,v in enumerate(y[:2]):ax.text((x[j]+x[j+1])/2,v+.182*np.ptp(y),f"{v:g}",ha="center",fontsize=8.58)
    axis_names(ax,d,9.34)


def draw_potentialGroups(ax,d,i):
    y=vector(d["y"]);x=np.arange(len(y));m=y.mean()
    ax.scatter(x,y,c=[[color(2),color(0),color(3),color(1),"#7ea62d"][j%5] for j in x],s=24,ec=INK,lw=.34)
    ax.axhline(m,c=color(3),ls=":",lw=1.12)
    for j,v in enumerate(y):ax.annotate("%.2f"%v,(j,v),xytext=(0,9 if v>=m else -13),textcoords="offset points",ha="center",fontsize=7.46)
    ax.text(.525,.141,"Mean   %.3f"%m,color=color(3),fontsize=9,transform=ax.transAxes)
    ax.set(ylim=tight_limits(y,2.32),xlim=[-.63,len(x)-.38]);ax.set_xticks(x,d["x"])
    ax.spines[:].set_visible(True);axis_names(ax,d,9.47)


def draw_potentialFit(ax,d,i):
    for j,item in enumerate(d["series"]):
        x,y=paired(item)
        ax.plot(x,y,":o",c=color(j),lw=.943,label=d["labels"][j],ms=3.7,mec=INK,mew=.314)
        ax.annotate("%.3f"%y[-1],(x[-1],y[-1]),xytext=(5,0),textcoords="offset points",fontsize=7.58,color=color(j),va="center")
    ax.margins(.204,.203);ax.spines[:].set_visible(True)
    ax.legend(fontsize=7.09,loc="lower right",labelspacing=.191,handletextpad=.352)
    axis_names(ax,d,9.43)


def draw_cycleTrace(ax,d,i):
    for j,line in enumerate(d["series"]):
        x,y=paired(line)
        ax.scatter(x,y,c=color(j),marker="s",lw=0,s=10,label=d["labels"][j]+"   mean = %.2f%%"%y.mean(),alpha=.906)
    ax.margins(.013,.23);ax.legend(loc="lower center",fontsize=8.08,labelcolor="linecolor",markerscale=1.39)
    ax.spines[:].set_visible(True);axis_names(ax,d,9.21)


def draw_voltageTurn(ax,d,i):
    x=vector(d["x"])
    for j,item in enumerate(d["signals"]):
        y=vector(item);ax.plot(x,y,lw=1.162,color=color(j),label=d["labels"][j])
    ix=np.flatnonzero(y>=d["level"])
    if ix.size:
        k=ix[0]
        ax.annotate("> %.3g at %.2f"%(d["level"],x[k]),(x[k],y[k]),xytext=(.48,.502),textcoords="axes fraction",ha="center",
                 fontsize=8.58,color=color(j),arrowprops=dict(arrowstyle="->",color=color(j),lw=.836))
    ax.margins(.019,.381);ax.legend(loc="lower left",fontsize=7.17)
    ax.spines[:].set_visible(True);axis_names(ax,d,9.36)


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


DRAW = {
    'cellSection': draw_cellSection,
    'cycleTrace': draw_cycleTrace,
    'potentialFit': draw_potentialFit,
    'potentialGroups': draw_potentialGroups,
    'potentialSteps': draw_potentialSteps,
    'shells': draw_shells,
    'voltageTurn': draw_voltageTurn,
}
EXAMPLE = sample_cellReadings
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
