"""N174 · 全球雨量站密度的环形比较
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10300-5/figures/2

python N174.py --data data.json --out figures --format svg pdf png
python N174.py --write-example copy.json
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
ID = 'N174'
SEED = 174
PALETTE = ['#448092', '#F68C4D', '#8693B5', '#4EBCD6']
SIZE = (10.44, 8.69)
PANELS = [
    ('a', 'zoneRing', (0.034, 0.573, 0.448, 0.401)),
    ('b', 'zoneRing', (0.521, 0.573, 0.448, 0.401)),
    ('c', 'zoneStrips', (0.066, 0.081, 0.906, 0.397)),
]
MARKS = [[0.009, 0.994], [0.502, 0.994], [0.009, 0.514]]
DESIGN = {'font': 7.39}


def color(i):
    return PALETTE[i % len(PALETTE)]


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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



def radial_frame(ax,x=1.45,y=None):
    ax.set_aspect("equal")
    ax.set_xlim(-x,x);ax.set_ylim(-(y or x),y or x);ax.set_axis_off()


def orbit(degree,radius):
    t=np.deg2rad(degree)
    return np.cos(t)*radius,np.sin(t)*radius


def peripheral_label(ax,angle,r,text,fs,tilt=False,c=INK,**kwargs):
    x,y=orbit(angle,r)
    rotation=(angle+90)%180-90 if tilt else 0
    ha="center" if abs(x)<.071*r and not tilt else "left" if x>=0 else "right"
    ax.text(x,y,text,ha=ha,va="center",rotation=rotation,rotation_mode="anchor",color=c,fontsize=fs,**kwargs)


def circular_note(ax,angle,r,text,fs,c=INK,bold=False):
    x,y=orbit(angle,r)
    ax.text(x,y,text,rotation=angle%180-90,rotation_mode="anchor",va="center",ha="center",
            fontsize=fs,color=c,weight="bold" if bold else "normal")


def sample_zones(rng):
    names7=['Polar','North','Tropical','South','East','West','Islands']
    doc={}
    for k,key in enumerate('ab'):
        parts=[]
        for j,s in enumerate(names7):
            n=9+j%5
            z=rng.beta(2.6+2*k,.47 if k else 1.35,(n,6))
            parts.append(dict(title=s,labels=names(n,chr(65+j)),samples=z))
        doc[key]=dict(statistics=parts,legend=['Covered','Gap'])
    groups=[]
    for j,s in enumerate(['Plains','Hills','Mountains','Coast','Islands','Urban','Protected']):
        vals=[]
        for r in range([5,6,6,5,3,5,5][j]):
            group=[]
            for z in range(3):
                sd=[.24,.37,.22,.141,.46,.39,.25][j]
                v=rng.normal([.31,-.26,.02][z]+[.19,-.19,.17,-.32,.29,.38,-.28][j]+.14*np.sin(r),sd,32)
                group.append(v)
            vals.append(group)
        groups.append(dict(name=s,samples=vals))
    doc['c']=dict(blocks=groups,key=['Indicator I','Indicator II','Indicator III'],ylabel='Change in coverage')
    return doc


def draw_zoneRing(ax,d,i):
    radial_frame(ax,1.248)
    n=sum(len(m["labels"])+1.12 for m in d["statistics"])
    w=360/n;angle=90
    for j,m in enumerate(d["statistics"]):
        values=np.asarray(m["samples"],float)
        if values.shape[0]!=len(m["labels"]) or np.any((values<0)|(values>1)):raise ValueError("请按每个类别给出同一组比例")
        stop=angle-w*values.shape[0]
        for k,(label,vec) in enumerate(zip(m["labels"],values)):
            a=angle-w*k;r=.4+.65*np.mean(vec)
            for b,t,c in [(.4,r,color(0)),(r,1.05,color(1))]:
                if t>b:ax.add_patch(patches.Wedge((0,0),t,a-.952*w,a,width=t-b,ec=PAPER,lw=.289,fc=c))
            peripheral_label(ax,a-.47*w,1.09,label,6.05,True)
        ax.add_patch(patches.Arc((0,0),.738,.738,theta1=stop,theta2=angle,lw=.77,color="#67686c"))
        circular_note(ax,.5*(angle+stop),.285,m["title"],5.43)
        angle=stop-w*1.12
    for r in [.55,.7,.85,1.]:ax.add_patch(patches.Circle((0,0),r,fc="none",ec=PAPER,lw=.566,ls=":"))
    if i:
        for k,name in enumerate(d["legend"]):
            ax.plot(1.081,.974-.164*k,"s",ms=7.49,c=color(k))
            ax.text(1.152,.947-.164*k,name,fontsize=6.34)


def draw_zoneStrips(ax,d,i):
    tones=["#f96142","#047c8c","#534a6e"]
    allv=[v for part in d['blocks'] for group in part['samples'] for v in group]
    lo,hi=min(0,min(map(min,allv))),max(0,max(map(max,allv)))
    rng=max(.01,hi-lo)
    p=0;xs=[];labels=[]
    for j,m in enumerate(d["blocks"]):
        n=len(m["samples"])
        ax.axvspan(p-.48,p+n-.52,color="#e5f0e7",lw=0,zorder=0)
        ax.text(p+(n-1)*.5,hi+.074*rng,m["name"],ha="center",fontsize=7.52,weight="bold")
        for r,group in enumerate(m["samples"]):
            xs.append(p+r);labels.append(str(r+1))
            for k,v in enumerate(group):
                x=p+r+(k-1)*.25;c=tones[k]
                q1,mu,q3=np.quantile(v,.25),np.mean(v),np.quantile(v,.75)
                ax.scatter(x+.082*np.cos(2.4*np.arange(len(v))),v,fc="none",ec=c,s=9.72,lw=.51,alpha=.76,
                          label=d['key'][k] if not j and not r else None)
                ax.plot([x,x],[q1,q3],lw=1.64,c=c,zorder=3)
                ax.plot(x,mu,marker="D",ms=3.9,mew=.72,mec=INK,mfc=c,lw=0,zorder=4)
        p+=n+.53
    ax.set_xlim(-.62,p-.91);ax.set_ylim(lo-.046*rng,hi+.164*rng)
    ax.set_xticks(xs,labels,fontsize=6.47);ax.axhline(0,ls="--",color=INK,lw=.68)
    ax.set_ylabel(d["ylabel"],fontsize=8.62)
    ax.legend(ncols=3,loc="lower center",bbox_to_anchor=(.5,.994),fontsize=7.15,handlelength=1.04)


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
    'zoneRing': draw_zoneRing,
    'zoneStrips': draw_zoneStrips,
}
EXAMPLE = sample_zones
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
