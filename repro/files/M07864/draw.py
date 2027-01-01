"""M07864  十项网球指标的相关性热图
2024C  2406324  Figure 2  ·  PDF 5
对两方跑动、破发机会、破发成功、破发失误和制胜分做逐分相关比较。
十阶对称方阵，蓝表示正，白色中心为零，黄绿对应负相关；逐格保留三位小数，深格换白字。下方斜排变量名与左侧顺序一致。色条固定在右侧。
用逐分原始变量算 Pearson 相关。破发派生列存在逻辑约束，相关不等于独立驱动因素。替换矩阵时需同时替换两轴名称。
独立重绘。先运行 python prepare.py --root "./inputs" --out data.json，再运行 python draw.py。
"""
import os, math, copy, json, argparse, datetime as dt, sys, re
from collections import Counter
from pathlib import Path
from statistics import NormalDist
import numpy as np
import matplotlib as mpl
from matplotlib import colors, patches, ticker, dates as mdates
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.path import Path as MplPath
from matplotlib.backends.backend_agg import FigureCanvasAgg

INK = '#263343'
COLS = ['#336aa3','#da6d45','#158377','#745595','#c69f31','#397eaf','#c04c70','#6b9353','#43496a','#a46a41']
FONT = ['Arial','DejaVu Sans','Microsoft YaHei'] if sys.platform=='win32' else ['DejaVu Sans']
STYLE = {'font.family':FONT,'font.size':9,'axes.titlesize':10,'axes.titlepad':7,
         'axes.labelsize':9,'axes.edgecolor':'#4d5760','axes.linewidth':.65,
         'axes.labelcolor':INK,'text.color':INK,'xtick.color':INK,'ytick.color':INK,
         'xtick.labelsize':8,'ytick.labelsize':8,'xtick.major.size':3,'ytick.major.size':3,
         'xtick.major.width':.6,'ytick.major.width':.6,'legend.fontsize':8,'legend.frameon':False,
         'legend.borderaxespad':.35,'pdf.fonttype':42,'svg.fonttype':'none',
         'lines.solid_capstyle':'round','axes.axisbelow':True,'axes.unicode_minus':True}


ID = 'M07864'
SIZE = (6.95, 6.15)
FIELD = 'corr'
CHANGE = 'sign'

def axis(fig,rect,grid=None,frame=True,**kwargs):
    ax=fig.add_axes(rect,**kwargs)
    if not frame and ax.name=='rectilinear':ax.spines[['top','right']].set_visible(False)
    if grid:ax.grid(True,axis=grid,color='#dde2e7',lw=.6,alpha=.8)
    return ax


def corr_labels(ax,labels,size):
    n=len(labels)
    ax.set_xticks(range(n),labels,rotation=43,ha='right',fontsize=size)
    ax.set_yticks(range(n),labels,fontsize=size)
    ax.tick_params(length=0,pad=3)
    ax.set_xticks(np.arange(n+1)-.5,minor=True);ax.set_yticks(np.arange(n+1)-.5,minor=True)
    ax.tick_params(which='minor',length=0)
    ax.grid(which='minor',lw=.46,c='#d9e0e5')
    ax.spines[:].set_visible(False)


def arr(value):
    x=np.asarray(value,dtype=float)
    if x.size<1 or not np.all(np.isfinite(x)):
        raise ValueError('数列不能为空，缺测需按该图说明显式处理')
    return x


def correlations(d):
    mat=arr(d['corr']);names=d['fields']
    if (mat.shape!=(len(names),len(names)) or not np.allclose(mat,mat.T)
        or not np.allclose(np.diag(mat),1) or np.max(abs(mat))>1.00001):
        raise ValueError('输入必须是对称、对角线为 1 的相关矩阵')
    return mat,names


def heat_labels(ax,M,im,fmt='.2f',pt=7,mask=None):
    for i,j in np.ndindex(M.shape):
        if mask is not None and mask[i,j]:continue
        v=M[i,j]
        if not np.isfinite(v):continue
        r,g,b,_=im.cmap(im.norm(v))
        ax.text(j,i,format(v,fmt),ha='center',va='center',color='white' if .2126*r+.7152*g+.0722*b<.51 else '#1f2733',fontsize=pt)


def vector_cells(ax,values,aspect='equal',**kwargs):
    """用以整数为中心的网格替代像素贴图，首行排在顶部。"""
    height,width=np.shape(values)
    xs=np.arange(width+1)-.5
    ys=np.arange(height+1)-.5
    cells=ax.pcolormesh(xs,ys,values,edgecolors='face',linewidth=.09,shading='flat',**kwargs)
    ax.set(xlim=(xs[0],xs[-1]),ylim=(ys[-1],ys[0]),aspect=aspect)
    return cells


