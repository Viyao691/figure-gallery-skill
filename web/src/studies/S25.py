"""S25 · 多源影像数据分析路线
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13754032/figure/F1/

python S25.py --write-example demo.json
python S25.py --data demo.json --out result --format svg pdf png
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
ID = 'S25'
SEED = 1025
PALETTE = ['#36617C', '#FDD9C8', '#A8B5CA', '#8A4C7A']
SIZE = (13.911, 8.888)
PANELS = [
    ('a', 'cohorts', (0.012, 0.049, 0.117, 0.894)),
    ('b', 'brainInputs', (0.141, 0.049, 0.514, 0.894)),
    ('c', 'cohortStats', (0.675, 0.049, 0.32, 0.894)),
]
MARKS = [[0.004, 0.994], [0.136, 0.994], [0.669, 0.994]]
DESIGN = {'letter': 12.865}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def board_axis(ax,box,fs=6.75,frame=False,ticks=4):
    left,bottom,width,height=box
    u,v=ax.get_xlim();x,y=ax.get_ylim()
    b=subpanel(ax,[(left-u)/(v-u),(bottom-x)/(y-x),width/(v-u),height/(y-x)],fs,frame,ticks)
    b.set_zorder(5);return b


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


def people_set(ax,x,y,r,c,n=8):
    """人数用文字另列，队列图标的个数仅表示类别。"""
    for k in range(n):
        u=x+((k%4)-1.5)*.649*r+(k//4)*.115*r;v=y+.247*(k//4)*r
        tone=blend(c,PAPER,(k//4)*.29+(k%4)*.071)
        z=3.08-.158*(k//4)
        plate_rect(ax,[u-.189*r,v+.587*r,r*.378,r*.675],fc=tone,ec="none",r=.067*r,z=z)
        for s in (-1,1):
            wire(ax,[(u+s*.107*r,v+.597*r),(u+s*.107*r,v+.047*r)],tone,.122*r,0,z=z)
            wire(ax,[(u+s*.172*r,v+1.147*r),(u+s*.268*r,v+.778*r)],tone,.096*r,0,z=z)
        plate_rect(ax,[u-.169*r,v+1.308*r,r*.338,r*.338],r=-1,fc=tone,ec=PAPER,lw=.379,z=z)


def sample_cohortView(rng):
    colorset = ['#873388', '#197294', '#0e9477']
    a = dict(labels=['Study cohort', 'Reference group', 'Regional atlas'], counts=[81, 65, 23], tones=colorset, title='Datasets')
    mats = []
    for n in [27, 34, 27, 16]:
        v = rng.random((n, n))
        v = 0.5 * (v + v.T)
        mats.append(np.where(v > 0.62, v, 0.07) if len(mats) < 2 else v)
    b = dict(title='Preprocessing', assets=[asset_slot('View ' + str(j + 1), False) for j in range(9)], maps=mats, labels=['T1 + FLAIR', 'Segmentation', 'Filling', 'Connection\nmatrix', 'Regional map', 'Structural\nconnectivity', 'Functional\nconnectivity', 'Connectivity-based\nneighbourhood', 'Regional features', 'Feature similarity', 'Feature-based\nneighbourhood'], style='diagram', spots=rng.uniform([-0.7, -0.65], [0.74, 0.7], (38, 2)))
    c = dict(title='Statistical analyses', titles=['Disconnection', 'Nodal stress', 'Neighbourhood effect', 'Feature association'], labels=['Regions linked\nto the index\nare compared.', 'Compare hubs\nagainst the\nsample mean.', 'The spatial unit\nis a local area.', 'The horizontal\naxis changes\nby feature.'], groups=[])
    for j in range(4):
        x = rng.uniform(0, 1, 18)
        c['groups'].append(dict(x=x, y=x * 1 + rng.normal(0, 0.183, len(x))))
    return dict(a=a, b=b, c=c)


def draw_cohorts(ax,d,i):
    drawing_board(ax,92,419)
    sheet_note(ax,45,413,d["title"],11.521,b=True)
    for k,y in enumerate([312,173,32]):
        people_set(ax,38,y,25.394,d["tones"][k],9)
        sheet_note(ax,39,y+67,d["labels"][k],9.963)
        sheet_note(ax,39,y-14,"n = "+str(d["counts"][k]),9.152)
        wire(ax,[(76,y+18),(92,y+18)],INK,.993,7.145)


def cortex_mark(ax,x,y,r,c,d,j,bilateral=False,highlight=False):
    box=[x-r,y-r,2*r,2*r]
    if place_asset(ax,d,d["assets"][j],box,z=3.112):return
    if d["style"]=="district":
        shape_fill(ax,axis_poly(ax,x,y,r*.94,7,30),blend(c,PAPER,.36),c,.674)
        for p,q in d["spots"]:plate_rect(ax,[x+.751*r*p,y+.746*r*q,.136*r,.112*r],fc=c,ec="none",z=3.072)
        return
    for k in [-1,1] if bilateral else [0]:
        t=np.linspace(-np.pi,np.pi,133)
        f=1+.062*np.sin(11*t+4*k)
        a=.368*r if bilateral else .833*r;b=.817*r if bilateral else .607*r
        u=x+k*.396*r
        shape_fill(ax,np.c_[u+a*f*np.cos(t),y+b*f*np.sin(t)],blend(c,PAPER,.28),c,.786)
        for dx,dy in d["spots"]:
            v=np.linspace(-1,1,9)
            wire(ax,np.c_[u+a*(dx+.051*np.sin(3*v+dy)),y+b*(dy+.16*v)],blend(c,INK,.26),.636,0)
        if highlight:
            for h,l in d["spots"][:6]:light_orb(ax,u+h*a,y+l*b,.071*r,"#e43c12",edge="#ff830a")


def draw_brainInputs(ax,d,i):
    drawing_board(ax,388,419);t=d["labels"];p=d["maps"]
    sheet_note(ax,87,412,d["title"],11.962,b=True)
    for j,x in enumerate([52,136,216]):
        if not j:plate_rect(ax,[9,304,65,72],fc="#333333")
        plate_rect(ax,[x-32,296,65,72],fc="#242424")
        cortex_mark(ax,x,332,31,"#939393",d,j,True,j==1)
        sheet_note(ax,x,282,t[j],8.839)
    for j,(x,y,c) in enumerate([(296,305,"#4299c8"),(138,191,"#287bb8"),(186,151,"#ea5431")]):
        tint_array(ax,x,y,58,55,p[j],c,lw=.329)
    sheet_note(ax,325,280,t[3],8.849)
    for j,(x,y,c) in enumerate([(282,255,"#b63626"),(30,217,"#615597"),(65,172,"#5385a4"),(330,187,"#d97a52"),(40,52,"#7d94be"),(333,55,"#277c9c")]):
        cortex_mark(ax,x,y,23.617,c,d,j+3)
    for x,y,k in [(282,228,4),(95,231,5),(126,174,6),(330,146,7),(203,16,8),(213,87,9),(333,20,10)]:
        sheet_note(ax,x,y,t[k],8.508)
    tint_array(ax,137,33,129,42,p[3],["#2582c1","#f7f7f7","#d97560"],"none",0)
    for x in [159,178,211,237]:wire(ax,[(x,28),(x,80)],INK,.847,0)
    for path in [[(255,331),(294,331)],[(354,331),(387,331)],[(59,213),(134,213)],[(90,158),(177,158)],[(250,187),(303,187)],
              [(62,49),(132,49)],[(269,51),(301,51)],[(280,220),(280,187),(303,187)],[(359,187),(387,187)],[(359,51),(387,51)]]:
        wire(ax,path,INK,.86,6.499)
    wire(ax,[(252,325),(276,276)],INK,1.028,6.323,bend=-.245)
    wire(ax,[(280,216),(308,73)],INK,1.094,7.139,ls=":",bend=.188)


def draw_cohortStats(ax,d,i):
    drawing_board(ax,239,419)
    sheet_note(ax,117,412,d["title"],12.084,b=True)
    for j,row in enumerate(d["groups"]):
        y=316-j*97
        a=board_axis(ax,[19,y,68,57],6.341)
        x=np.array(row["x"]);v=np.array(row["y"])
        a.scatter(x,v,c="#822e94",s=8.42,lw=0)
        u=np.array([x.min(),x.max()])
        a.plot(u,np.polyval(np.polyfit(x,v,1),u),color="#8e898b",lw=.666)
        a.set(xticks=[],yticks=[],xlabel="x",ylabel="y")
        sheet_note(ax,31,y+76,d["titles"][j],10.278,b=True,ha="left")
        sheet_note(ax,105,y+26,d["labels"][j],9.318,ha="left")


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'brainInputs': draw_brainInputs,
    'cohortStats': draw_cohortStats,
    'cohorts': draw_cohorts,
}
EXAMPLE = sample_cohortView
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
