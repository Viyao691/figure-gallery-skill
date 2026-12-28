"""N148 · 导航实测的环境与小提琴图
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10461-3/figures/3

python N148.py --write-example demo.json
python N148.py --data demo.json --out result --format svg pdf png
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
ID = 'N148'
SEED = 148
PALETTE = ['#969578', '#DD6666', '#FFE871', '#2A849A']
SIZE = (10.13, 9.143)
PANELS = [
    ('a', 'fieldView', (0.004, 0.597, 0.992, 0.379)),
    ('b', 'flightTraces', (0.059, 0.21, 0.332, 0.352)),
    ('c', 'flightWidths', (0.553, 0.364, 0.432, 0.195)),
    ('d', 'flightWidths', (0.553, 0.145, 0.432, 0.194)),
]
MARKS = [[0.004, 0.997], [0.005, 0.581], [0.484, 0.582], []]
DESIGN = {'letter': 11.347, 'font': 8.28}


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


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write-example", type=Path, help="写出可编辑的 JSON 示例后退出")
    parser.add_argument("--data", type=Path, help="按示例结构替换数据，确认全部换好后将 _demo 设为 false")
    parser.add_argument("--out", type=Path, default=Path("figures"), help="输出目录")
    parser.add_argument("--format", choices=("svg", "pdf", "png"), nargs="+", default=["svg", "pdf"])
    args = parser.parse_args()
    if args.write_example:
        with args.write_example.open("x", encoding="utf-8") as handle:
            json.dump(make_example(), handle, ensure_ascii=False, default=normalise, indent=2)
        return
    spec = json.loads(args.data.read_text("utf-8-sig")) if args.data else make_example()
    root = args.data.parent if args.data else Path(".")
    args.out.mkdir(parents=True, exist_ok=True)
    stem = ID + ("_demo" if spec.get("_demo", False) else "")
    with rc_context(STYLE):
        fig = render(spec, root)
        for extension in args.format:
            target = args.out / (stem + "." + extension)
            meta = {"Creator": None, "Date": None} if extension == "svg" else (
                {"Creator": None, "Producer": None, "CreationDate": None} if extension == "pdf" else {"Software": None})
            fig.savefig(target, dpi=300, metadata=meta)
            print(target)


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


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def scout_quad(ax,x,y,r,bearing=0,z=3.323):
    p=axis_poly(ax,x,y,r,4,turn=bearing+42)
    for a,b in p:
        wire(ax,[(x,y),(a,b)],"#25272b",.17*r,0,z=z)
        plate_rect(ax,[a-.417*r,b-.135*r,.834*r,.27*r],fc="#262930b8",ec=INK,lw=.383,r=-1,z=z+.091)
        light_orb(ax,a,b,r*.113,"#ebae37",z=z+.152,steps=2)
    plate_rect(ax,[x-r*.416,y-r*.296,r*.834,r*.694],fc="#dbb238",ec=INK,r=r*.161,lw=.587,z=z+.36)
    plate_rect(ax,[x-r*.362,y-r*.258,r*.687,r*.181],fc=INK,ec="none",z=z+.371)


def flight_hall(ax,box,night=False):
    x,y,w,h=box
    tinted_poly(ax,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]],"#524941" if night else "#baa996","#1b1819" if night else "#d1c7b9",z=.48)
    shape_fill(ax,[[x,y],[x+w,y],[x+w,y+.387*h],[x+.61*w,y+.61*h],[x,y+.402*h]],"#9da344" if night else "#c1b9aa",z=.731)
    if night:
        shape_fill(ax,[[x,y],[x+.122*w,y],[x+.08*w,y+.426*h],[x,y+.424*h]],"#2987a5",z=.813)
    for j in range(12):
        a=x+j*w/11
        wire(ax,[(a,y+h*.93),(a,y+h*(.419+.151*np.sin(np.pi*j/11)))],"#6b6360" if night else "#a29784",.686,0,z=.91)
        wire(ax,[(a,y+.965*h),(x+.551*w,y+.644*h)],"#ada99f",.521,0,z=.962)
        plate_rect(ax,[a,y+.875*h,w*.019,h*.025],fc="#d7d6cd",ec="none",z=.981)
    for j in range(4):
        a=x+w*(.273+.122*j);b=y+h*(.456+.088*np.sin(.922*j))
        plate_rect(ax,[a,b,.02*w,.281*h],fc="#a9492c" if night else "#d5d4cd",ec="#5a5246",lw=.592,z=1.141)
        shape_fill(ax,[[a,b],[a+.02*w,b],[a+.048*w,b-.038*h]],"#201d2293",z=1.164)


def sample_hangarRecord(rng):
    colors0 = ['#fce524', '#76d337', '#ff605d', '#d74ddc', '#515edf', '#2de9ec']
    labels = ['Unit A, live', 'Unit A, batch', 'Unit A, hybrid', 'Unit B, live', 'Unit B, batch', 'Unit B, hybrid']
    marks = [[0.821, 0.514], [0.663, 0.804], [0.213, 0.54], [0.167, 0.419]]
    a = dict(assets=media_slots(['Hangar panorama']), marks=marks, target=[0.538, 0.552], seed=int(rng.integers(81500)))
    paths = []
    for k, c in enumerate(colors0):
        for j in range(8):
            t = np.linspace(1, 0.004, 84)
            theta = j * np.pi / 4 + 0.147 * k / 4
            v = np.c_[np.cos(theta) * t * 3.48, np.sin(theta) * t * 3.83] + rng.normal(0, 0.045, (84, 2))
            v += np.c_[np.sin(4 * t + 1.8 * k), np.cos(4 * t + 0.89 * k)] * 0.34
            paths.append(dict(color=c, name=labels[k], xy=v))

    def violin_data(j):
        bodies = []
        for k in range(6):
            n = int(rng.integers(82, 166))
            vals = rng.exponential([16, 10, 20, 16, 8, 11][k] * 1, n) if not j else rng.normal([0.68, 0.5, 1.12, 0.866, 0.42, 0.32][k], 0.54, n)
            bodies.append(dict(values=vals, caption=labels[k], color=colors0[k]))
        return dict(bodies=bodies, ylabel=['Heading error (°)', 'Distance error (m)'][j], xlabel='Control system')
    return dict(a=a, b=dict(paths=paths, home=[0, 0], radius=0.54, extent=5), c=violin_data(0), d=violin_data(1))


def draw_fieldView(ax,d,i):
    drawing_board(ax,604,210)
    box=[0,0,604,210]
    if not artwork(ax,d,0,box):
        flight_hall(ax,box,True)
        rng=np.random.default_rng(d["seed"])
        for j,t in enumerate(np.linspace(-.321,2.89,19)):
            scout_quad(ax,306+215*np.cos(t)+rng.normal(0,9),83+45*np.sin(t)+rng.normal(0,4),rng.uniform(6,13),j*42)
        for a,b in d["marks"]:scout_quad(ax,a*604,(1-b)*210,10.121)
    ax.scatter(604*d["target"][0],210*(1-d["target"][1]),marker="*",s=66,fc=INK,ec=PAPER,lw=.571,zorder=4.3)
    for j,(u,v) in enumerate(d["marks"]+[d["target"]]):
        a=u*604;b=(1-v)*210;tx=a+(38 if a<502 else -38);ty=b+24 if j!=2 else b-21
        wire(ax,[(tx,ty),(a,b)],PAPER if j in [0,3] else INK,.87,6.21,z=4.62)
        sheet_note(ax,tx,ty,("Start "+str(j+1)) if j<len(d["marks"]) else "Home",8.11,z=4.73,bbox=dict(fc="#ffffffc9",ec="none",pad=1.174))


def draw_flightTraces(ax,d,i):
    ax.set_facecolor("#5f5b60");r=d["extent"]
    ax.set(xlim=(-r,r),ylim=(-r,r));ax.set_aspect("equal",adjustable="box")
    plate_rect(ax,[-.812*r,-.814*r,1.625*r,1.628*r],fc="#93945b",ec="none",z=.1)
    for a in [-.958,.796]:ax.axvspan(a*r,(a+.11)*r,fc="#60809e",zorder=.102)
    ax.grid(color=PAPER,alpha=.56,ls=":",lw=.493)
    keys={}
    for line in d["paths"]:
        pts=np.array(line["xy"]);c=line["color"]
        ax.plot(*pts.T,c=c,lw=.657,alpha=.879,zorder=2.3)
        keys[line["name"]]=Line2D([],[],c=c,lw=1.383,label=line["name"])
    ax.scatter(*d["home"],marker="*",s=119,color=INK,zorder=4)
    ax.add_patch(patches.Circle(d["home"],d["radius"],ec=INK,lw=.541,ls="--",fc="none",zorder=4.1))
    ax.set_xlabel("x (m)");ax.set_ylabel("y (m)")
    ax.legend(handles=list(keys.values()),loc="upper center",bbox_to_anchor=(.5,-.238),fontsize=7.451,ncol=2,columnspacing=1.087,handlelength=1.526)


def draw_flightWidths(ax,d,i):
    v=[vector(p["values"],"误差",3) for p in d["bodies"]]
    if any(np.ptp(z)==0 for z in v):raise ValueError("小提琴图至少需要有差异的观测值")
    art=ax.violinplot(v,showmedians=True,showextrema=False,widths=.684)
    art["cmedians"].set(color=INK,linewidth=1.278)
    for p,q in zip(art["bodies"],d["bodies"]):p.set(fc=q["color"],ec=INK,lw=.81,alpha=.838)
    ax.axhline(0,c="#67696f",lw=.547,zorder=.397)
    u=1+np.arange(len(v))
    if i==2:ax.set_xticks(u,[])
    else:
        ax.set_xticks(u,[q["caption"]+"\n(n="+str(len(z))+")" for q,z in zip(d["bodies"],v)],ha="right",rotation=40,fontsize=7.217)
        ax.set_xlabel(d["xlabel"],fontsize=8.175)
    ax.set_ylabel(d["ylabel"],fontsize=8.517)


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
            d=page_data(spec,i,root)
            ax=fig.add_axes(rect,projection=DESIGN.get("proj",{}).get(kind))
            page_paint(ax,d,i)
            if MARKS[i]:
                x,y,*label=MARKS[i]
                default=label[0] if label else key.upper() if ID.startswith("S") else key
                fig.text(x,y,d.get("panel_label",default),fontsize=d.get("letter_size",DESIGN.get('letter',10)),
                         va="top",weight="bold",color=DESIGN.get('letter_color',INK))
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
    'fieldView': draw_fieldView,
    'flightTraces': draw_flightTraces,
    'flightWidths': draw_flightWidths,
}
EXAMPLE = sample_hangarRecord
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
