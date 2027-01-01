"""N20 · 多源数据管线与独立验证
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-021-03436-z/figures/5

python N20.py --data data.json --out figures --format svg pdf png
python N20.py --write-example copy.json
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
ID = 'N20'
SEED = 20
PALETTE = ['#68AA9E', '#F7CECC', '#D8E9F9', '#2B4641', '#A20123']
SIZE = (7.82, 12.47)
PANELS = [
    ('a', 'stepwise', (0.009, 0.024, 0.981, 0.969)),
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



def code_disc(ax,x,y,label,r=5.1,fc=PAPER,fs=7.39):
    plate_rect(ax,[x-r,y-r,2*r,2*r],str(label),fc,INK,fs,.52,-1,bold=True,z=4)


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


def routed_board(ax,d,i):
    w,h=d["board"]
    drawing_board(ax,w,h)
    for p in d.get("regions",[]):
        x,y,b,a,fc,ec,r,*opts=p
        kw=opts[0] if opts else {}
        plate_rect(ax,[x,h-y-a,b,a],fc=fc,ec=ec,r=r,lw=kw.get("lw",.72),z=kw.get("level",.325),pattern=kw.get("ls","-"))
    keys={}
    styles=d["styles"]
    for row in d["nodes"]:
        k,x,y,b,a,label,style,*misc=row
        if k in keys:raise ValueError("节点名重复 "+k)
        keys[k]=np.array([x,y,b,a],float)
        s=styles[style]
        left=x-b/2;bottom=h-y-a*.5
        font=misc[0] if misc else s.get("fs",8.16)
        fc=s.get("fc",PAPER);ec=s.get("ec",INK)
        shadow=s.get("depth",0)
        if shadow:
            right=left+b;top=bottom+a
            shape_fill(ax,[(left,bottom),(left-shadow,bottom+shadow),(left-shadow,top+shadow),(left,top)],blend(fc,INK,.127),ec,.53,2.113)
            shape_fill(ax,[(left-shadow,top+shadow),(right-shadow,top+shadow),(right,top),(left,top)],blend(fc,PAPER,.374),ec,.556,2.135)
        plate_rect(ax,[left,bottom,b,a],label,fc,ec,font,s.get("lw",.728),s.get("r",0),s.get("tc",INK),
                   s.get("bold",False),z=2.28,pattern=s.get("ls","-"))
        for f in s.get("bars",[]):
            wire(ax,[[left+b*f,bottom],[left+b*f,bottom+a]],ec,.47,0,z=2.755)
    def attach(pos):
        if isinstance(pos,str):
            name,_,where=pos.partition(".")
            x,y,b,a=keys[name]
            u,v={"T":(0,-.5),"B":(0,.5),"L":(-.5,0),"R":(.5,0),"":(0,0)}[where]
            x+=u*b;y+=v*a
        else:x,y=pos
        return np.array([x,h-y])
    for rel in d["links"]:
        *pts,meta=rel
        opts=meta if isinstance(meta,dict) else {}
        if not isinstance(meta,dict):pts.append(meta)
        path=[attach(p) for p in pts]
        wire(ax,path,opts.get("c",INK),opts.get("lw",.753),opts.get("head",6.79),opts.get("ls","-"),opts.get("z",1.365),opts.get("bend",0),opts.get("alpha",1))
    for u in d.get("notes",[]):
        x,y,s,fs,*extra=u
        sheet_note(ax,x,h-y,s,fs,**(extra[0] if extra else {}))
    for u in d.get("numbers",[]):
        x,y,t,*extra=u
        r=extra[0] if extra else 9.74
        code_disc(ax,x,h-y,t,r,PAPER,8.425)


def draw_stepwise(ax,d,i):
    routed_board(ax,d,i)


def sample_stepwise(rng):
    edge = '#696661'
    a = color(0)
    gray = '#888381'
    white = PAPER
    red = '#ce1030'
    t = dict(ls='--')
    dots = dict(lw=0.622, ls=':', head=5.367)
    emphasis = dict(c=red, lw=0.898, head=6.72)
    panels = [[14, 2, 207, 43, a, edge, 6, t], [4, 54, 337, 54, a, edge, 9, t], [1, 114, 184, 125, white, edge, 17], [190, 114, 153, 125, white, edge, 16], [8, 244, 303, 47, gray, edge, 6, t], [1, 296, 391, 289, white, edge, 38], [403, 287, 99, 95, gray, INK, 14, t], [404, 384, 132, 107, white, edge, 17], [404, 493, 126, 84, gray, edge, 9, t], [404, 579, 132, 157, white, edge, 13], [382, 743, 157, 109, gray, edge, 12, t], [8, 600, 75, 178, a, edge, 11, t], [88, 593, 285, 101, white, edge, 14], [88, 699, 184, 153, white, edge, 22], [277, 699, 99, 153, white, edge, 12], [359, 1, 179, 264, white, INK, 0, dict(lw=1.18)], [381, 94, 57, 33, a, INK, 4, t], [451, 94, 61, 33, gray, INK, 4, t]]
    styles = {}
    for name, fc, ec, r in [('main', '#f5f5f5', '#777', 0), ('warm', '#f7cccc', '#b96066', 5), ('plain', white, edge, 4), ('sky', '#dceafa', '#5b8cb6', 4), ('unc', '#fff4c8', '#d6a349', 6), ('point', '#e6d6ec', '#75598d', 5), ('stack', '#f7cccc', '#ba5b63', 0), ('time', '#ffe7bc', '#d4a140', 0), ('begin', color(3), color(3), 0), ('end', color(4), color(4), 0), ('stop', INK, INK, 0)]:
        styles[name] = dict(fc=fc, ec=ec, lw=0.512, r=r, bold=name != 'main', fs=7.484, tc=PAPER if name in ['begin', 'end', 'stop'] else INK)
    styles['legend'] = dict(styles['time'])
    styles['main']['bars'] = [0.091, 0.911]
    for k in ['stack', 'time']:
        styles[k]['depth'] = 9
    notes = [[48, 24, 'Reference\ndata', 9.1, dict(b=True)], [154, 80, 'Estimation\ndata', 9.4, dict(b=True)], [19, 189, 'Input A', 9.874, dict(b=True, rot=90)], [211, 189, 'Input B', 9.57, dict(b=True, rot=90)], [168, 269, 'Raster\nacquisition', 8.482, dict(b=True, c=PAPER, ital=True)], [451, 300, 'Monthly', 9.126, dict(b=True, c=PAPER, ital=True)], [449, 28, 'Parameter', 7.661], [503, 58, 'Transform', 7.331], [448, 13, 'LEGEND', 9.653, dict(b=True)], [410, 110, 'Input', 8.21], [482, 110, 'Output', 8.24, dict(c=PAPER)], [485, 239, 'Processing\nstep', 8.347], [63, 401, 'Filtering steps', 8.803, dict(c=red, b=True)], [44, 616, 'Validation\ndata', 8.58, dict(b=True)], [463, 838, 'Per area and interval', 8.915, dict(c=PAPER, ital=True)], [202, 568, 'Elevation time series', 10.75, dict(b=True)], [516, 450, 'Spatial\nintegration', 9.127, dict(b=True, rot=90)], [516, 660, 'Conversion &\naggregation', 9.17, dict(b=True, rot=90)], [517, 538, 'Local totals', 8.327, dict(b=True, c=PAPER, rot=90)], [244, 606, 'Time series validation', 9.757, dict(b=True)], [186, 834, 'Change estimates\nvalidation', 9.328, dict(b=True)], [335, 832, 'Uncertainty\nanalysis', 8.85, dict(b=True)]]
    nodes = [['start', 280, 23, 57, 28, 'START', 'begin', 9.78], ['ref', 123, 25, 57, 33, 'Reference\nraster', 'warm'], ['aux', 181, 25, 54, 33, 'Grid\nmetadata', 'plain'], ['primary', 67, 79, 87, 32, 'Source A\nscene data', 'sky'], ['b1', 230, 79, 60, 37, 'Source B\ngrid 1', 'warm'], ['b2', 303, 79, 60, 37, 'Source B\ngrid 2', 'warm'], ['ia', 67, 136, 66, 33, 'Stereo\npair', 'main'], ['ib', 154, 151, 51, 34, 'Mask &\nresample', 'main', 6.683], ['ic', 67, 178, 60, 32, 'Local\ngrid', 'warm'], ['id', 154, 207, 53, 45, 'Reference\nsurface', 'warm'], ['ie', 67, 217, 66, 32, 'Correct\noffsets', 'main'], ['i', 67, 265, 60, 33, 'Source A\ncorrected', 'warm'], ['ja', 265, 136, 79, 33, 'Pairwise\nregistration', 'main'], ['jb', 265, 180, 68, 44, 'Combined\ntiles', 'warm'], ['jc', 265, 222, 75, 24, 'Resample', 'main'], ['j', 265, 265, 69, 39, 'Source B\ncorrected', 'warm'], ['assemble', 151, 320, 77, 33, 'Co-register\n& project', 'main'], ['map', 163, 378, 70, 55, 'Stack by\nobservation\nperiod', 'stack'], ['slope', 242, 346, 49, 34, 'Terrain\nslope', 'warm'], ['local', 224, 417, 64, 33, 'Local\nvariance', 'main'], ['model', 352, 347, 63, 46, 'Time\nregression', 'main'], ['smooth', 149, 480, 68, 33, 'Weighted\nfit', 'main'], ['change', 149, 525, 67, 34, 'Local\nchange', 'unc'], ['measure', 224, 472, 65, 55, 'Observed\nerror', 'unc'], ['cov', 310, 465, 76, 48, 'Temporal\ncorrelation', 'main'], ['summary', 310, 528, 71, 34, 'Dependence\nstructure', 'unc'], ['f1', 46, 374, 65, 35, 'Filter I\nReference', 'main'], ['f2', 46, 458, 75, 35, 'Filter II\nTrend', 'main'], ['f3', 46, 534, 75, 34, 'Filter III\nFit', 'main'], ['out', 453, 347, 72, 47, 'Gridded\ntime series', 'time'], ['total', 454, 421, 84, 46, 'Integrate\nby zone', 'main'], ['prop', 454, 465, 84, 33, 'Propagate\nuncertainty', 'main'], ['date', 458, 540, 76, 45, 'Zone totals\nby interval', 'time'], ['convert', 454, 602, 83, 31, 'Unit conversion', 'main'], ['result', 458, 657, 76, 50, 'Mass\nchange', 'time'], ['sum', 454, 712, 83, 37, 'Time average', 'main'], ['all', 449, 789, 78, 55, 'Aggregated\nchange', 'time'], ['end', 515, 787, 35, 29, 'END', 'end', 9.388], ['d1', 157, 644, 81, 40, 'Study of\ndifferences', 'main'], ['d2', 249, 635, 58, 33, 'At sample A', 'point'], ['d3', 249, 675, 60, 32, 'At sample B', 'warm'], ['d4', 335, 644, 57, 40, 'Extract\nseries', 'main'], ['v1', 219, 739, 62, 36, 'Extract by\narea', 'main'], ['v2', 219, 792, 90, 47, 'Estimated\nchange', 'warm'], ['v3', 136, 765, 60, 33, 'Compare', 'main'], ['s1', 326, 737, 71, 48, 'Random\nerror', 'unc'], ['s2', 326, 786, 71, 39, 'Spatial\nbias', 'unc'], ['stop', 43, 827, 72, 33, 'VALIDATION', 'stop', 8.867], ['ex', 443, 70, 59, 33, 'Process', 'main'], ['cube', 409, 242, 35, 31, 'Data\ncube', 'time', 6.872]]
    for k, s in enumerate(['Points A', 'Points B', 'Profiles', 'High-res']):
        nodes.append(['v' + str(k + 5), 45, [645, 678, 715, 754][k], 54, 28, s, 'point' if not k else 'warm'])
    for k, c in enumerate(['plain', 'warm', 'sky', 'point', 'unc', 'legend']):
        nodes.append(['k' + str(k), 388 + 59 * (k % 3), 156 + 39 * (k // 3), 51, 32, ['Metadata', 'Raster', 'Images', 'Points', 'Variance', 'Series'][k], c, 7.163])
    links = [['ex.L', [389, 70]], [[487, 70], 'ex.R'], [[493, 37], [443, 37], 'ex.T', dots], ['ref.B', [123, 98], [154, 98], 'ib.T'], ['aux.B', [181, 98], [165, 98], [165, 134], dots], ['id.L', [105, 207], [105, 217], 'ie.R', dots], ['b1.B', [230, 102], [265, 102], 'ja.T'], ['b2.B', [303, 102], [265, 102], 'ja.T'], ['i.B', [67, 320], 'assemble.L'], ['j.B', [265, 320], 'assemble.R'], ['assemble.B', [151, 345], [163, 345], 'map.T'], ['map.R', [242, 378], 'slope.B', dots], ['map.R', [224, 378], 'local.T'], ['map.R', [316, 378], [316, 347], 'model.L'], ['cov.T', [310, 378], [339, 378], [339, 370]], ['map.B', [163, 440], [149, 440], 'smooth.T'], ['smooth.R', 'measure.L', dots], ['f1.R', [105, 374], [105, 367], [119, 367], emphasis], ['map.L', [97, 378], [97, 438], [46, 438], 'f2.T', emphasis], ['f2.R', [111, 458], [111, 393], [119, 393], emphasis], ['smooth.L', [100, 480], [100, 508], [46, 508], 'f3.T', emphasis], ['f3.R', [111, 534], [111, 480], 'smooth.L', dots], ['summary.R', [389, 528], [389, 463], 'prop.L', dots], ['model.R', 'out.L'], ['all.R', 'end.L'], ['d4.L', [294, 644], [294, 635], 'd2.R'], ['d4.B', [335, 675], 'd3.R'], ['d2.L', [207, 635], 'd1.R'], ['d3.L', [206, 675], [206, 652], [197, 652]], ['out.L', [398, 347], [398, 644], 'd4.R'], ['date.L', [403, 540], [403, 707], [219, 707], 'v1.T'], ['v2.L', [171, 792], [171, 765], 'v3.R'], ['v8.R', [98, 754], [98, 765], 'v3.L'], ['v3.B', [136, 800], [51, 800], [51, 809]], ['d1.B', [157, 696], [96, 696], [96, 794], [33, 794], [33, 811]], ['s1.L', [284, 737], [284, 792], 'v2.R', dots], ['s2.R', [386, 786], [386, 473], 'prop.L', dots]]
    for k in range(3):
        links.append(['v' + str(k + 5) + '.R', [101, 645 + 36 * k], [101, 644], 'd1.L', dots])
    for seq in [['primary', 'ia', 'ic', 'ie', 'i'], ['ib', 'id'], ['ja', 'jb', 'jc', 'j'], ['local', 'measure'], ['smooth', 'change'], ['cov', 'summary'], ['out', 'total', 'prop', 'date', 'convert', 'result', 'sum', 'all'], ['v1', 'v2']]:
        links.extend([[u + '.B', v + '.T'] for u, v in zip(seq, seq[1:])])
    numbers = [[16, 151, '1a', 10.5], [209, 138, '1b', 10.5], [121, 568, 2], [121, 606, 3], [291, 831, 4], [517, 403, 5], [111, 832, 6], [517, 607, 7], [449, 240, 'x']]
    return dict(a=dict(board=[540, 854], styles=styles, regions=panels, nodes=nodes, links=links, notes=notes, numbers=numbers))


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
    'stepwise': draw_stepwise,
}
EXAMPLE = sample_stepwise
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
