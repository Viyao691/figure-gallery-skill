"""N347 · 语义分组与不确定性评估
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-07421-0/figures/1

python N347.py --data data.json --out figures --format svg pdf png
python N347.py --write-example copy.json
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
ID = 'N347'
SEED = 347
PALETTE = ['#E0F4FB', '#3B5998', '#53AE8C', '#96A6C8']
SIZE = (12.981, 12.621)
PANELS = [
    ('a', 'groupAnswers', (0.011, 0.672, 0.975, 0.312)),
    ('b', 'nestedAnswer', (0.011, 0.036, 0.975, 0.597)),
]
MARKS = [[0.007, 0.992], [0.007, 0.645]]
DESIGN = {'letter': 15}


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



def sample_answerSets(rng):
    a = dict(labels=['Semantic entropy', 'User question', 'Generate', 'Group by\nmeaning', 'Answers', 'Probability', 'Individual answers', 'Merged answers'], question='Where is the\nEiffel Tower?', answers=['Paris', 'It’s Paris', 'Capital of France', 'Rome', 'It’s Rome', 'Berlin'], group=[0, 0, 0, 1, 1, 2], weights=[0.32, 0.279, 0.102, 0.131, 0.089, 0.079])
    b = dict(labels=['Application to a short report', 'User question', 'Extract', 'Source facts', 'Possible questions', 'Answers grouped by meaning', 'Relative\nfrequency', 'Consistent', 'Disagreement'], user='Which link failed?', report='A rail service\nincident delayed\ntrains in the\nwestern suburb.\n\nThe rail link\nbetween Forest\nand Bridge was\nclosed on day 3.\n\nPassenger services\nwere diverted\nthrough Central.\n\nThe main road\nremained open.\n\nA shuttle replaced\nthe local train\nuntil day 5.\n\nAll lines returned\nto regular service\non day 6.', facts=['Rail services were\ndisrupted.', 'The route closed\non day 3.'], keys=['Service', 'Affected link', 'Closure day', 'Date of closure'], questions=['Which service\nwas disrupted?', 'Which link\nwas affected?', 'When did the\nroute close?', 'What day was it?'], answer=[['Rail transport', 'Rail services', 'Local trains'], ['Forest to Bridge', 'Bridge–Forest', 'Main road'], ['Day 3', 'The third day', 'Three'], ['Day 2', 'Day 3', 'Day 5']], groups=[[0, 0, 0], [0, 0, 1], [2, 2, 2], [1, 3, 4]])
    return dict(a=a, b=b)


def draw_groupAnswers(ax,d,i):
    drawing_board(ax,715,208);t=d["labels"];blue="#26419a"
    p=np.asarray(d["weights"],float);idx=np.asarray(d["group"]);labels=d["answers"]
    if min(p)<0 or p.sum()<=0 or len(p)!=len(idx) or len(p)!=len(labels):raise ValueError("回答、组号和非负权重需一一对应")
    p=p/p.sum();order=np.argsort(idx,kind="stable");pal=["#4da889","#fd9a19","#ae3968","#1a76b2"]
    def entropy(a):
        v=np.asarray(a);v=v[v>0]
        return -np.sum(v*np.log2(v))
    sheet_note(ax,22,199,t[0],13.175,ha="left")
    sheet_note(ax,50,122,t[1],10.819)
    plate_rect(ax,[1,69,92,40],d["question"],"#e6eaf0",blue,10.761,1.18)
    for x in [133,437]:
        system_glyph(ax,x,89,14.36,blue,"robot")
        wire(ax,[(x-38,89),(x-15,89)],blue,.96,0)
        wire(ax,[(x+15,89),(x+36,89)],blue,.96,6.52)
    sheet_note(ax,133,122,t[2],11.155)
    sheet_note(ax,437,136,t[3],10.975)
    wire(ax,[(226,20),(226,6),(437,6),(437,70)],blue,.891,6.72)
    for j,x in enumerate([171,478]):
        seq=order if j else np.arange(len(p));hh=137/len(p);u=x+117
        groups=list(dict.fromkeys(idx[seq])) if j else seq
        mass=[p[idx==k].sum() if j else p[k] for k in groups]
        wire(ax,[(x,172),(x,180),(x+230,180),(x+230,172)],INK,.86,0,":")
        sheet_note(ax,x+115,191,t[6+j]+f"  ·  H = {entropy(mass):.2f}",11.312)
        sheet_note(ax,x+57,165,t[4],11.721)
        sheet_note(ax,x+174,165,t[5],11.721)
        for k,n in enumerate(seq):
            c=pal[int(idx[n])%len(pal)] if j else pal[0];y=155-(k+1)*hh
            plate_rect(ax,[x,y+1,115,hh-2],labels[n],blend(c,PAPER,.871),"none",10.388)
            if j:plate_rect(ax,[x,y+1,4,hh-2],fc=c,ec="none")
        r=155;wire(ax,[(u,r),(u,18)],blue,.798,0)
        for k,v in zip(groups,mass):
            h=hh*(np.sum(idx==k) if j else 1);c=pal[int(k)%len(pal)] if j else pal[0]
            plate_rect(ax,[u,r-.5*h-7,108*v,14],fc=blend(c,PAPER,.891),ec=c,lw=.927)
            sheet_note(ax,u+101,r-.5*h,f"{v:.0%}",8.163,ha="right")
            r-=h;wire(ax,[(u,r),(u+109,r)],"#777777",.681,0)


def draw_nestedAnswer(ax,d,i):
    drawing_board(ax,715,389);t=d["labels"];blue="#2544a0";green="#36a685";pal=[green,"#fe9e1b","#1b94d8","#db5d54","#a04062"]
    sheet_note(ax,21,382,t[0],12.594,ha="left")
    sheet_note(ax,339,361,t[1],11.556)
    plate_rect(ax,[264,322,150,26],d["user"],"#ebecf0",blue,10.973,1.238)
    wire(ax,[(339,322),(339,310),(58,310),(58,289)],blue,1.06,7.859)
    system_glyph(ax,95,311,10.915,blue,"robot")
    for x,k in [(95,2),(190,3),(333,4),(504,5),(657,6)]:sheet_note(ax,x,330 if k==2 else 300,t[k],10.116)
    plate_rect(ax,[1,2,119,284],d["report"],"#e5e9ed",blue,8.984,.926)
    for j,y in enumerate([216,71]):
        plate_rect(ax,[131,y-67,115,133],"","#e7f2ee",green,9.873)
        sheet_note(ax,188,y,f"{j+1}  /  2\n"+d["facts"][j],10.043)
        wire(ax,[(246,y),(261,y)],green,.9,0)
        if j:wire(ax,[(126,143),(692,143)],INK,.981,0,":")
        for l in range(2):
            k=2*j+l;v=y+34-68*l
            wire(ax,[(261,y),(261,v),(277,v)],blue,.964,6.989)
            plate_rect(ax,[277,v-29,109,58],d["questions"][k],PAPER,INK,10.189)
            sheet_note(ax,331,v+20,d["keys"][k],9.438,INK,True)
            a=d["answer"][k];g=d["groups"][k];height=59/len(a)
            if len(a)!=len(g) or not len(a):raise ValueError("回答及组号应一一对应")
            for n,m in enumerate(np.argsort(g,kind="stable")):
                w=v+29-(n+.5)*height;shade=pal[g[m]%len(pal)]
                wire(ax,[(386,v),(399,v),(399,w),(412,w)],blue,.866,0)
                plate_rect(ax,[412,w-height*.432,197,height*.864],a[m],blend(shade,PAPER,.872),"none",9.98)
                light_orb(ax,412,w,2.71,shade,edge=blue)
            wire(ax,[(622,v-29),(622,v+29)],blue,.908,0)
            for h,r in enumerate(sorted(set(g))):
                p=g.count(r)/len(g);c=pal[r%len(pal)]
                plate_rect(ax,[622,v+13-h*19,61*p,14],fc=blend(c,PAPER,.878),ec=c)
                for u in range(g.count(r)):light_orb(ax,629+u*15,v+20-h*19,2.536,c)
            sheet_note(ax,701,v,str(len(set(g)))+" grp",8.449,rot=90)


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


def system_glyph(ax,x,y,r,c,mode,z=3):
    """用局部单位绘制文档、终端、工具及流程符号。"""
    def xy(dx,dy):return (x+r*dx,y+r*dy)
    def seg(*v,width=.85,tone=c):wire(ax,[xy(*p) for p in v],tone,width,0,z=z+.525)
    def box(dx,dy,w,h,fc=PAPER,ec=c,curve=.0,level=z,lw=.873):
        plate_rect(ax,[*xy(dx,dy),r*w,r*h],fc=fc,ec=ec,r=curve*r,z=level,lw=lw)
    if mode in ("doc","multi","code","stats"):
        for j in range(2 if mode=="multi" else 0,-1,-1):
            box(-.71-.18*j,-.983-.18*j,1.411,1.89,level=z-.124*j)
        for k in range(6):
            if mode=="stats":box(-.51+k*.163,-.798,.106,[.46,1.08,.82,.34,.68,1.358][k],c,"none",level=z+.631)
            else:
                u=-.502+.14*(mode=="code" and k%3!=0);v=.573-k*.224
                seg((u,v),(.51-.15*(k%3),v),tone=["#e12480","#0da6b4","#4c6a97"][k%3] if mode=="code" else c)
    elif mode=="robot":
        box(-.68,-.517,1.36,1.048,PAPER,c,.118)
        for dx in (-.373,.373):
            box(dx-.145,-.093,.272,.291,c,c,-1,z+.16)
            seg((dx,-.56),(dx-.17*np.sign(dx),-.887))
            seg((2*dx,.147),(2.342*dx,.512))
        seg((0,.551),(0,.819))
        box(-.101,.802,.202,.204,c,c,-1)
        seg((-.19,-.28),(.19,-.28))
    elif mode=="circle":
        box(-.52,.115,1.04,1.05,c,c,-1)
        box(-.46,.418,.908,.346,PAPER,"none",.06,z+.184)
        box(-1,-.706,2,.704,c,c,.244)
        for s in (-1,1):seg((s*.553,-.09),(s*.27,-.651),tone=PAPER)
    elif mode=="db":
        for j in range(3):
            box(-.841,-.787+j*.531,1.688,.586,c,PAPER)
            box(-.841,-.426+j*.531,1.688,.47,c,PAPER,-1,z+.282+j*.041)
    elif mode=="gear":
        for j,t in enumerate([.0,.46,1.044]):
            p=np.array(xy([-.417,.551,.312][j],[-.485,-.211,.649][j]))
            q=np.linspace(.0,2*np.pi,48,endpoint=False)
            v=p+r*np.c_[np.cos(q),np.sin(q)]*(.453+.067*np.sign(np.sin(q*10+t)))[:,None]
            shape_fill(ax,v,PAPER,c,.649,z+.235)
            plate_rect(ax,[*(p-.224*r),.448*r,.448*r],fc=PAPER,ec=c,z=z+.36,r=-1)
    elif mode=="arm":
        for a,b in [((-.68,-.53),(-.157,.33)),((-.157,.33),(.526,.564)),((.526,.564),(.781,-.283))]:
            seg(a,b,width=2.92)
            box(a[0]-.196,a[1]-.195,.382,.382,PAPER,c,-1,z+.671)
        box(-1,-.81,.982,.33,c,c)
    else:
        box(-1,-.623,2,1.416,PAPER,c,.115)
        seg((0,-.613),(0,-.932));seg((-.618,-.931),(.631,-.931))
        for j in (-1,1):seg((.32*j,-.257),(.691*j,.075),(.32*j,.426))
        seg((-.153,-.262),(.122,.455))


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
    'groupAnswers': draw_groupAnswers,
    'nestedAnswer': draw_nestedAnswer,
}
EXAMPLE = sample_answerSets
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
