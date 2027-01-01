"""N26 · 网络总览与四列路径分解
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.sciencedirect.com/science/article/pii/S1934590926002729

python N26.py --data data.json --out figures --format svg pdf png
python N26.py --write-example copy.json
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
ID = 'N26'
SEED = 26
PALETTE = ['#E7B9AA', '#F5DCD5', '#BA2B2F', '#429B7D']
SIZE = (10.907, 13.383)
PANELS = [
    ('a', 'linkedWheel', (0.014, 0.747, 0.473, 0.237)),
    ('b', 'linkedWheel', (0.509, 0.747, 0.477, 0.237)),
    ('c', 'rankStream', (0.014, 0.422, 0.473, 0.31)),
    ('d', 'rankStream', (0.509, 0.422, 0.477, 0.31)),
    ('e', 'lineup', (0.059, 0.211, 0.913, 0.201)),
    ('f', 'splitSummary', (0.094, 0.062, 0.166, 0.115)),
    ('g', 'splitSummary', (0.321, 0.062, 0.166, 0.115)),
    ('h', 'splitSummary', (0.58, 0.062, 0.166, 0.115)),
    ('i', 'splitSummary', (0.808, 0.062, 0.166, 0.115)),
]
MARKS = [[0.008, 0.995, 'A'], [0.502, 0.995, 'B'], [0.008, 0.744, 'C'], [0.502, 0.744, 'D'], [0.008, 0.411, 'E'], [0.008, 0.193, 'F'], [], [0.506, 0.193, 'G'], []]
DESIGN = {'font': 7.362, 'letter': 12.443}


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


def synthetic_categories(rng,centers,spread=1.8,n=9,groups=None,ylabel="Score",tones=None,view="mean"):
    """每列一组原始样本，误差条默认为均值标准误。"""
    return dict(names=groups or names(len(centers)),samples=[rng.normal(mu,spread,n) for mu in centers],
               ylabel=ylabel,tones=tones or ["#9ba7af","#c94355"],view=view,error="sem")


def weave_channel(ax,box,seed,tones,mode="field",z=1.153):
    """抽象色点和纤维带。无真实观测含义。"""
    rng=np.random.default_rng(seed);x,y,w,h=box
    base=plate_rect(ax,box,fc="#06070d",ec="none",z=z)
    for j,c in enumerate(tones):
        n=1854 if len(tones)<3 else 1329
        a=rng.uniform(.01,.99,n)
        if mode=="band":
            b=.512+.105*np.cos(a*5.133+j*.16)+rng.normal(0,.061+.043*j,n)
        elif mode=="ring":
            t=a*2*np.pi;r=rng.normal(.344,.053+j*.024,n)
            a=.5+r*np.cos(t);b=.5+r*np.sin(t)
        elif mode=="sparse":
            k=rng.integers(0,9,n);theta=np.arange(9)*2.358
            a=.5+.317*np.sin(theta[k])+rng.normal(0,.046,n);b=.5+.291*np.cos(.478+theta[k])+rng.normal(0,.052,n)
        else:
            b=rng.uniform(.01,.99,n)
        keep=(a>=0)&(a<1)&(b>=0)&(b<1)
        sz=rng.lognormal(-.313,.904,keep.sum())*max(.275,min(w,h)/82)
        art=ax.scatter(x+a[keep]*w,y+b[keep]*h,c=c,s=sz,ec="none",alpha=.37+.077*(j%3),zorder=z+.159+j*.04)
        art.set_clip_path(base)


def multi_channel_tile(ax,d,k,box,tag=None,z=2.183):
    view=d["tiles"][k]
    if not artwork(ax,d,k,box,z):
        weave_channel(ax,box,view["seed"],view["tones"],view.get("mode","field"))
    x,y,w,h=box
    if tag:panel_stamp(ax,x+2.1,y+h-1.8,tag,6.761,PAPER,back="#0e0e1293",z=z+1.18)


def optical_tiles(rng,labels,tones,modes=None):
    tiles=[]
    for k,s in enumerate(labels):
        tiles.append(dict(seed=int(rng.integers(76238)),tones=tones[k%len(tones)],mode=(modes or ["field"])[k%len(modes or ["field"])]))
    return dict(assets=media_slots(labels,"contain"),tiles=tiles)


def reduced_violin(ax,x,values,c,side=1,width=.362,points=True,weight=1):
    v=vector(values,"样本",3)
    if np.ptp(v)>1e-12:
        low,high=np.min(v),np.max(v)
        y=np.linspace(low,high,88);h=max(np.std(v,ddof=1)*len(v)**-.2,(high-low)/77)
        f=np.exp(-.5*((v[None,:]-y[:,None])/h)**2).sum(axis=1)
        ax.fill_betweenx(y,x,x+side*width*f/f.max(),fc=blend(c,PAPER,.338),ec=c,lw=.647,alpha=.939)
    if points:
        a=((np.arange(len(v))*.61803399+.361)%1)*width
        ax.scatter(x-side*(a+.041),v,s=weight*2.43,fc=c,lw=0,alpha=.724,zorder=3)
    ax.plot([x-.13,x+.13],[np.median(v)]*2,c=INK,lw=.783,zorder=4)


def cubic_flow(ax,a,b,c,d,r,tint,alpha,lw=0,edge="none",bow=.47):
    """上下边界同宽，宽度单位与节点高度一致。"""
    s=(c-a)*bow
    path=Shape([(a,b),(a+s,b),(c-s,d),(c,d),(c,d+r),(c-s,d+r),(a+s,b+r),(a,b+r),(a,b)],
               [1,4,4,4,2,4,4,4,79])
    ax.add_patch(patches.PathPatch(path,fc=tint,alpha=alpha,lw=lw,ec=edge))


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


def sample_linkedCases(rng):
    doc = {}
    for case in range(2):
        n = 18 + case
        nodes = ['Site ' + str(j + 1) for j in range(n)]
        vals = rng.uniform(0.091, 0.896, n)
        vals[3 + case] = 1
        links = []
        for j in range(n):
            for k in range(j + 1, n):
                if rng.random() < (0.11 if k != n - 4 and j != 2 else 0.405):
                    w = rng.uniform(0.38, 3.36) * (-1 if rng.random() < 0.074 else 1)
                    links.append([j, k, float(w)])
        title = ['Network I', 'Network II'][case]
        doc['ab'[case]] = dict(nodes=nodes, weights=vals, links=links, title=title, scale=3.5, unit='Strength', nodekey='Size', tones=['#69b773', '#ccc194', '#ec7953', '#80a5d2', '#6b5382', '#7e3a43', '#d8677a', '#d3cdcd'])
        m = 12 + case
        labels = [['Zone ' + s for s in 'AB'], ['Hub ' + str(j + 1) for j in range(m)], ['R' + str(k + 1) for k in range(m + 1)], ['Center']]
        paths = [[int(j > m // 2), j, (j + 3 * k + case) % (m + 1), 0] for j in range(m) for k in [0, 1]]
        doc['cd'[case]] = dict(names=labels, paths=paths, amount=rng.uniform(0.863, 1.229, len(paths)), scores=np.linspace(0.135, 1.48, len(paths))[::-1], title=title, headers=['Origin', 'Link', 'Route', 'Target'], legend='Index')
    doc['e'] = optical_tiles(rng, ['Field ' + str(i) for i in range(3)], [['#cf1259', '#37b6d2', '#e1b833']], ['ring', 'band', 'sparse'])
    doc['e']['channels'] = ['Channel A', 'Channel B', 'Channel C']
    doc['e']['caption'] = ['View A', 'View B', 'View C']
    for j, key in enumerate('fghi'):
        d = synthetic_categories(rng, [0.091, 0.171], 0.058, 128 if j < 2 else 58, ['Base', 'Alt'], 'Indicator' if j % 2 == 0 else '', ['#338867', '#bf6b2f' if j < 2 else '#edb746'])
        d.update(title='Comparison ' + str(j + 1))
        doc[key] = d
    return doc


def draw_linkedWheel(ax,d,i):
    drawing_board(ax,315,195)
    n=len(d["nodes"]);sizes=vector(d["weights"],"节点权重")
    if n!=len(sizes) or min(sizes)<0 or max(sizes)<=0 or d["scale"]<=0:raise ValueError("请核对节点权重与颜色范围")
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.pi/2
    xy=np.column_stack((156+87*np.cos(t),102+68*np.sin(t)))
    tones=d["tones"];scale=float(d["scale"])
    for a,b,w in sorted(d["links"],key=lambda row:abs(row[2])):
        if not 0<=a<n or not 0<=b<n or a==b or abs(w)>scale:raise ValueError("请核对连边端点和幅度")
        if w==0:continue
        r=abs(w)/scale;u,v=xy[a],xy[b]
        center=.5*(u+v)
        bend=.155+.287*np.linalg.norm(u-v)/171
        q=(1-bend)*center+bend*np.array([156.,102.])
        path=Shape([tuple(u),tuple(q),tuple(v)],[1,3,3])
        ax.add_patch(patches.PathPatch(path,fc="none",ec="#c12825" if w>0 else "#373c99",
                        alpha=.078+.86*r**2,lw=.283+2.22*r,zorder=1.36))
    for j,(x,y) in enumerate(xy):
        c=tones[j%len(tones)]
        ax.add_patch(patches.Circle((x,y),1.884+3.693*np.sqrt(sizes[j]/max(sizes)),fc=c,ec=INK,lw=.647,zorder=2))
        left=x<156-3;right=x>159
        sheet_note(ax,x+(7 if right else -7 if left else 0),y+(2.16 if y>102 else -2.16)*(1 if right or left else 4),
                   d["nodes"][j],7.622,ha="right" if left else "left" if right else "center")
    sheet_note(ax,155,190,d["title"],10.546,b=True)
    for j,tone in enumerate(["#373c99","#c12825"]):
        wire(ax,[(228+43*j,11),(243+43*j,11)],tone,1.706,0)
        sheet_note(ax,256+43*j,11,format((-1 if not j else 1)*scale,"+g"),6.83)
    sheet_note(ax,216,11,d["unit"],6.917,ha="right")
    sheet_note(ax,8,11,d["nodekey"],7.263,ha="left")
    for j,k in enumerate([.25,1.]):
        ax.add_patch(patches.Circle((46+50*j,11),1.884+3.693*np.sqrt(k),fc=INK))
        sheet_note(ax,56+50*j,11,f"{k*max(sizes):.2g}",7.236,ha="left")


def draw_rankStream(ax,d,i):
    """每条路径分四段登记。输入路径索引、流量和着色量分开，以免把评分当流量。"""
    from matplotlib.cm import ScalarMappable
    drawing_board(ax,315,253)
    values=vector(d["amount"]);path=np.asarray(d["paths"]);score=vector(d["scores"])
    counts=list(map(len,d["names"]))
    if path.shape!=(len(values),4) or path.dtype.kind not in "iu" or len(counts)!=4 or np.any(path<0) or np.any(path>=counts):
        raise ValueError("每条流需有四级节点序号，从零开始")
    if len(score)!=len(values) or values.min()<0 or values.sum()<=0:raise ValueError("流量非负且与评分对应")
    mass=values/values.sum()*191;left=[44,119,198,269];levels=[];heights=[]
    for k,n in enumerate(counts):
        h=np.bincount(path[:,k],weights=mass,minlength=n)
        heights.append(h)
        levels.append(233-np.cumsum(h)-np.linspace(0,10,n)-(5 if n==1 else 0))
    scale=ScalarMappable(colors.Normalize(*tight_limits(score,0)),colors.LinearSegmentedColormap.from_list("val",["#ffece2","#d79278","#a8272b"]))
    for j in range(3):
        u=levels[j].copy();v=levels[j+1].copy()
        for k in np.lexsort((-path[:,j+1],-path[:,j])):
            a,b=path[k,j:j+2]
            cubic_flow(ax,left[j]+3,u[a],left[j+1]-3,v[b],mass[k],scale.to_rgba(score[k]),.742,.445,"#563a32")
            u[a]+=mass[k];v[b]+=mass[k]
    for k,x in enumerate(left):
        for j,(y,h) in enumerate(zip(levels[k],heights[k])):
            plate_rect(ax,[x-3,y,6,h],fc="#edeae9",ec=INK,lw=.71)
            sheet_note(ax,x,y+.5*h,d["names"][k][j],7.649,bbox=dict(fc=PAPER,pad=.892,ec=INK,lw=.547))
        sheet_note(ax,x,21,d["headers"][k],7.431)
    sheet_note(ax,153,247,d["title"],10.327)
    inset_bar(ax,scale,[.902,.579,.023,.333],6.172,"vertical",ticks=np.linspace(*tight_limits(score,0),3)).ax.yaxis.set_major_formatter("{x:0.1f}")
    sheet_note(ax,295,238,d["legend"],6.828)


def draw_lineup(ax,d,i):
    drawing_board(ax,620,178)
    for j,title in enumerate(d["caption"]):
        x=1+206.52*j
        multi_channel_tile(ax,d,j,[x,19,204,142])
        sheet_note(ax,x+102,171,title,9.352)
    for j,tag in enumerate(d["channels"]):
        x=108+156*j
        plate_rect(ax,[x,3,9,8],fc=d["tiles"][0]["tones"][j],ec=INK,lw=.447)
        sheet_note(ax,x+13,7,tag,7.861,ha="left")


def draw_splitSummary(ax,d,i):
    for j,v in enumerate(d["samples"]):
        reduced_violin(ax,j,v,d["tones"][j],side=1,width=.319,points=False)
        spread=((np.arange(len(v))*.61803399+.361)%1)*.212+.045
        ax.scatter(j-spread,v,s=2.753,fc=INK,lw=0,alpha=.61,zorder=3)
    ax.set_xlim(-.49,len(d["samples"])-.5);ax.set_xticks(range(len(d["samples"])),d["names"])
    ax.tick_params(axis="x",rotation=23);ax.yaxis.set_major_locator(MaxNLocator(4))
    ax.spines[["right","top"]].set_visible(True)
    axis_names(ax,d,7.939)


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'lineup': draw_lineup,
    'linkedWheel': draw_linkedWheel,
    'rankStream': draw_rankStream,
    'splitSummary': draw_splitSummary,
}
EXAMPLE = sample_linkedCases
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
