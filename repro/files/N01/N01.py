"""N01 · 中心机制与四类应用
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41378-025-00993-5/figures/1

python N01.py --data data.json --out figures --format svg pdf png
python N01.py --write-example copy.json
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
ID = 'N01'
SEED = 1
PALETTE = ['#000066', '#DEEBF7', '#E2D6C5', '#FFC14D']
SIZE = (9.28, 7.16)
PANELS = [
    ('a', 'ringMonitor', (0.005, 0.028, 0.99, 0.966)),
]
MARKS = [[]]
DESIGN = {'font': 8.2}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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



def sample_monitor(kind,rng,i):
    return dict(title_inner="Wearable sensing\nSignal monitoring",
                footer="Continuous monitoring",
                quadrants=["Drug monitoring","Wound management","Disease management","Health monitoring"],
                ring=["Metabolism","Medication","Inflammation","Response","Proteins","Hormones","Signals","Feedback"],
                traces=[np.exp(-((np.arange(55)-k)/11)**2)*.78+rng.uniform(0,.15,55) for k in (15,24,34)],
                readings=rng.uniform(.22,.85,8),
                captions=["Signal transduction","Wearable patch","Continuous recording","Time",
                          "Contact layer","Readout","Skin","Device","Monitoring","Markers"])


def monitor_icon(ax,x,y,t,c,s=1):
    from matplotlib.transforms import Affine2D
    tr=Affine2D().scale(s).translate(x,y)+ax.transData
    def add(obj):
        obj.set_transform(tr)
        ax.add_patch(obj)
    if t=="patch":
        for k,col in enumerate(("#d98576","#ffd4b3","#90b2a2","#7bb6ac")):
            add(patches.Polygon([(-49,k*7-14),(-16,k*7+8),(48,k*7+1),(18,k*7-21)],
                                fc=col,ec=blend(col,INK,.3),lw=.46))
        for i in range(6):
            add(patches.Arc((0,12),12+7*i,7+2*i,angle=-5,theta1=9,theta2=342,ec="#fbdf88",lw=.55))
    elif t=="pill":
        for k in (0,1):
            r=Affine2D().rotate_deg_around(k*30-14,0,-25*k-15)+tr
            for j,fc in enumerate((c,"#ffedc7")):
                z=patches.FancyBboxPatch((k*30-25,-30+26*j),21,33,boxstyle="round,pad=0,rounding_size=8",
                                         fc=fc,ec="#805952",lw=.45,transform=r)
                ax.add_patch(z)
            ax.plot([30*k-20]*2,[-18,13],c=PAPER,lw=.86,transform=r)
    elif t=="person":
        add(patches.Circle((0,39),7,fc=c,lw=0))
        for a in (-1,1):
            ax.plot(np.array([19,14,8,0,6,7,9])*a,[0,22,29,29,3,-21,-46],color=c,lw=s*4,
                    solid_joinstyle="round",transform=tr)
        add(patches.Polygon([(-11,29),(11,29),(8,1),(12,-12),(-12,-12),(-8,1)],fc=c,lw=0))
    elif t=="chain":
        t=np.linspace(-1,1,45)
        ax.plot(7*np.sin(8*t),37*t,c=c,lw=1.2,transform=tr)
        for k in range(5):
            add(patches.Circle((7*np.sin(8*t[k*10]),37*t[k*10]),4,fc=blend(c),ec=c,lw=.4))
        add(patches.Ellipse((0,39),21,15,angle=23,fc=c,ec=INK,lw=.4))
        add(patches.FancyBboxPatch((-23,-42),46,7,boxstyle="round,pad=0,rounding_size=3",fc="#edc660",lw=.4))
    else:
        for k in range(9):
            a=k*np.pi*2/9
            pos=(25*np.cos(a),22*np.sin(a))
            add(patches.Circle(pos,9,ec=blend(c,INK,.27),fc=blend(c,PAPER,.46),lw=.33))
            add(patches.Circle(pos,4,fc=c,lw=0))
        add(patches.Circle((0,0),17,ec=c,fc=blend(c),lw=.5))
        add(patches.Circle((-4,4),7,fc=PAPER,alpha=.67,lw=0))


def plot_monitor(ax,d,kind):
    schematic(ax)
    ax.set(xlim=(0,1000),ylim=(0,746),aspect="equal")
    def txt(x,y,s,fs=6.7,ink="#1e2023",bold=False):
        ax.text(x,y,s,ha="center",va="center",fontsize=fs,color=ink,
                weight="bold" if bold else "normal",zorder=7)
    def mini(x,y,w,h,t):
        a=ax.inset_axes([x/1000,y/746,w/1000,h/746])
        a.set_facecolor("none")
        for k,v in enumerate(t):
            a.plot(v,c=("#415695","#b64548","#398281")[k%3],lw=.72)
        a.spines[["top","right"]].set_visible(False)
        a.set_xticks([])
        a.set_yticks([])
        a.margins(x=0)
    fills=["#ebeceb","#f3e9ea","#f3ebe2","#eceaf2"]
    for i,(x,y) in enumerate(((2,375),(502,375),(2,3),(502,3))):
        ax.add_patch(patches.FancyBboxPatch((x,y),496,368,boxstyle="round,pad=0,rounding_size=85",
                     fc=fills[i],ec="#666",lw=.62))
        ax.add_patch(patches.Wedge((500,373),293,[90,0,180,270][i],[180,90,270,360][i],
                     width=86,fc=blend(fills[i],["#acb5ae","#d1aaaa","#c4a889","#afa5c6"][i],.43),ec=PAPER,lw=.25))
        txt(x+248, y+(347 if i<2 else 20),d["quadrants"][i],8.4,bold=True)
    for r in range(212,149,-2):
        ax.add_patch(patches.Circle((500,367),r,ec="#e8bd59" if r==212 else "none",lw=.96,
                     fc=blend("#dce9f8",PAPER,(212-r)/62)))
    txt(500,532,d["title_inner"],9.3,color(0),True)
    txt(500,211,d["footer"],9.3,color(0),True)
    hues=["#819fcd","#db6453","#c13d51","#f58861","#71b389","#417bc2","#ba2d59","#9c76bd"]
    for j,a in enumerate((153,115,67,35,8,-20,-67,-145)):
        x,y=np.array([500,373])+251*np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
        monitor_icon(ax,x,y+13,d["icons"][j] if "icons" in d else "pill" if j==1 else "dot",hues[j],.72 if j==1 else .47)
        txt(x,y-16,d["ring"][j],6.6,bold=True)
    caps=d["captions"]
    for x,y,w,h in [(32,550,126,154),(29,419,151,126),(460,278,192,183)]:
        ax.add_patch(patches.Rectangle((x,y),w,h,fc="#fffdf8",ec="#9e9b90",ls=":",lw=.54))
    txt(95,692,caps[0],5.45,bold=True)
    for j in range(3):
        monitor_icon(ax,58+j*36,654,"chain",hues[j],.45)
    mini(49,566,91,48,d["traces"][:2])
    monitor_icon(ax,98,471,"patch",hues[0],1.38)
    txt(99,524,caps[4])
    monitor_icon(ax,226,629,"person","#dfa795",1.45)
    monitor_icon(ax,206,657,"patch",hues[0],.28)
    txt(221,705,caps[1],5.5)
    mini(305,661,86,40,[d["traces"][0]])
    txt(362,707,caps[2],5.4)
    txt(345,649,caps[3],5.5)
    for j in range(2):
        for k in range(5):
            monitor_icon(ax,788+24*k,665-107*j,"chain","#8c9f53",.55)
        monitor_icon(ax,933,665-107*j,["dot","pill"][j],"#d87654",.94)
        arrow(ax,(884,637-j*107),(927,637-j*107),lw=.87)
    monitor_icon(ax,896,461,"patch","#84acac",1.79)
    txt(899,417,caps[7])
    for j in range(2):
        monitor_icon(ax,76+j*85,259,"chain","#519f9e",1.4)
        arrow(ax,(56+94*j,320),(77+94*j,301),lw=.8)
    txt(123,342,caps[9],6.5)
    arrow(ax,(117,257),(135,257),lw=1.36)
    mini(42,59,195,92,d["traces"])
    monitor_icon(ax,314,98,"patch","#c5ad53",1.28)
    txt(303,144,caps[7])
    monitor_icon(ax,893,276,"patch","#ebbbb2",1.52)
    monitor_icon(ax,769,125,"person","#efb742",1.63)
    for y in range(61,191,33):
        for x in (726,809):
            monitor_icon(ax,x,y,"dot","#cc4858",.29)
    monitor_icon(ax,908,103,"dot","#a7ad49",1.6)
    txt(903,193,caps[8],6.3)
    monitor_icon(ax,377,416,"person","#cbaca2",.93)
    for j in (-1,1):
        ax.plot([387,377+j*58],[436,337],ls="--",lw=.7,c="#b64744")
    for j,fc in enumerate(("#bd5b75","#e69587","#e7baa7")):
        xx=np.linspace(316,446,80)
        z=287+21*j+4*np.sin(xx/11)
        ax.fill_between(xx,z,z+22,color=fc,lw=.1)
    monitor_icon(ax,380,358,"patch","#7bb6ac",1.14)
    txt(382,273,caps[6])
    for x in (499,604):
        monitor_icon(ax,x,404,"chain","#179076",.83)
    arrow(ax,(536,407),(569,407))
    arrow(ax,(569,394),(536,394))
    mini(477,301,89,57,[d["readings"]])
    mini(578,301,60,47,d["traces"])
    txt(552,376,caps[5],6.2)


def sample_ringMonitor(rng):
    d = sample_monitor('monitor', rng, 0)
    d.update(track=rng.uniform(0.09, 0.96, 14), icons=['dot', 'pill', 'dot', 'pill', 'chain', 'dot', 'dot', 'chain'])
    return dict(a=d)


def draw_ringMonitor(ax,d,i):
    if len(d["ring"])!=8 or len(d["quadrants"])!=4:raise ValueError("环图按八个观测项、四个场景组织")
    plot_monitor(ax,d,"monitor")
    data=vector(d["track"])
    for j,v in enumerate(data):
        t=214+75*j/len(data)
        ax.add_patch(patches.Wedge((500,370),224+10*np.clip(v,0,1),t,t+58/len(data),
                     width=3.5+10*np.clip(v,0,1),fc=blend(color(3),color(0),np.clip(v,0,1)),ec=PAPER,lw=.38))
    for x,y in [(840,474),(902,465),(364,353)]:
        for r in np.arange(5,28,4):
            ax.add_patch(patches.Arc((x,y),r*1.76,r*.76,angle=-10,theta1=13,theta2=345,lw=.54,color="#fae188"))
    for k,(x,y) in enumerate([(486,427),(586,427),(791,681),(791,573)]):
        for j in range(7):
            u=x+9*j;v=y+5*np.sin(j*2.1)
            ax.plot([u,u+9],[v,y+5*np.sin((j+1)*2.1)],c="#6e774a",lw=.45)
            ax.add_patch(patches.Circle((u,v),3.19,fc=["#c7d54b","#9f503a","#75b786"][j%3],ec=INK,lw=.25,zorder=6))
    for x,y in [(750,665),(750,560),(894,333),(294,544)]:
        arrow(ax,(x-21,y+16),(x+14,y-14),"#846859",.78,.26)
    ax.plot([813,865,935,960,936],[64,31,49,115,150],c="#6b639c",lw=.7,ls="--")
    for k in range(12):
        v=2*np.pi*k/12
        ax.add_patch(patches.Ellipse((910+59*np.cos(v),103+58*np.sin(v)),14,9,
                angle=360*k/12,fc=color(1),ec="#78889a",lw=.52))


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
    'ringMonitor': draw_ringMonitor,
}
EXAMPLE = sample_ringMonitor
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
