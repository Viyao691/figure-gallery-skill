"""N306 · 盐沼消浪的实地尺度与模拟场地
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-11145-8/figures/1

python N306.py --write-example demo.json
python N306.py --data demo.json --out result --format svg pdf png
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
ID = 'N306'
SEED = 306
PALETTE = ['#84A9F9', '#C6B9A9', '#665948', '#363718']
SIZE = (10.535, 10.926)
PANELS = [
    ('a', 'flumeView', (0.009, 0.374, 0.982, 0.621)),
    ('b', 'flumeProfile', (0.008, 0.026, 0.981, 0.345)),
]
MARKS = [[], []]
DESIGN = {}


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


def demo_room(ax,box,tone,z=1):
    x,y,w,h=box
    tinted_poly(ax,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],blend(tone,INK,.476),blend(tone,PAPER,.244),horiz=True,z=z)
    shape_fill(ax,[(x,y),(x+w,y),(x+w,y+.158*h),(x,y+.177*h)],blend("#d5cbb5",tone,.176),z=z+.09)
    wire(ax,[(x,y+.168*h),(x+w,y+.168*h)],"#292c31",1.268,0,z=z+.151)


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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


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


def sample_flumeTest(rng):
    return dict(a=dict(assets=media_slots(['Field installation', 'Marsh blocks', 'Wave tank']), seed=int(rng.integers(70000))), b=dict(depth=54, width=5, length=200, zones=[0, 0.24, 0.512, 0.858, 1], stations=[0.201, 0.225, 0.243, 0.796, 0.827, 0.845], titles=['Offshore', 'Foreshore', 'Salt marsh', 'Dike'], section=['Cross section', 'Top view'], amplitude=9.57, cycles=5.856, seed=int(rng.integers(70000))))


def marsh_tuft(ax,x,y,w,h,seed,z=2.03,n=290):
    from matplotlib.collections import LineCollection
    rng=np.random.default_rng(seed)
    starts=np.c_[rng.uniform(x,x+w,n),rng.uniform(y,y+h*.34,n)]
    tips=starts+np.c_[rng.uniform(-h*.216,h*.216,n),rng.uniform(.31*h,.71*h,n)]
    ax.add_collection(LineCollection(np.stack([starts,tips],axis=1),lw=rng.uniform(.343,1.226,n),
                      colors=rng.choice(["#afae7c","#526338","#38462c","#77944f","#8d7138"],n),zorder=z))


def draw_flumeView(ax,d,i):
    drawing_board(ax,552,353)
    for k,box in enumerate([[0,143,316,210],[0,0,316,140],[318,0,234,353]]):
        x,y,w,h=box
        if not artwork(ax,d,k,box):
            if k==0:
                tinted_poly(ax,[(0,143),(316,143),(316,353),(0,353)],"#f7f7f7","#658ffa")
                plate_rect(ax,[0,143,316,104],fc="#7e8660",ec="none",z=1.19)
                marsh_tuft(ax,0,156,315,73,d["seed"],1.351,1421)
                wire(ax,[(275,185),(259,315),(132,299)],"#bd8131",10.23,0,z=1.483)
                wire(ax,[(275,185),(259,315),(132,299)],"#f4af33",6.44,0,z=1.489)
                for u in (109,163):wire(ax,[(u,217),(132,301)],"#45464d",1.704,0,z=1.67)
                plate_rect(ax,[40,170,139,49],fc="#c7bfb5",ec="#91887d")
                shape_fill(ax,[(179,170),(206,188),(206,233),(179,219)],"#7c766e",INK)
                wire(ax,[(108,275),(195,261),(207,167)],"#4d545a",14.693,0,z=2.436)
                wire(ax,[(108,275),(195,261),(207,167)],"#b2b6ba",11.339,0,z=2.438)
                tiny_walker(ax,280,155,59,"#dbed34",3.462)
            elif k==1:
                demo_room(ax,box,"#a59d8e")
                plate_rect(ax,[0,76,316,64],fc="#c0cace",ec="none",z=1.296)
                for j in range(6):
                    a=3+j*49;b=76-j*11
                    plate_rect(ax,[a,b,64,26],fc="#c49875",ec="#866e54",lw=.527,z=2.38+j*.09)
                    marsh_tuft(ax,a,b+19,63,28,seed=d["seed"]+j,z=2.41+j*.09)
            else:
                tinted_poly(ax,[(318,0),(552,0),(552,353),(318,353)],"#6f6c5c","#dddcd3")
                shape_fill(ax,[(318,0),(484,0),(394,317),(371,317)],"#504d35",z=1.128)
                for j in range(11):
                    a=j/10;b=22+280*a
                    marsh_tuft(ax,325+a*45,b,93*(1-.84*a),27*(1-.48*a),seed=d["seed"]+j)
                shape_fill(ax,[(482,0),(552,70),(552,332),(397,336),(394,317)],"#998e7c","#6e6964",z=1.372)
                for j in range(9):
                    a=398+j*18
                    wire(ax,[(a,335),(a,312-j*26)],"#777670",1.19,0,z=1.633)
                wire(ax,[(395,335),(550,291)],"#525052",3.24,0,z=2.621)
                for j in range(3):tiny_walker(ax,461+j*29,4,33,["#8a9745","#505867","#e04d34"][j],3.244)
        panel_stamp(ax,x+4,y+h-4,"abc"[k],10.437,back="#ffffffaa")


def draw_flumeProfile(ax,d,i):
    drawing_board(ax,550,196)
    panel_stamp(ax,1,195,"d",10.474)
    bounds=vector(d["zones"]);xx=9+510*bounds
    if len(xx)!=5 or (np.diff(xx)<=0).any() or bounds[0]!=0 or bounds[-1]!=1:raise ValueError("将四区边界按 [0, 1] 的递增次序填写")
    t=np.linspace(0,1,349);x=9+t*510
    bed=np.interp(t,bounds,[85,85,103,103,163])
    water=85+float(d["depth"])+d["amplitude"]*np.sin(t*2*np.pi*d["cycles"])*(1-.596*t)
    p=np.c_[x,water]
    tinted_poly(ax,[[9,85],*p,[519,85]],"#0b20da","#05e9ff",z=1.12)
    tinted_poly(ax,[[9,85],*np.c_[x,bed],[519,85]],"#744011","#d6b38c",z=1.436)
    shape_fill(ax,[(xx[3]-28,85),(519,163),(519,85)],"#999999",z=1.549)
    marsh_tuft(ax,xx[2],103,xx[3]-xx[2],11.76,d["seed"],n=568)
    for y,label in zip([164,44],d["section"]):sheet_note(ax,10,y,label,8.391,ha="left",va="bottom")
    for j,name in enumerate(d["titles"]):
        a,b=xx[j:j+2];mid=.5*(a+b)
        wire(ax,[(a,184),(b,184)],INK,.668,0)
        wire(ax,[(a-3,181),(a+3,187)],INK,.628,0)
        sheet_note(ax,mid,184,name,8.852,bbox=dict(fc=PAPER,ec="none",pad=2.332))
    for f in np.linspace(0,1,5):
        u=9+510*f;sheet_note(ax,u,76,f'{d["length"]*f:g} m',7.695)
    for k in range(20):
        plate_rect(ax,[9+25.5*k,61,25.5,4.27],fc=PAPER if k%2 else "#828585",ec=INK,lw=.531)
    for j,c in enumerate(["#067fed","#cccccc","#6d7b58","#878887"]):
        plate_rect(ax,[xx[j],5,xx[j+1]-xx[j],32],fc=c,ec="none",z=.647)
    for seed,y in enumerate([6,23]):marsh_tuft(ax,xx[2],y,xx[3]-xx[2],13,d["seed"]+seed+1,n=499)
    for a in d["stations"]:
        u=9+510*a
        wire(ax,[(u,127),(u,159)],INK,2.557,0,z=3.87)
        plate_rect(ax,[u-2,31,4,6],fc=INK,z=4)
    for a in [xx[2]+27,xx[3]-19]:
        t=np.linspace(.1,5.931,64)
        wire(ax,np.c_[a+27*np.cos(t),119+4*np.sin(t)],INK,.721,5.319)
    wire(ax,[(530,5),(530,37)],INK,.648,5.157)
    sheet_note(ax,534,21,f'{d["width"]} m',7.022,ha="left")
    for j in (0,1):
        u=9+510*np.mean(d["stations"][3*j:3*j+3]);s=f"Gauge {3*j+1}–{3*j+3}"
        for y in [166,49]:sheet_note(ax,u,y,s,7.785)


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


def tiny_walker(ax,x,y,r,c,z=4,bike=False):
    if bike:
        for k in [-1,1]:plate_rect(ax,[x+k*.41*r-r*.278,y-.25*r,r*.527,r*.57],fc="none",ec=INK,r=-1,lw=.723,z=z)
        wire(ax,np.array([[-.4,0],[0,0],[.24,.41],[-.13,.38],[-.4,0]])*r+[x,y],"#e9ba3c",1.52,0,z=z)
    for j in (-1,1):
        wire(ax,np.array([[0,.575],[j*.162,.304],[j*.18+.086,0]])*r+[x,y],"#4c6175",r*.141,0,z=z+.06)
        wire(ax,np.array([[0,.94],[j*.139,.776],[j*.219+.057,.53]])*r+[x,y],"#ebaf71",r*.091,0,z=z+.19)
    plate_rect(ax,[x-.142*r,y+.469*r,.288*r,.566*r],fc=c,ec="none",r=r*.147,z=z+.31)
    light_orb(ax,x,y+r*1.123,r*.162,"#dd946a",z=z+.45)
    ax.add_patch(patches.Wedge((x,y+r*1.124),r*.171,24,222,fc="#683b2c",ec="none",zorder=z+.52))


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
    'flumeProfile': draw_flumeProfile,
    'flumeView': draw_flumeView,
}
EXAMPLE = sample_flumeTest
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
