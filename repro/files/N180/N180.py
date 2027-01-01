"""N180 · 实验空间的分布与降维对照
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09490-1/figures/5

python N180.py --data data.json --out figures --format svg pdf png
python N180.py --write-example copy.json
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
ID = 'N180'
SEED = 180
PALETTE = ['#166cac', '#ff6d13', '#21af35', '#fb1833', '#8654af', '#7199e8', '#ab6d47', '#444444']
SIZE = (11.784, 13.764)
PANELS = [
    ('a', 'logCloud', (0.102, 0.794, 0.307, 0.183)),
    ('b', 'profileSignals', (0.505, 0.795, 0.404, 0.181)),
    ('c', 'routeTree', (0.015, 0.271, 0.965, 0.468)),
    ('d', 'screenSurfaces', (0.013, 0.044, 0.276, 0.195)),
    ('e', 'screenSurfaces', (0.338, 0.044, 0.276, 0.195)),
    ('f', 'screenSurfaces', (0.661, 0.044, 0.276, 0.195)),
]
MARKS = [[0.008, 0.997], [0.454, 0.997], [0.008, 0.756], [0.01, 0.256], [0.334, 0.256], [0.66, 0.256]]
DESIGN = {'proj': {'screenSurfaces': '3d'}, 'font': 8.11, 'letter': 12}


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



def grid3(ax,labels,angle,ratio,zoom=1.07,fs=7.43,pad=1.24):
    ax.view_init(elev=angle[0],azim=angle[1])
    ax.set_box_aspect(ratio,zoom=zoom)
    for j,(t,name) in enumerate(zip((ax.xaxis,ax.yaxis,ax.zaxis),labels)):
        t.set_major_locator(MaxNLocator(4 if j<2 else 3));t.set_label_text(name,fontsize=fs+.61);t.labelpad=pad
        t.set_tick_params(labelsize=fs,pad=-1.63,length=2.1)
        t.pane.set_facecolor("#f6f6f6")
        t._axinfo["grid"].update(color="#c6c6c6",linewidth=.51)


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


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def route_symbol(ax,x,y,r,variant,c=INK,label="",fs=8,arms=3):
    """多边形图标，边与端点可单独编辑。"""
    k=5+int(variant)%2
    v=axis_poly(ax,x,y,r,k,90 if k==5 else 30)
    wire(ax,[*v,v[0]],c,.981,0)
    for a in range(1,k,2):
        line=.812*v[[a,(a+1)%k]]+.188*np.array([x,y])
        wire(ax,line,c,.716,0)
    for a in range(min(arms,k)):
        start=v[int((a*k/arms)+variant)%k]
        q=start-[x,y];u=start+.661*q
        wire(ax,[start,u,u+.497*q[::-1]*[1,-1]],c,1.014,0)
    if label:sheet_note(ax,x,y-2.11*r,label,fs,c,True)


def sample_sampleField(rng):
    m = 8
    seq = [rng.lognormal(-1.23 - 0.437 * j, 0.641, 190) for j in range(m)]
    doc = dict(a=dict(values=seq, labels=[str(3 + j * 2) for j in range(m)], threshold=0.039, xlabel='Components detected', ylabel='Intensity (relative)'))
    x = np.linspace(220, 445, 84)
    sig = []
    for j in range(14):
        centers = rng.uniform(222, 381, 3)
        width = rng.uniform(12, 39, 3)
        s = np.exp(-0.5 * ((x[:, None] - centers) / width) ** 2) @ rng.uniform(0.16, 0.825, 3)
        sig.append(dict(x=x, y=s, name='G' + str(j + 1)))
    doc['b'] = dict(series=sig, xlabel='Wavelength (nm)', ylabel='Absorbance')
    doc['c'] = dict(sites=names(13, 'G'), codes=rng.integers(0, 7, 13), category=[1, 0, 2, 0, 1, 2, 2, 0, 1, 2, 2, 1, 2], geometry=[[62, 433], [370, 433], [678, 433], [68, 304], [237, 304], [430, 304], [619, 304], [68, 161], [237, 161], [430, 161], [619, 161], [68, 43], [405, 43]], scale=[1.07, 0.91, 1, 0.68, 0.78, 0.87, 0.85, 0.73, 0.87, 0.91, 0.98, 0.69, 0.86], edges=[[1, 0], [1, 2], [1, 3], [1, 4], [3, 7], [4, 8], [5, 9], [6, 10], [7, 11], [9, 12], [4, 5], [5, 6]], tokens=['Route A', 'Route B', 'Group A', 'Group B', 'Subtype'])
    for j in range(3):
        x = np.linspace(0, 1, 14)
        y = np.linspace(0, 1, 17)
        u, v = np.meshgrid(x, y)
        mat = [0.144 + 0.54 * u * v + 0.086 * np.cos(v * 4.31) + 0.194 * k for k in range(3)] if j == 0 else [0.133 + 0.109 * np.sin(v * 3.7 - u * 4.01) + 0.212 * k + 0.065 * u ** 2 for k in range(4)] if j == 1 else [0.061 + 0.115 * (1 + np.sin((u - v) * 3.11)) + 0.194 * k + 0.18 * v ** 2 for k in range(3)]
        p = rng.random((13, 3))
        doc['def'[j]] = dict(x=x, y=y, iso=mat, rotated=j == 1, locations=p, weight=(p[:, 0] + p[:, 2]) * 0.5, axes=['Index A', 'Index B', 'Index C'], bar='Score')
    return doc


def draw_logCloud(ax,d,i):
    m=len(d["values"])
    if min(min(v) for v in d["values"])<=0:raise ValueError("对数坐标只接受正数")
    ax.boxplot(d["values"],tick_labels=d["labels"],widths=.729,patch_artist=True,notch=True,
               boxprops=dict(fc="#686d71",ec="#4a5055"),medianprops=dict(color="#e0d780"),
               whiskerprops=dict(color="#555555"),flierprops=dict(ms=1.9,marker="d",mfc=INK))
    for j,a in enumerate(d["values"]):
        dx=np.sin(np.arange(len(a))*21.62)*.233*np.cos(np.arange(len(a))*.533)
        ax.scatter(j+1+dx,a,c="#4298ed",s=3.66,alpha=.49,lw=0,zorder=2.38)
    ax.set_yscale("log");ax.axhline(d["threshold"],color="#20a93e",ls="--",lw=1.22);axis_names(ax,d,9.6)


def draw_profileSignals(ax,d,i):
    for j,s in enumerate(d["series"]):
        ax.plot(*paired(s),c=color(j),lw=1.02,ls="-" if j<len(PALETTE) else "--",label=s["name"])
    axis_names(ax,d,9.6)
    ax.legend(loc="upper right",fontsize=7.885,ncols=2,labelspacing=.286,handletextpad=.432,columnspacing=.86,bbox_to_anchor=(1.031,1.04))


def draw_routeTree(ax,d,i):
    drawing_board(ax,745,493)
    a=d["tokens"]
    geometry=np.asarray(d["geometry"],float)
    for j in (0,2,9):
        x,y=geometry[j];plate_rect(ax,[x-53,y-48,106,96],fc=["#e2e1ee","#f5f4d6","#f9d6d7"][(0,2,9).index(j)],ec="none")
    for j,(x,y) in enumerate(geometry):
        c=[INK,"#2958b1","#de1d38"][d["category"][j]]
        route_symbol(ax,x,y,16.093*d["scale"][j],d["codes"][j],c,d["sites"][j],9.34,4)
        if j in [1,4,5,6,8,9,10,12]:
            for side in [-1,1]:
                wire(ax,[(x+side*17,y),(x+side*34,y+11),(x+side*51,y),(x+side*62,y+6)],c,.977,0)
                sheet_note(ax,x+side*42,y+21,"R"+str(j+1),7.9,c)
    for j,(src,dst) in enumerate(d["edges"]):
        p,q=geometry[[src,dst]];vec=q-p
        unit=vec/max(.01,np.linalg.norm(vec))
        m=74 if abs(unit[0])>.5 else 46
        if np.linalg.norm(vec)>2*m:wire(ax,[p+unit*m,q-unit*m],INK,.961,8.63)
        if j in (0,1,4,5):
            sheet_note(ax,*((p+q)*.5+([0,23] if j<2 else [45,0])),a[[0,1,4,5].index(j)],9.31)
    plate_rect(ax,[288,383,164,91],fc="none",ec="#20b47c",lw=.955)
    plate_rect(ax,[550,3,167,84],fc="none",ec=INK,r=4)
    route_symbol(ax,594,49,18.7,1,"#214a91")
    sheet_note(ax,666,46,a[4],11.42)


def draw_screenSurfaces(ax,d,i):
    x=vector(d["x"]);y=vector(d["y"]);u,v=np.meshgrid(x,y)
    b=np.asarray(d["iso"],float)
    if b.ndim!=3 or b.shape[1:]!=u.shape:raise ValueError("每张曲面按行 Y、列 X 输入高度")
    edges=np.asarray(d["locations"],float);s=vector(d["weight"])
    grid3(ax,d["axes"],(28,-49),[1,1,1],1.028,6.88,-1.84)
    for j,w in enumerate(b):
        xyz=(w,u,v) if d["rotated"] else (u,v,w)
        c=blend("#e0e93d" if d["rotated"] else "#028d8b","#288e8e",j/max(len(b)-1,1))
        ax.plot_surface(*xyz,color=c,alpha=.481,shade=False,edgecolor=(*c,.17),linewidth=.176)
    p=ax.scatter(*edges.T,c=s,s=14+57*s,cmap="viridis",vmin=0,vmax=1,ec=INK,lw=.41,depthshade=False)
    if i==5:
        cb=inset_bar(ax,p,[1.061,.34,.023,.511],7.42,"vertical")
        cb.ax.set_title(d["bar"],fontsize=7.88,pad=4.15)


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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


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
    'logCloud': draw_logCloud,
    'profileSignals': draw_profileSignals,
    'routeTree': draw_routeTree,
    'screenSurfaces': draw_screenSurfaces,
}
EXAMPLE = sample_sampleField
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
