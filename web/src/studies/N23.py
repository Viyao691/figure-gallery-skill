"""N23 · 卷对卷工艺与显微证据
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://advanced.onlinelibrary.wiley.com/doi/full/10.1002/adfm.202308039

python N23.py --write-example demo.json
python N23.py --data demo.json --out result --format svg pdf png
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
ID = 'N23'
SEED = 23
PALETTE = ['#C7C789', '#ADE0F5', '#4364AB', '#E5D2CC']
SIZE = (9.556, 11.615)
PANELS = [
    ('a', 'sheetSummary', (0.009, 0.766, 0.985, 0.228)),
    ('b', 'sheetRoll', (0.006, 0.243, 0.989, 0.52)),
    ('c', 'sheetMicro', (0.014, 0.021, 0.978, 0.222)),
]
MARKS = [[], [], []]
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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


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


def film_chip(ax,x,y,w,h,c,z=2,pattern=False):
    u=.221*w;b=.43*h
    p=np.array([[x,y+b],[x+.636*w,y],[x+w,y+.517*h],[x+u,y+h]])
    shape_fill(ax,p-[0,3],blend(c,INK,.241),INK,.484,z)
    shape_fill(ax,p,c,blend(c,INK,.194),.527,z+.061)
    if pattern:
        for j in np.linspace(.13,.87,6):
            wire(ax,[p[0]*(1-j)+p[1]*j,p[3]*(1-j)+p[2]*j],blend(c,INK,.276),.689,0,z=z+.088)
    return p


def sample_rollingSheet(rng):
    return dict(a=dict(labels=['Layer interface', 'Aligned fibres', 'Lattice'], particles=rng.uniform(0, 1, (76, 2)), spacing=18.711), b=dict(steps=[[37, 258], [139, 155], [278, 113], [411, 121], [503, 128]], key=['Roll', 'Ribbon', 'Surface', 'Drive', 'Output'], specimens=['Input', 'I', 'II', 'Result'], seed=int(rng.integers(20000))), c=dict(assets=media_slots(['Left field', 'Left inset', 'Left detail', 'Right field', 'Right inset', 'Right detail'], 'contain'), seed=int(rng.integers(55000))))


def draw_sheetSummary(ax,d,i):
    drawing_board(ax,545,146)
    for j,x in enumerate([1,180,357]):
        panel_stamp(ax,x,144,"abc"[j],10.48)
        sheet_note(ax,x+85,138,d["labels"][j],8.264)
    for j,c in enumerate(["#e2d277","#89b5d2","#547eaa"]):
        plate_rect(ax,[19+j*47,12,42,112],fc=blend(c,PAPER,.36),ec=c,lw=.635,z=.57)
        for q in range(7):wire(ax,[(23+47*j+4*q,15),(31+47*j+4*q,118)],c,1.073,0,z=.781)
    x,y=np.array(d["particles"]).T
    ax.scatter(x*124+27,y*88+19,c=np.where(x>.51,"#243c78","#ada33d"),s=5.94,lw=0,zorder=1.917)
    wire(ax,[(35,124),(35,131),(142,131),(142,123)],INK,.698,0)
    shape_fill(ax,[(186,83),(202,102),(225,86),(214,22),(208,56),(196,27)],"#e2a332","#c58842",.525)
    shape_fill(ax,[(194,85),(203,94),(217,83),(210,53),(205,67),(197,54)],"#d6332b",z=2.22)
    plate_rect(ax,[238,16,109,109],fc="#fafafa",ec=INK,lw=.548,r=-1,z=.584)
    for j in range(29):
        a=257+j*2.453
        soft_path(ax,[(a,104),(a+3,51),(292+(j-14)*.81,77),(287+j*.66,34)],"#8f8c88",.741)
    wire(ax,[(222,87),(257,109)],"#888888",.469,0)
    for k in range(2):
        for j in range(7):
            u=370+j*d["spacing"]+6*k;v=91-k*45
            wire(ax,[(u,v),(u+8,v+14),(u+17,v-2),(u+21,v+12)],"#555757",1.086,0)
            light_orb(ax,u,v,6.27,"#298584" if not k else "#75649b")
            light_orb(ax,u+9,v+14,4.616,"#b03840")
            wire(ax,[(u,v-6),(u,v-28)],"#a08529",.691,0,ls=":")
    for j,tone in enumerate(["#258482","#b03840","#75649b"]):light_orb(ax,523,106-j*26,5.417,tone)


def draw_sheetRoll(ax,d,i):
    drawing_board(ax,542,321);panel_stamp(ax,1,319,"d",10.481)
    p=np.asarray(d["steps"],float)
    for j,(x,y) in enumerate(p):
        if j in (1,3):tile_stack(ax,[x-54,y-43,103,68],["#9b9789","#85bfc9","#b9d4d7"],.597,5,lw=.337)
    for j,(a,b) in enumerate(zip(p,p[1:])):
        u=np.array([20.0,13.5]);v=-u
        shape_fill(ax,[a-u,a-v,b-v,b-u],"#eacb6a" if not j else "#d3cf96","#a89d77",.531,z=2.53,alpha=.8)
        wire(ax,[a*.673+b*.327,a*.25+b*.75],"#bc3533",1.251,6.725,z=3.571)
    for j,(x,y) in enumerate(p):
        sheet_note(ax,x,y+45,d["key"][j],8.893,b=True)
        wire(ax,[(x,y+38),(x,y+11)],INK,.568,4.61,z=3.159)
    for a,b in [p[0],p[-1]]:
        wire(ax,[(a-22,b-13),(a+22,b+13)],"#8f823b",14.674,0,z=2.61)
        wire(ax,[(a-22,b-11),(a+22,b+15)],"#d4bd59",8.217,0,z=2.69)
    rng=np.random.default_rng(d["seed"])
    for j,tone in enumerate(["#7baf5e","#adadae","#b28567","#9f918a"]):
        x=15+134*j
        v=film_chip(ax,x,9,108,45,tone,2.76)
        u,q=rng.random((2,350,1))
        pts=(v[0]*(1-u)+v[1]*u)*(1-q)+(v[3]*(1-u)+v[2]*u)*q
        ax.scatter(*pts.T,fc=rng.choice([PAPER,INK],len(pts)),lw=0,s=1.662,zorder=3.71,alpha=.419)
        sheet_note(ax,x+53,63,d["specimens"][j],8.462)
        if j<3:wire(ax,[(x+113,32),(x+129,32)],INK,.739,5.217)


def draw_sheetMicro(ax,d,i):
    drawing_board(ax,539,152)
    for j in range(6):
        x=271*(j//3);k=j%3
        box=[[x,1,171,149],[x+174,78,93,72],[x+174,1,93,75]][k]
        if not artwork(ax,d,j,box):
            mock_texture(ax,box,d["seed"]+j,mode="stripe" if k==2 else "grain")
            if k==0:
                wire(ax,[(x+26,10),(x+147,146)],"#e9d36f",.776,0,ls="--")
                mock_texture(ax,[x+2,3,73,48],d["seed"]+j+7,["#215284","#a3adb0","#ddddcb"],z=2.16,detail=32)
    panel_stamp(ax,4,149,"e",10.733,PAPER,back="#333333ab")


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
    'sheetMicro': draw_sheetMicro,
    'sheetRoll': draw_sheetRoll,
    'sheetSummary': draw_sheetSummary,
}
EXAMPLE = sample_rollingSheet
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
