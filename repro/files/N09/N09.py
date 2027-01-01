"""N09 · 筛选流程与排名证据
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41587-024-02143-0/figures/1

python N09.py --data data.json --out figures --format svg pdf png
python N09.py --write-example copy.json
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
ID = 'N09'
SEED = 9
PALETTE = ['#03B078', '#387DBD', '#79C5AC', '#EBC648']
SIZE = (12.27, 6.8)
PANELS = [
    ('a', 'filterSteps', (0.004, 0.543, 0.986, 0.434)),
    ('b', 'gateScores', (0.013, 0.061, 0.528, 0.388)),
    ('c', 'selectionFan', (0.553, 0.055, 0.435, 0.407)),
]
MARKS = [[0.005, 0.998], [0.004, 0.491], [0.539, 0.49]]
DESIGN = {}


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


def sample_cascade(rng):
    n = 5
    cols = 13
    network = [4, 3, 2, 3, 4]
    cube = rng.random((n, cols))
    bounds = rng.choice([0, 1], (n, 4), p=[0.26, 0.74])

    def split(u, v):
        if v - u == 1:
            return dict(leaf=u)
        k = u + int(np.clip((v - u) * rng.uniform(0.311, 0.661), 1, v - u - 1))
        return dict(left=split(u, k), right=split(k, v), fraction=rng.uniform(0.086, 0.285))
    m = 121
    return dict(a=dict(stages=['Target discovery', 'Candidate design'], entry=['Observed\nsignals', 'Measured\nfeatures'], steps=['Match groups', 'Rule-based\nanalysis', 'Network scoring', 'Overlap', 'Validate short list', 'Generate candidates', 'Filter designs', 'Synthesis\n& analysis', 'Model\nvalidation'], bullets=['Evidence', 'Coverage', 'Score', 'Adjusted rank', 'Topological fit', 'Joint penalty', 'Potential gain', 'Storage', 'Location', 'Calibration', 'Restrictions'], cases=np.c_[rng.uniform(-1, 1, 92), rng.normal(0, 0.52, 92)], bars=np.sort(rng.uniform(0.1, 1, 9)), network=network), b=dict(ranking=cube, rows=names(n, 'Ref '), accepted=bounds, group=[['A', 'B', 'C'][j % 3] for j in range(n)], criteria=['Degree', 'Path count', 'Weighted paths', 'Module fit', 'Association', 'Relevance', 'Expression', 'Structure', 'Coverage', 'Scores', 'Proximity', 'Interaction', 'Selectivity'], flags=['Overlap', 'Eligible', 'Short list', 'Selected'], label='Rank', low='Low', high='High', groups=['Group A', 'Group B', 'Group C']), c=dict(tree=split(0, m), highlight=int(0.47 * m), other=rng.choice(m, 15, False), limits=rng.uniform(0.713, 0.963, m), groups=['Class A', 'Class B', 'Class C'], title='Candidate families', tag='Selected'))


def flow_gradient(ax,x,y,w,h,c):
    for k in range(13):
        plate_rect(ax,[x+w*.65*k/13,y-h/2,w*.06,h],fc=blend(c,PAPER,.66-.036*k),ec="none",z=1.4)
    shape_fill(ax,[(x+w*.644,y+h/2),(x+w,y),(x+.644*w,y-h/2)],blend(c,PAPER,.19),z=1.462)


def tier_net(ax,x,y,w,h,layers,c=INK,r=3,full=True):
    for j,n in enumerate(layers):
        if n<1 or len(layers)<2:raise ValueError("给出至少两列，节点数为正数")
        xx=x+w*j/(len(layers)-1)
        t=np.linspace(-1,1,n) if n>1 else np.array([0.])
        ys=y+.5*h+.5*h*n/max(layers)*t
        if j:
            for a in last:
                for k,b in enumerate(ys):
                    if full or abs(a-b)<.517*h:wire(ax,[[left,a],[xx,b]],c,.388,0,z=2.21)
        for u in ys:plate_rect(ax,[xx-r,u-r,2*r,2*r],fc=PAPER,ec=c,lw=.722,r=-1,z=2.46)
        last=ys;left=xx


def draw_filterSteps(ax,d,i):
    drawing_board(ax,765,183)
    g=color(0);b=color(1)
    for j,x in enumerate([205,537]):sheet_note(ax,x,174,d["stages"][j],10.55)
    for x,c in [(112,g),(451,b)]:
        plate_rect(ax,[x,4,194,158],fc=PAPER,ec=c,r=4,lw=.825,z=.5)
        wire(ax,[[x,85],[x+194,85]],c,.695,0,"--")
    for j,s in enumerate(d["entry"]):
        y=86-41*j
        plate_rect(ax,[1,y,85,37],s,g,g,8.186,r=4,tc=PAPER)
    for x,y,w,h,c in [(87,84,23,25,g),(307,38,27,25,g),(430,132,20,25,g),(647,136,26,26,b)]:flow_gradient(ax,x,y,w,h,c)
    wire(ax,[[381,61],[381,97]],g,3.662,13.16,z=1.767)
    plate_rect(ax,[334,98,94,64],d["steps"][4].replace(" ","\n",1),g,g,8.711,r=4,tc=PAPER)
    for j,x in enumerate([162,251]):
        sheet_note(ax,x,148,d["steps"][j],8.694)
    points=np.asarray(d["cases"])
    ax.scatter(162+points[:,0]*36,110+points[:,1]*11.7,c=np.where(points[:,0]>0,"#eea873","#91ca94"),s=3.138,alpha=.75,zorder=2.4,lw=0)
    wire(ax,[[210,88],[210,157]],g,.61,0,ls="--")
    for k,v in enumerate(d["bars"]):plate_rect(ax,[263+4.21*k,92,3.28,25*v],fc=g,ec="none")
    sheet_note(ax,120,73,d["steps"][2],8.62,ha="left")
    for j,x,y,count in [(0,218,122,3),(3,120,59,4),(7,460,132,4)]:
        for k,s in enumerate(d["bullets"][j:j+count]):
            sheet_note(ax,x,y-12*k,"• "+s,6.86,ha="left")
    tier_net(ax,220,21,66,35,d["network"],g,3.19,False)
    for x,y in [(363,29),(399,29),(381,59)]:plate_rect(ax,[x-23,y-23,46,46],fc="none",ec="#827c76",r=-1,lw=.482,z=2)
    sheet_note(ax,381,40,d["steps"][3],7.77)
    for j,(x,y) in enumerate([(458,151),(458,76)]):sheet_note(ax,x,y,d["steps"][5+j],8.603,ha="left")
    tier_net(ax,588,106,42,31,[2,3,4],b,2.5)
    for j in range(4):
        x=461+86*(j%2);y=13+27*(j//2)
        plate_rect(ax,[x,y,77,21],d["bullets"][7+j],PAPER,b,7.688,lw=.601,r=2.6)
    for j in range(2):plate_rect(ax,[674,5+99*j,90,56],d["steps"][8-j],b,b,8.634,r=5,tc=PAPER)
    wire(ax,[[719,98],[719,63]],b,5.548,14.38)
    for j,(x,y) in enumerate([(12,139),(290,147),(293,16),(422,16),(322,147),(633,146),(750,82)]):
        plate_rect(ax,[x-6,y-6,12,12],str(j+1),"#f7f7f7","#dedede",7.28,r=-1,z=5)


def draw_gateScores(ax,d,i):
    drawing_board(ax,404,181)
    rank=np.asarray(d["ranking"]);checks=np.asarray(d["accepted"])
    n,m=rank.shape;k=checks.shape[1]
    w=234/(m+k);h=75/n
    left=53+m*w
    tint_array(ax,53,3,m*w,75,rank,"#16ac7e")
    for j,s in enumerate(d["rows"]):
        y=78-(j+.5)*h
        sheet_note(ax,29,y,s,7.426,ha="right")
        plate_rect(ax,[32,y-h*.5,20,h],str(j+1),color(0),PAPER,7.63,tc=PAPER)
        for u,v in enumerate(checks[j]):
            x=left+u*w
            plate_rect(ax,[x,y-h/2,w,h],fc=[color(0),color(2),color(3),color(3)][u%4] if v else "#e76058",ec=PAPER,lw=.571)
            check_mark(ax,x+w/2,y,v,PAPER,min(w,h)*.313)
        sheet_note(ax,291,y,d["group"][j],7.56,ha="left")
        sheet_note(ax,321,y,d["groups"][["A","B","C"].index(d["group"][j])],7.63,ha="left")
    for j,s in enumerate([d["label"],*d["criteria"],*d["flags"]]):
        x=38.6 if not j else 53+w*(j-.5)
        sheet_note(ax,x,85,s,7.395,ha="left",va="bottom",rot=46,rotation_mode="anchor")
    tint_array(ax,384,91,13,73,np.linspace(1,.089,43).reshape(-1,1),"#11ad76","none",0)
    for t,v in enumerate([d["low"],"0.5",d["high"]]):sheet_note(ax,378,94+t*34,v,7.622,ha="right")


def draw_selectionFan(ax,d,i):
    drawing_board(ax,340,188)
    n=len(d["limits"])
    leaves=[]
    def point(t,r):return np.array([167+158*r*np.cos(t),4+149*r*np.sin(t)])
    for a,b,c in [(6,26,"#dadedf"),(26,67,"#dcebf3"),(67,84,"#e8eceb")]:
        ax.add_patch(patches.Wedge((167,4),147,a,b,fc=c,ec="none",alpha=.632))
    def visit(node,r,depth):
        if depth>45:raise ValueError("层级过多")
        if "leaf" in node:
            i=node["leaf"]
            a=np.deg2rad(178-(175*(len(leaves)+.5)/n));leaves.append(i)
            h=d["limits"][i]
            if i in d["other"] or i==d["highlight"]:
                light_orb(ax,*point(a,h),4.349 if i==d["highlight"] else 2.486,
                             "#ed3430" if i==d["highlight"] else "#2c70ac")
            return a,h
        h=r+(.692-r)*node["fraction"]
        children=[visit(node[s],h,depth+1) for s in ["left","right"]]
        for a,t in children:wire(ax,[point(a,h),point(a,t)],"#59636d",.398,0,z=1.27)
        v=np.linspace(children[0][0],children[1][0],13)
        wire(ax,point(v,h).T,INK,.528,0,z=1.32)
        return np.mean([x for x,y in children]),h
    visit(d["tree"],0,0)
    if sorted(leaves)!=list(range(n)):raise ValueError("叶节点编号从 0 到 n−1，不重不漏")
    plate_rect(ax,[2,133,148,51],fc="#ffffff",ec="#c3c5c8",lw=.501,r=5,z=2.363)
    sheet_note(ax,10,173,d["title"],8.36,b=True,ha="left")
    for k,s in enumerate(d["groups"]):sheet_note(ax,10,161-k*10,"• "+s,7.1,ha="left")
    for j,(s,c) in enumerate([(d["tag"],"#ed3430"),("Others","#2c70ac")]):
        light_orb(ax,254,169-j*18,4.226,c)
        sheet_note(ax,265,169-j*18,s,7.8,ha="left")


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
    'filterSteps': draw_filterSteps,
    'gateScores': draw_gateScores,
    'selectionFan': draw_selectionFan,
}
EXAMPLE = sample_cascade
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
