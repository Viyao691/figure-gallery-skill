"""N358 · 结构设计到成品的图解步骤
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-75175-6/figures/2

python N358.py --write-example demo.json
python N358.py --data demo.json --out result --format svg pdf png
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
ID = 'N358'
SEED = 358
PALETTE = ['#277EBB', '#ACDDFC', '#11093C', '#A5ABBE']
SIZE = (9.57, 9.63)
PANELS = [
    ('a', 'designSequence', (0.008, 0.024, 0.983, 0.966)),
]
MARKS = [[]]
DESIGN = {}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def mock_texture(ax,box,seed,palette=None,z=1.423,mode="grain",detail=57):
    """与任何原始影像无关的合成纹理。正式模式在调用此函数前必须读取素材。"""
    rng=np.random.default_rng(seed)
    x,y,w,h=box;nx=detail;ny=max(9,round(detail*h/w))
    a,b=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
    v=rng.normal(0,.396,(ny,nx))
    if mode=="grain":v+=.23*np.cos(29*a+12*b)
    if mode=="stripe":v+=.423*np.cos(72*b+np.sin(34*a))
    if mode=="frame":v+=.527*np.cos(6.421*b+7.24*np.sin(a*2.115))+.37*np.sin(9*a+4*b)
    if mode=="spot":
        v*=.235
        for _ in range(36):
            u,r=rng.random(2)
            v+=rng.uniform(.21,1.34)*np.exp(-((a-u)**2+(b-r)**2)*rng.uniform(100,1200))
        v-=.665
    if mode=="cut":
        v*=.28
        for u,r,dx,dy,tone in [(.5,.5,.394,.466,.736),(.5,.5,.37,.427,-.382),(.29,.44,.086,.231,.292),(.688,.433,.087,.22,.258),
                                   (.55,.67,.18,.077,-.295),(.5,.64,.029,.26,.417)]:
            v+=np.where(((a-u)/dx)**2+((b-r)/dy)**2<1,tone,0)
        v-=.961
    cmap=colors.LinearSegmentedColormap.from_list("sample",palette or ["#0d0e12","#8b8b8c","#f7f7f7"])
    ax.pcolormesh(np.linspace(x,x+w,nx+1),np.linspace(y,y+h,ny+1),v,vmin=-.986,vmax=.987,cmap=cmap,zorder=z)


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


def sample_designSequence(rng):
    labels = ['Design', 'Assignment', 'Export', 'Handling', 'Prototype', 'Sorting', 'Assembly', 'Inspection', 'Image', 'Layout', 'Tool path', 'Printing']
    return dict(a=dict(assets=media_slots(['Detail image'], 'contain'), labels=labels, levels=[4, 3, 4, 2], sequence=[0, 1, 2, 5, 4, 3, 6, 7, 8, 9, 10, 11], heading='3D printing workflow', seed=int(rng.integers(40000))))


def design_glyph(ax,x,y,j,d):
    blue="#24478a";w=158
    if j in [0,9,10]:
        if j==0:
            for k in range(3):
                p=axis_poly(ax,x+72+14*k,y+44,32,6,23)
                shape_fill(ax,p,blend(blue,INK,.121*k),PAPER,.537,z=2.3+k*.21)
        else:
            tile_stack(ax,[x+19,y+14,77,51],["#6d7792","#c7ccdb","#9da7b7"],.488,3)
            if j==9:tile_stack(ax,[x+64,y+16,47,18],["#b1bbbd"],.41,2)
            else:plate_rect(ax,[x+108,y+26,41,32],"File",fs=8.492)
        wire(ax,[(x+8,y+75),(x+31,y+75)],blue,2.632,0)
    if j in [1,3,4,5,6,7]:
        if j in [1,5,7]:
            for k,n in enumerate(d["levels"]):
                for l in range(n):plate_rect(ax,[x+92+7*l,y+53+k*5,4.54,3.342],fc="#4a7ba5",ec=INK,lw=.276)
        if j==1:
            plate_rect(ax,[x+11,y+12,w-23,12],fc=PAPER,ec=blue,lw=.924)
            for k,c in enumerate(["#d6752e","#bf5d7d","#5378aa"]):
                a=x+37*k+22
                soft_path(ax,[(a,y+52),(a+18,y+74),(a+17,y+40),(a+23,y+49)],c,1.676)
                wire(ax,[(a+16,y+43),(a+16,y+26)],INK,.727,5.53)
        else:
            for k in (0,1):
                u=x+39+76*k
                plate_rect(ax,[u-27,y+8,54,51],fc="#f7fbff",ec=INK,lw=.621,r=-1,z=.91)
                if j in (6,7):
                    for m in range(5):
                        wire(ax,[(u-13+m*6,y+19),(u-13+m*6,y+48)],blue,1.273,0)
                        wire(ax,[(u-14,y+20+m*6),(u+13,y+20+m*6)],blue,.731,0)
                else:
                    for m in range(4):
                        t=np.linspace(0,1,44)
                        p=u-16+32*t;v=y+33+8*np.sin(5*t+m*2.19+j)+3*m-5
                        wire(ax,np.c_[p,v],[blue,"#807897","#386095","#e28267"][m],.854,0)
    if j==2:
        plate_rect(ax,[x+19,y+19,74,49],"CAD",fs=13.81,r=5)
        wire(ax,[(x+93,y+41),(x+110,y+41)],INK,.811,6.56)
        plate_rect(ax,[x+111,y+21,36,41],"File",fs=7.522,r=3.411)
    if j==8:
        box=[x+1,y+1,156,80]
        if not artwork(ax,d,0,box):mock_texture(ax,box,d["seed"],["#444444","#b9b9bc","#dddddd"],mode="frame")
    if j==11:
        plate_rect(ax,[x+27,y+47,32,28],fc="#e7ad3d",ec=INK)
        shape_fill(ax,[(x+33,y+47),(x+54,y+47),(x+44,y+29)],"#dda02b",INK)
        wire(ax,[(x+44,y+29),(x+59,y+14),(x+134,y+14)],blue,6.339,0)


def draw_designSequence(ax,d,i):
    drawing_board(ax,518,513)
    plate_rect(ax,[1,2,516,132],fc="#fafafa",ec=INK,lw=.811,pattern="--",z=.428)
    sheet_note(ax,259,120,d["heading"],10.069)
    pos=[]
    for j,k in enumerate(d["sequence"]):
        x=8+172*(k%3);y=[408,283,158,9][k//3];pos.append((x,y))
        if j in [9,10,11]:prefix="   "
        else:prefix=chr(97+j)+"  "
        sheet_note(ax,x+79,y+92,prefix+d["labels"][j],8.517,b=True)
        plate_rect(ax,[x,y,158,82],fc="#f6f6f7",ec=INK,r=5,lw=.841,z=.655)
        design_glyph(ax,x,y,j,d)
        if j and j!=9:
            a,b=pos[-2]
            if a==x:wire(ax,[(a+79,b),(x+79,y+101)],INK,.787,5.655)
            else:
                s=1 if x>a else -1
                wire(ax,[(a+79+s*79,y+41),(x+79-s*79,y+41)],INK,.847,5.194)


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


DRAW = {
    'designSequence': draw_designSequence,
}
EXAMPLE = sample_designSequence
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
