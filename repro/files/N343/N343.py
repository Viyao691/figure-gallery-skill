"""N343 · 论文到交互式助手的转换流程
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-11044-y/figures/1

python N343.py --data data.json --out figures --format svg pdf png
python N343.py --write-example copy.json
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
ID = 'N343'
SEED = 343
PALETTE = ['#FBE6DB', '#5294E2', '#0E2035', '#3B5775']
SIZE = (12.784, 11.517)
PANELS = [
    ('a', 'paperAgent', (0.012, 0.38, 0.977, 0.607)),
    ('b', 'agentSteps', (0.012, 0.038, 0.977, 0.303)),
]
MARKS = [[0.004, 0.996], [0.004, 0.348]]
DESIGN = {'letter': 12.79}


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


def sample_paperAgent(rng):
    a = dict(labels=['Input papers', 'Paper2MCP', 'Paper MCP servers', 'Remote server', 'MCP tools', 'MCP resources', 'MCP prompts', 'Paper agent', 'Connect to an agent\nwith tool support', 'Research with paper agents', 'paper_mcp.py', 'Code archive'], tools=['Tool 1', 'Tool K'], items=['Manuscript', 'Repository link', 'Supplementary data'], tasks=['Scientific task 1', 'Scientific task 2', 'Reproduce figure'], chat=['User  ·  Apply the method to\nmy data', 'Agent  ·  Analysis and summary'], values=rng.exponential(0.11, 160) ** 1.3)
    b = dict(steps=['Paper', 'Codebase', 'Environment\nagent', 'Configured\nenvironment', 'Extraction\nagent', 'Implemented tools', 'Test', 'Testing\nagent', 'Server file', 'Paper agent'], actions=['Locate\nrepository', 'Remote\nserver', 'Connect\nto AI', 'Refine', 'Data hub'], icons=['doc', 'multi', 'robot', 'screen', 'robot', 'gear', 'stats', 'robot', 'code', 'robot'], repeat=True)
    return dict(a=a, b=b)


def draw_paperAgent(ax,d,i):
    drawing_board(ax,720,392);s=d["labels"];cs=["#fbe6db","#dbf5d5","#cbf0fc"];t="#6f7376"
    sheet_note(ax,39,357,s[0],10.49)
    system_glyph(ax,43,319,24,"#35496d","multi")
    wire(ax,[(36,285),(36,212),(102,212)],INK,1,8.31)
    sheet_note(ax,72,223,s[1],9.625)
    sheet_note(ax,277,384,s[2],10.523,b=True)
    for k in reversed(range(3)):
        plate_rect(ax,[147-16*k,92-16*k,279,282],"","#fbfbfa",t,lw=.75,pattern="--")
    system_glyph(ax,212,353,11,INK,"code")
    sheet_note(ax,290,353,s[10],10.34,ital=True)
    for j,y in enumerate([298,236]):plate_rect(ax,[157,y,258,43],d["tools"][j],cs[0],"none",11.877,r=6.363)
    sheet_note(ax,285,288,"…",8.59)
    for j,(item,task) in enumerate(zip(d["items"],d["tasks"])):
        for x,text,c in [(157,item,cs[1]),(289,task,cs[2])]:
            plate_rect(ax,[x,193-j*41,125,34],text,c,"none",9.251,r=4)
    for j,x in enumerate([131,218,305]):plate_rect(ax,[x,26,80,20],s[4+j],cs[j],"none",9.318)
    wire(ax,[(429,363),(536,363)],INK,1.027,9.31)
    sheet_note(ax,482,376,s[3],9.521)
    sheet_note(ax,577,363,s[11],10.721)
    wire(ax,[(579,348),(579,302)],INK,1.063,8.87)
    sheet_note(ax,598,327,s[8],9.808,ha="left")
    sheet_note(ax,595,282,s[9],10.651)
    for k in reversed(range(3)):
        plate_rect(ax,[509-14*k,44-13*k,196,226],fc="#f1f0f1",ec="#33344a",lw=.97)
    sheet_note(ax,614,254,s[7],10.606,b=True)
    system_glyph(ax,543,255,11.3,"#021639","robot")
    plate_rect(ax,[518,195,177,45],d["chat"][0],"#f6e5f2","none",10.591,r=7)
    plate_rect(ax,[518,53,177,135],fc="#e7eef7",ec="none",r=8.584)
    sheet_note(ax,607,170,d["chat"][1],9.056)
    g=subpanel(ax,[542/720,80/392,141/720,75/392],fs=5.889,ticks=3)
    g.set_zorder(5)
    g.plot(d["values"],color="#5684b7",lw=.845)
    g.margins(x=.03,y=.09)


def draw_agentSteps(ax,d,i):
    drawing_board(ax,720,188)
    steps=[(26,88),(141,88),(188,155),(266,155),(188,34),(266,34),(337,88),(401,161),(452,88),(675,88)]
    for j,(x,y) in enumerate(steps):
        system_glyph(ax,x,y,19.463 if j!=9 else 23.8,["#253345","#305da2"][j in (1,2,4,7,9)],d["icons"][j])
        if j in (2,4,7):
            sheet_note(ax,x-27,y,d["steps"][j],9.686,ha="right")
        else:sheet_note(ax,x,y-30,d["steps"][j],9.268,va="top")
    for a,b in [(0,1),(1,3),(1,5),(3,6),(5,6),(6,8),(8,9)]:
        v=np.array(steps[a]);w=np.array(steps[b]);u=(w-v)/np.linalg.norm(w-v)
        wire(ax,[v+u*26,w-u*26],INK,.995,8.739)
    for j,x in enumerate([85,514,611]):sheet_note(ax,x,110,d["actions"][j],9.775)
    sheet_note(ax,566,77,d["actions"][4],8.985)
    if d["repeat"]:
        for j in (1,-1):wire(ax,[(339,136+j*17),(339,136-j*17)],INK,.837,6.81,bend=1.04)
        sheet_note(ax,339,136,d["actions"][3],6.454)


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'agentSteps': draw_agentSteps,
    'paperAgent': draw_paperAgent,
}
EXAMPLE = sample_paperAgent
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
