"""N140 · 光学计算的输入与输出
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09430-z/figures/2

python N140.py --data data.json --out figures --format svg pdf png
python N140.py --write-example copy.json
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
ID = 'N140'
SEED = 140
PALETTE = ['#40AA9C', '#E89684', '#CAE2DE', '#0F66B0']
SIZE = (10.016, 9.777)
PANELS = [
    ('a', 'hardwareFlow', (0.012, 0.604, 0.979, 0.388)),
    ('b', 'hardwareFlow', (0.012, 0.294, 0.979, 0.303)),
    ('c', 'hardwareResponse', (0.063, 0.078, 0.396, 0.192)),
    ('d', 'hardwareScores', (0.534, 0.078, 0.459, 0.192)),
]
MARKS = [[0.009, 0.995], [0.009, 0.601], [0.009, 0.278], [0.485, 0.278]]
DESIGN = {'letter': 11.91, 'font': 8.219}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def sample_hardware(rng):
    x = np.linspace(-1, 1, 84)
    y = -1 + 2.087 * np.exp(-14 * (x - 0.038) ** 2)
    w = 0.47 * np.sin(np.pi * x * 3) + 0.41 * x - 0.13 * np.sin(16 * x)
    ys = [y, w]
    first = rng.random(10) * 0.08
    first[7] = 0.593
    first[6] = 0.238
    first[2] = 0.113
    grid = np.indices([20, 20])
    u, v = (grid[0], grid[1])
    glyph = ((u > 3) & (u < 6) & (v > 3) & (v < 15) | (u > 4) & (u < 17) & (abs(18 - v - u * 0.715) < 1.51)).astype(float)
    bottom = 0.78 * np.exp(-0.5 * ((u - 13 + np.sin(v / 4) * 2.7) / 2.38) ** 2) + 0.26 * (u == 15)
    z = rng.uniform(0, 0.18, glyph.shape)
    a = dict(inputs=[np.minimum(1, glyph + z), np.minimum(1, bottom + z)], n=7, stages=['Classification', 'Regression', 'Input\nprocessing', 'Output\nprocessing', 'Training', 'Inference', 'Sampled results', 'Average', 'Probability'], array=first / first.sum(), trace=np.sin(2 * np.pi * x) + x + 0.66 * np.cos(13 * x), layers=[3, 3])
    b = dict(a)
    b.update(choices=rng.dirichlet(1 + 5 * first, 3), waves=[w[k::3] for k in range(3)])
    labs = ['AOC', 'AOC-DT', 'GND']
    return dict(a=a, b=b, c=dict(x=x, paths=[dict(mean=v, models=[v + rng.normal(0, 0.015, len(x)) * (j + 1) for j in range(3)], error=0.102 + 0.077 * (1 + np.sin(7 * x + i))) for i, v in enumerate(ys)], names=labs, title=a['stages'][1]), d=dict(accuracy=[[0.951, 0.949, 0.946, 0.981, 0.979, 0.963], [0.868, 0.859, 0.86, 0.897, 0.888, 0.882]], delta=rng.uniform(0.001, 0.006, (2, 6)), levels=['256', '4096'], labels=['Images', 'Audio'], reference=[0.925, 0.849], names=labs, ylabel='Test accuracy', title=a['stages'][0]))


def vector_line_card(ax,box,values,tone,highlight=False):
    x,y,w,h=box
    plate_rect(ax,box,fc=PAPER,ec=INK,lw=.538,z=1.27)
    v=vector(values)
    yy=y+.14*h+.72*h*(v-v.min())/max(np.ptp(v),1.e-9)
    wire(ax,np.c_[x+np.linspace(1,w-1,len(v)),yy],tone,.784,0)
    if highlight:
        for path in [[[x+w*.34,y],[x+w*.34,y+h]],[[x,y+.3*h],[x+w*.34,y+.3*h]]]:
            wire(ax,path,INK,.372,0,"--")
        sheet_note(ax,x+w*.34,y-6,"x",7.23,ital=True)
        sheet_note(ax,x-6,y+h*.3,"y",7.23,ital=True)


def prob_rack(ax,x,y,w,h,v,tone):
    counts=vector(v)
    if min(counts)<0:raise ValueError("类别权重不能为负")
    bar=w/len(counts)
    for j,u in enumerate(counts):
        plate_rect(ax,[x+j*bar,y,bar*.524,u/max(max(counts),1.e-9)*h],fc=tone,ec="none",z=2.05)
        sheet_note(ax,x+j*bar+.261*bar,y-7,str(j),6.229,tone)
    wire(ax,[[x-3,y],[x+w,y]],INK,.618,0)


def draw_hardwareFlow(ax,d,i):
    h=224 if not i else 172
    drawing_board(ax,608,h)
    s=d["stages"];line="#ed873e";green="#04aa84";blue="#0970b8"
    if i==0:
        for j,f in enumerate(d["inputs"]):
            plate_rect(ax,[23,h-64-j*58,49,49],fc=INK,ec="none")
            tint_array(ax,23,h-64-58*j,49,49,f,["#070708","#1d1e20","#f4f4f4"],"none",0,z=2.253)
            wire(ax,[[72,h-42-58*j],[99,h-84-j*17]],INK,.643,6,bend=-.262)
        sheet_note(ax,47,93,"Label  "+str(d["n"]),8.965)
        sheet_note(ax,13,148,s[0],8.656,rot=90)
        sheet_note(ax,13,46,s[1],8.656,rot=90)
        vector_line_card(ax,[23,19,49,49],d["trace"],line)
        wire(ax,[[73,41],[101,104]],INK,.716,6.603,bend=.265)
    else:
        tint_array(ax,24,124,48,46,d["inputs"][0],["#070708","#1d1e20","#f4f4f4"],"none",0)
        tint_array(ax,24,73,48,46,d["inputs"][1],["#070708","#1d1e20","#f4f4f4"],"none",0)
        sheet_note(ax,49,65,"Label  "+str(d["n"]),8.315)
        vector_line_card(ax,[24,8,48,45],d["trace"],line)
        for y in [148,96,34]:wire(ax,[[73,y],[101,91]],INK,.631,6.253,bend=.148 if y>110 else -.148)
        sheet_note(ax,13,121,s[0],8.656,rot=90);sheet_note(ax,13,35,s[1],8.656,rot=90)
    mid=112 if i==0 else 87
    for k,x in enumerate([101,439]):
        plate_rect(ax,[x,mid-41,37,82],["Wᵢ","Wₒ"][k],PAPER,INK,11.05,r=2)
        if not i:sheet_note(ax,x+18,mid-54,s[2+k],8.73)
        plate_rect(ax,[149+270*k,2 if i else 8,6,151 if i else 131],fc="#f3f3f3",ec="#d9d9d9",lw=.381,z=.97).set_hatch("////")
    plate_rect(ax,[479,mid-2,12,46],"Softmax",PAPER,INK,7.644,rotation=90)
    wire(ax,[[491,mid+3],[516,mid+3]],INK,.767,6.615)
    if not i:
        for k,c in enumerate(["#e97468","#05af7d"]):
            y=118-k*20
            b=mid+48*(1-2*k)
            plate_rect(ax,[164,119-k*115,252,105],fc="#f3f4f5",ec="none",z=.466)
            sheet_note(ax,290,214-k*201,s[4+k],9.19)
            wire(ax,[[138,mid],[174,y+6]],c,.764,5.817,bend=-.13)
            wire(ax,[[198,y+6],[355,y+6]],c,.689,0)
            for j,x in enumerate([184,240,291,355,393]):
                if j in [0,4]:
                    plate_rect(ax,[x-11,b-10,22,22],"s₀" if not j else "s′",PAPER,c,8.34,lw=.675)
                else:
                    shape_fill(ax,[(x-11,b-23),(x+11,b-11),(x+11,b+23),(x-11,b+11)],PAPER,c,.69)
                    sheet_note(ax,x,b,"W",9.506,ital=True)
                    wire(ax,[[x,y+6],[x,b-(21 if not k else -21)]],c,.679,5.631)
                if j<4:
                    end=[240,291,355,393][j]
                    wire(ax,[[x+11,b],[end-11,b]],c,.654,5.72)
            plate_rect(ax,[174,y-4,25,19],"x",PAPER,c,8.167,lw=.717)
            wire(ax,[[404,b],[439,mid+(4 if not k else -4)]],c,.75,6.281,bend=-.136)
        sheet_note(ax,551,201,s[8],9.057)
        prob_rack(ax,525,174,58,20,d["array"],blue)
        prob_rack(ax,525,116,58,19,d["array"],green)
        wire(ax,[[491,mid+4],[519,174]],INK,.588,6,bend=.327)
        vector_line_card(ax,[521,21,50,43],d["trace"],line,True)
        wire(ax,[[476,mid-9],[521,44]],INK,.694,6.384,bend=-.277)
    else:
        for j,(p,q) in enumerate(zip(d["choices"],d["waves"])):
            x=181+75*j
            prob_rack(ax,x,116,58,22,p,green)
            vector_line_card(ax,[x+7,40,46,42],q,line,True)
        for j in range(2):
            y=[115,57][j]
            wire(ax,[[138,mid],[177,y]],green,.757,6.147,bend=-.146)
            wire(ax,[[390,y],[439,mid]],green,.747,6.337,bend=.128)
        prob_rack(ax,529,120,58,21,np.mean(d["choices"],axis=0),blue)
        sheet_note(ax,559,156,s[7],9.089)
        t=np.asarray(d["waves"])
        vector_line_card(ax,[528,40,46,42],t.mean(axis=0),line,True)
        wire(ax,[[476,mid-16],[524,59]],INK,.596,6.161)


def draw_hardwareResponse(ax,d,i):
    schematic(ax)
    sheet_note(ax,.5,1.03,d["title"],9.118,va="bottom")
    for k,p in enumerate(d["paths"]):
        q=subpanel(ax,[.016+k*.514,.016,.463,.965],8.256,True,3)
        x=vector(d["x"])
        e=vector(p["error"])
        ym=vector(p["mean"])
        q.fill_between(x,ym-e,ym+e,color="#cce4e4",lw=.528,ec="#8acbcb",zorder=1)
        for j,s in enumerate(p["models"]):q.plot(x,s,c=[color(0),color(1),INK][j],lw=.93 if j<2 else .612,ls="-" if j<2 else ":",label=d["names"][j])
        q.set_xticks([-1,0,1]);q.set_xlabel("x",fontsize=8.372,labelpad=1.773);q.margins(y=.25)
        if not k:
            q.set_ylabel("y",fontsize=8.486)
            q.legend(fontsize=6.728,loc="upper left",handlelength=.85,handletextpad=.353,labelspacing=.027,borderaxespad=.16)
        else:q.tick_params(labelleft=False)


def draw_hardwareScores(ax,d,i):
    schematic(ax)
    sheet_note(ax,.5,1.03,d["title"],9.118,va="bottom")
    low=max(0,min(.8,np.floor(np.min(d["accuracy"])*10)/10-.012))
    for k,row in enumerate(d["accuracy"]):
        q=subpanel(ax,[.023+k*.494,.016,.478,.965],8.178,True,ticks=4)
        x=np.array([0,1,2,3.56,4.56,5.56]);vals=vector(row)
        for j,v in enumerate(vals):
            c=[color(0),color(1),"#424242"][j%3]
            q.bar(x[j],v,width=.93,yerr=d["delta"][k][j],color=c,error_kw=dict(capsize=2,lw=.627,capthick=.58),label=d["names"][j] if j<3 else None)
            q.text(x[j],low+.008,f"{v:.2f}",ha="center",va="bottom",rotation=90,fontsize=8.461,color=PAPER if j%3==2 else INK)
        q.set_ylim(low,1.061)
        q.axhline(d["reference"][k],c=INK,ls="--",lw=.795)
        q.set_xticks(x,np.repeat(d["levels"],3),rotation=44,ha="right",fontsize=7.352)
        q.text(.029,.979,d["labels"][k],fontsize=8.731,va="top",transform=q.transAxes)
        if not k:q.set_ylabel(d["ylabel"],fontsize=8.61)
        else:
            q.tick_params(labelleft=False)
            q.legend(loc="upper right",fontsize=6.523,handlelength=1.26,borderaxespad=0,labelspacing=.104)


def tint_array(ax,x,y,w,h,values,c,lf=PAPER,lw=.63,z=2):
    from matplotlib.collections import PolyCollection
    a=np.asarray(values,float)
    if a.ndim!=2 or not np.isfinite(a).all():raise ValueError("需给出完整二维色块")
    rows,cols=a.shape
    fac=np.array([w/cols,h/rows])
    e=np.indices(a.shape)[::-1].reshape(2,-1).T
    xy=(e[:,None,:]+np.array([[0,0],[1,0],[1,1],[0,1]]))*fac+[x,y]
    t=np.clip(a[::-1,:].ravel(),0,1)[:,None]
    if isinstance(c,list):
        cm=colors.LinearSegmentedColormap.from_list("series",c)
        fc=cm(t.ravel())
    else:fc=t*np.asarray(colors.to_rgb(c))+(1-t)*np.asarray(colors.to_rgb(PAPER))
    ax.add_collection(PolyCollection(xy,fc=fc,ec=lf,lw=lw,zorder=z))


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
    'hardwareFlow': draw_hardwareFlow,
    'hardwareResponse': draw_hardwareResponse,
    'hardwareScores': draw_hardwareScores,
}
EXAMPLE = sample_hardware
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
