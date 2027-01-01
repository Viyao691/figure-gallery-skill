"""N83 · 证明长度分布与典型几何实例
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06747-5/figures/4

python N83.py --data data.json --out figures --format svg pdf png
python N83.py --write-example copy.json
直接运行优先读取同目录 data.json。用 _style 改画布和主面板，固定颜色可在绘图函数中修改。
用 --panel a 单独导出一级面板。另核对整页共享图例、标注与跨面板连线。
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
ID = 'N83'
SEED = 83
PALETTE = ['#185fb7', '#3a8e21', '#004563', '#ff6f31']
SIZE = (11.47, 7.45)
PANELS = [
    ('a', 'proofTails', (0.077, 0.063, 0.886, 0.825)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


# 面板的相对位置和基础版式可在 JSON 中修改。局部间距、字距和固定色在对应绘图函数里。
_ORIGINAL_SIZE, _ORIGINAL_PANELS = SIZE, list(PANELS)
_ORIGINAL_STYLE, _ORIGINAL_PALETTE = dict(STYLE), list(PALETTE)

def _before_panel(fig):
    return tuple(map(len,(fig.axes,fig.texts,fig.legends,fig.artists,fig.patches,fig.lines,fig.images)))

def _panel_groups(fig):
    return (fig.axes,fig.texts,fig.legends,fig.artists,fig.patches,fig.lines,fig.images)

def _tag_panel(fig,start,key):
    """SVG 中保留图号及面板组名，包含该面板派生的子图和手写标注。"""
    def tag(obj,part):
        obj._gallery_key=key
        obj.set_gid(ID+'-'+key+'-'+part)
        for idx,child in enumerate(getattr(obj,'child_axes',[])):
            tag(child,part+'-detail'+str(idx+1))
    for kind,n,group in zip(('axis','label','key','element','patch','line','image'),start,_panel_groups(fig)):
        for j,obj in enumerate(group[n:]):tag(obj,kind+str(j+1))

def _letter(index,x,y,top_down=False):
    _,_,(x0,y0,_,h0)=_ORIGINAL_PANELS[index]
    _,_,(x1,y1,_,h1)=PANELS[index]
    return x+(x1-x0), y+(-1 if top_down else 1)*((y1+h1)-(y0+h0))

def _isolate(fig,key,demo):
    """收起其余面板。共享图例、跨面板引线与跨图注释请回看整页。"""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.transforms import Bbox
    from matplotlib.axes import Axes
    keep=[]
    for group in _panel_groups(fig):
        for obj in group:
            if getattr(obj,'_gallery_key',None)==key:
                if obj.get_visible():keep.append(obj)
            else:obj.set_visible(False)
    canvas=FigureCanvasAgg(fig)
    canvas.draw()
    renderer=canvas.get_renderer()
    boxes=[]
    for obj in keep:
        bounds=obj.get_tightbbox(renderer)
        if bounds is not None and np.isfinite(bounds.extents).all() and (bounds.width>0 or bounds.height>0):
            boxes.append(bounds.transformed(fig.dpi_scale_trans.inverted()))
    if not boxes:raise ValueError('面板没有可见元素 '+key)
    box=Bbox.union(boxes)
    if max(box.width,box.height)>48:raise ValueError('面板有远离画布的对象，请检查外置标签')
    crop=Bbox.from_extents(box.x0-.055,box.y0-(.179 if demo else .066),box.x1+.055,box.y1+.071)
    if demo:
        fig.text(box.x1/SIZE[0],(crop.y0+.022)/SIZE[1],ID+"   /   DEMO DATA",ha="right",va="bottom",
                 fontsize=6,color="#596b77")
    return crop


def configure(spec):
    """版式参数只在本次程序内生效。面板坐标用左下为原点的相对值。"""
    global SIZE, PALETTE, PANELS
    SIZE, PALETTE, PANELS = _ORIGINAL_SIZE, list(_ORIGINAL_PALETTE), list(_ORIGINAL_PANELS)
    STYLE.update(_ORIGINAL_STYLE)
    cfg = spec.get("_style", {})
    if not isinstance(cfg,dict):raise ValueError("_style 必须是对象")
    forbidden = set(cfg) - {"canvas_in", "panels", "palette", "font_family", "axis_pt"}
    if forbidden:
        raise ValueError("未知版式字段 " + ", ".join(sorted(forbidden)))
    def numbers(v, n):
        return (isinstance(v, (list, tuple)) and len(v) == n
                and all(type(x) in (int, float) and np.isfinite(x) for x in v))
    if "canvas_in" in cfg:
        x = cfg["canvas_in"]
        if not numbers(x, 2) or min(x) < 1 or max(x) > 32:
            raise ValueError("canvas_in 应给出 1 至 32 英寸的宽和高")
        SIZE = tuple(x)
    if "palette" in cfg:
        cols = cfg["palette"]
        if not isinstance(cols, list) or len(cols) < len(PALETTE) or not all(colors.is_color_like(c) for c in cols):
            raise ValueError("palette 需提供不短于原色板的有效颜色列表")
        PALETTE = list(cols)
    if "font_family" in cfg:
        family = cfg["font_family"]
        if not isinstance(family, list) or not family or not all(isinstance(v,str) and v.strip() for v in family):
            raise ValueError("font_family 请给字体名列表")
        STYLE["font.family"] = family
    if "axis_pt" in cfg:
        v = cfg["axis_pt"]
        if type(v) not in (float, int) or not 0 < v <= 8:
            raise ValueError("axis_pt 超过范围")
        STYLE["axes.linewidth"] = v
    positions = cfg.get("panels", {})
    if not isinstance(positions, dict) or set(positions) - {p[0] for p in PANELS}:
        raise ValueError("panels 面板键与当前图不符")
    for key, box in positions.items():
        if (not numbers(box, 4) or min(box[:2]) < 0 or min(box[2:]) <= 0
                or box[0]+box[2] > 1.00001 or box[1]+box[3] > 1.00001):
            raise ValueError(key + " 应为画布内的 [左, 下, 宽, 高]")
    PANELS = [(k, t, tuple(positions.get(k, box))) for k, t, box in PANELS]
    if type(spec.get("_demo")) is not bool:
        raise ValueError("保留布尔型 _demo。仅在全部换为自己的数据后才设为 false")
    if not spec["_demo"] and spec.get("_case"):
        raise ValueError("练习输入不能作为正式数据，请完整换数并移除 _case")
    if spec.get("_figure", ID) != ID:
        raise ValueError("输入与图号不符")
    missing = [k for k, _, _ in PANELS if not isinstance(spec.get(k), dict)]
    if missing:
        raise ValueError("缺少面板或其格式有误 " + ", ".join(missing))
    json.dumps(spec, default=normalise, allow_nan=False)


def editable_example():
    d = make_example()
    return {"_figure":ID, "_style":{"canvas_in":list(SIZE), "panels":{k:list(b) for k,t,b in PANELS},
                                  "palette":list(PALETTE), "font_family":STYLE["font.family"],
                                  "axis_pt":STYLE["axes.linewidth"]}, **d}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    choice = p.add_mutually_exclusive_group()
    choice.add_argument("--write-example", type=Path, help="导出完整示例及可编辑参数，保留已有文件")
    choice.add_argument("--data", type=Path, help="改图用 JSON，素材相对该文件定位")
    p.add_argument("--out", type=Path, default=Path("figures"))
    p.add_argument("--format", choices=("svg","pdf","png"), nargs="+", default=["svg","pdf","png"])
    p.add_argument("--dpi", type=int, default=300)
    p.add_argument("--panel", help="单独输出一级面板，隐藏其余面板，检查共享图例")
    args = p.parse_args()
    if args.write_example:
        with args.write_example.open("x", encoding="utf-8") as f:
            json.dump(editable_example(), f, default=normalise, ensure_ascii=False, indent=2, allow_nan=False)
        return
    if not 48 <= args.dpi <= 1200:
        p.error("dpi 应在 48 至 1200 之间")
    data = args.data
    if not data:
        default = Path(__file__).resolve().with_name("data.json")
        data = default if default.is_file() else None
    spec = json.loads(data.read_text("utf-8-sig")) if data else editable_example()
    root = data.parent if data else Path(".")
    configure(spec)
    suffix = "_trial" if spec.get("_case") else "_demo" if spec["_demo"] else ""
    stem = ID + suffix
    crop = None
    if args.panel:
        rect = next((rect for k, t, rect in PANELS if k == args.panel), None)
        if rect is None:
            p.error("可选面板 " + ", ".join(k for k,t,r in PANELS))
        stem += "_panel_" + args.panel
    args.out.mkdir(parents=True,exist_ok=True)
    with rc_context({**STYLE, "svg.hashsalt":ID}):
        fig = render(spec,root)
        if args.panel:
            crop = _isolate(fig, args.panel, spec["_demo"])
        for ext in args.format:
            dest = args.out/(stem+"."+ext)
            meta = {"Creator":None, "Date":None} if ext=="svg" else (
                {"Creator":None, "Producer":None, "CreationDate":None} if ext=="pdf" else {"Software":None})
            fig.savefig(dest,dpi=args.dpi,bbox_inches=crop,metadata=meta)
            print(dest)



def sample_proofTails(rng):
    n = 248
    rank = np.arange(1, n + 1)
    totals = rng.poisson(16100000.0 * (rank + 0.671) ** (-0.76) * np.exp(-rank / 16.3))
    totals[-1] = 1
    return dict(a=dict(count=totals, parts=[91, 9], milestones=[58, 112, 187], labels=['Typical', 'Advanced', 'Long path'], examples=[1, 20, n], titles=['Short construction', 'Intermediate', 'Longest example'], points=[[0.29, 0.89], [0, 0.09], [1, 0]], angles=[132, 212, 302, 17], vertices=[[0.545, 0.939], [0.101, 0.031], [0.975, 0.109]], xname='Synthetic proof length', yname='Count (log scale)', heading='Distribution of synthetic cases', split=['Direct', 'Auxiliary']))


def construction_points(ax,vertices,depth=0):
    p=np.asarray(vertices,float)
    def circle(v):
        ctr=np.linalg.solve(2*(v[1:]-v[0]),(v[1:]**2-v[0]**2).sum(1))
        return ctr,np.linalg.norm(ctr-v[0])
    def edge(a,b,c=INK,width=.959):
        ax.plot(*np.array([a,b]).T,c=c,lw=width)
    def ring(o,r,c=INK,lw=.917):
        ax.add_patch(patches.Circle(o,r,ec=c,fc="none",lw=lw))
    def spots(x,letters,tone,centre,size):
        ax.scatter(*np.asarray(x).T,c=tone,s=size,ec=INK,lw=.353,zorder=6)
        for point,label in zip(x,letters):
            u=point-centre
            offset=(6.83 if depth>1 else 9.14)*u/max(1e-4,np.linalg.norm(u))
            ax.annotate(label,point,xytext=offset,textcoords="offset points",color=tone,fontsize=8.05,ha="center",va="center",weight="bold",zorder=8)
    if p.shape!=(3,2) or abs(np.linalg.det(p[1:]-p[0]))<1e-8:raise ValueError("请输入三个不共线的点")
    centre=p.mean(0)
    o,r=circle(p)
    h=3*centre-2*o
    mids=(p.sum(0)-p)/2
    feet=[]
    for j,a in enumerate(p):
        b=p[(j+1)%3];v=p[(j+2)%3]-b
        feet.append(b+v*((a-b) @ v)/(v @ v))
        edge(a,b)
    feet=np.asarray(feet)
    ax.set_aspect("equal","datalim");ax.set_axis_off()
    if depth in (0,1):
        if depth:
            edge(p[0],mids[0],color(0),2.23)
            spots(mids[:1],"D",color(0),centre,67)
        spots(p,"ABC",INK,centre,31)
    else:
        main=color(1) if depth in (2,3) else color(0)
        if depth!=4:ring(o,r)
        for a,b in zip(p,feet):
            edge(a,b,INK,.785)
        nine=(o+h)/2
        ring(nine,r/2,main,1.07 if depth!=4 else 2.2)
        spots(p,"ABC",INK,centre,11 if depth!=4 else 26)
        spots([h],"H",INK,centre,12)
        if depth!=4:
            spots([o],"O",main,p[0],10)
        if depth in (3,5):
            for a,b in zip(p,mids):
                edge(a,b,color(0),1.17)
            spots(mids,"MNP",color(0),centre,16)
            if depth==5:
                for k in (0,1,2):
                    a,b=p[k],p[(k+1)%3]
                    ring((a+b)/2,np.linalg.norm(a-b)/2,INK,.625)
                q=p[1]-.354*(p[2]-p[1])
                edge(q,feet[1],color(0),2.1);edge(q,p[2],color(0),1.12)
                spots([q],"Q",INK,centre,14)
        if depth==4:
            spots(feet,"DEF",color(0),centre,25)
            for a,b in zip(p,feet):
                u=.05*(a-b)/np.linalg.norm(a-b)
                v=np.array([-u[1],u[0]])
                if (centre-b) @ v<0:v*= -1
                ax.plot(*np.array([b+u,b+u+v,b+v]).T,lw=1,c=INK)
    ax.margins(.14)


def draw_proofTails(ax,d,i):
    schematic(ax)
    p=subpanel(ax,[0,.554,.941,.458],8.64,False,6)
    v=vector(d["count"]);x=np.arange(1,len(v)+1)
    if min(v)<0 or not max(v)>0:raise ValueError("计数须非负且有观测")
    p.bar(x,v,width=.731,color="#999999",lw=0)
    p.set_yscale("log");p.set_ylim(.881,max(v)*1.23)
    p.grid(axis="y",ls="--",lw=.434,c=GRID);p.set_axisbelow(True)
    p.set_xlim(0,len(x))
    p.set(xlabel=d["xname"],ylabel=d["yname"])
    p.set_title(d["heading"],fontsize=9.2,pad=9.61)
    for j,k in enumerate(d["milestones"]):
        y=.855-j*.211
        p.axvline(k,0,y+.09,lw=1.33,c=color(min(j,1)))
        p.text(k+2,y,d["labels"][j]+"   "+str(k),color=color(min(j,1)),fontsize=8.24,transform=p.get_xaxis_transform())
        p.text(k+2,y-.121,"%.3g%%"%(v[k-1:].sum()/v.sum()*100),transform=p.get_xaxis_transform(),fontsize=7.62)
    q=ax.inset_axes([.807,.757,.222,.343])
    q.pie(vector(d["parts"]),colors=PALETTE[2:4],startangle=90,autopct=lambda n:("%.1f%%"%n if n>=15 else ""),textprops=dict(color=PAPER,fontsize=9.15))
    ax.text(.92,1.1,d["split"][1],ha="center",fontsize=8.74)
    ax.text(.81,.955,d["split"][0],ha="right",fontsize=8.66)
    for j,(bx,by,w,h) in enumerate([(-.077,.066,.16,.244),(.171,.046,.324,.415),(.551,.033,.456,.475)]):
        q=ax.inset_axes([bx,by,w,h])
        if j==0:
            theta=np.radians(d["angles"])
            pts=np.c_[np.cos(theta),np.sin(theta)]
            q.set_axis_off();q.set_aspect("equal","datalim")
            q.add_patch(patches.Circle((0,0),1,fc="none",ec=color(0),lw=2.6))
            q.plot(*pts[[0,1,2,3,0]].T,"-o",lw=1.68,ms=6.8,c=INK)
            for pt,lab in zip(pts,"ABCD"):q.text(*(1.29*pt),lab,fontsize=8.22,ha="center",va="center")
            q.margins(.16)
        else:construction_points(q,d["points" if j==1 else "vertices"],3+j)
        k=d["examples"][j];a=.941*(k/len(x))
        p.scatter(a,.554,c=color(2),s=81,zorder=5,clip_on=False,transform=ax.transData)
        p.annotate("",(bx+w*(.348 if j==1 else .49),by+h+(.029 if j==1 else 0)),xycoords=ax.transData,xytext=(a,.55),textcoords=ax.transData,
                 arrowprops=dict(arrowstyle="-|>",connectionstyle="arc3,rad="+str(-.237 if j==2 else .239),color=color(0),lw=.96),annotation_clip=False)
        ax.text(bx+w/2,.014,d["titles"][j]+"\n"+d["xname"]+" = "+str(k),ha="center",fontsize=8.39,va="top")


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
            start=_before_panel(fig)
            d=page_data(spec,i,root)
            ax=fig.add_axes(rect,projection=DESIGN.get("proj",{}).get(kind))
            page_paint(ax,d,i)
            if MARKS[i]:
                x,y,*label=MARKS[i]
                x,y=_letter(i,x,y)
                default=label[0] if label else key.upper() if ID.startswith("S") else key
                fig.text(x,y,d.get("panel_label",default),fontsize=d.get("letter_size",DESIGN.get('letter',10)),
                         va="top",weight="bold",color=DESIGN.get('letter_color',INK))
            _tag_panel(fig,start,key)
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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'proofTails': draw_proofTails,
}
EXAMPLE = sample_proofTails
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
