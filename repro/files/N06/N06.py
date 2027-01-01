"""N06 · 样本变换与编码解码架构
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-023-40219-8/figures/1

python N06.py --data data.json --out figures --format svg pdf png
python N06.py --write-example copy.json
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
ID = 'N06'
SEED = 6
PALETTE = ['#DEEBF7', '#C5E0B4', '#FFE699', '#F0CDBE', '#41719C']
SIZE = (9.82, 8.87)
PANELS = [
    ('a', 'tokenModel', (0.008, 0.036, 0.982, 0.952)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def check_mark(ax,x,y,good,c=None,size=6,z=4):
    c=c if c is not None else ("#12815c" if good else "#ea1717")
    if good:
        wire(ax,np.array([[-.74,-.08],[-.24,-.63],[.89,.68]])*size+[x,y],c,size*.271,0,z=z)
    else:
        for k in (1,-1):wire(ax,np.array([[-.659,-.82*k],[.659,.82*k]])*size+[x,y],c,size*.237,0,z=z)


def tint_array(ax,x,y,w,h,values,c,lf=PAPER,lw=.63,z=2):
    from matplotlib.collections import PolyCollection
    a=np.asarray(values,float)
    if a.ndim!=2 or not np.isfinite(a).all():raise ValueError("需给出完整二维色块")
    rows,cols=a.shape
    fac=np.array([w/cols,h/rows])
    e=np.indices(a.shape)[::-1].reshape(2,-1).T
    xy=(e[:,None,:]+np.array([[0,0],[1,0],[1,1],[0,1]]))*fac+[x,y]
    t=np.clip(a[::-1,:].ravel(),0,1)[:,None]
    if isinstance(c,list):
        cm=colors.LinearSegmentedColormap.from_list("series",c)
        fc=cm(t.ravel())
    else:fc=t*np.asarray(colors.to_rgb(c))+(1-t)*np.asarray(colors.to_rgb(PAPER))
    ax.add_collection(PolyCollection(xy,fc=fc,ec=lf,lw=lw,zorder=z))


def chain_figure(ax,x,y,r,angles,gold=False,dashes=False):
    v=np.array([x,y],float)
    for j,a in enumerate(angles):
        ring=axis_poly(ax,*v,r,6,a)
        shape_fill(ax,ring,"#ffef9f" if gold else "none",INK,.863)
        if dashes:
            plate_rect(ax,[v[0]-r*1.34,v[1]-r*1.34,r*2.68,r*2.68],fc="none",ec="#6e98d2",r=-1,pattern="--",z=3.07)
        for k in (0,2,4):
            edge=ring[k:k+2,:]
            wire(ax,.826*edge+.174*v,"#efc510" if gold else "#3f4643",1.581 if gold else .518,0)
            if dashes:sheet_note(ax,*(v+(ring[k]-v)*1.145),str(3*j+k//2),6.08)
        branch=ring[1]
        wire(ax,[branch,branch+[.27*r,.49*r]],INK,.69,0)
        light_orb(ax,*(branch+[.3*r,.507*r]),2.024,"#db4141")
        if j+1!=len(angles):
            dest=v+[r*2.49,r*(.773 if j%2==0 else -.491)]
            wire(ax,[max(ring,key=lambda w:w[0]),dest-[r*.85,0]],"#00679b",1.177,0)
            v=dest


def sample_tokenModel(rng):
    return dict(a=dict(head=['Input graph', 'Candidate path', 'Connector', 'Split & compare', 'Model training'], example=['Original graph', 'Training pattern', 'Rotated example', 'Target pattern'], model=['Add and norm', 'Feed forward', 'Self attention', 'Cross attention', 'Linear', 'Softmax'], codes=['A–B–C · X₂–Y · X–Z', 'E–B–A · C–Q–X', 'A / C / B / Q / X', 'C / X / A / Q / B', 'A / B / C / X / Q'], angles=[[30, 90, 14], [30, 58], [30, 0, 16]], correct=[False, True], stages=[4, 4], token=rng.random((3, 2, 4)) * 0.83 + 0.13, maps=rng.random((5, 3, 3)) * 0.48 + 0.498, encoding=['Input vector', 'Token embedding', 'Positional encoding']))


def draw_tokenModel(ax,d,i):
    drawing_board(ax,628,554)
    blue=color(4);ice=color(0)
    for k,(box,c,x,y) in enumerate([([1,376,625,177],"#eefbf9",9,537),([1,1,209,371],PAPER,9,357),([216,1,410,371],PAPER,225,357)]):
        plate_rect(ax,box,fc=c,ec=blue,lw=.847,r=8,pattern="--",z=.58)
        sheet_note(ax,x,y,"abc"[k],11.33,b=True,ha="left")
    for j,(x,y) in enumerate([(110,538),(376,538),(520,538),(256,493),(256,433)]):
        sheet_note(ax,x,y,d["head"][j],8.496,b=True)
    chain_figure(ax,55,467,21.6,d["angles"][0])
    for j,y in enumerate([499,429]):
        chain_figure(ax,349,y,12.47,d["angles"][1 if not j else 2])
        sheet_note(ax,453,y,"+",14,"#969696",True)
        if j:wire(ax,[[490,y+5],[498,y-14],[526,y-16],[539,y+4],[562,y-2]],INK,.737,0)
        else:chain_figure(ax,519,y,13.18,[30])
        check_mark(ax,599,y,d["correct"][j],"#ef0f0a",8.29)
    for j in [0,1]:
        y=477-j*59
        for k in [0,1]:wire(ax,[[247,y],[214+75*k,y]],[blue,"#599927"][j],1.485,9.057)
        sheet_note(ax,26+j*285,398,d["example"][j],7.741,b=True,ha="left")
        sheet_note(ax,26+j*285,385,d["codes"][j],7.432,ha="left")
    for j,(x,y) in enumerate([(108,350),(108,205),(108,33)]):
        sheet_note(ax,x,y,[d["example"][1],*d["example"][2:]][j],8.69,b=True)
        sheet_note(ax,x,y-14,d["codes"][j+2],8.076,"#d8261a" if j else INK,True)
        if j<2:
            wire(ax,[[x,y-23],[x,y-41]],INK,1.19,11.57)
            chain_figure(ax,49,y-95,21.96,d["angles"][0 if not j else 2],bool(j),True)
    for box in [[228,73,177,271],[489,73,128,214],[228,10,390,48]]:plate_rect(ax,box,fc=ice,ec=blue,r=18 if box[1]==10 else 7,pattern="--",z=.859)
    plate_rect(ax,[232,80,168,146],fc="none",ec=INK,r=8,z=1)
    def unit(x,y,w,j):
        plate_rect(ax,[x-w/2,y-10,w,20],d["model"][j],color([1,2,3,3,0,0][j]),INK if j<4 else blue,8.403,.783,10,z=3)
    for x,ys,ks in [(321,[252,284,316],[0,1,0]),(551,[96,129,165,198,232,267,307,341],[2,0,3,0,1,0,4,5])]:
        for j,(y,k) in enumerate(zip(ys,ks)):
            unit(x,y,100,k)
            if j:wire(ax,[[x,ys[j-1]+10],[x,y-10]],INK,.871,7.23)
            if k==0:wire(ax,[[x,y-51],[x-61,y-51],[x-61,y],[x-50,y]],INK,.674,6.42,"--",1.615)
    wire(ax,[[321,326],[321,335],[454,335],[454,261]],INK,.974,0)
    wire(ax,[[551,351],[551,372]],INK,.929,9.286)
    for j,x in enumerate([258,314,368,429,467]):
        y=128 if j<3 else 211
        tint_array(ax,x-9,y+5,29,29,d["maps"][j],"#b3c0c9",lw=.401,z=2.056)
        tint_array(ax,x-14,y,29,29,d["maps"][j],["#286dc9","#0ec397","#ed0a18","#56c7bd","#ea7791"][j],lw=.698,z=2.188)
        if j<3:
            plate_rect(ax,[x-20,94,40,15],d["model"][4],ice,blue,7,.694,7.44,z=3)
            wire(ax,[[x,109],[x,128]],INK,.874,8.687)
            sheet_note(ax,x+14,117,"QKV"[j],8.635,b=True)
            wire(ax,[[314,86],[x,86],[x,94]],INK,.823,7.147)
            wire(ax,[[x,163],[x,172],[299,172],[299,189]],INK,.682,8.104)
        else:
            wire(ax,[[454,261],[x,261],[x,246]],INK,.829,6.981)
            wire(ax,[[x,209],[x,194],[454,194],[454,165],[501,165]],INK,.897,8.291)
    unit(299,199,88,2)
    wire(ax,[[299,209],[299,229],[321,229],[321,242]],INK,.944,8.188)
    for j in range(2):
        plate_rect(ax,[412,85+j*43,68,28],["Decoder","Encoder"][j]+"\n×"+str(d["stages"][j]),"#fbebd9","#ddb895",8.07,.475)
        wire(ax,[[314+j*237,59],[314+j*237,86]],INK,1.18,8.52)
    for j,x in enumerate([293,422,549]):
        tint_array(ax,x-28,15,56,23,d["token"][j],["#37bd6b","#d82b81","#3b64bd"][j],lw=.58)
        sheet_note(ax,x,46,d["encoding"][j],7.399)
        if j:sheet_note(ax,x-65,28,["=","+"][j-1],15.55,b=True)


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
    'tokenModel': draw_tokenModel,
}
EXAMPLE = sample_tokenModel
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
