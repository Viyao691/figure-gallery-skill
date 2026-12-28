"""N111 · 净零能源情景的五步图解
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-025-01898-3/figures/1

python N111.py --write-example demo.json
python N111.py --data demo.json --out result --format svg pdf png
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
ID = 'N111'
SEED = 111
PALETTE = ['#135e80', '#074460', '#b6d8db', '#645a72']
SIZE = (12.52, 6.27)
PANELS = [
    ('a', 'scenarioSteps', (0.01, 0.052, 0.98, 0.918)),
]
MARKS = [[]]
DESIGN = {'font': 8.29}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def sample_scenarioSteps(rng):
    keys = 'PESTLE'
    evidence = [list(x) for x in zip(keys, ['Cost', 'Use', 'Access', 'Skills', 'Safety', 'Air'], rng.integers(2, 96, 6))]
    return dict(a=dict(evidence=evidence, topics=list(keys), scenarios=['?', '?', '?', '?'], steps=['Which factors\naffect demand?', 'Which effects are\nmost uncertain?', 'How might drivers\ncombine?', 'What changes\nfor operations?', 'How do users\nrespond?'], captions=['Evidence\ncollection', 'Driver\nmapping', 'Scenario\nworkshop', 'Energy\nmodelling', 'Public\ndialogue'], drivers=['Impact', 'Uncertainty', 'Driver one', 'Driver two'], charts=rng.random((5, 9))))


def step_ribbon(ax,x,y,w,h,tone,label,fs=8.02):
    v=min(w*.171,h*.415)
    ax.add_patch(patches.Polygon([(x,y),(x+w-v,y),(x+w,y+h*.5),(x+w-v,y+h),(x,y+h),(x+v,y+h*.5)],
                 ec=blend(tone,INK,.32),fc=tone,lw=.946))
    ax.text(x+w*.501,y+h*.503,label,c=PAPER,ha="center",va="center",fontsize=fs,linespacing=1.31)


def workshop_icon(ax,kind,tone="#101010"):
    """线描图标。四周留出 5% 供对齐与连接。"""
    schematic(ax)
    ax.set_aspect("equal")
    def person(u,v,r):
        ax.add_patch(patches.Circle((u,v+r*.49),r*.248,fc=tone,lw=0))
        ax.add_patch(patches.FancyBboxPatch((u-r*.418,v-r*.306),r*.836,r*.507,boxstyle="round,pad=0.004,rounding_size=.047",
                                            fc=tone,lw=0))
        ax.add_patch(patches.Ellipse((u,v+r*.502),.312*r,.337*r,fc=PAPER,lw=0))
    if kind=="team":
        for x,y in [(.257,.29),(.748,.29),(.5,.695)]:person(x,y,.379)
        ax.plot([.248,.5,.75,.248],[.29,.707,.29,.29],lw=1.42,c=tone,zorder=0)
    elif kind=="talk":
        for k in range(2):
            a=.084+k*.24;b=.452-k*.184
            ax.add_patch(patches.Polygon([(a,b),(a+.247,b),(a+.36,b-.141),(a+.364,b),(a+.559,b),(a+.559,b+.378),(a,b+.378)],
                         ec=tone,fc=PAPER,lw=1.21))
    elif kind=="model":
        person(.5,.419,.752)
        ax.add_patch(patches.Rectangle((.187,.112),.626,.364,fc=tone,ec=PAPER,lw=1.21))
        ax.plot([.106,.904],[.083]*2,c=tone,lw=2.07)
        ax.text(.5,.281,"< / >",ha="center",va="center",color=PAPER,fontsize=8.73)
    elif kind=="laptop":
        ax.add_patch(patches.Rectangle((.1,.24),.8,.559,ec=tone,fc=PAPER,lw=1.38))
        ax.add_patch(patches.Rectangle((.153,.29),.694,.453,ec=tone,fc=PAPER,lw=.97))
        ax.plot([.031,.969],[.166]*2,c=tone,lw=2.02)
        for w in [.325,.161]:ax.add_patch(patches.Ellipse((.5,.53),w,.315,lw=.998,ec=tone,fc="none"))
        ax.plot([.342,.658],[.53]*2,color=tone,lw=.824)
    elif kind=="search":
        ax.add_patch(patches.Circle((.41,.577),.303,ec=tone,fc=PAPER,lw=2.596))
        ax.plot([.623,.879],[.361,.105],color=tone,lw=2.79)
        ax.plot([.232,.338,.44,.47,.595],[.53,.633,.451,.686,.535],c=tone,lw=1.04)
    elif kind=="optics":
        for a in [.251,.749]:
            ax.add_patch(patches.Polygon([(a-.191,.207),(a-.126,.776),(a+.126,.776),(a+.191,.207)],fc=tone))
            ax.add_patch(patches.Rectangle((a-.094,.785),.188,.117,fc=tone,lw=0))
        ax.plot([.336,.667],[.531]*2,c=tone,lw=2.36)
    else:raise ValueError("未指定研讨图标")


def draw_scenarioSteps(ax,d,i):
    schematic(ax);blue="#135d7e"
    for j,(question,caption) in enumerate(zip(d["steps"],d["captions"])):
        step_ribbon(ax,.196*j,.826,.213,.173,blue,question,9.08)
        ax.text(.096+.2*j,.018,caption,ha="center",va="center",fontsize=8.64)
    for j,icon in enumerate(["optics","talk","search"]):
        workshop_icon(ax.inset_axes([.014+j*.059,.638,.049,.126]),icon)
    for j,row in enumerate(d["evidence"]):
        x=.012;y=.532-j*.071
        for k,(w,value) in enumerate(zip([.029,.067,.058],row)):
            ax.add_patch(patches.Rectangle((x,y),w,.071,fc=PAPER,ec=INK,lw=.843))
            ax.text(x+w/2,y+.0355,str(value),fontsize=7.46,va="center",ha="center")
            x+=w
    for j,label in enumerate(d["topics"]):
        x=.201+.044*(j%3)+.046*(j//3);y=.693-.093*(j//3)
        for p in [0,.003,.006]:
            ax.add_patch(patches.Rectangle((x+p,y-p*2),.032,.069,ec=INK,fc=PAPER,lw=.753))
        ax.text(x+.022,y+.023,label,fontsize=7.91,ha="center",va="center")
    for j,(x,y,c) in enumerate([(.261,.316,blue),(.488,.498,blue)]):
        arrow(ax,(x-.091,y),(x+.108,y),c,1.06)
        arrow(ax,(x,y-.222),(x,y+.206),c,1.06)
        rect_text(ax,x-.091,y-.028,.092,.056,blue,d["drivers"][2*j],7.29,PAPER)
        ax.add_patch(patches.Rectangle((x-.014,y-.221),.028,.21,fc=blue))
        ax.text(x,y-.12,d["drivers"][2*j+1],ha="center",va="center",fontsize=7.47,rotation=90,color=PAPER)
    rect_text(ax,.273,.373,.094,.092,"#acbfd2","Selected\ndrivers",7.31)
    for j,c in enumerate(["#f0c9ee","#dceaf7","#c0f1c4","#f9e1d6"]):
        x=.401+.105*(j%2);y=.539-.243*(j//2)
        rect_text(ax,x,y,.071,.136,c,d["scenarios"][j],9.56)
    workshop_icon(ax.inset_axes([.611,.514,.092,.159]),"laptop")
    workshop_icon(ax.inset_axes([.609,.253,.098,.214]),"model")
    for j,data in enumerate(d["charts"]):
        sub=subpanel(ax,[.724,.676-j*.118,.044,.088])
        sub.set_xticks([]);sub.set_yticks([])
        if j==0:sub.bar(range(len(data)),data,fc=PAPER,ec=INK,lw=.84)
        elif j<4:sub.plot(data if j==1 else np.cumsum(data),color=INK,lw=1.01)
        else:sub.scatter(range(len(data)),data,c=INK,s=4.14)
        for k in range(2):
            workshop_icon(ax.inset_axes([.817+.078*k,.651-.117*j,.065,.12]),"talk" if (k+j)%2 else "team")


def rect_text(ax,x,y,w,h,tone,text,fs=6.46,c=INK,left=False,bold=False):
    ax.add_patch(patches.Rectangle((x,y),w,h,fc=tone,ec=PAPER,lw=.453))
    ax.text(x+(.007 if left else w*.5),y+.492*h,text,ha="left" if left else "center",va="center",
            color=c,fontsize=fs,weight="bold" if bold else "normal")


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'scenarioSteps': draw_scenarioSteps,
}
EXAMPLE = sample_scenarioSteps
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
