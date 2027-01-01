"""S16 · 多源物种记录的交集图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13721986/figure/F2/

python S16.py --data data.json --out figures --format svg pdf png
python S16.py --write-example copy.json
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
ID = 'S16'
SEED = 1016
PALETTE = ['#5ec4bc', '#9cb985', '#00919f', '#c8c95c', '#418823', '#813d16', '#fb8838', '#b85824', '#356500']
SIZE = (13.08, 13.21)
PANELS = [
    ('a', 'intersectionGrid', (0.023, 0.031, 0.958, 0.949)),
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


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def sample_incidence(rng):
    items = []
    categories = ['Amphibia', 'Aves', 'Fish', 'Mammalia', 'Reptilia', 'Arachnida', 'Lepidoptera', 'Invertebrates', 'Plants']
    for j, k in enumerate([9, 18, 21, 11, 15, 5, 5, 9, 19]):
        subset = rng.choice(np.arange(1, 32), k, replace=False)
        seq = np.arange(1, k + 1, dtype=float)
        values = np.maximum(1, rng.poisson((457 + 134 * j) * seq ** (-[1.4, 0.97, 1.24, 1.8, 0.9, 2.4, 2, 1.65, 1.85][j])))
        items.append(dict(label=categories[j], icon=j, sets=['Survey', 'Inventory', 'Trade', 'Audit', 'Registry'], membership=[[int(m >> v) & 1 for v in range(5)] for m in subset], count=values))
    return dict(a=dict(rows=items, keys=['Source totals', 'Number of records\nper unique intersection', 'Coloured dots\nindicate membership']))


def animal_badge(q,k,tone):
    schematic(q)
    def poly(xy):
        q.add_patch(patches.Polygon(xy,fc=tone,ec=tone,lw=.399))
    def ellipse(x,y,w,h,a):
        q.add_patch(patches.Ellipse((x,y),w,h,angle=a,fc=tone,ec="none"))
    if k in (0,1,3,8):
        path=np.array(icon_paths()[{0:0,1:1,3:2,8:3}[k]])
        poly((path-path.min(0))/np.ptp(path,axis=0)*.87+.038)
        if k==8:
            for j in range(4):ellipse(.23+.17*j,.663,.116,.465,17-11*j)
    elif k==2:
        poly([(.09,.557),(.228,.707),(.49,.76),(.744,.607),(.954,.912),(.862,.5),(.947,.081),(.713,.393),(.45,.268),(.218,.381)])
        poly([(.319,.689),(.623,.974),(.531,.679)]);poly([(.327,.401),(.507,.058),(.578,.346)])
        ellipse(.451,.519,.708,.435,0);q.scatter(.228,.592,s=5,c=PAPER)
    elif k==4:
        t=np.linspace(0,1,88);q.plot(.094+.824*t,.46+.129*np.sin(t*7),lw=3.4,c=tone)
        ellipse(.455,.51,.471,.167,-34);ellipse(.815,.478,.266,.137,26)
        for j in [-1,1]:
            for x in [.322,.601]:
                q.plot([x,x-.028,x+.076],[.456,.451+.193*j,.466+.316*j],c=tone,lw=2.57)
                for a in [-1,1]:q.plot([x+.076,x+.157],[.466+.316*j,.466+.316*j+a*.076],c=tone,lw=1.11)
    elif k in (5,6,7):
        ellipse(.487,.477,.142,.43,0);ellipse(.472,.636,.172,.171,0)
        for s in [-1,1]:
            if k==6:
                ellipse(.5+s*.22,.624,.362,.702,-53*s);ellipse(.5+s*.142,.267,.329,.421,-27*s)
            else:
                ellipse(.491,.396,.265,.348,0)
                for j in range(4 if k==5 else 3):
                    q.plot([.49,.49+s*(.198+.04*j),.473+s*(.296+.039*j)],[.48,.291+.159*j,.085+.268*j],c=tone,lw=1.395)
            q.plot([.48,.469+s*.116,.49+s*.27],[.593,.87,.967],c=tone,lw=1.08)
    else:
        for j in range(4):plate_rect(q,[.111+.206*j,.067,.175,.164*(j+1)],fc=tone,ec="none")


def draw_intersectionGrid(ax,d,i):
    schematic(ax)
    for j,s in enumerate(d["rows"]):
        x=.516*(j//5);y=.811-.204*(j%5)
        col=color(j);n=len(s["sets"]);count=vector(s["count"]);m=np.asarray(s["membership"],int)
        if m.shape!=(len(count),n) or not np.isin(m,[0,1]).all() or not m.any(axis=1).all() or len(np.unique(m,axis=0))!=len(count) or min(count)<0:
            raise ValueError("每个组合只能出现一次，成员关系填 0 或 1，计数须非负")
        order=np.argsort(-count);m=m[order];count=count[order]
        sheet_note(ax,x,y+.178,s["label"],12.74,col,True,"left",ital=True)
        sheet_note(ax,x+.027,y+.121,"Total\n"+f"{count.sum():,.0f}",9.37,blend(col,INK,.23),True)
        sheet_note(ax,x+.028,y+.076,"Shared\n"+f"{count[m.sum(1)>1].sum():,.0f}",6.82,col,True)
        animal_badge(ax.inset_axes([x+.059,y+.073,.098,.088]),s["icon"],col)
        levels=np.arange(n)[::-1]
        b=subpanel(ax,[x+.001,y+.005,.124,.051],5.37,ticks=3)
        b.barh(levels,m.T @ count,color=col,height=.6);b.invert_xaxis()
        b.set_yticks(levels,s["sets"],fontsize=5.09);b.yaxis.tick_right();b.tick_params(length=0,pad=1.69)
        b.spines[:].set_visible(False);b.set_ylim(-.531,n-.444)
        u=subpanel(ax,[x+.191,y+.071,.282,.086],5.47,ticks=3)
        xs=np.arange(len(m))
        u.bar(xs,count,color=col,width=.883)
        for a,v in enumerate(count):
            if len(m)<17 or a<6:
                u.text(a,v+.031*max(count),f"{v:g}",fontsize=5.11,ha="center",va="bottom")
        u.spines[:].set_visible(False);u.set(xlim=(-.547,len(m)-.453),xticks=[],ylim=(0,max(count)*1.213))
        u.tick_params(length=1.21,width=.411)
        g=subpanel(ax,[x+.191,y+.005,.282,.051])
        g.set(xlim=u.get_xlim(),ylim=b.get_ylim());g.set_axis_off()
        for t,row in enumerate(m):
            selected=levels[row>0]
            g.plot([t,t],[selected.min(),selected.max()],lw=1.446,c=col)
            g.scatter([t]*n,levels,s=10.88,fc=np.where(row>0,col,PAPER),ec=np.where(row>0,col,INK),lw=.656,zorder=3)
        if j in (0,1,3,5,6,8):
            u.annotate("Top group   %.1f%%"%(100*count[0]/max(1,count.sum())),(0,count[0]),xytext=(.568,.835),
                    textcoords="axes fraction",fontsize=7.15,arrowprops=dict(arrowstyle="->",lw=.82,connectionstyle="arc3,rad=.21"))
    for j,w in enumerate(d["keys"]):
        sheet_note(ax,.599+j*.155,.107,w,8.22,b=True)
        if j==0:
            for k in range(4):plate_rect(ax,[.549+.014*k,.068-.012*k,.096-.014*k,.007],fc=color(5),ec="none")
        elif j==1:
            for k in range(5):plate_rect(ax,[.714+.017*k,.026,.011,.011*(5-k)],fc=color(6),ec="none")
        else:
            for k in range(4):ax.scatter([.887,.909,.931],[.032+.012*k]*3,s=17,fc=[color(7) if n==k or n==1 and k==2 else PAPER for n in range(3)],ec=INK,lw=.617)


def icon_paths():
    return [
      [[0,1],[.14,.37],[.78,.04],[1.8,0],[1.25,.26],[1.93,.37],[1.72,.66],[2,.76],[2.25,.42],[2.06,.11],[2.62,.18],[2.45,.46],[2.01,.94],[2.59,1.19],[3.03,1.29],[2.92,1.71],[2.49,1.87],[2.32,2.14],[2.03,2.17],[1.79,1.97],[1.53,1.95],[.79,1.72],[.33,1.45]],
      [[0,0],[1.04,1.22],[1.46,1.6],[1.94,1.76],[2.07,2.02],[2.31,2.15],[2.56,2.06],[2.65,1.9],[3.03,1.81],[2.64,1.7],[2.6,1.34],[2.3,1.02],[1.87,.79],[2.06,.31],[2.33,.273],[2.03,.18],[1.87,.23],[1.78,.73],[1.58,.73],[1.65,.22],[1.9,.14],[1.57,.086],[1.45,.65],[1.1,.65],[.42,0],[.42,.16]],
      [[0,.73],[.28,1.13],[1.26,1.19],[1.75,1.31],[2.13,1.8],[2.35,2.04],[2.34,2.36],[2.52,2.13],[2.72,2.38],[2.71,2.07],[3.09,1.81],[2.92,1.59],[2.64,1.59],[2.47,1.14],[2.19,.88],[2.14,0],[1.95,.01],[1.92,.69],[1.76,.72],[1.62,.13],[1.42,.12],[1.53,.77],[.72,.85],[.68,.01],[.49,.01],[.42,.62],[.26,.4],[.25,.03],[.07,.03],[.14,.69],[-.16,.47],[-.56,.15],[-.44,.53]],
      [[0,1.1],[.53,.91],[1.19,.32],[.59,1.22],[.52,1.86],[1,1.67],[1.54,.48],[1.35,1.69],[1.68,2.18],[1.98,1.74],[1.79,.44],[2.4,1.5],[2.87,1.85],[2.85,1.25],[2.12,.34],[2.98,.91],[3.48,1.13],[3.11,.5],[2.38,.13],[1.69,0],[.83,.09],[.31,.43]],
      [[0,.46],[.72,1.33],[.22,1.13],[.87,1.96],[.46,1.86],[1.09,2.86],[1.8,1.84],[1.31,1.99],[2.02,1.11],[1.58,1.37],[2.34,.46],[1.29,.71],[1.3,0],[1.05,0],[1.05,.7]]]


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
    'intersectionGrid': draw_intersectionGrid,
}
EXAMPLE = sample_incidence
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
