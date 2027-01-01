"""N271 · 隧道通风与热场剖面
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-71221-5/figures/4

python N271.py --data data.json --out figures --format svg pdf png
python N271.py --write-example copy.json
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
ID = 'N271'
SEED = 271
PALETTE = ['#f57913', '#f14b5a', '#59c362', '#98241a', '#b87b7d']
SIZE = (9.81, 9.99)
PANELS = [
    ('a', 'sectionCompare', (0.018, 0.619, 0.953, 0.348)),
    ('b', 'constraintFace', (0.082, 0.404, 0.179, 0.159)),
    ('c', 'constraintFace', (0.403, 0.404, 0.179, 0.159)),
    ('d', 'constraintFace', (0.721, 0.404, 0.179, 0.159)),
    ('e', 'costSurface', (0.044, 0.14, 0.231, 0.222)),
    ('f', 'costSurface', (0.363, 0.14, 0.232, 0.222)),
    ('g', 'costSurface', (0.681, 0.14, 0.23, 0.222)),
    ('h', 'choiceBand', (0.016, 0.029, 0.957, 0.094)),
]
MARKS = [[0.008, 0.995], [0.012, 0.603], [0.332, 0.603], [0.644, 0.603], [], [], [], []]
DESIGN = {'proj': {'costSurface': '3d'}, 'font': 7.46}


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



def grid3(ax,labels,angle,ratio,zoom=1.07,fs=7.43,pad=1.24):
    ax.view_init(elev=angle[0],azim=angle[1])
    ax.set_box_aspect(ratio,zoom=zoom)
    for j,(t,name) in enumerate(zip((ax.xaxis,ax.yaxis,ax.zaxis),labels)):
        t.set_major_locator(MaxNLocator(4 if j<2 else 3));t.set_label_text(name,fontsize=fs+.61);t.labelpad=pad
        t.set_tick_params(labelsize=fs,pad=-1.63,length=2.1)
        t.pane.set_facecolor("#f6f6f6")
        t._axinfo["grid"].update(color="#c6c6c6",linewidth=.51)


def sample_powerOptions(rng):
    centres = [[-0.285, -0.498], [0.285, -0.498]]
    x = np.linspace(-1, 1, 68)
    u, v = np.meshgrid(x, x)
    z = sum((1 / (((u - a) ** 2 + (v - b) ** 2) * 50 + 1) for a, b in centres))
    doc = dict(a=dict(centres=centres, x=x, cases=[dict(field=21 + z * 64 + 5 * (1 - v), summary=['Detailed field', 'Mesh / full', 'Runtime  521 s']), dict(field=21 + z * 59 + 7 * (1 - v), summary=['Reduced field', 'Mesh / compact', 'Runtime  48 s'])], heading=['Ventilation', 'Heat flow'], unit='°C'))
    captions = ['Round assembly', 'Stacked assembly', 'Insulated tunnel']
    for j in range(3):
        x = np.linspace(0, 3, 31)
        y = np.linspace(1, 8, 31)
        u, v = np.meshgrid(x, y)
        out = 1600 + 200 * j ** 3 + (312 + 127 * j) * (u + 0.4) ** 0.595 - 18 * v - 250 / (u + 0.236) + 65 * np.sin(v + u)
        cost = 499 / (j + 1) + 91 * (u - 1.77) ** 2 + (135 - j * 11) / (v * 0.68) + 8.4 * v
        data = dict(capacity=out, cost=cost, x=x, y=y, minimum=[1824, 2089, 3650][j], caption=captions[j], labels=['Wind speed (m/s)', 'Distance (km)', 'Output (A)', 'Cost (a.u.)'])
        doc['bcd'[j]] = data
        doc['efg'[j]] = dict(surface_from='bcd'[j])
    doc['h'] = dict(items=captions, foot='Minimise cost among feasible grid cells. The pentagon identifies the same candidate on both planes.', rule='Capacity limits and fields are independent inputs. Cost is reported in arbitrary units.')
    return doc


def draw_sectionCompare(ax,d,i):
    schematic(ax);x=np.asarray(d["x"]);u,v=np.meshgrid(x,x)
    for j,case in enumerate(d["cases"]):
        z=np.asarray(case["field"],float)
        q=ax.inset_axes([.034+.59*j,.314,.32,.691]);schematic(q);q.set_aspect("equal")
        q.set(xlim=(-1,1),ylim=(-1,1))
        shade=["#b68080","#890000"][j]
        circle=patches.Circle((0,0),.989,ec="#57242c",fc=shade,lw=.866)
        q.add_patch(circle)
        cm=colors.LinearSegmentedColormap.from_list("section",[shade,"#fe3000","#ffbc00","#fffbb5","#3fa5f1"])
        inside=z[(u*u+v*v)<.989**2]
        levels=np.linspace(np.min(z),np.max(z),26)
        field=q.contourf(u,v,z,levels,cmap=cm);field.set_clip_path(circle)
        q.contour(u,v,z,levels[::3],colors="#63394e" if j==0 else "#fdab20",linewidths=.418).set_clip_path(circle)
        for a,b in d["centres"]:
            for k in range(3):
                dx=.063*np.cos((k+.25)*np.pi*2/3);dy=.063*np.sin((k+.25)*np.pi*2/3)
                q.add_patch(patches.Circle((a+dx,b+dy),.061,fc="#f9c353",ec=INK,lw=.537))
                q.add_patch(patches.Circle((a+dx,b+dy),.029,fc="#a86040",ec=INK,lw=.32))
        if not j:
            gy,gx=np.gradient(z)
            use=(u*u+v*v)<.88
            step=np.s_[::5,::5]
            q.quiver(u[step],v[step],np.where(use,-gx,np.nan)[step],np.where(use,-gy,np.nan)[step],color="#523e38",width=.004,scale=63)
        b=inset_bar(q,field,[-.172 if not j else 1.116,.014,.043,.924],6.59,"vertical",levels[::4])
        if not j:b.ax.yaxis.set_ticks_position("left")
        b.ax.set_title(d["unit"],fontsize=7.07,pad=2.79)
        rect_text(ax,.009+.565*j,.012,.418,.277,color(4-j),case["summary"][0]+"\n"+"  ·  ".join(case["summary"][1:])+"\nRange  %.1f – %.1f "%(inside.min(),inside.max())+d["unit"],9.17,PAPER,bold=True)
        ax.text(.371+.232*j,.657,d["heading"][j],ha="center",va="center",weight="bold",fontsize=8.48)
    for y,c in [(.657,"#fdb51a"),(.143,"#871108")]:
        ax.add_patch(patches.FancyArrow(.446,y,.083,0,width=.037,head_width=.089,head_length=.021,fc=c,lw=0,length_includes_head=True))


def choice_cell(d):
    q=np.asarray(d["capacity"],float);z=np.asarray(d["cost"],float)
    u,v=np.meshgrid(vector(d["x"]),vector(d["y"]))
    if not q.shape==z.shape==u.shape or not np.isfinite(z+q).all():raise ValueError("请按同一网格提供成本与容量")
    if not np.any(q>=d["minimum"]):raise ValueError("没有满足最低容量的方案")
    k=np.unravel_index(np.argmin(np.where(q>=d["minimum"],z,np.inf)),q.shape)
    return u,v,q,z,k


def draw_constraintFace(ax,d,i):
    u,v,q,z,k=choice_cell(d)
    cs=ax.contourf(u,v,q,38,cmap=["YlOrBr_r","magma","viridis"][i-1])
    ax.contour(u,v,q,8,colors=INK,linewidths=.42)
    ax.contour(u,v,q,[d["minimum"]],colors=PAPER,linewidths=1.256)
    inset_bar(ax,cs,[1.064,0,.064,1],6.58,"vertical")
    ax.scatter(u[k],v[k],s=74.79,marker="p",clip_on=False,zorder=7,lw=1,ec=INK,fc=["#eb6970","#ffd364","#aae43d"][i-1])
    ax.set_title(d["labels"][2]+"   ≥ %.0f"%d["minimum"],fontsize=8.25,pad=3.4)
    ax.text(.067,.118 if v[k]>np.median(v) else .939,"Pick   %.0f"%q[k],transform=ax.transAxes,fontsize=8.41,va="top",weight="bold",bbox=dict(fc=PAPER,ec="none",alpha=.826,pad=1.55))
    axis_names(ax,dict(xlabel=d["labels"][0],ylabel=d["labels"][1]),7.98)


def draw_costSurface(ax,d,i):
    u,v,q,z,k=choice_cell(d)
    grid3(ax,[*d["labels"][:2],d["labels"][3]],(26,-113),(1.45,.929,.918),1.027,6.82,-1.67)
    ax.computed_zorder=False
    s=ax.plot_surface(u,v,z,cmap="inferno_r",lw=0,shade=False,antialiased=True)
    ax.scatter(u[k],v[k],z[k],c="#aff032",s=66,ec=INK,marker="p",depthshade=False,zorder=9)
    ax.text2D(.5,.902,"Min. cost   %.1f"%z[k],transform=ax.transAxes,fontsize=8.39,ha="center",weight="bold")
    inset_bar(ax,s,[1.028,.224,.051,.566],6.66,"vertical")


def draw_choiceBand(ax,d,i):
    schematic(ax)
    for j,label in enumerate(d["items"]):
        rect_text(ax,.012+.332*j,.599,.311,.381,color(j),label,9.38,PAPER,bold=True)
    for j,m in enumerate([d["foot"],d["rule"]]):
        ax.text(.013,.371-.247*j,m,fontsize=8.07,weight="bold" if not j else "normal")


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
    if source:=d.get("surface_from"):
        d.update(spec[source])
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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'choiceBand': draw_choiceBand,
    'constraintFace': draw_constraintFace,
    'costSurface': draw_costSurface,
    'sectionCompare': draw_sectionCompare,
}
EXAMPLE = sample_powerOptions
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
