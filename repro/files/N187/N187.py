"""N187 · 手势解码任务与混淆矩阵
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09255-w/figures/3

python N187.py --data data.json --out figures --format svg pdf png
python N187.py --write-example copy.json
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
ID = 'N187'
SEED = 187
PALETTE = ['#808080', '#5788ff', '#1112ae', '#fb748f', '#65b5e1', '#9ed38d']
SIZE = (11.77, 7.51)
PANELS = [
    ('a', 'responseBoard', (0.047, 0.104, 0.927, 0.835)),
]
MARKS = [[]]
DESIGN = {}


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



def panel_letters(ax,coords,fs=10.16,start=0):
    for j,row in enumerate(coords):
        x,y,*tag=row
        ax.text(x,y,tag[0] if tag else chr((65 if ID.startswith("S") else 97)+j+start),fontsize=fs,weight="bold",va="top")


def dot_quartiles(ax,items,styles,labels=None,edge=.857,show=True,fs=7.4,mean=False,spread=.21):
    """每个列表画一列原始点。横向用固定低差异偏移，数据变化时点序不动。"""
    for j,raw in enumerate(items):
        y=vector(raw);tone=styles[j%len(styles)]
        if show:
            dx=(np.mod(np.arange(len(y))*.61803398875,1)-.5)*spread*2
            ax.scatter(j+dx,y,c=tone,s=3.42 if len(y)>80 else 7.17,lw=0,alpha=.68,zorder=1)
        if mean:
            m=y.mean();se=np.std(y,ddof=1)/np.sqrt(len(y)) if len(y)>1 else 0.
            ax.errorbar(j,m,yerr=se,fmt="_",color=INK,ms=12.3,capsize=3.05,elinewidth=.89,mew=1.12,zorder=4)
        else:
            line=dict(color=tone,lw=edge)
            ax.boxplot([y],positions=[j],widths=.646,whis=1.5,showfliers=not show,manage_ticks=False,patch_artist=True,
                boxprops=dict(fc=colors.to_rgba(tone,.17 if show else .0),ec=tone,lw=edge),medianprops=line,capprops=line,whiskerprops=line,
                flierprops=dict(marker="o",markerfacecolor="none",markersize=2.19,markeredgewidth=.567,markeredgecolor=tone))
    ax.set_xlim(-.566,len(items)-.434)
    ax.set_xticks(range(len(items)),labels or [str(k+1) for k in range(len(items))],fontsize=fs)


def sample_responseBoard(rng):
    traffic = np.eye(8) * rng.uniform(514, 724, (8, 1)) + rng.integers(0, 23, (8, 8))
    data = []
    for j in range(6):
        m = [1.82, 0.69, 0.96, 1.17, 0.063, 17.31][j]
        base = rng.normal(m, m * 0.163, 58)
        data.append([base, base * rng.normal(0.83, 0.12, len(base)), base * rng.normal(0.76, 0.21, len(base))])
    return dict(a=dict(traffic=traffic, labels=names(8, 'Act '), trials=data, blocks=['Practice', 'Session I', 'Session II'], headers=['Time (s)', 'Latency (s)', 'Precision', 'Rate', 'Error rate', 'Speed'], target=8, start=3, prompt='Move to target', entry='Move to target', seconds=45, actions=['Hold', 'Rest', 'Tap', 'Select']))


def count_grid(ax,table,keys,fs=6.71):
    v=np.asarray(table)
    if v.shape!=(len(keys),len(keys)) or v.min()<0 or np.any(v.sum(1)<=0):raise ValueError("各行给出真实类别对应的非负计数，行和必须为正")
    score=100*v/v.sum(1,keepdims=True)
    art=ax.pcolormesh(score,cmap="Greens",vmin=0,vmax=100,ec=PAPER,lw=.493)
    for (r,c),z in np.ndenumerate(score):
        ax.text(c+.5,r+.5,f"{z:.0f}" if z>=10 or z==0 else f"{z:.1f}",
                ha="center",va="center",fontsize=fs,c=PAPER if z>=53 else INK)
    ax.set_yticks(np.arange(len(keys))+.5,keys,fontsize=fs);ax.set_xticks(np.arange(len(keys))+.5,keys,fontsize=fs,rotation=46,ha="right")
    ax.set_ylabel("Expected",fontsize=7.25)
    ax.tick_params(length=0,pad=1.7)
    ax.invert_yaxis();ax.spines[:].set_visible(False)
    return art


def metric_strip(ax,sets,blocks,header,index):
    dot_quartiles(ax,sets,PALETTE[:3],edge=1.24,show=False,labels=blocks,fs=6.12)
    ax.tick_params(labelbottom=index%2==1,axis="x",labelrotation=22)
    ax.set_ylabel(header,fontsize=7.03,labelpad=1.62)
    y=np.array([np.median(v) for v in sets])
    lo,hi=tight_limits(np.concatenate(sets),.113);delta=hi-lo
    ax.set_ylim(lo,hi+delta*.32)
    ax.axhspan(y[0]-.047*delta,y[0]+.047*delta,color="#ffe4c9",zorder=0)
    ax.axhline(y[0],c="#df7d38",lw=.774)
    for j,t in enumerate(y):
        ax.text(j,t,f"{t:.2g}",fontsize=6.32,va="center",ha="center",bbox=dict(fc=PAPER,ec="none",pad=.457))
    for j,(u,v) in enumerate([(0,1),(0,2)]):
        t=hi+(.03+j*.166)*delta
        ax.plot([u,u,v,v],[t-.032*delta,t,t,t-.032*delta],lw=.661,c=INK)
        ax.text((u+v)/2,t+.018*delta,f"Δ {y[v]-y[u]:+.2g}",fontsize=5.99,ha="center")


def draw_responseBoard(ax,d,i):
    schematic(ax)
    for x,w in [(0,.216),(.244,.465),(.738,.259)]:
        ax.add_patch(patches.Rectangle((x,.685),w,.311,lw=.83,ec=INK,fc="none"))
    for j,y in enumerate([.875,.748]):
        for k in range(10):
            u=.009+k*.02
            ax.add_patch(patches.Rectangle((u,y),.012,.047,lw=0,fc="#1fba72" if k==d["target"] else "#cecece"))
            if k==[d["start"],d["target"]][j]:ax.scatter(u+.006,y+.023,fc=INK,s=24,zorder=4)
    ax.text(.108,.64,"Cursor      Inactive      Target",ha="center",fontsize=7.14)
    for j,(x,y,c) in enumerate([(.297,.928,3),(.35,.929,0),(.409,.925,4),(.414,.85,0),(.414,.79,3),(.473,.782,0),(.508,.782,5)]):
        ax.scatter(x,y,fc=color(c),marker="s" if j==6 else "o",s=272 if c!=0 else 173,ec="none")
    ax.add_patch(patches.Wedge((.297,.841),.022,134,415,fc="#ffeb00",ec=INK,lw=.648))
    ax.text(.331,.706,d["prompt"],ha="center",fontsize=7.93)
    ax.add_patch(patches.Rectangle((.539,.716),.155,.268,lw=.727,ec=INK,fc="none"))
    for j,name in enumerate(d["actions"]):
        x=.576+.081*(j%2);y=.893-.116*(j//2)
        ax.text(x,y+.048,name,ha="center",fontsize=7.29)
        ax.scatter(x,y,marker="s" if j==3 else "o",fc=color([4,0,3,5][j]),s=226)
    for j,(lab,t) in enumerate(zip(["Prompt","Entry","Time"],[d["prompt"],d["entry"],str(d["seconds"])+" s"])):
        ax.text(.758,.924-.084*j,lab,fontsize=7.37)
        ax.text(.842,.924-.084*j,t,fontsize=7.58)
    ax.add_patch(patches.Rectangle((.84,.717),.129,.018,ec=INK,fc=PAPER,lw=.586))
    ax.add_patch(patches.Rectangle((.84,.717),.129*d["seconds"]/60,.018,fc="#6abeb8",lw=0))
    q=subpanel(ax,[.462,.193,.263,.39],6.81)
    m=count_grid(q,d["traffic"],d["labels"])
    cb=inset_bar(ax,m,[.485,.067,.214,.013],6.88,"horizontal",[0,20,40,60,80,100])
    cb.set_label("Detected action (%)",fontsize=7.69)
    for j,s in enumerate(d["trials"]):
        p=subpanel(ax,[[.01,.246,.837][j//2],.365-.341*(j%2),.154,.233],6.66,False,3)
        metric_strip(p,s,d["blocks"],d["headers"][j],j)
    panel_letters(ax,[(-.012,1.061),(.225,1.061),(.716,1.061),(-.047,.609),(-.047,.259),
                      (.187,.609),(.187,.259),(.414,.609),(.776,.609),(.776,.259)])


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'responseBoard': draw_responseBoard,
}
EXAMPLE = sample_responseBoard
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
