"""N231 · 三角洲沉降强度与局部影像
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09928-6/figures/2

python N231.py --write-example demo.json
python N231.py --data demo.json --out result --format svg pdf png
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
ID = 'N231'
SEED = 231
PALETTE = ['#FFFF99', '#F9A975', '#FF3F45', '#9D0142']
SIZE = (10.32, 10.52)
PANELS = [
    ('a', 'deltaRing', (0.006, 0.022, 0.987, 0.974)),
]
MARKS = [[]]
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


def noise_field(rng,lon,lat,scale):
    a,b=np.deg2rad(np.meshgrid(lon,lat))
    z=np.zeros_like(a)
    for k in range(12):
        z+=np.sin(a*rng.integers(1,11)*scale+rng.uniform(-3,3))*np.cos(b*rng.integers(1,12)*scale+rng.uniform(-3,3))
    return z/(np.std(z)+1.e-12)


def sample_deltaRing(rng):
    outlines = []
    for j in range(12):
        t = np.linspace(0, 2 * np.pi, 30)
        r = rng.uniform(0.253, 0.401, 30) + 0.047 * np.sin(3 * t + j)
        x = 0.5 + r * np.cos(t) + 0.095 * np.sin(2 * t + j)
        y = 0.5 + r * np.sin(t) + 0.031 * np.sin(4 * t)
        x = np.clip(x, 0.047, 0.961)
        y = np.clip(y, 0.057, 0.898)
        outlines.append(dict(xy=np.c_[x, y], label='Basin ' + chr(65 + j), seed=int(rng.integers(20000))))
    rivers = []
    for j in range(35):
        weight = rng.dirichlet([2, 2, 3, 4] if j < 18 else [1, 1, 1, 8])
        rivers.append(dict(name='R' + f'{j + 1:02d}', counts=rng.multinomial(160, weight), region=j // 7))
    return dict(a=dict(assets=media_slots([s['label'] for s in outlines], 'contain'), tiles=outlines, rivers=rivers, levels=['Class I', 'Class II', 'Class III', 'Class IV'], regions=names(5, 'Zone '), bounds=[-2, 0.5], colors=['#8b0b0b', '#f73d3f', '#ffbb51', '#fff99a'], unit='Rate (cm/yr)'))


def delta_demo(ax,box,tile,cmap):
    x,y,w,h=box
    rng=np.random.default_rng(tile["seed"])
    mask=shape_fill(ax,np.asarray(tile["xy"])*[w,h]+[x,y],"#5b6064",z=1.608)
    field=noise_field(rng,np.linspace(0,143,63),np.linspace(0,196,58),.758)
    values=.537+.169*field+rng.normal(0,.167,field.shape)
    a=ax.pcolormesh(x+np.linspace(0,w,64),y+np.linspace(0,h,59),values,vmin=-.218,vmax=1.378,cmap=cmap,zorder=1.725)
    a.set_clip_path(mask)
    for k in range(7):
        t=np.linspace(0,1,63);p=np.c_[.38+t*rng.uniform(-.39,.57)+.022*np.sin(18*t+1.14*k),t]
        a,=ax.plot(*(p*[w,h]+[x,y]).T,lw=rng.uniform(.241,1.173),alpha=.694,c="#313738",zorder=1.846)
        a.set_clip_path(mask)


def stacked_rosette(ax,center,inner,reach,rows,tones,groups):
    """每根柱按分档数量转为百分比。相邻属区留缝，组内柱宽相同。"""
    values=np.array([row["counts"] for row in rows],float)
    if values.ndim!=2 or values.shape[1]!=len(tones) or np.min(values)<0 or np.min(values.sum(1))<=0:
        raise ValueError("各分区各档计数应为非负数，每区合计必须大于零")
    classes=[row["region"] for row in rows];gaps=[j==0 or c!=classes[j-1] for j,c in enumerate(classes)]
    step=360/(len(rows)+.811*sum(gaps))
    last=91;starts=[]
    for j,(row,heights) in enumerate(zip(rows,values)):
        if gaps[j]:
            last-=step*.811;starts.append((row["region"],last))
            for v in [.5,1]:
                a=np.deg2rad(last+step*.378)
                p=(inner+reach*v)*np.array([np.cos(a),np.sin(a)])
                sheet_note(ax,*(center+p),str(int(v*100)),5.12,rot=np.rad2deg(a)%180-90)
        a=np.deg2rad(last-.5*step);u=np.array([np.cos(a),np.sin(a)])
        r=inner
        for v,c in zip(heights/heights.sum(),tones):
            w=v*reach
            if w>0:ax.add_patch(patches.Wedge(center,r+w,last-.952*step,last-.048*step,width=w,ec=INK,fc=c,lw=.491,zorder=2.36))
            r+=w
        angle=((np.rad2deg(a)+90)%180)-90
        sheet_note(ax,*(center+(r+12)*u),row["name"],6.956,rot=angle)
        last-=step
    for k,(idx,start) in enumerate(starts):
        end=starts[k+1][1]+step*.811 if k+1<len(starts) else last
        a=np.deg2rad((start+end)*.5);u=np.array([np.cos(a),np.sin(a)])
        sheet_note(ax,*(center+(inner-7)*u),groups[idx],6.04,b=True,rot=(np.rad2deg(a)%180)-90)


def draw_deltaRing(ax,d,i):
    drawing_board(ax,552,551)
    cmap=colors.LinearSegmentedColormap.from_list("coast",["#790132","#ef5434","#fca25f","#fff9bd","#8aceaf","#27459c"])
    cells=[(j,3) for j in range(4)]+[(0,2),(3,2),(0,1),(3,1)]+[(j,0) for j in range(4)]
    for k,((ix,iy),tile) in enumerate(zip(cells,d["tiles"],strict=True)):
        x=3+ix*137;y=3+iy*137;box=[x,y,133,133]
        plate_rect(ax,box,fc="#303035",ec="#dadadc",r=8,z=.788)
        if not artwork(ax,d,k,box,1.97,8):delta_demo(ax,box,tile,cmap)
        panel_stamp(ax,x+5,y+127,chr(98+k),8.141,PAPER,back="#22222a83")
        sheet_note(ax,x+126,y+124,tile["label"],7.383,PAPER,ha="right",z=4.721,bbox=dict(fc="#27272baf",ec="none",pad=.793))
    panel_stamp(ax,146,410,"a",9.843)
    center=np.array([278,282])
    for r in [42,54.6,67.2,79.8,92.4,105]:
        ax.add_patch(patches.Circle(center,r,fc="none",ec="#888888",lw=.423,ls="--",zorder=1))
    stacked_rosette(ax,center,42,63,d["rivers"],d["colors"],d["regions"])
    for j,label in enumerate(d["levels"]):
        y=267+j*9.612
        plate_rect(ax,[256,y,13,7.821],fc=d["colors"][j],ec=INK,lw=.471)
        sheet_note(ax,272,y+3.92,label,6.887,ha="left")
    from matplotlib.cm import ScalarMappable
    sm=ScalarMappable(norm=colors.Normalize(*d["bounds"]),cmap=cmap)
    c=inset_bar(ax,sm,[.266,.274,.137,.013],5.832)
    c.ax.set_title(d["unit"],fontsize=6.357,pad=2.12)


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'deltaRing': draw_deltaRing,
}
EXAMPLE = sample_deltaRing
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
