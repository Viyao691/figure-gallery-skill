"""N146 · 蜜蜂归巢与机器人导航策略
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10461-3/figures/1

python N146.py --write-example demo.json
python N146.py --data demo.json --out result --format svg pdf png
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
ID = 'N146'
SEED = 146
PALETTE = ['#4EA72E', '#465A65', '#878667', '#2A9D8F']
SIZE = (10.09, 9.79)
PANELS = [
    ('a', 'radioTag', (0.008, 0.674, 0.287, 0.31)),
    ('b', 'returnPaths', (0.317, 0.674, 0.671, 0.309)),
    ('c', 'learningLoops', (0.012, 0.368, 0.287, 0.288)),
    ('d', 'modelRoute', (0.331, 0.354, 0.662, 0.295)),
    ('e', 'droneEvidence', (0.006, 0.03, 0.987, 0.318)),
]
MARKS = [[0.005, 0.997], [], [0.005, 0.66, 'b'], [0.319, 0.66, 'c'], []]
DESIGN = {'letter': 11.84}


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


def ruffle_disc(ax,x,y,r,c,n=9,amp=.113,ratio=1,ec=None,z=1.2):
    t=np.linspace(0,2*np.pi,141)
    f=r*(1+amp*(np.cos(n*t+.7)+.61*np.cos(5*t)))
    v=np.c_[f*np.cos(t),ratio*f*np.sin(t)]
    for j in range(6):
        q=j*.14
        shape_fill(ax,v*(1-q)+[x,y],blend(c,PAPER,.874*q),ec if ec is not None and not j else "none",.48,z+.036*j)


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def scout_quad(ax,x,y,r,bearing=0,z=3.323):
    p=axis_poly(ax,x,y,r,4,turn=bearing+42)
    for a,b in p:
        wire(ax,[(x,y),(a,b)],"#25272b",.17*r,0,z=z)
        plate_rect(ax,[a-.417*r,b-.135*r,.834*r,.27*r],fc="#262930b8",ec=INK,lw=.383,r=-1,z=z+.091)
        light_orb(ax,a,b,r*.113,"#ebae37",z=z+.152,steps=2)
    plate_rect(ax,[x-r*.416,y-r*.296,r*.834,r*.694],fc="#dbb238",ec=INK,r=r*.161,lw=.587,z=z+.36)
    plate_rect(ax,[x-r*.362,y-r*.258,r*.687,r*.181],fc=INK,ec="none",z=z+.371)


def sample_beeNavigation(rng):
    anchor = [76, 78]
    us = []
    palette = ['#415b6b', '#109a89', '#f28104', '#c53016']
    for j, w in enumerate([[[0, 0], [18, -14], [46, -13], [64, -2], [51, 12], [25, 5], [0, 0], [-5, 17], [-16, 7], [-11, -10], [0, 0], [19, -27], [47, -36], [6, -2], [0, 0]], [[49, -2], [105, 14], [145, 58], [216, 61], [262, 29], [289, 19]], [[289, 19], [245, 13], [202, 20], [140, 13], [116, 20], [71, 31]], [[71, 31], [48, 56], [18, 36], [0, 0]]]):
        p = np.array(w, dtype=float) * [1, 1] + anchor
        pts = np.concatenate([np.linspace(a, b, 7, endpoint=False) for a, b in zip(p, p[1:])] + [p[-1:]])
        pts[1:-1] += rng.normal(0, 2.09, pts[1:-1].shape)
        us.append(dict(points=pts, color=palette[j], name=['Local', 'Outbound', 'Return', 'Homing'][j]))
    a = dict(assets=media_slots(['Tagged insect']))
    b = dict(legs=us, home=anchor, radius=67)
    t = np.linspace(0, 17, 144)
    r = t * 2.8
    c = dict(path=np.c_[58 + np.sin(t) * r, 54 + np.cos(t) * r], landmarks=[[24, 104], [76, 111], [137, 82]], title='Learning path')
    s = np.linspace(0, 1, 106)
    d = dict(path=np.c_[57 + 324 * s, 48 + 79 * np.sin(s * np.pi) ** 1.21 + 22 * np.cos(s * 11.6 + 0)], home=[49, 43], landmarks=[[23, 98], [52, 114], [119, 85]], title='Visual return', outbound='Global route', inbound='Distance-based return')
    e = dict(assets=media_slots(['Sensor carrier', 'Side view'], 'contain'), layers=[4, 5, 3, 1], distance=69, direction=37, labels=['Optical sensor', 'Heading', 'Camera', 'Position estimate', 'Stored features', 'Home cue'])
    return dict(a=a, b=b, c=c, d=d, e=e)


def draw_radioTag(ax,d,i):
    drawing_board(ax,168,164)
    if artwork(ax,d,0,[0,0,168,164]):return
    tinted_poly(ax,[(0,0),(168,0),(168,164),(0,164)],"#948360","#475636",True)
    shape_fill(ax,[(0,71),(168,12),(168,0),(0,0)],"#beb4a3",z=1.43)
    for x in [53,82,91]:
        wire(ax,[(x,69),(x-21,47),(x-23,39)],"#332e22",1.757,0)
        wire(ax,[(x,69),(x+14,50),(x+16,26)],"#383027",1.723,0)
    for j in range(9):
        light_orb(ax,25+6*j,61+4*np.sin(j*.54),7.74,"#342b1d" if j%2 else "#9c6a2b",ry=9+5*np.sin(j*.37),z=3+j*.042)
    light_orb(ax,78,59,19.18,"#7a5429",z=3.741)
    light_orb(ax,102,51,13.11,"#25281b",z=3.872)
    for v in [1,1.42]:
        soft_path(ax,[(82,69),(74,93*v),(6,95*v),(20,85*v),(33,81*v),(66,72),(82,69)],"#c3c3aa",.758,z=4.01,fc="#ecebe133")
    wire(ax,[(77,76),(131,152)],INK,1.176,0,z=4.226)
    wire(ax,[(113,126),(99,106)],"#ad2938",2.394,0,z=4.35)
    wire(ax,[(72,86),(89,77)],"#eabe37",3.841,0,z=4.34)
    for b in [48,57]:wire(ax,[(109,54),(127,b),(137,b-5)],INK,1.063,0,z=4.63)


def draw_returnPaths(ax,d,i):
    drawing_board(ax,383,164)
    ax.add_patch(patches.Circle(d["home"],d["radius"],fc="none",ec="#415865",ls="--",lw=.827))
    for j,part in enumerate(d["legs"]):
        p=np.asarray(part["points"])
        wire(ax,p,part["color"],1.421,0)
        m=len(p)//2
        if j:wire(ax,[p[m-2],p[m+2]],INK,.72,5.647,z=3.43)
        b=60-13*j;wire(ax,[(288,b),(308,b)],part["color"],1.774,0)
        sheet_note(ax,313,b,part["name"],7.758,ha="left")
    ax.scatter(*d["home"],marker="*",s=132,fc=INK,zorder=4)
    ax.scatter(298,74,marker="*",s=52,c=INK,zorder=4)
    sheet_note(ax,313,74,"Nest",7.758,ha="left")


def landmark_tree(ax,x,y):
    ruffle_disc(ax,x,y,9.36,"#459630",n=11,amp=.102,ratio=1.138,ec=INK,z=2.49)


def draw_learningLoops(ax,d,i):
    drawing_board(ax,170,153)
    ax.add_patch(patches.Circle([58,54],50,ls="--",lw=1.433,ec="#3a5867",fc="none"))
    sheet_note(ax,72,146,d["title"],9.025)
    p=np.array(d["path"])
    wire(ax,p,"#526571",1.157,0)
    for q in p[::13]:light_orb(ax,*q,2.392,"#d18626",z=3.72)
    ax.scatter(*p[0],marker="*",c=INK,zorder=4,s=91)
    for x,y in d["landmarks"]:landmark_tree(ax,x,y)


def draw_modelRoute(ax,d,i):
    drawing_board(ax,388,156)
    u=d["home"];p=np.array(d["path"]);q=np.array(u)+[45,-22]
    ax.add_patch(patches.Circle(u,43,ls="--",lw=1.203,ec="#3a5867",fc="none"))
    wire(ax,[u,*p],"#079e8c",1.176,0)
    for j in [23,58,88]:wire(ax,[p[j],p[j+4]],"#078f79",.945,7.12)
    wire(ax,[p[-1],q],"#e48c15",1.599,8.719)
    wire(ax,[q,u],"#b32628",1.527,7.128)
    ax.scatter(*u,marker="*",c=INK,s=94,zorder=4)
    sheet_note(ax,133,44,d["title"],8.179)
    sheet_note(ax,172,146,d["outbound"],8.623)
    sheet_note(ax,241,64,d["inbound"],8.138)
    for x,y in d["landmarks"]:landmark_tree(ax,x,y)


def draw_droneEvidence(ax,d,i):
    drawing_board(ax,573,174)
    labels=d["labels"]
    for j,box in enumerate([[112,86,83,76],[211,87,97,72]]):
        if not artwork(ax,d,j,box):
            scout_quad(ax,box[0]+box[2]/2,122,32.41,38*j)
    for x,y,s in [(2,172,"d"),(207,172,"e")]:panel_stamp(ax,x,y,s,11.33)
    for j,(x,y) in enumerate([(60,151),(61,87),(279,166),(459,166),(400,8),(530,8)]):sheet_note(ax,x,y,labels[j],8.009)
    plate_rect(ax,[18,67,75,69],fc="none",ec="#6f7680",pattern="--")
    scout_quad(ax,54,114,10)
    shape_fill(ax,[[54,107],[44,77],[68,77]],"#bad2b6","#546974",.688,alpha=.585)
    wire(ax,[(96,145),(146,129)],INK,.659,4.632)
    for k in range(3):landmark_tree(ax,136+k*41,60-10*(k%2))
    scout_quad(ax,182,27,9.67,21)
    wire(ax,[(180,23),(259,51)],INK,.763,6.937)
    plate_rect(ax,[374,99,186,55],fc="#f9fafb",ec=INK,lw=.738,z=.88)
    for x in [395,428,468]:landmark_tree(ax,x,130)
    wire(ax,[(459,100),(459,150)],INK,.863,6.54)
    wire(ax,[(459,110),(459+d["distance"],122)],"#dc3e31",1.083,6.377)
    ax.scatter(459+d["distance"],122,marker="*",s=86,c=INK,zorder=4)
    soft_path(ax,[(375,109),(352,93),(335,81),(309,78),(257,56),(302,40),(337,47)],"#696966",.774)
    tier_net(ax,344,26,99,54,d["layers"],INK,4.663)
    wire(ax,[(453,55),(495,55)],"#6b6b6d",.885,6.445)
    a=np.deg2rad(d["direction"])
    wire(ax,[(520,42),(520,87)],INK,.876,6.286)
    wire(ax,[(520,42),(520+38*np.sin(a),42+38*np.cos(a))],"#e14d42",1.172,5.339)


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


def tier_net(ax,x,y,w,h,layers,c=INK,r=3,full=True):
    for j,n in enumerate(layers):
        if n<1 or len(layers)<2:raise ValueError("给出至少两列，节点数为正数")
        xx=x+w*j/(len(layers)-1)
        t=np.linspace(-1,1,n) if n>1 else np.array([0.])
        ys=y+.5*h+.5*h*n/max(layers)*t
        if j:
            for a in last:
                for k,b in enumerate(ys):
                    if full or abs(a-b)<.517*h:wire(ax,[[left,a],[xx,b]],c,.388,0,z=2.21)
        for u in ys:plate_rect(ax,[xx-r,u-r,2*r,2*r],fc=PAPER,ec=c,lw=.722,r=-1,z=2.46)
        last=ys;left=xx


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
    'droneEvidence': draw_droneEvidence,
    'learningLoops': draw_learningLoops,
    'modelRoute': draw_modelRoute,
    'radioTag': draw_radioTag,
    'returnPaths': draw_returnPaths,
}
EXAMPLE = sample_beeNavigation
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
