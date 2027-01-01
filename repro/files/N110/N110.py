"""N110 · 产品存量与废弃物流的分层拆解
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s43247-025-02169-5/figures/4

python N110.py --data data.json --out figures --format svg pdf png
python N110.py --write-example copy.json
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
ID = 'N110'
SEED = 110
PALETTE = ['#48cdb7', '#feeb78', '#9941b4', '#76aad8', '#1e6d2c', '#dd6316', '#bcebff', '#cecbe8', '#758c98']
SIZE = (12.18, 7.26)
PANELS = [
    ('a', 'materialStreams', (0.021, 0.061, 0.956, 0.882)),
]
MARKS = [[]]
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


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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



def cubic_flow(ax,a,b,c,d,r,tint,alpha,lw=0,edge="none",bow=.47):
    """上下边界同宽，宽度单位与节点高度一致。"""
    s=(c-a)*bow
    path=Shape([(a,b),(a+s,b),(c-s,d),(c,d),(c,d+r),(c-s,d+r),(a+s,b+r),(a,b+r),(a,b)],
               [1,4,4,4,2,4,4,4,79])
    ax.add_patch(patches.PathPatch(path,fc=tint,alpha=alpha,lw=lw,ec=edge))


def sample_materialStreams(rng):
    regions = names(9, 'Region ')
    size = np.array([81, 41, 9, 3, 14, 7, 24, 31, 66], float)
    flows = np.array([rng.dirichlet([1, 1.57, 6, 4, 2.16]) * x for x in size])
    return dict(a=dict(flow=flows, stocks=[0.64, 58, 20, 9.5, 14, 1.3, 10], areas=regions, headers=['Trade', 'Unmanaged', 'Landfill', 'Treatment', 'Recycling'], categories=['Packing', 'Buildings', 'Transport', 'Electronics', 'Home', 'Farming', 'Other'], title='Material flows', unit='Mt'))


def miniature_streams(ax,values,names,tones,maximum=None):
    """每条带连接一个来源与一个去向。宽度按矩阵单元格决定。"""
    schematic(ax)
    v=np.atleast_2d(values)
    if v.shape[1]!=len(names) or not np.isfinite(v).all() or np.min(v)<0:raise ValueError("来源和去向的数量不符或含有非法流量")
    wide=maximum is None
    full=v.sum() if wide else maximum
    if full<=0:raise ValueError("总分配量必须为正")
    h=v*.518/full
    gap=(.9-h.sum())/4
    ends=.95-np.arange(5)*gap-np.cumsum(h.sum(0))+.5*h.sum(0)
    y0=.5+h.sum()*.5
    targets=np.asarray(ends)+h.sum(0)*.5
    for j,group in enumerate(h):
        y1=y0-group.sum()
        ax.add_patch(patches.Rectangle((.102,y1),.235,group.sum(),fc=tones[j],lw=0))
        if group.sum()>.038 or not wide:
            ax.text(.222,(y1+y0)/2,f"{sum(v[j]):.1f}",ha="center",va="center",fontsize=6.33 if wide else 6.97,weight="bold")
        for k,w in enumerate(group):
            y0-=w;targets[k]-=w
            if w>0:cubic_flow(ax,.357,y0,.789,targets[k],w,tones[j],.94,lw=.216,edge=tones[j],bow=.678)
    for x in [.068,.337]:
        ax.add_patch(patches.Rectangle((x,y0),.034,h.sum(),fc="#26517b" if wide else blend(tones[0],INK,.35),lw=0))
    for k,(e,w) in enumerate(zip(ends,h.sum(0))):
        ax.add_patch(patches.Rectangle((.789,e-w/2),.035,w,fc="#23517e" if wide else INK,lw=0))
        an=f"{sum(v[:,k]):.2f}"
        ax.text(.744,e,an,ha="right",va="center",fontsize=7.31 if wide else 6.71,weight="bold")
        if wide:ax.text(.87,e-.049,names[k],fontsize=6.86,ha="center",va="top")
        root=.911
        if k==0:
            ax.add_patch(patches.Ellipse((root,e),.069,.054,fc=PAPER,ec=INK,lw=.673))
            ax.add_patch(patches.Ellipse((root,e),.039,.054,fc="none",ec=INK,lw=.573))
            ax.plot([root-.034,root+.034],[e,e],c=INK,lw=.63)
        elif k==4:
            for u in np.arange(3)*2*np.pi/3:
                p=np.array([root,e])+np.array([.061,.041])*[np.cos(u),np.sin(u)]
                q=np.array([root,e])+np.array([.061,.041])*[np.cos(u+2.04),np.sin(u+2.04)]
                arrow(ax,p,q,"#186d8a" if wide else INK,.886,.32)
        else:
            ax.fill([.862,.862,.897,.897,.941,.941,.956,.956],[e-.021,e+.004,e+.019,e+.004,e+.018,e+.002,e+.046,e-.021],color=INK,lw=0)
            ax.plot([.873,.905,.934],[e-.009]*3,marker="s",ms=1.368,c=PAPER,lw=0)


def draw_materialStreams(ax,d,i):
    schematic(ax)
    raw=vector(d["stocks"])
    if min(raw)<0 or not sum(raw):raise ValueError("存量应非负且至少一个为正")
    levels=raw*.56/raw.sum()+.009
    top=.837
    for j,(v,dz) in enumerate(zip(raw,levels)):
        c=["#fff0aa","#f7ccb4","#abbde9","#cecaff","#e8b0ec","#b3e996","#b1b5b4"][j]
        ax.add_patch(patches.Rectangle((.091,top-dz),.053,dz,fc=blend(c,PAPER,.375),ec=c,lw=.784))
        for r in [top-dz,top]:ax.add_patch(patches.Ellipse((.1175,r),.053,.014,ec=c,lw=.746,fc=blend(c,PAPER,.483)))
        ax.text(.076,top-dz*.5,d["categories"][j],fontsize=6.84,ha="right",va="center",weight="bold")
        ax.text(.1175,top-dz*.5 if dz>.034 else top+.017,f"{v:.1f}",fontsize=6.55,ha="center",va="center",weight="bold")
        top-=dz+.024
    ax.text(.111,.017,"Stocks\n"+f"{sum(raw):.1f} {d['unit']}",fontsize=7.68,weight="bold",ha="center",color="#164876")
    v=np.asarray(d["flow"])
    if v.shape!=(9,5) or len(d["areas"])!=9:raise ValueError("本页的 3×3 分区与五种去向应逐格对应")
    ax.text(.306,.952,d["title"],fontsize=10.57,weight="bold",ha="center",color="#134173")
    q=ax.inset_axes([.211,.081,.293,.841])
    miniature_streams(q,v,d["headers"],PALETTE)
    ax.text(.207,.529,"Total\n"+f"{v.sum():.1f}",ha="center",va="center",fontsize=7.19,weight="bold",color="#23517e")
    for j,seq in enumerate(v):
        b=ax.inset_axes([.538+.157*(j%3),.694-.342*(j//3),.156,.298])
        miniature_streams(b,seq,d["headers"],[color(j)],v.sum(1).max())
        b.text(.137,.932,d["areas"][j],fontsize=7.55,va="center",weight="bold")
        rect_text(ax,.204+.101*(j%3),.048-.0366*(j//3),.011,.019,color(j),"")
        ax.text(.218+.101*(j%3),.056-.0366*(j//3),d["areas"][j],fontsize=6.8,ha="left",va="center")
    for x in [.168,.518]:ax.plot([x-.028,x,x],[.982,.982,.008],color=INK,lw=1.13)
    for a,c in zip([0,.188,.529],"abc"):ax.text(a,1.019,c,weight="bold",fontsize=12.81)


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


DRAW = {
    'materialStreams': draw_materialStreams,
}
EXAMPLE = sample_materialStreams
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
