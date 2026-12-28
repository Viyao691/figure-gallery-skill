"""N112 · 四类未来情景的分部门雷达图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-025-01898-3/figures/3

python N112.py --write-example demo.json
python N112.py --data demo.json --out result --format svg pdf png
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
ID = 'N112'
SEED = 112
PALETTE = ['#DA7844', '#64449F', '#2475BD', '#55A84F']
SIZE = (10.01, 6.99)
PANELS = [
    ('a', 'radarBook', (0.019, 0.057, 0.962, 0.926)),
]
MARKS = [[]]
DESIGN = {'font': 8.46}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_radarBook(rng):
    cells = []
    titles = ['Built environment', 'Travel and transport', 'Work and industry', 'Food and land use']
    tags = [['Insulation', 'Lighting', 'Demand', 'Floor area', 'Urbanization'], ['Car uptake', 'Active travel', 'Shared travel', 'Road traffic', 'Aviation'], ['Recycling', 'Efficiency', 'Reuse', 'Sharing', 'Manufacturing'], ['Restoration', 'Diet', 'Food supply', 'Materials', 'Food waste']]
    for j, title in enumerate(titles):
        cells.append(dict(ratios=rng.uniform(0.12, 1, (4, 5)), title=title, codes=[k + 5 * j for k in range(5)], rows=tags[j]))
    return dict(a=dict(cells=cells, key=['AT', 'MT', 'SL', 'SP']))


def black_symbol(ax,x,y,k,r):
    """等宽图标，表内和雷达端点共用相同编号。"""
    from matplotlib.transforms import Affine2D
    trans=Affine2D().scale(r).translate(x,y)+ax.transData
    def poly(pts,c=INK):ax.add_patch(patches.Polygon(pts,fc=c,ec="none",transform=trans))
    def circle(p,r,c=INK):ax.add_patch(patches.Circle(p,r,ec="none",fc=c,transform=trans))
    def bar(x,y,w,h,c=INK):poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c)
    def line(xx,yy,c=INK,width=1.29):ax.plot(xx,yy,lw=width,transform=trans,color=c)
    if k==0:
        poly([(-1,0),(0,.96),(1,0),(.78,0),(.78,-.8),(-.78,-.8),(-.78,0)]);bar(-.19,-.81,.38,.81,PAPER)
    elif k==1:
        circle((0,.26),.681);circle((0,.26),.45,PAPER);bar(-.39,-.71,.78,.51);bar(-.24,-1,.48,.18)
    elif k==2:bar(-.91,-.42,1.82,1.18);bar(-.74,-.29,1.47,.884,PAPER);bar(-1,-.85,2,.27)
    elif k==3:
        for j in range(4):bar(j*.55-.953,-.73,.31,[1.2,1.67,1.06,.79][j])
        line([-.98,.98],[.23,.23])
    elif k==4:
        for j in range(3):
            bar(j*.622-.96,-.89,.581,[1.2,1.89,1.57][j])
            for t in range(2):bar(j*.622-.819,-.55+.58*t,.14,.231,PAPER)
    elif k in (5,7):
        bar(-1,-.53,2,.9);bar(-.67,.28,1.33,.49);bar(-.51,.35,1,.29,PAPER)
        for p in [-.63,.63]:circle((p,-.594),.29)
        for p in [-.67,.27]:bar(p,-.196,.43,.17,PAPER)
        if k==7:bar(-.835,.79,1.67,.26)
    elif k==6:
        for p in [-.612,.612]:
            circle((p,-.383),.456);circle((p,-.383),.337,PAPER)
        line([-.62,-.12,.61,.21,-.62],[-.39,.25,-.39,.427,-.39],width=.89);circle((-.1,.76),.24)
    elif k==8:
        poly([(-.83,-1),(-.4,.967),(.37,.967),(.84,-1)])
        for v in [-.857,-.25,.357]:bar(-.084,v,.169,.374,PAPER)
    elif k==9:
        poly([(-.989,.024),(-.137,.189),(.292,.97),(.53,.97),(.31,.151),(.928,.107),(1,-.053),(.28,-.131),(.46,-.98),(.19,-.98),(-.14,-.2)])
    elif k==12:
        bar(-.77,-.86,1.54,1.78);circle((0,-.09),.554,PAPER);circle((0,-.1),.358);bar(-.51,.606,.778,.11,PAPER)
    elif k==13:
        for t in (0,120,240):
            a,b=orbit(t,.631);circle((a,b),.341);line([0,a],[0,b],width=.84)
    elif k==14:
        poly([(-1,-.83),(-1,.11),(-.53,.487),(-.53,.11),(-.077,.459),(-.077,.11),(.39,.435),(.39,.11),(.538,.11),(.59,.945),(.89,.945),(.99,-.83)])
        for j in range(4):bar(-.84+.45*j,-.466,.261,.26,PAPER)
    elif k==15:
        for x,y in [(-.547,-.186),(.43,.13)]:
            poly([(x-.454,y-.384),(x,y+.84),(x+.454,y-.384)]);bar(x-.063,y-.76,.131,.46)
    elif k==16:
        circle((0,-.16),.77);circle((0,-.16),.545,PAPER)
        for j in [-1,1]:poly([(0,-.18),(.414*j,.261),(.39*j,-.17),(.231*j,-.46)])
        line([0,.28],[.48,.91])
    elif k==17:
        poly([(-.91,.28),(.91,.28),(.42,-.674),(-.39,-.674)])
        for x in [-.48,0,.48]:circle((x,.39),.328)
    elif k==18:
        poly([(-.884,-.71),(-.724,.32),(-.116,.817),(.883,.933),(.77,-.081),(.227,-.666)])
        line([-.976,.61],[-.99,.592],PAPER,.92)
    elif k==19:bar(-.924,.495,1.848,.216);bar(-.307,.71,.614,.184);bar(-.732,-.817,1.464,1.18)
    elif k==10:
        for j in range(3):
            a=j*120+90;z=np.array([orbit(a+t,r) for t,r in [(0,.97),(60,.97),(58,.61),(0,.61)]])
            poly(z);poly([z[1],z[2],orbit(a+82,.865)])
    else:
        circle((0,0),.86);circle((0,0),.57,PAPER);circle((0,0),.25)
        for t in range(8):circle(orbit(t*45,.878),.19)


def draw_radarBook(ax,d,i):
    schematic(ax)
    for j,c in enumerate(d["cells"]):
        x=.5*(j%2);y=.5-.5*(j//2)
        ax.add_patch(patches.Rectangle((x,y),.5,.5,ec=INK,lw=.78,fc="none"))
        ax.text(x+.25,y+.465,c["title"],ha="center",fontsize=9.06)
        ax.plot([x,x+.5],[y+.43]*2,lw=.74,c=INK)
        a=ax.inset_axes([x+.011,y+.008,.283,.409]);radial_frame(a,1.451)
        t=90-72*np.arange(6);co=np.array(orbit(t,1))
        for v in [.25,.5,.75,1]:a.plot(*(co*v),lw=.53,color="#bdbec2")
        ratio=np.asarray(c["ratios"])
        if ratio.shape!=(len(d["key"]),5) or np.any((ratio<0)|(ratio>1)):raise ValueError("雷达表须为五轴归一化指标")
        for k,series in enumerate(ratio):
            a.plot(*(co*np.r_[series,series[0]]),lw=1.17,color=color(k))
        for k,code in enumerate(c["codes"]):
            a.plot([0,co[0,k]],[0,co[1,k]],lw=.51,c=GRID,zorder=1)
            black_symbol(a,*orbit(t[k],1.24),code,.128)
            ty=y+.387-.086*k
            if k:ax.plot([x+.303,x+.5],[ty+.043]*2,lw=.67,c=INK)
            a1=ax.inset_axes([x+.308,ty-.039,.048,.073]);radial_frame(a1,1.53)
            black_symbol(a1,0,0,code,.98)
            ax.text(x+.43,ty,c["rows"][k],ha="center",va="center",fontsize=7.16)
        for u in [.303,.359]:ax.plot([x+u]*2,[y,y+.43],lw=.73,c=INK)
    for k,name in enumerate(d["key"]):
        x=.018+k*.091
        ax.plot([x,x+.039],[-.024]*2,lw=1.31,c=color(k),clip_on=False)
        ax.text(x+.044,-.026,name,ha="left",va="center",fontsize=7.24)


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
    'radarBook': draw_radarBook,
}
EXAMPLE = sample_radarBook
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
