"""N323 · 双部门经济与气候反馈
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s43247-023-01109-5/figures/1

python N323.py --write-example demo.json
python N323.py --data demo.json --out result --format svg pdf png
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
ID = 'N323'
SEED = 323
PALETTE = ['#C00000', '#548235', '#BF9000', '#FFD966']
SIZE = (10.299, 8.682)
PANELS = [
    ('a', 'sectorLoop', (0.012, 0.035, 0.979, 0.95)),
]
MARKS = [[]]
DESIGN = {}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def code_disc(ax,x,y,label,r=5.1,fc=PAPER,fs=7.39):
    plate_rect(ax,[x-r,y-r,2*r,2*r],str(label),fc,INK,fs,.52,-1,bold=True,z=4)


def sample_sectorLoop(rng):
    t = ['Labor', 'Capital', 'Abatement', 'Productivity', 'Output', 'Consumption', 'Abatement\ncost', 'Damage\ncost', 'Green\nsector', 'Brown\nsector', 'Capital and labor\ntransfers']
    labels = ['Total output', 'Emissions', 'Total\nemissions', 'Temperature', 'Damages', 'Composite\nconsumption', 'Final\nutility']
    links = [['total.B', 'pollute.T'], ['pollute.B', 'net.T'], ['net.B', 'temp.T'], ['temp.B', 'effect.T'], ['sum.B', 'utility.T'], ['effect.L', 'dam0.R'], ['effect.R', 'dam1.L']]
    return dict(a=dict(t=t, labels=labels, links=links, return_curve=0.241, cross=[True, True]))


def draw_sectorLoop(ax,d,i):
    t=d["t"];nodes=[];links=list(d["links"]);regions=[];notes=[]
    gray="#d4d4d4";r="#bf0603";w=601;h=491
    styles=dict(main=dict(fc=gray,r=-1,fs=10.156),blue=dict(fc="#ddebf7",r=-1,ec="#6495d5",fs=11.06),
        white=dict(fc=PAPER,r=4,fs=11.498),black=dict(fc="black",r=-1,tc=PAPER,fs=11.471),
        warm=dict(fc="#ffe7d3",r=3,ec="#a44818",fs=10.258),red=dict(fc=r,ec=r,tc=PAPER,r=7,fs=10.67))
    for j,(name,y,b,a,s) in enumerate([("total",105,131,46,"blue"),("pollute",157,72,44,"main"),("net",231,71,42,"main"),
                        ("temp",298,91,32,"white"),("effect",359,94,29,"warm"),("sum",411,105,48,"main"),("utility",473,91,36,"black")]):
        nodes.append([name,300,y,b,a,d["labels"][j],s])
    notes.append([300,16,t[-1],10.42])
    for j,(x,col,fill) in enumerate([(95,"#548435","#6fb34a"),(505,"#956701","#c49812")]):
        direction=1-2*j;s=str(j);u=x+direction*101;outer="L" if not j else "R";inner="R" if not j else "L"
        styles[s]=dict(fc=fill,ec=fill,r=4,fs=11.91,tc=PAPER)
        styles["p"+s]=dict(fc=blend(fill,PAPER,.53),ec="none",fs=8.991,r=3)
        styles["out"+s]=dict(fc=col,ec=col,tc=PAPER,fs=10.462,r=-1)
        styles["f"+s]=dict(fc=blend(fill,PAPER,.493),ec=col,fs=10.256,r=-1)
        regions.append([x-49,81,98,152,blend(fill,PAPER,.8),col,15,dict(lw=2.27)])
        notes.append([x-16*direction,59,t[8+j],10.938,dict(c=col)])
        for k in [0,1]:
            nodes.extend([[s+"res"+str(k),x,107+55*k,73,30,t[k],s],[s+"rate"+str(k),x,130+55*k,73,15,t[3],"p"+s]])
        nodes.extend([["ab"+s,x,214,73,19,t[2],s],["prod"+s,x,331,57,54,t[4],"out"+s],
                    ["demand"+s,x,411,104,51,t[5],"f"+s],["cost"+s,u,259,76,43,t[6],"red"],["dam"+s,u,359,76,43,t[7],"red"]])
        q=dict(c=col,lw=1.412);curv=dict(c=col,bend=direction*d["return_curve"],lw=1.211)
        dot=dict(c=col,ls=":",lw=1.324,bend=direction*.047)
        links.extend([[f"ab{s}.B",f"prod{s}.T",q],[f"prod{s}.B",f"demand{s}.T",q],[f"demand{s}.{inner}","sum."+outer,dict(q,lw=2.06)],
            [s+"rate0."+inner,"total."+outer,dot],[s+"rate1."+inner,"pollute."+outer,dot],
            [f"ab{s}.B",f"cost{s}."+outer,curv],[f"cost{s}.B",f"prod{s}."+inner,dict(c=r,bend=direction*.171)],
            [f"dam{s}."+outer,f"prod{s}."+inner,dict(c=r,bend=direction*-.127)],
            [f"prod{s}."+outer,(x-direction*91,331),(x-direction*91,39),(x+direction*157,39),"total.T",q],
            [f"prod{s}."+inner,"pollute."+outer,dict(c="#6e6e6e",bend=direction*.358)]])
        if d["cross"][j]:links.append([[x,81],[300-50*direction,15],dict(dot,bend=-direction*.234)])
    routed_board(ax,dict(board=[w,h],nodes=nodes,regions=regions,notes=notes,styles=styles,links=links),i)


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


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def routed_board(ax,d,i):
    w,h=d["board"]
    drawing_board(ax,w,h)
    for p in d.get("regions",[]):
        x,y,b,a,fc,ec,r,*opts=p
        kw=opts[0] if opts else {}
        plate_rect(ax,[x,h-y-a,b,a],fc=fc,ec=ec,r=r,lw=kw.get("lw",.72),z=kw.get("level",.325),pattern=kw.get("ls","-"))
    keys={}
    styles=d["styles"]
    for row in d["nodes"]:
        k,x,y,b,a,label,style,*misc=row
        if k in keys:raise ValueError("节点名重复 "+k)
        keys[k]=np.array([x,y,b,a],float)
        s=styles[style]
        left=x-b/2;bottom=h-y-a*.5
        font=misc[0] if misc else s.get("fs",8.16)
        fc=s.get("fc",PAPER);ec=s.get("ec",INK)
        shadow=s.get("depth",0)
        if shadow:
            right=left+b;top=bottom+a
            shape_fill(ax,[(left,bottom),(left-shadow,bottom+shadow),(left-shadow,top+shadow),(left,top)],blend(fc,INK,.127),ec,.53,2.113)
            shape_fill(ax,[(left-shadow,top+shadow),(right-shadow,top+shadow),(right,top),(left,top)],blend(fc,PAPER,.374),ec,.556,2.135)
        plate_rect(ax,[left,bottom,b,a],label,fc,ec,font,s.get("lw",.728),s.get("r",0),s.get("tc",INK),
                   s.get("bold",False),z=2.28,pattern=s.get("ls","-"))
        for f in s.get("bars",[]):
            wire(ax,[[left+b*f,bottom],[left+b*f,bottom+a]],ec,.47,0,z=2.755)
    def attach(pos):
        if isinstance(pos,str):
            name,_,where=pos.partition(".")
            x,y,b,a=keys[name]
            u,v={"T":(0,-.5),"B":(0,.5),"L":(-.5,0),"R":(.5,0),"":(0,0)}[where]
            x+=u*b;y+=v*a
        else:x,y=pos
        return np.array([x,h-y])
    for rel in d["links"]:
        *pts,meta=rel
        opts=meta if isinstance(meta,dict) else {}
        if not isinstance(meta,dict):pts.append(meta)
        path=[attach(p) for p in pts]
        wire(ax,path,opts.get("c",INK),opts.get("lw",.753),opts.get("head",6.79),opts.get("ls","-"),opts.get("z",1.365),opts.get("bend",0),opts.get("alpha",1))
    for u in d.get("notes",[]):
        x,y,s,fs,*extra=u
        sheet_note(ax,x,h-y,s,fs,**(extra[0] if extra else {}))
    for u in d.get("numbers",[]):
        x,y,t,*extra=u
        r=extra[0] if extra else 9.74
        code_disc(ax,x,h-y,t,r,PAPER,8.425)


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
    'sectorLoop': draw_sectorLoop,
}
EXAMPLE = sample_sectorLoop
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
