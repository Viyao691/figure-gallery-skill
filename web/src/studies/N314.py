"""N314 · 耦合谐振器中的信号传递
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41377-024-01577-0/figures/1

python N314.py --write-example demo.json
python N314.py --data demo.json --out result --format svg pdf png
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
ID = 'N314'
SEED = 314
PALETTE = ['#F9D3D3', '#AAB6C5', '#3757A7', '#68BC67']
SIZE = (12.453, 6.208)
PANELS = [
    ('a', 'phaseRings', (0.013, 0.039, 0.975, 0.944)),
]
MARKS = [[]]
DESIGN = {}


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


def plate_rect(ax,box,label="",fc=PAPER,ec=INK,fs=8.23,lw=.71,r=.0,tc=INK,bold=False,z=2,rotation=0,pattern="-"):
    x,y,w,h=box
    style=dict(fc=fc,ec=ec,lw=lw,zorder=z,ls=pattern)
    if r<0:a=patches.Ellipse((x+w/2,y+h/2),w,h,**style)
    elif r==0:a=patches.Rectangle((x,y),w,h,**style)
    else:a=patches.FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",**style)
    ax.add_patch(a)
    if label:
        ax.text(x+.5*w,y+.5*h,label,fontsize=fs,color=tc,ha="center",va="center",rotation=rotation,
                weight="bold" if bold else "normal",zorder=z+.4,linespacing=1.16)
    return a


def wire(ax,pts,c=INK,lw=.851,head=6.53,ls="-",z=3,bend=0,alpha=1):
    v=np.asarray(pts,float)
    if len(v)>2 or not head:
        ax.plot(*(v[:-1] if head else v).T,color=c,lw=lw,ls=ls,zorder=z,alpha=alpha)
    if head:
        ax.add_patch(patches.FancyArrowPatch(v[-2],v[-1],connectionstyle=f"arc3,rad={bend}",arrowstyle="-|>",
                    mutation_scale=head,shrinkA=.0,shrinkB=.413,color=c,lw=lw,zorder=z,ls=ls,alpha=alpha))


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def drawing_board(ax,w,h):
    """制图坐标以左下为原点。矢量图元共享等比例坐标，字号另用点指定。"""
    schematic(ax)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.set_aspect("equal",adjustable="box")


def sample_phaseRings(rng):
    return dict(a=dict(pulses=[[0.9, 1.75, 3.76, 5.62], [0.136, 1.41, 3.225]], amplitude=[1, 0.875, 0.733], cycles=162, labels=['Signal', 'Pump', 'Idler', 'Input', 'Output', 'Aux', 'Main'], turn=0.107))


def ellipse_carrier(ax,x,y,a,b,phase,gain,tone,cycles=None):
    t=np.linspace(0,2*np.pi,3491)
    xx=x+a*np.cos(t);yy=y+b*np.sin(t)
    if cycles:
        h=gain*np.sin(cycles*t)
    else:
        width=9.73/a
        dist=np.min([abs((t-v+np.pi)%(2*np.pi)-np.pi) for v in phase],axis=0)
        h=gain*np.exp(-2.241*(dist/width)**2)
    ax.plot(xx,yy,c=tone,lw=.513,zorder=2.021)
    if cycles:
        ax.plot(xx,yy+h,c=tone,lw=.561,zorder=2.035)
    else:
        for s in [-1,-.566,.566,1]:
            wire(ax,np.column_stack([xx,yy+s*h]),tone,.541,0,z=2.079)
        for v in phase:
            pts=np.arange(-.993,1,.221);r=x+a*np.cos(v);u=y+b*np.sin(v)
            for t in pts:
                wire(ax,[(r+t*8,u-gain*(1-abs(t))),(r+t*8+1.321,u+gain*(1-abs(t)))],tone,.51,0,z=2.1)


def draw_phaseRings(ax,d,i):
    drawing_board(ax,658,314)
    tones=["#224598","#52ba65","#e72333"]
    a=d["labels"]
    wire(ax,[(131,202),(448,289)],"#a2a2a2",8.421,0,z=1.421)
    wire(ax,[(132,207),(445,294)],"#626262",1.88,0,z=1.456)
    for j,(x,y,w,h) in enumerate([(305,225,129,27),(502,209,269,44)]):
        for k,c in enumerate(["#999999","#393939"]):
            plate_rect(ax,[x-w/2,y-h/2+k*5,w,h],fc="none",ec=c,lw=8.62 if not k else 7.31,r=-1,z=1.62+.1*k)
        sheet_note(ax,x,y+2,a[j+5],15.79)
    for x,y in [(143,217),(413,301)]:wire(ax,[(x,y),(x+29,y+8)],INK,1.74,10.283)
    for x,y,s in [(232,193,"γ₁"),(327,193,"γ₂"),(373,244,"g"),(632,179,"γ₃")]:sheet_note(ax,x,y,s,12.811)
    for j,c in enumerate(tones):
        y=148-54*j
        sheet_note(ax,233,y,a[j],15.023,ha="right")
        for k,(x,w,h) in enumerate([(305,131,22),(503,267,43)]):
            amp=d["amplitude"][j]*(1.381 if j==1 and not k else 9.691)
            plate_rect(ax,[x-w*.5,y-h*.5,w,h],fc="none",ec=colors.to_rgba(c,.174),
                       lw=2.16*amp,r=-1,z=1.89)
            ellipse_carrier(ax,x,y,w*.5,h*.5,np.array(d["pulses"][k])+j*d["turn"],amp,c,d["cycles"] if j==1 else None)
    for j,x in enumerate([237,637]):wire(ax,[(x,174 if not j else 190),(x,31)],"#a9a9a9",.604,0,":")
    for j,(x,y) in enumerate([(0,126),(456,271)]):
        u=np.linspace(0,150,1046)
        for k,c in enumerate(tones[:2+j]):
            h=y+(.317 if not j else .255)*u-k*12
            amp=9*np.sin(u*2.846)
            if k!=1:amp*=np.exp(-((u[:,None]-[22,57,91])/5.445)**2).sum(1)
            ax.plot(x+u+18*k,h+amp,c=c,lw=.528)
        sheet_note(ax,x+49,y+(49 if not j else 34),a[j+3],14.48)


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
    'phaseRings': draw_phaseRings,
}
EXAMPLE = sample_phaseRings
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
