"""N292 · 沙滩防洪作用的沿岸剖面
独立示例 · D 素材示意。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-023-39168-z/figures/1

python N292.py --write-example demo.json
python N292.py --data demo.json --out result --format svg pdf png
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
ID = 'N292'
SEED = 292
PALETTE = ['#DEEBF7', '#49634B', '#898974', '#9DC3E6']
SIZE = (10.67, 6.71)
PANELS = [
    ('a', 'surgeStory', (0.004, 0.028, 0.992, 0.966)),
]
MARKS = [[]]
DESIGN = {}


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


def sample_surgeStory(rng):
    stages = []
    titles = ['Expected loss\nreduction', 'Damage to\nbuildings', 'Inland flow', 'Seasonal\nsand change', 'Peak level\nand run-up', 'Baseline\nbeach profile', 'Incident\nwave train']
    for j, message in enumerate(titles):
        x = np.linspace(0, 1, 31)
        bed = 11 + (22 + 2.5 * np.sin(j)) * np.exp(-3.06 * x) + 7.6 * (1 - x) + rng.uniform(-0.43, 0.43, len(x))
        if j < 3:
            bed = 16 + np.sqrt(x + 0.04) * 26
        stages.append(dict(caption=message, bed=bed, water=32 + 1.35 * j, level=7 - j))
    return dict(a=dict(stages=stages, assets=media_slots(['Shore panorama']), source_line='Synthetic landscape   /   Layout illustration', seed=int(rng.integers(40000))))


def coast_mock(ax,box,seed):
    rng=np.random.default_rng(seed)
    x,y,w,h=box
    plate_rect(ax,box,fc="#536046",ec="none",z=.9)
    t=np.linspace(0,1,69)
    profile=.181+.588*t-.166*t**2
    for j,(delta,c) in enumerate([(.119,"#999279"),(.079,"#f2e5d2"),(.014,"#e3d1b5"),(-.01,"#fcf6eb"),(-.022,"#a0bab0"),(-.048,"#628c80"),(-.117,"#425e50"),(-.232,"#364b3f")]):
        v=np.c_[x+t*w,y+h*np.maximum(0,profile+delta+rng.normal(0,.005,len(t)))]
        shape_fill(ax,[[x,y],*v,[x+w,y]],c,z=1+j*.033)
    for j in range(8):
        yy=profile+.132+j*.056
        mask=yy<.973
        wire(ax,np.c_[x+t[mask]*w,y+h*yy[mask]],"#cdc6ae",.771,0,z=1.52)
        for a,b in zip(t[mask],yy[mask]):
            if a>.977 or rng.random()<.193:continue
            plate_rect(ax,[x+a*w,y+(b+.012)*h,rng.uniform(3,9),rng.uniform(2,5)],fc=rng.choice(["#786753","#a49f92","#dad2bd","#d9caca"]),ec="#55554c",lw=.28,z=1.63)
    for v in [1.51,1.7]:
        ax.scatter(rng.uniform(x,x+w,4700),rng.uniform(y,y+h,4700),s=rng.uniform(.27,2.79,4700),
                   color=PAPER if v>1.6 else "#171b0f",edgecolor="none",alpha=.143,zorder=v)


def draw_surgeStory(ax,d,i):
    drawing_board(ax,620,373)
    if not artwork(ax,d,0,[0,11,620,362],1):coast_mock(ax,[0,11,620,362],d["seed"])
    m=len(d["stages"]);w=620/m
    if not 2<=m<=8:raise ValueError("沿岸流程宜拆成 2 至 8 阶段")
    for k,item in enumerate(d["stages"]):
        x=k*w+4.5;y=29+228*(1-k/(m-1));v=w-9
        if k:
            wire(ax,[(k*w,11),(k*w,373)],INK,.743,0,ls="--",z=2.03)
            wire(ax,[(x+19,y+100),(x-14,y+100+228/(m-1))],"#b64c82",2.43,9.1,z=2.16,bend=.72,alpha=.79)
        plate_rect(ax,[x+4,y+62,v-8,36],"STEP "+str(item["level"])+"\n"+item["caption"],fs=6.749,lw=.36,z=2.2)
        level=item["water"]
        bed=vector(item["bed"])
        p=np.c_[np.linspace(x,x+v,len(bed)),bed+y]
        plate_rect(ax,[x,y,v,level],fc="#9dc6ec",ec="none",z=2.41)
        shape_fill(ax,[[x,y],*p,[x+v,y]],"#ffefb4" if k>1 else "#c5aaba","#a87435",.418,z=2.56)
        if k<3:
            wire(ax,p+[0,4.53],"#d993a8",2.358,0,z=2.724)
            wire(ax,p+[0,-2],"#ae5d80",.855,0,ls="--",z=2.74)
        if 2<=k<=5:
            wire(ax,p+[0,2*np.sin(k)+2],"#528456",1.021,0,z=2.77)
            wire(ax,p[:12],"#c13a3b",1.088,0,z=2.8)
        for j in range(7 if k<3 else 1):
            a,b=p[j*4] if k<3 else p[0]
            plate_rect(ax,[a,b,6.64,6.33],fc="#e5d8d4",ec=INK,lw=.287,z=3.13)
            shape_fill(ax,[(a-1,b+6),(a+3.36,b+10.5),(a+7.64,b+6)],"#dd8467",z=3.18)
            plate_rect(ax,[a+2,b,2.4,3.7],fc="#686e79",ec="none",z=3.21)
        if k>=4:
            for t in (.42,.8):
                a=x+t*v;b=y+level
                soft_path(ax,[(a-6,b),(a-5,b+10),(a+3,b+9),(a+5,b),(a+3,b+4),(a,b+3),(a+1,b)],PAPER,1,z=3.3,fc="#bbd6f6")
    footer=d["assets"][0].get("source") or d["source_line"]
    sheet_note(ax,3,4.5,footer,6.012,ha="left")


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


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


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
    'surgeStory': draw_surgeStory,
}
EXAMPLE = sample_surgeStory
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
