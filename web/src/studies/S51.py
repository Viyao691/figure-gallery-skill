"""S51 · 河道形态与水位变化
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC12662209/figure/F1/

python S51.py --write-example demo.json
python S51.py --data demo.json --out result --format svg pdf png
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
ID = 'S51'
SEED = 1051
PALETTE = ['#7BA7D6', '#577947', '#273747', '#A69988']
SIZE = (10.66, 8.497)
PANELS = [
    ('a', 'crossStage', (0.009, 0.737, 0.32, 0.26)),
    ('b', 'crossStage', (0.339, 0.737, 0.32, 0.26)),
    ('c', 'crossStage', (0.668, 0.737, 0.322, 0.26)),
    ('d', 'riverFrame', (0.005, 0.388, 0.326, 0.344)),
    ('e', 'riverFrame', (0.337, 0.388, 0.326, 0.344)),
    ('f', 'riverFrame', (0.669, 0.388, 0.326, 0.344)),
    ('g', 'riverShift', (0.006, 0.03, 0.493, 0.348)),
    ('h', 'riverShift', (0.502, 0.03, 0.492, 0.348)),
]
MARKS = [[0.009, 0.987], [], [], [], [], [], [], []]
DESIGN = {'letter': 12.17}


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


def sample_riverStages(rng):
    doc = {}
    for j, tag in enumerate('abc'):
        u = np.linspace(0, 1, 151)
        ground = 35 + 34 * np.exp(-((u - 0.244) / 0.071) ** 2) + 34 * np.exp(-((u - 0.569) / 0.083) ** 2) - 19 * np.exp(-((u - 0.402) / 0.052) ** 2)
        doc[tag] = dict(ground=ground, water=[66, 44, 81][j], span=[0.244, 0.574] if j < 2 else [0, 1], title=['Bankfull stage', 'Low stage', 'High stage'][j], caption=['Downstream flow', 'Reduced depth', 'Floodplain'][j], seed=int(rng.integers(72000)))
        t = np.linspace(0, 1, 219)
        path = np.c_[0.145 + 0.767 * t + 0.034 * np.sin(30 * t + 1.872 * j) + 0.011 * np.cos(54 * t), 1 - 0.993 * t - 0.021 * np.sin(30 * t + 1.872 * j)]
        img = dict(assets=media_slots(['River scene ' + str(j + 1)]), stamp=['Survey I', 'Survey II', 'Survey III'][j], path=np.clip(path, 0.01, 0.99), seed=int(rng.integers(30000)), palette=[['#3c5936', '#728458', '#9e9478'], ['#756c55', '#a3977b', '#9b9977'], ['#193455', '#43644b', '#9ba05c']][j])
        doc['def'[j]] = img
    for j, tag in enumerate('gh'):
        reaches = []
        for k in range(2):
            t = np.linspace(0, 1, 121)
            if k == 0 and j == 0:
                p = np.c_[10 + t * 172, 95 + 13 * np.sin(2 * np.pi * t)]
                q = p + np.c_[0 * t, 9 * np.sin(2 * np.pi * t + 0.164)]
            else:
                x = 19 + k * 171
                turn = 2.5 * np.pi * t
                p = np.c_[x + 141 * t + 2.9 * np.sin(turn), 80 - 39 * np.cos(turn)]
                q = p + np.c_[5.52 * np.sin(turn + j * 0.144), -15.6 * np.cos(turn)]
            reaches.append(dict(start=p, end=q, heading=[['Small curvature', 'Large curvature'], ['Soft banks', 'Firm banks']][j][k], note=['Reach 1', 'Reach 2'][k]))
        doc[tag] = dict(reaches=reaches, seed=int(rng.integers(17000)), key=['Migration', 'Earlier', 'Later'])
    return doc


def draw_crossStage(ax,d,i):
    drawing_board(ax,225,134)
    sheet_note(ax,115,126,d["title"],10.745)
    y=vector(d["ground"],"剖面",4);x=np.linspace(20,180,len(y))
    low,high=d["span"];h=d["water"]
    p=np.c_[x,y];delta=np.array([37.,21.])
    shape_fill(ax,np.r_[p,(p+delta)[::-1]],PAPER,INK,.94)
    shape_fill(ax,[p[-1],p[-1]+delta,[217,27],[180,6]],PAPER,INK,.9)
    for a in (39,86,119,131):
        o=np.array([x[a%len(x)],y[a%len(y)]])
        wire(ax,[o,o+delta],INK,.523,0,z=2.191)
    shape_fill(ax,[[20,6],*p,[180,6]],PAPER,INK,1.037,z=2.237)
    use=(y<h)&(x>=20+160*low)&(x<=20+160*high)
    rng=np.random.default_rng(d["seed"])
    for idx in np.split(np.where(use)[0],np.flatnonzero(np.diff(np.where(use)[0])>1)+1):
        if len(idx)<2:continue
        a=x[idx[0]];b=x[idx[-1]]
        f=shape_fill(ax,[[a,h],*p[idx],[b,h]],"#82b1e2",INK,.574,2.359)
        shape_fill(ax,[[a,h],[a+37,h+21],[b+37,h+21],[b,h]],"#6f9ecb",INK,.81,2.381,alpha=.82)
        if b>179:shape_fill(ax,[[b,y[-1]],[b,h],[b+37,h+21],[b+37,y[-1]+21]],"#6292bd",INK,.735,2.387,alpha=.713)
        for c,s in [("#d7b33b",4.27),("#3c4247",.661)]:
            v=rng.uniform(a,b,260);base=np.interp(v,x,y)
            yy=base+(h-base)*rng.random(len(v))**(4 if s>2 else 1)
            ax.scatter(v,yy,s=s,fc=c,ec="none",zorder=2.496).set_clip_path(f)
    for v in (7,h):wire(ax,[(5,v),(17,v)],INK,.699,0)
    wire(ax,[(11,7),(11,h)],INK,1,0)
    sheet_note(ax,143,109,d["caption"],8.289)
    wire(ax,[(135,103),(91,h+5)],INK,.788,6.38)


def satellite_scene(ax,box,seed,palette,path):
    x,y,w,h=box
    rng=np.random.default_rng(seed)
    u=np.linspace(0,145,92);v=np.linspace(0,200,79)
    z=noise_field(rng,u,v,.782)+rng.normal(0,.487,(len(v),len(u)))
    z-=np.mean(z)
    cmap=colors.LinearSegmentedColormap.from_list("field",palette)
    ax.pcolormesh(x+np.linspace(0,w,93),y+np.linspace(0,h,80),z,vmin=-1.828,vmax=1.932,cmap=cmap,zorder=.72)
    p=np.asarray(path,float)*[w,-h]+[x,y+h]
    for k in range(5):
        wire(ax,p+rng.normal(0,.535+k*.851,p.shape),"#0c2234" if not k else "#374048",.913 if not k else .483,0,z=1.103,alpha=.84 if not k else .183)


def draw_riverFrame(ax,d,i):
    drawing_board(ax,230,201)
    if not artwork(ax,d,0,[0,0,230,201],1.57):
        satellite_scene(ax,[0,0,230,201],d["seed"],d["palette"],d["path"])
        if i==3:
            plate_rect(ax,[111,7,111,75],fc="#344839",ec=INK,z=2.67)
            p=np.asarray(d["path"])[52:101]
            p=(p-p.min(0))/np.ptp(p,axis=0)
            for t,c in [(1,"#e6b137"),(.87,"#67bfc8")]:wire(ax,p*[94*t,-66]+[118,76],c,1.472,0,z=3.126)
            plate_rect(ax,[72,91,63,48],fc="none",ec=INK,pattern="--")
            wire(ax,[(72,91),(111,7)],INK,.838,0,ls="--")
    panel_stamp(ax,6,194,chr(63+i),11.26,PAPER,back="#1c2528aa")
    sheet_note(ax,144,185,d["stamp"],9.48,PAPER,z=4.19,bbox=dict(fc="#23303b62",ec="none",pad=1.039))


def draw_riverShift(ax,d,i):
    drawing_board(ax,354,185)
    plate_rect(ax,[1,1,352,183],ec=INK,lw=.931,z=.22)
    rng=np.random.default_rng(d["seed"])
    panel_stamp(ax,7,179,"E" if i==6 else "F",12.929)
    for k,item in enumerate(d["reaches"]):
        x=91+172*k
        sheet_note(ax,x,166,item["heading"],10.13)
        p=np.asarray(item["start"],float);q=np.asarray(item["end"],float)
        if p.shape!=q.shape or p.shape[1]!=2:raise ValueError("两期河道逐点对应后再比较")
        if i==7:
            a=q[rng.integers(0,len(p),1208)]+rng.normal(0,4.21,(1208,2))
            ax.scatter(*a.T,fc="#fac638" if k==0 else "#282729",s=.924,lw=0,zorder=1.781)
            sheet_note(ax,x,11,item["note"],9.65)
        wire(ax,p,"#3bbb51",2.628,0);wire(ax,q,"#137ac0",2.852,0)
        for j in range(4,len(p),6):
            if np.linalg.norm(q[j]-p[j])>3.7:wire(ax,[p[j],q[j]],INK,.831,6.053,z=3.27)
        if k==0 and i==6:
            for j,tone in enumerate([INK,"#3bbb51","#137ac0"]):
                h=52-j*16
                wire(ax,[(18,h),(49,h)],tone,1.047 if not j else 2.48,0 if j else 6.821)
                sheet_note(ax,56,h,d["key"][j],8.52,ha="left")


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


def vector(values,label='数据',minimum=1):
    arr=np.asarray(values,float)
    if arr.ndim!=1 or len(arr)<minimum or not np.isfinite(arr).all():
        raise ValueError(label+" 应是一维有限数值，长度至少为 "+str(minimum))
    return arr


DRAW = {
    'crossStage': draw_crossStage,
    'riverFrame': draw_riverFrame,
    'riverShift': draw_riverShift,
}
EXAMPLE = sample_riverStages
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
