"""N288 · 同一组出行记录的两种方向性
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-48909-7/figures/1

python N288.py --data data.json --out figures --format svg pdf png
python N288.py --write-example copy.json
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
ID = 'N288'
SEED = 288
PALETTE = ['#5C8ECB', '#5DB67B', '#BD1A23', '#0E6BA4']
SIZE = (8.15, 7.79)
PANELS = [
    ('a', 'flowAngles', (0.044, 0.039, 0.933, 0.894)),
]
MARKS = [[0.012, 0.993, 'a']]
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



def sample_flowAngles(rng):
    sites = np.array([[0.685, 0.422], [0.878, 0.79], [0.474, 0.194], [0.821, 0.118]])
    data = [[0, 2, 10, 6, 0], [0, 0, 0, 0, 0], [0, 1, 0, 0, 5], [0, 0, 0, 0, 3], [0, 0, 0, 0, 0]]
    routes = []
    for k, dest in enumerate(sites[1:]):
        origin = sites[0]
        waypoints = [origin]
        for t in [0.222, 0.587, 0.88]:
            x, y = origin + (dest - origin) * t + rng.normal(0, 0.037, 2)
            waypoints.extend([[x, waypoints[-1][1]], [x, y]])
        waypoints.extend([[dest[0], waypoints[-1][1]], dest])
        routes.append(waypoints)
    return dict(a=dict(sites=sites, centre=[0.131, 0.095], amount=data, labels=list('ABCDE'), routes=routes, configs=[[[0.5, 0.48], [0.689, 0.856], [0.903, 0.426], [0.136, 0.413], [0.501, 0.107]], [[0.893, 0.153], [0.548, 0.462], [0.768, 0.723], [0.102, 0.168], [0.37, 0.863]], [[0.1, 0.127], [0.851, 0.107], [0.701, 0.449], [0.457, 0.842], [0.548, 0.625]]], blocks=[[x, y, w, h] for x, w in zip([0.008, 0.204, 0.331, 0.538, 0.729, 0.85], [0.164, 0.108, 0.169, 0.17, 0.094, 0.144]) for y, h in zip([0.013, 0.133, 0.325, 0.512, 0.646, 0.883], [0.097, 0.164, 0.151, 0.115, 0.216, 0.105])], titles=['Non-spatial links', 'Spatial direction', 'Trajectories', 'OD flow', 'Angle from north', 'Angle to centre']))


def link_weight(ax,p1,p2,w,c,fs=7.23):
    ax.add_patch(patches.FancyArrowPatch(p1,p2,arrowstyle="-|>",color=c,lw=w,mutation_scale=fs,
                  shrinkA=2.82,shrinkB=3.7,joinstyle="miter",zorder=4))


def draw_flowAngles(ax,d,i):
    schematic(ax)
    from matplotlib import colormaps
    sheet_note(ax,.011,1.043,d["titles"][0],10.22,ha="left")
    sheet_note(ax,.704,1.043,d["titles"][1],10.22)
    sheet_note(ax,.307,1.051,"b",15.61,b=True)
    arr=np.asarray(d["amount"],float);tags=d["labels"]
    if arr.shape!=(5,5) or np.any(arr<0):raise ValueError("演示网络使用 5×5 非负 OD 表")
    for j in range(6):
        for k in range(6):
            txt=(tags[j-1] if j else "") if not k else (tags[k-1] if j==0 else "%g"%arr[j-1,k-1])
            plate_rect(ax,[.034+.0364*k,.871-.043*j,.0364,.043],txt,fs=8.65,lw=.492)
    sheet_note(ax,.139,.95,"Destination",8.88);sheet_note(ax,.014,.775,"Origin",8.88,rot=90)
    ax.add_patch(patches.FancyArrow(.146,.637,0,-.049,width=.016,head_length=.022,head_width=.034,fc=color(0),lw=.6,length_includes_head=True))
    sheet_note(ax,.013,.295,"Alternative layouts",8.58,rot=90)
    for j,xy in enumerate(d["configs"]):
        q=ax.inset_axes([.044,.39-.194*j,.214,.167]);schematic(q)
        plate_rect(q,[0,0,1,1])
        for a,b in np.argwhere(arr>0):
            link_weight(q,xy[a],xy[b],.74+arr[a,b]*.094,color(0),6.25)
        for (x,y),tag in zip(xy,tags):
            q.scatter(x,y,c="#50b980",lw=.49,ec=PAPER,s=123,zorder=5)
            sheet_note(q,x,y,tag,7.86,z=6)
    p=np.array(d["sites"],float);ctr=np.asarray(d["centre"],float)
    for j in range(4):
        q=ax.inset_axes([.306+.352*(j%2),.508-(j//2)*.509,.341,.497]);schematic(q)
        plate_rect(q,[0,0,1,1],lw=.772)
        for x,y,w,h in d["blocks"]:
            plate_rect(q,[x,y,w,h],fc=blend(color(4),PAPER,.5 if j==0 else .918),ec="none",z=2.1)
            if not j:
                for s in range(1,5):wire(q,[(x+w*s/5,y),(x+w*s/5,y+h)],PAPER,.576,0,z=2.12)
        sheet_note(q,.089,.906,d["titles"][2+j],8.82,ha="left")
        sheet_note(q,.074,.166,"Centre",8.26,ha="left")
        q.scatter(*ctr,c=PAPER,s=86,lw=1,ec=INK,zorder=4)
        q.scatter(*p.T,c="#54b77b",ec=PAPER,s=46,lw=.47,zorder=5)
        for k,(x,y) in enumerate(p):sheet_note(q,x-.049 if not k else x,y+.033 if k!=3 else y-.047,tags[k],8.83,z=6)
        if j<2:
            for k,v in enumerate(["High","Low"]):sheet_note(q,.174,.804-.099*k,v,8.13,ha="left")
            q.add_patch(patches.Polygon([[.119,.819],[.14,.819],[.129,.685]],fc=color(0),ec="none",zorder=3))
        else:
            v=(np.array([p[0,0],.869]) if j==2 else ctr)
            wire(q,[p[0],v],color(3) if j==2 else color(2),lw=1.762,head=9.7,ls="--")
            if j==2:sheet_note(q,v[0],v[1]+.031,"N",8.37,b=True)
            for k in range(20):plate_rect(q,[.102,.694+k*.005,.061,.0051],fc=colors.to_hex(colormaps["RdBu"](k/19)),ec="none",z=4)
            for k,a in enumerate([0,180]):sheet_note(q,.182,.697+k*.099,str(a)+"°",8.27,ha="left")
        for k,b in enumerate(p[1:]):
            w=.77+arr[0,k+1]*.287
            if j==0:
                line=d["routes"][k]
                if not np.allclose([line[0],line[-1]],[p[0],b]):raise ValueError("道路轨迹端点与 OD 表不符")
                wire(q,line,color(0),w,0,z=3)
                ix=np.argmax(np.linalg.norm(np.diff(line,axis=0),axis=1))
                link_weight(q,line[ix],line[ix+1],w,color(0),8.47)
            elif j==1:link_weight(q,p[0],b,w,color(0),9.65)
            else:
                f=np.array([.8,1])
                bearing=np.arctan2(*((v-p[0])*f)[::-1])
                vec=(b-p[0])*f
                delta=(np.arctan2(vec[1],vec[0])-bearing+np.pi)%(2*np.pi)-np.pi
                tone=colormaps["RdBu"](abs(delta)/np.pi)
                link_weight(q,p[0],b,1+w*.41,tone,9.61)
                t=np.linspace(bearing,bearing+delta,52)
                ring=p[0]+(.045+.025*k)*np.c_[np.cos(t),np.sin(t)]/f
                wire(q,ring,tone,lw=1.62,head=0)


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
    'flowAngles': draw_flowAngles,
}
EXAMPLE = sample_flowAngles
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
