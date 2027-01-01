"""N348 · 文献检索与回答评估框架
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-10072-4/figures/1

python N348.py --data data.json --out figures --format svg pdf png
python N348.py --write-example copy.json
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
ID = 'N348'
SEED = 348
PALETTE = ['#73B150', '#103546', '#CCE4F6', '#9B4E8F']
SIZE = (13.432, 11.672)
PANELS = [
    ('a', 'draftLoop', (0.008, 0.609, 0.982, 0.383)),
    ('b', 'reviewBench', (0.008, 0.322, 0.982, 0.267)),
    ('c', 'autoTask', (0.008, 0.036, 0.483, 0.269)),
    ('d', 'humanTask', (0.51, 0.036, 0.48, 0.269)),
]
MARKS = [[], [], [], []]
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



def sample_reviewSystem(rng):
    a = dict(title='OpenScholar system overview', question='Which papers discuss\noptical systems with\nfeedback?', summary='The retrieval stage\nselects relevant papers.\n\nFor each draft the system\nchecks whether the cited\nevidence supports the\nproposed summary.\n\nA revised answer follows\nfrom the feedback.\n\n[1] Optical systems\n[2] Feedback control', names=['OSDS', 'OpenScholar\nretriever', 'OpenScholar reranker', 'OpenScholar\nLM', 'Self-feedback inference', 'Draft', 'Feedback'], cycles=3)
    b = dict(title='ScholarQABench', sections=['Data', 'Evaluation', 'Single-paper tasks', 'Multi-paper tasks', 'By model', 'By model and human', 'By human'], data=[['SciFact', 'Computer science'], ['PubMed QA', 'Biomedicine'], ['QASA', 'Computer science'], ['Scholar-CS', 'Computer science'], ['Scholar-Neuro', 'Neuroscience'], ['Scholar-Bio', 'Biomedicine'], ['Scholar-Multi', 'Multidiscipline']], metrics=['Citation support', 'Citation accuracy', 'Usefulness', 'Relevance', 'Coverage', 'Organization'])
    c = dict(title='Automatic evaluation results', models=['Model A', 'Model B', 'Model C', 'Model D', 'Model E'], metrics=['Accuracy', 'Citations'], values=[[40, 40, 45, 51, 57], [41, 20, 1, 43, 37]])
    d = dict(title='Human evaluation results', metrics=['Pairwise win\nagainst experts', 'Three-way\nclassification', 'Usefulness'], groups=['Model D', 'Model E', 'Model D', 'Model E', 'Human'], percent=[[53, 28, 19], [67, 24, 9], [76, 19, 5], [79, 16, 5], [91, 6, 3]], names=[['Model', 'Expert', 'Tie'], ['Useful', 'Neutral', 'Other']])
    return dict(a=a, b=b, c=c, d=d)


def review_strip(ax,w,h,title,x=14):
    drawing_board(ax,w,h)
    plate_rect(ax,[0,0,w,h],fc="#f6f2f0",ec="none",z=.103)
    sheet_note(ax,x,h-11,title,10.294,ha="left" if x<50 else "center")


def draw_draftLoop(ax,d,i):
    review_strip(ax,754,249,d["title"],377)
    n=d["names"];c="#407836";g="#c6cbd9";blue="#1d293e"
    plate_rect(ax,[306,12,228,214],fc=PAPER,ec="none",r=8.356,z=.443)
    plate_rect(ax,[40,81,116,81],d["question"],"#cbe4f7","none",9.716,r=5.876)
    for j in range(3):
        plate_rect(ax,[171,159-57*j,119,42],n[j],g,"none",10.133,r=4.13)
    for p,q in [((157,123),(171,123)),((237,159),(237,144)),((224,144),(224,159)),((231,102),(231,87)),((291,65),(327,65)),((326,123),(289,123))]:wire(ax,[p,q],INK,.87,6.815)
    sheet_note(ax,421,205,n[4],10.481)
    plate_rect(ax,[322,26,85,161],n[3],"#74af51",c,11.362,.8,4.5)
    plate_rect(ax,[550,27,157,183],d["summary"],PAPER,c,9.394,1.116)
    shape_fill(ax,[(686,210),(708,188),(686,188)],c,z=3.12)
    ys=np.linspace(161,64,d["cycles"]);h=min(30,125/len(ys))
    wire(ax,[(364,173),(446,173)],c,.977,7.12)
    light_orb(ax,364,173,4.624,c)
    for k,y in enumerate(ys):
        for j in range(2):
            plate_rect(ax,[439,y-h/2+(1-j)*h*.5,82,h*.5],n[5+j]+" "+str(k+1),[blend(blue,PAPER,.156),blue][j],"none",9.234,r=2.127,tc=PAPER)
        v=y-h*.333;w=ys[k+1]+h*.341 if k<len(ys)-1 else 35
        soft_path(ax,[(439,v),(404,v),(396,w),(439,w)],c,1.156)
        if k!=len(ys)-1:wire(ax,[(428,w),(439,w)],c,.935,6.082)
        else:wire(ax,[(439,w),(550,w)],c,1.202,6.881)


def draw_reviewBench(ax,d,i):
    review_strip(ax,754,168,d["title"],377);t=d["sections"]
    for x,j in [(215,0),(585,1)]:sheet_note(ax,x,136,t[j],10.682)
    for j,x in enumerate([14,225,438]):
        plate_rect(ax,[x,14,203 if j<2 else 303,107],fc="#e5e4e8" if j<2 else PAPER,ec="none",r=8.654,z=.36)
        if j<2:sheet_note(ax,x+102,106,t[2+j],10.329)
    for j,(title,detail) in enumerate(d["data"]):
        k=j if j<3 else j-3;x=22+96*(k%2)+211*(j>=3);y=62-36*(k//2)
        for n,s in enumerate([title,detail]):plate_rect(ax,[x,y+(1-n)*15.2,92,15.96],s,["#103546","#296178"][n],"none",8.914,r=3.135,tc=PAPER)
    for j,(x,y) in enumerate([(532,106),(659,106),(532,57)]):sheet_note(ax,x,y,t[4+j],9.207)
    for j,s in enumerate(d["metrics"]):
        plate_rect(ax,[475+128*(j>=3),82-20*(j%3)-21*(j==2),112,16],s,("#a44244" if j<2 else "#2867a6" if j==2 else "#9c4d88"),"none",8.966,r=3.295,tc=PAPER)


def draw_autoTask(ax,d,i):
    review_strip(ax,370,176,d["title"]);g="#b8c1ca";b="#10aedd";a=np.asarray(d["values"]);m=np.ceil(max(1,a.max())/15)*15
    for j,name in enumerate(d["models"]):
        y=93-j*14.38
        plate_rect(ax,[19,y,10,11],fc=g if j<3 else b,ec="none")
        sheet_note(ax,34,y+5,name,9.721,ha="left")
    for j,x in enumerate([135,244]):
        plate_rect(ax,[x,111,79,17],d["metrics"][j],"#cc5964","none",9.586,tc=PAPER)
        wire(ax,[(x,30),(x,106)],INK,.851,0)
        for k,v in enumerate(a[j]):
            w=79*v/m;y=93-k*14.38
            plate_rect(ax,[x,y,w,11],fc=g if k<3 else b,ec="none")
            sheet_note(ax,x+w+3,y+5,str(v),9.01,ha="left")
        for u in np.linspace(0,1,5):sheet_note(ax,x+79*u,20,f"{u*m:g}",8.648,rot=47)


def draw_humanTask(ax,d,i):
    review_strip(ax,370,176,d["title"])
    cs=["#00adde","#c95767","#777877"]
    plate_rect(ax,[191,132,92,17],d["metrics"][2],"#2867a6","none",9.447,tc=PAPER)
    for j,y in enumerate([106,45]):
        plate_rect(ax,[16,y-19,81,37],d["metrics"][j],"#2871b8","none",9.037,tc=PAPER)
        for k,name in enumerate(d["names"][j]):
            v=y+15-14*k
            plate_rect(ax,[298,v-6,11,11],fc=cs[k],ec="none")
            sheet_note(ax,314,v,name,9.061,ha="left")
        for k in range(2+j):
            idx=k+2*j;v=y+(1+j)*8.436-17*k
            sheet_note(ax,164,v,d["groups"][idx],9.766,ha="right")
            weights=np.asarray(d["percent"][idx],float)
            if min(weights)<0 or not weights.sum():raise ValueError("分组值必须非负且总和大于 0")
            x=169
            for c,p in zip(cs,weights/weights.sum()):
                if p>0:plate_rect(ax,[x,v-6,112*p,12],fc=c,ec="none")
                x+=112*p
        for u in np.linspace(0,1,6):sheet_note(ax,169+112*u,v-14,f"{u*100:.0f}",8.257)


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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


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


DRAW = {
    'autoTask': draw_autoTask,
    'draftLoop': draw_draftLoop,
    'humanTask': draw_humanTask,
    'reviewBench': draw_reviewBench,
}
EXAMPLE = sample_reviewSystem
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
