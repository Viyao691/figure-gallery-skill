"""N349 · 自动化材料实验的计算与执行
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06734-w/figures/1

python N349.py --data data.json --out figures --format svg pdf png
python N349.py --write-example copy.json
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
ID = 'N349'
SEED = 349
PALETTE = ['#B3C8D1', '#5C9ABB', '#4A5867', '#E2625C']
SIZE = (13.339, 7.16)
PANELS = [
    ('a', 'labEvidence', (0.005, 0.036, 0.99, 0.962)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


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



def demo_room(ax,box,tone,z=1):
    x,y,w,h=box
    tinted_poly(ax,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],blend(tone,INK,.476),blend(tone,PAPER,.244),horiz=True,z=z)
    shape_fill(ax,[(x,y),(x+w,y),(x+w,y+.158*h),(x,y+.177*h)],blend("#d5cbb5",tone,.176),z=z+.09)
    wire(ax,[(x,y+.168*h),(x+w,y+.168*h)],"#292c31",1.268,0,z=z+.151)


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


def tile_stack(ax,box,tones,side=.4,wire_grid=5,edge="#adaca8",lw=.35):
    x,y,w,h=box;dx=w*side*.6;dy=h*side*.48;w=w-dx;h=h-dy
    z=h/len(tones)
    for j,tone in enumerate(tones):
        v=y+j*z
        plate_rect(ax,[x,v,w,z],fc=tone,ec=edge,lw=lw)
        ax.add_patch(patches.Polygon([(x+w,v),(x+w+dx,v+dy),(x+w+dx,v+z+dy),(x+w,v+z)],
                   fc=blend(tone,INK,.116),ec=edge,lw=lw,zorder=2))
    v=y+h
    ax.add_patch(patches.Polygon([(x,v),(x+dx,v+dy),(x+w+dx,v+dy),(x+w,v)],
               fc=blend(tones[-1],PAPER,.146),ec=edge,lw=lw,zorder=2))
    for k in range(1,wire_grid):
        u=k/float(wire_grid)
        wire(ax,[(x+u*w,y),(x+u*w,v),(x+u*w+dx,v+dy)],edge,lw*.711,0)
        wire(ax,[(x+u*dx,v+u*dy),(x+w+u*dx,v+u*dy),(x+w+u*dx,y+u*dy)],edge,lw*.711,0)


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


def metal_arm(ax,x,y,size,angles):
    """底座固定在 (x,y)，各节方向为画板中的绝对角。"""
    g="#87898c"
    plate_rect(ax,[x-.48*size,y,.96*size,.323*size],fc="#9b9a9d",ec=g,r=2.412,z=3.116)
    p=np.array([x,y+size*.21])
    for j,(theta,length) in enumerate(zip(angles,[1.15,1.06,.74,.44])):
        v=np.deg2rad(theta)
        u=np.array([np.cos(v),np.sin(v)]);n=u[::-1]*[1,-1]
        q=p+size*length*u;z=3.22+.1*j
        for k in range(8):
            a=.224*size*(1-.088*j);b=a*(1-k/8)
            shape_fill(ax,[p-b*n,p+b*n,q+b*.739*n,q-b*.739*n],blend(g,PAPER,.381+.075*k),z=z+k*.005)
        light_orb(ax,*p,.22*size,g,edge="#76747b",z=z+.056,steps=3)
        light_orb(ax,*p,.11*size,"#282a2c",z=z+.077,steps=2)
        p=q
    for s in (-1,1):
        wire(ax,[p+n*.171*s*size,p+.272*size*u+n*.171*s*size,p+.418*size*u+n*.072*s*size],"#494a4d",1.318,0,z=4)
    for j,(dx,dy,c) in enumerate([(1,0,"#1c88bd"),(0,1,"#c53b35"),(-.71,-.49,"#45ad85")]):
        wire(ax,[p,p+size*.688*np.array([dx,dy])],c,.776,6.514,z=4.117)


def tinted_poly(ax,v,c1,c2,horiz=False,edge="none",lw=.46,z=1.04,steps=61):
    """以矢量色带沿坐标方向填充自定义轮廓，保留可编辑的外缘。"""
    from matplotlib.collections import PolyCollection
    p=np.array(v);mask=shape_fill(ax,p,c1,edge,lw,z)
    low=p.min(axis=0);high=p.max(axis=0);scale=high-low
    xx=np.linspace(.0,1.,steps+1)
    out=np.array([[[0,s],[1,s],[1,t+.013],[0,t+.013]] for s,t in zip(xx,xx[1:])])
    if horiz:out=out[:,:,::-1]
    f=PolyCollection(out*scale+low,fc=[blend(c1,c2,t) for t in xx[:-1]],ec="none",lw=0,zorder=z+.011)
    f.set_clip_path(mask);ax.add_collection(f)
    if edge!="none":shape_fill(ax,p,"none",edge,lw,z+.02)
    return mask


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


def asset_slot(name,required=True,fit="contain"):
    """路径和来源记录随 JSON 走。演示图只提供矢量图层示例。"""
    return dict(role=name,image="",source="",required=required,fit=fit)


def local_asset(asset,root):
    """从输入表同目录或其子目录读取位图，不跟随指向外部的链接。"""
    value=asset.get("image","")
    if not isinstance(value,str) or not value.strip():
        raise ValueError("请提供当前项目素材 "+str(asset.get("role","")))
    p=Path(value)
    base=Path(root).resolve()
    if p.is_absolute() or p.drive or ".." in p.parts or ":" in value:
        raise ValueError("请把素材放在输入 JSON 旁，用相对路径引用")
    path=(base/p).resolve()
    if not path.is_relative_to(base) or path.suffix.lower() not in {".png",".jpg",".jpeg",".tif",".tiff",".bmp"}:
        raise ValueError("请使用本地 PNG、JPEG、BMP 或 TIFF 文件")
    arr=imread(path)
    if arr.ndim not in (2,3) or min(arr.shape[:2])<1:raise ValueError("无法读取图片像素 "+value)
    return arr


def place_asset(ax,d,asset,box,mask=None,z=2.6):
    """实拍图等比例显示，可选择保留完整图幅或裁至版心。返回每像素宽度和实际位置。"""
    if not asset.get("image"):
        if asset.get("required",True) and not d.get("_demo"):
            raise ValueError("正式出图需提供本题素材 "+str(asset.get("role","")))
        return None
    if not d.get("_demo") and not str(asset.get("source") or "").strip():
        raise ValueError("请在 source 记录素材的取得方式或来源 "+str(asset.get("role","")))
    arr=local_asset(asset,d.get("_root","."))
    ph,pw=arr.shape[:2];x,y,w,h=box
    if asset.get("fit","contain") not in ("contain","cover"):raise ValueError("fit 请用 contain 或 cover")
    a=(max if asset.get("fit")=="cover" else min)(w/pw,h/ph)
    x0=x+(w-a*pw)/2;y0=y+(h-a*ph)/2
    p=ax.imshow(arr,extent=(x0,x0+pw*a,y0,y0+ph*a),origin="upper",interpolation="none",
                cmap="gray",aspect=ax.get_aspect(),zorder=z)
    if mask is None:mask=patches.Rectangle((x,y),w,h,transform=ax.transData)
    p.set_clip_path(mask)
    if asset.get("scale_pixels") is not None:
        length=float(asset["scale_pixels"])*a
        if not 0<length<=.87*min(w,pw*a) or not asset.get("scale_label"):
            raise ValueError("请核对标尺像素宽度、原图尺寸与实际标注")
        x1=max(x,x0)+.057*min(w,pw*a);y1=max(y,y0)+.067*min(h,ph*a)
        c=asset.get("scale_color",PAPER)
        wire(ax,[(x1,y1),(x1+length,y1)],c,2.162,0,z=z+.044)
        sheet_note(ax,x1,y1+.036*min(h,ph*a),asset["scale_label"],asset.get("scale_font",7.02),c,
                   ha="left",va="bottom",z=z+.075)
    return dict(scale=a,extent=(x0,y0,pw*a,ph*a),pixels=[pw,ph])


def artwork(ax,d,k,box,z=2.6,r=0):
    """必需的影像格。正式出图不绘制示教底图，仅允许载入自有素材。"""
    asset=dict(d["assets"][k],required=True)
    mask=None
    if r:mask=plate_rect(ax,box,fc="none",ec="none",r=r,z=z-.01)
    return place_asset(ax,d,asset,box,mask,z)


def media_slots(names,fit="cover"):
    return [asset_slot(name,True,fit) for name in names]


def panel_stamp(ax,x,y,s,fs=10,c=INK,back=None,va="top",z=6):
    args=dict(bbox=dict(fc=back,ec="none",pad=1.83)) if back else {}
    sheet_note(ax,x,y,s,fs,c,True,ha="left",va=va,z=z,**args)


def sample_labEvidence(rng):
    x = np.linspace(0, 1, 645)
    y = sum((rng.uniform(0.086, 0.92) * np.exp(-((x - u) / rng.uniform(0.0015, 0.006)) ** 2) for u in rng.random(29)))
    return dict(a=dict(assets=media_slots(['Platform ' + s for s in 'ABC'], 'contain'), titles=['Computation', 'Review', 'Workcell plan', 'Selection', 'Evidence'], spectrum=y, ranking=rng.uniform(0.22, 1, 3), sizes=[6, 5, 3], nodes=[[301, 219], [296, 274], [408, 220]], tags=['Source', 'Model', 'Filter', 'Subset', 'Candidates', 'Proposal', 'Database', 'Rank', 'Trace', 'Compare', 'Readout', 'Update'], levels=['Input', 'Options', 'Subset'], accept=[True, True, False, True, False, False, True, True, False], seed=int(rng.integers(20000))))


def draw_labEvidence(ax,d,i):
    drawing_board(ax,644,334)
    tags=d["tags"];gray="#727476"
    for j,box in enumerate([[4,199,136,116],[149,199,64,116],[224,157,234,158],[4,12,209,134],[224,12,234,120]]):
        x,y,w,h=box
        plate_rect(ax,box,fc=PAPER,ec=INK,r=6,lw=.908,z=.639)
        sheet_note(ax,x+w/2,y+h+8,d["titles"][j],9.577,b=True)
    for j in range(2):sheet_note(ax,43+60*j,303,tags[j],8.541)
    plate_rect(ax,[26,267,34,23],fc="#fdfdfc",lw=1.032)
    wire(ax,[(43,266),(43,255)],INK,.718,5.6)
    for j in range(3):
        ax.add_patch(patches.Ellipse((102,278),38,12,angle=60*j,fc="none",ec=["#2876ac","#dc6b27","#288358"][j],lw=1.047))
    light_orb(ax,102,278,3.883,"#b53c31")
    plate_rect(ax,[27,236,88,18],tags[2],fs=8.934)
    plate_rect(ax,[48,212,46,13],tags[3],fs=8.756)
    for y,n in [(229,3),(205,1)]:
        for j in range(n):plate_rect(ax,[68+(2*j-n+1)*4,y,5,5],fc="#c9cccd",lw=.539)
    for j in range(3):
        plate_rect(ax,[161+3*j,258+3*j,36,36],fc="#eff0f1",ec=INK,lw=.703,z=1.348+j*.05)
    for j in range(5):
        wire(ax,[(171,293-j*5),(199-5*(j%2),293-j*5)],"#b64a3d" if j%3==0 else INK,.804,0)
    for j,count in enumerate([4,3,2,1]):
        x0=181-(count-1)*6;y=245-13.5*j
        for k in range(count):
            x=x0+12*k
            if j<3:
                for t in range(count-1):wire(ax,[(x,y),(x0+6+12*t,y-13.5)],"#44474b",.553,0,z=1.657)
            plate_rect(ax,[x-3.6,y-3.6,7.2,7.2],fc="#2a2d2b",r=-1)
    for j in range(12):plate_rect(ax,[74+j*9,184,5,5],fc="#f4f3f3",lw=.637)
    sheet_note(ax,67,186,tags[4],8.793,ha="right")
    wire(ax,[(70,203),(70,190)],INK,.838,5.322)
    wire(ax,[(181,201),(181,174)],INK,.859,5.573)
    for j in range(2):
        for k in range(5):plate_rect(ax,[164+k*8,154+j*9,6,6],fc=INK,lw=.477)
    sheet_note(ax,149,163,tags[5],8.731,ha="right")
    plate_rect(ax,[244,181,69,67],fc="#bdcfd6",ec=gray,lw=.619)
    plate_rect(ax,[249,265,160,15],fc="#dcdad1",ec=gray,lw=.631)
    plate_rect(ax,[345,178,53,22],fc="#d4d0c1",ec=gray,lw=.594)
    for u,v in [(335,237),(363,237),(426,265),(426,288)]:plate_rect(ax,[u,v,21,20],fc="#dfbdbb",ec=gray,lw=.554)
    plate_rect(ax,[425,203,18,29],fc="#d4d0c1",ec=gray,lw=.597)
    for j,(x,y) in enumerate(d["nodes"]):
        ax.add_patch(patches.Circle((x,y),37 if j!=2 else 32,fc="none",ec=gray,ls=(0,(2,2)),lw=.622,zorder=2.23))
        plate_rect(ax,[x-8,y-8,16,16],str(j+1),fc="#686969",ec="#4c4c4c",r=-1,tc=PAPER,fs=8.368,bold=True,z=3.455)
    a,b,c=d["nodes"]
    wire(ax,[(191,171),a,b,(396,273),(434,214),c,(365,188),(333,153)],INK,.892,6.397,z=3.159)
    wire(ax,[(378,269),(358,269)],INK,.723,5.619,z=3.579)
    sheet_note(ax,280,170,"01",7.635,gray)
    sheet_note(ax,336,291,"02",7.635,gray)
    sheet_note(ax,381,165,"03",7.635,gray)
    for k,count in enumerate(d["sizes"]):
        y=103-25*k
        sheet_note(ax,12,y,d["levels"][k],8.246,ha="left")
        for j,x in enumerate(np.linspace(72,191,count)):
            plate_rect(ax,[x-5,y-5,10,10],fc="#dfdfdf" if j%3==1 else PAPER,r=-1,ec=gray,lw=.768)
            if k:
                for x0 in np.linspace(72,191,d["sizes"][k-1]):
                    if abs(x0-x)<35:wire(ax,[(x0,y+20),(x,y+5)],gray,.555,0,z=1.477)
    wire(ax,[(76,131),(141,131),(141,110)],INK,.822,6.017)
    sheet_note(ax,18,130,tags[5],8.648,ha="left")
    for j,(x,ok) in enumerate(zip(np.linspace(80,193,len(d["accept"])),d["accept"])):
        if ok:plate_rect(ax,[x-4,19,8,8],fc="#459acd",r=-1,lw=.338)
        else:
            for s in [-1,1]:wire(ax,[(x-4,23-4*s),(x+4,23+4*s)],"#b63d38",.831,0)
        if j%2==0:wire(ax,[(x,31),(x,45)],gray,.615,4.793,ls="--")
    sheet_note(ax,12,23,tags[11],8.782,ha="left")
    sheet_note(ax,256,103,tags[6],8.686)
    tile_stack(ax,[248,69,22,22],["#464646","#6c6969","#676769"],.48,2)
    tier_net(ax,288,80,48,35,[3,4,1],INK,2.693)
    sheet_note(ax,366,92,tags[7],8.486,rot=90)
    for k,f in enumerate(vector(d["ranking"],"相对评分")):
        if not 0<=f<=1:raise ValueError("相对评分按 0 到 1 输入")
        plate_rect(ax,[377,79+9*k,69*f,8],fc=("#5483bd" if k else "#da523e"),ec=INK,lw=.337)
    sheet_note(ax,404,113,tags[10],8.667)
    y=vector(d["spectrum"]);span=np.ptp(y) or 1.
    wire(ax,np.c_[np.linspace(247,394,len(y)),24+27*(y-y.min())/span],"#d92718",.731,0)
    wire(ax,[(243,21),(445,21)],"#53689e",.694,0)
    sheet_note(ax,244,63,tags[8],8.147,ha="left")
    sheet_note(ax,442,43,tags[9],8.527,ha="right")
    wire(ax,[(421,63),(396,56),(359,56)],INK,.686,5.893)
    wire(ax,[(244,21),(202,21)],INK,.786,5.683)
    for j in range(3):
        box=[476,5+109*(2-j),165,105];x,y,_,_=box
        if not artwork(ax,d,j,box):
            demo_room(ax,box,"#5a7183")
            for a in range(3):
                plate_rect(ax,[x+4+a*55,y+16,46,78],fc="#aeb3ba",ec="#404954",lw=.525,z=1.264)
                plate_rect(ax,[x+7+a*55,y+42,39,39],fc="#414e5d",ec=INK,lw=.539,z=1.422)
            if j==0:metal_arm(ax,x+93,y+18,30,[78,117,199,281])
            if j==1:
                for q in range(4):tile_stack(ax,[x+11+q*35,y+23,29,34],["#506282","#6695aa","#757b7f"],.38,3)
            if j==2:
                for q in range(2):metal_arm(ax,x+42+q*82,y+18,22,[83,84+q*16,14+q*144,266])
        panel_stamp(ax,x+4,y+102,str(j+1),8.186,back=PAPER)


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
    'labEvidence': draw_labEvidence,
}
EXAMPLE = sample_labEvidence
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