def vector_key(fig,artist,**kwargs):
    """以矢量条带保存连续色标，便于放大或改色。"""
    cb=fig.colorbar(artist,**kwargs)
    if cb.solids is not None:
        cb.solids.set_rasterized(False)
        cb.solids.set_edgecolor('face')
        cb.solids.set_linewidth(.1)
    return cb


def corr_square(f,d):
    c,labels=correlations(d)
    a=axis(f,[.213,.242,.631,.679])
    cmap=colors.LinearSegmentedColormap.from_list('signed',['#91c845','#ffffff','#0679be'])
    im=vector_cells(a,c,vmin=-1,vmax=1,cmap=cmap)
    corr_labels(a,labels,7.05)
    heat_labels(a,c,im,'.3f',6.9)
    a.set_title('Correlation matrix heatmap',fontsize=11)
    vector_key(f,im,cax=f.add_axes([.879,.3,.019,.55]))
    return dict(r_distance=c[0,1],n=d['n'],names=labels)

plot = corr_square

def modified(data):
    """做一次可以还原的输入改动。只写新图，不会覆盖 data.json。"""
    out=copy.deepcopy(data)
    path=FIELD.split('.')
    dst=out
    for part in path[:-1]:
        dst=dst[int(part) if part.isdigit() else part]
    last=int(path[-1]) if path[-1].isdigit() else path[-1]
    before=dst[last]
    if CHANGE=='sign':
        matrix=np.array(before,dtype=float)
        matrix[0,:]*=-1
        matrix[:,0]*=-1
        dst[last]=matrix.tolist()
    elif CHANGE=='reverse':dst[last]=before[::-1]
    elif CHANGE=='swap':dst[last]=2 if before==1 else 1
    elif CHANGE=='invert':dst[last]=1-before
    elif CHANGE.startswith('='):dst[last]=float(CHANGE[1:])
    elif CHANGE.startswith('*'):dst[last]=before*float(CHANGE[1:])
    elif CHANGE.startswith(('+','-')):dst[last]=before+json.loads(CHANGE.lstrip('+'))
    else:raise ValueError('未知的试改方式')
    if dst[last]==before:raise ValueError('请另选一个能改变示例的值')
    out['_trial']=True
    return out

def render(data):
    if data.get('_figure')!=ID:raise ValueError('输入与图号不匹配')
    if type(data.get('_demo')) is not bool:raise ValueError('请保留 _demo 布尔标记')
    json.dumps(data,allow_nan=False)
    size=data.get('canvas_in',SIZE)
    if len(size)!=2 or not all(1<=n<=32 for n in size):raise ValueError('请以英寸给出合理画幅')
    with mpl.rc_context(STYLE):
        fig=Figure(figsize=size,facecolor='white')
        result=plot(fig,data)
        for j,ax in enumerate(fig.axes):
            ax.set_gid(ID+'-view-'+str(j+1))
        if data.get('_trial'):mark='INPUT TEST'
        elif data['_demo']:mark='SIMULATED DATA'
        elif data.get('_source')=='attachment':mark='CONTEST DATA'
        elif data.get('_source')=='label':mark='FIGURE LABELS'
        else:mark=''
        if mark:
            fig.text(.99,.012,f'{ID}   /   {mark}',ha='right',va='bottom',fontsize=6.4,color='#647385')
        return fig,result

def main():
    cmd=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    cmd.add_argument('--data',type=Path,default=Path(__file__).resolve().with_name('data.json'))
    cmd.add_argument('--out',type=Path,default=Path('figures'))
    cmd.add_argument('--format',nargs='+',choices=('svg','pdf','png'),default=['svg','pdf','png'])
    cmd.add_argument('--probe',action='store_true',help='只试改一个字段，另存图和输入')
    cmd.add_argument('--dpi',default=300,type=int)
    a=cmd.parse_args()
    if not 48<=a.dpi<=1200:cmd.error('dpi 应在 48 至 1200 之间')
    if not a.data.is_file():cmd.error('请先按 prepare.py 开头的说明生成输入，或用 --data 指定已准备的文件')
    data=json.loads(a.data.read_text(encoding='utf-8-sig'))
    if a.probe:data=modified(data)
    name=ID+('_probe' if a.probe else '_demo' if data.get('_demo') else '')
    with mpl.rc_context({**STYLE,'svg.hashsalt':ID}):
        fig,metrics=render(data)
        a.out.mkdir(parents=True,exist_ok=True)
        for ext in a.format:
            p=a.out/(name+'.'+ext)
            meta=({"Date":None,"Creator":None} if ext=="svg" else
                  {"CreationDate":None,"ModDate":None,"Creator":None,"Producer":None} if ext=="pdf" else {"Software":None})
            fig.savefig(p,metadata=meta,dpi=a.dpi)
            print(p)
        (a.out/(name+'_values.json')).write_text(json.dumps(metrics,ensure_ascii=False,allow_nan=False,
            indent=2,default=lambda x:x.tolist()),encoding='utf8')
        if a.probe:(a.out/(name+'_input.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':
    main()
