"""N272 · 分区能源情景的多指标差异
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-73522-1/figures/2

python N272.py --data data.json --out figures --format svg pdf png
python N272.py --write-example copy.json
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
ID = 'N272'
SEED = 272
PALETTE = ['#5ccebe', '#4b8abc', '#faac56', '#fe8984', '#b9e686', '#f998e6', '#984cb7', '#818181']
SIZE = (9.88, 10.91)
PANELS = [
    ('a', 'policyGrid', (0.069, 0.069, 0.894, 0.898)),
]
MARKS = [[]]
DESIGN = {'font': 6.68}


def color(i):
    return PALETTE[i % len(PALETTE)]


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



def sample_policyGrid(rng):
    titles = ['S1', 'S2', 'S3', 'S4']
    regions = ['Africa', 'China', 'India', 'Lat. Am.', 'RoA', 'Asia', 'West']
    base = rng.uniform(13, 28, (2, 8))
    change = rng.normal(-0.69, 1.274, (2, 4, 8))
    change[1] *= 4.73
    change[1, 3, -1] = -18
    raw = base[:, None, :] * (1 + change / 100)
    reference = rng.uniform(170, 377, (7, 4, 5))
    add = rng.normal(0, 127, (4, 7, 4, 1)) * np.linspace(0, 1, 5)[None, None, None, :]
    totals = np.maximum(reference[None, ...] + add + rng.normal(0, 24, add.shape) * np.linspace(0, 1, 5)[None, None, None, :], 0.2)
    part = rng.dirichlet([2, 0.48, 0.17, 0.21], 8)
    shares = rng.dirichlet([24, 0.37, 0.66, 0.73], 8)
    height = rng.uniform(0.7, 8, 8)
    height[7] = 24
    return dict(a=dict(years=[2030, 2050], regions=regions + ['All'], columns=titles, reference=base, raw=raw, quantity=part * height[:, None], shares=shares, dates=np.arange(2030, 2051, 5), groups=['Bio', 'Fossil', 'Nuclear', 'Wind + solar'], sources=reference, rows=totals, types=['Oil', 'Coal', 'Gas', 'Bio', 'Wind', 'Solar', 'Nuclear'], delta=rng.normal(0, 4.3, (7, 4, 7))))


def facet_header(a,label,fs=6.45):
    a.add_patch(patches.Rectangle((0,1.01),1,.107,fc="#e6e7e7",lw=0,clip_on=False,transform=a.transAxes))
    a.text(.5,1.059,label,fontsize=fs,ha="center",va="center",transform=a.transAxes)


def draw_policyGrid(ax,d,i):
    schematic(ax)
    base=np.asarray(d["reference"])
    if base.shape!=(2,8) or (base==0).any():raise ValueError("两期八个区域的相对变化须有非零基准")
    values=100*(np.asarray(d["raw"])/base[:,None,:]-1)
    lim=np.max(np.abs(values))*1.087
    for j in range(8):
        r,c=divmod(j,4)
        p=subpanel(ax,[c*.131,.779-r*.215,.126,.209],6.63,True,4)
        p.bar(range(8),values[r,c],width=.93,color=PALETTE,ec=INK,lw=.419)
        p.axhline(0,c=INK,lw=.735)
        p.set_xticks([]);p.tick_params(labelleft=c==0,left=c==0)
        p.set_ylim(-lim,lim)
        if not r:facet_header(p,d["columns"][c])
        if c==3:p.text(1.066,.501,str(d["years"][r]),rotation=270,va="center",transform=p.transAxes,fontsize=6.6)
    ax.text(-.054,.753,"Change from baseline (%)",ha="center",va="center",rotation=90,fontsize=7.71)
    legend1=ax.legend(handles=[patches.Patch(fc=color(k),label=v,ec=INK,lw=.3) for k,v in enumerate(d["regions"])],
       fontsize=6.27,loc="center",bbox_to_anchor=(.259,.53),ncols=8,columnspacing=.506,handlelength=1.,handletextpad=.296)
    ax.add_artist(legend1)
    for j,v in enumerate([d["quantity"],d["shares"]]):
        p=subpanel(ax,[.639,.794-.237*j,.363,.199],6.68)
        p.set_axisbelow(True);p.grid(lw=.432,c="#e3e3e3")
        stack_matrix(p,range(8),np.asarray(v)*(100 if j else 1),d["columns"],["#bcbcbc","#8e50cc","#82f672","#adf0f0"],.577,"#797979",.294)
        p.set_xticks(range(8),d["regions"],fontsize=5.61);p.set_ylabel(["Volume","Share (%)"][j],fontsize=7.45)
        if not j:p.legend(fontsize=6.13,loc="upper left",bbox_to_anchor=(.379,1.0))
    gap=np.array(d["rows"])-np.array(d["sources"])[None,...]
    palette=["#efb246","#0a0a0a","#fc3a85","#1ce9d5"]
    bounds=np.array([np.minimum(gap,0).sum(2).min(),np.maximum(gap,0).sum(2).max()])*1.04
    for j,row in enumerate(gap):
        for k,block in enumerate(row):
            p=subpanel(ax,[.0741*k,.357-j*.108,.0712,.1024],5.97,True,3)
            for l,(a,b) in enumerate(balance_layers(block)[0]):
                p.fill_between(d["dates"],a,b,fc=palette[l],lw=0)
            p.axhline(0,c=INK,lw=.559)
            p.set_ylim(*bounds);p.set_xlim(d["dates"][0],d["dates"][-1])
            p.set_xticks(d["dates"][::2],map(str,d["dates"][::2]),rotation=51,fontsize=5.32)
            p.tick_params(labelleft=k==0,left=k==0,labelbottom=j==3,bottom=j==3)
            if not j:facet_header(p,d["regions"][k],5.94)
            if k==6:p.text(1.077,.52,d["columns"][j],va="center",rotation=-90,fontsize=6.24,transform=p.transAxes)
    ax.legend(handles=[patches.Patch(fc=c,label=t) for c,t in zip(palette,d["groups"])],fontsize=6.48,
             loc="center",bbox_to_anchor=(.254,-.03),ncols=4)
    tones=["#5da0ea","#050505","#06c0f9","#fbd931","#2d6819","#e6fa19","#f42e71"]
    v=np.asarray(d["delta"]);limit=max(np.maximum(v,0).sum(2).max(),-np.minimum(v,0).sum(2).min())*1.08
    for j,rows in enumerate(v):
        p=subpanel(ax,[.63+.199*(j%2),.368-.1215*(j//2),.174,.093],5.84,True,2)
        for k,(low,hi) in enumerate(balance_layers(rows.T)[0]):
            p.bar(np.arange(4),hi-low,bottom=low,width=.872,fc=tones[k],ec=PAPER,lw=.242,hatch="//" if k in (1,3) else "")
        p.axhline(0,color=INK,lw=.533)
        p.set_xticks(range(4),d["columns"],fontsize=6.32)
        p.tick_params(labelbottom=j>=5,bottom=j>=5)
        p.set_ylim(-limit,limit);facet_header(p,d["regions"][j],6.1)
    key=ax.inset_axes([.817,-.031,.176,.11]);key.set_axis_off()
    key.legend(handles=[patches.Patch(fc=c,label=t,ec=PAPER,hatch="//" if j in (1,3) else "") for j,(c,t) in enumerate(zip(tones,d["types"]))],
        loc="center",fontsize=6.51,ncols=2,columnspacing=.83,handlelength=1.124,labelspacing=.36)
    for key,l,b in zip("abcd",[-.053,.575,-.054,.565],[1.023,1.023,.491,.491]):ax.text(l,b,key,fontsize=10.74,weight="bold")


def stack_matrix(ax,x,values,names,tones,width=.83,edge=PAPER,lw=.36,labels=0,cut=.06,percent=False):
    """负贡献累计在零轴下。返回每个项目的正负端点。"""
    v=np.asarray(values,float);x=vector(x)
    if v.shape!=(len(x),len(names)) or len(tones)!=len(names) or not np.isfinite(v).all():
        raise ValueError("检查柱高矩阵和分项名称、颜色")
    p=np.zeros(len(x));n=p.copy()
    lim=np.abs(v).sum(1).max()
    for j,(z,t,c) in enumerate(zip(v.T,names,tones)):
        bottom=np.where(z>=0,p,n)
        ax.bar(x,z,bottom=bottom,label=t,fc=c,ec=edge,lw=lw,width=width)
        if labels:
            for a,y,b in zip(x,z,bottom):
                if abs(y)>cut*lim:
                    value=f"{y:.0%}" if percent else f"{y:.0f}"
                    contrast=np.dot(colors.to_rgb(c),[.299,.587,.114])
                    ax.text(a,b+y*.5,value,ha="center",va="center",fontsize=labels,color="white" if contrast<.46 else INK)
        p+=np.maximum(z,0);n+=np.minimum(z,0)
    ax.axhline(0,lw=.65,c=INK)
    return p,n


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


def balance_layers(v):
    bottom=np.zeros(v.shape[1]);negative=bottom.copy();out=[]
    for row in v:
        base=np.where(row>=0,bottom,negative)
        out.append((base,base+row))
        bottom+=np.maximum(row,0);negative+=np.minimum(row,0)
    return out,bottom,negative


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'policyGrid': draw_policyGrid,
}
EXAMPLE = sample_policyGrid
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
