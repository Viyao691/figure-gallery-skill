"""M06071  牛市和熊市分色的币价曲线
2022C  2218743  Figure 12  ·  PDF 12
让每个相邻日线段按当日价格相对过去 50 日均值的位置着色，不把状态直接等同于市场结论。
同一条价格曲线分段用亮蓝和橙红，下方横排图例。初始样本不足的部分画灰色，分色界点不能露出白缝。白色画布浅灰网格，纵轴是美元。
原文的牛熊模型未重建。本例仅用截至 T−1 日的均线作阈值，颜色由 T 日观测确定，图不展示回测收益。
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


ID = 'M06071'
SIZE = (8.56, 4.18)
FIELD = 'window'
CHANGE = '+160'

def axis(fig,rect,grid=None,frame=True,**kwargs):
    ax=fig.add_axes(rect,**kwargs)
    if not frame and ax.name=='rectilinear':ax.spines[['top','right']].set_visible(False)
    if grid:ax.grid(True,axis=grid,color='#dde2e7',lw=.6,alpha=.8)
    return ax


def date_axis(ax,n=6):
    auto=mdates.AutoDateLocator(minticks=3,maxticks=n)
    ax.xaxis.set_major_locator(auto)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(auto))


def keybox(ax,items,**kwargs):
    handles=[patches.Patch(facecolor=c,label=t)for t,c in items]
    return ax.legend(handles=handles,**kwargs)


def arr(value):
    x=np.asarray(value,dtype=float)
    if x.size<1 or not np.all(np.isfinite(x)):
        raise ValueError('数列不能为空，缺测需按该图说明显式处理')
    return x


def rolling(y,n):
    n=int(n)
    c=np.insert(np.cumsum(arr(y)),0,0.)
    idx=np.arange(len(y))+1
    return (c[idx]-c[np.maximum(0,idx-n)])/np.minimum(idx,n)


def time_rows(data,field):
    t=np.array(data['dates'],dtype='datetime64[D]')
    v=arr(data[field])
    if len(t)!=len(v) or np.isnat(t).any() or not (np.diff(t).astype(int)>0).all():
        raise ValueError('日期必须递增、无重复，并逐行对应数值')
    return t,v


def color_regime(f,d):
    from matplotlib.collections import LineCollection
    t,y=time_rows(d,'usd');n=int(d['window'])
    if n<2 or n>=len(y):raise ValueError('检查均线窗口')
    signal=y[n:]>=rolling(y,n)[n-1:-1]
    c=['#2062ee','#f07c2b','#9da8b0']
    x=mdates.date2num(t);p=np.c_[x,y]
    col=np.r_[np.full(n-1,2),np.where(signal,0,1)].astype(int)
    ax=axis(f,[.11,.198,.865,.75],'both')
    ax.add_collection(LineCollection(np.stack([p[:-1],p[1:]],axis=1),colors=np.asarray(c)[col],lw=1.45,capstyle='round'))
    ax.xaxis_date()
    ax.set(xlim=(x.min(),x.max()),ylim=(0,y.max()*1.09),ylabel='Bitcoin price (USD)')
    date_axis(ax,8)
    keybox(ax,[('At or above prior mean',c[0]),('Below prior mean',c[1]),('Warm-up',c[2])],ncol=3,loc='upper center',bbox_to_anchor=(.5,-.135))
    return dict(above=signal.sum(),below=(~signal).sum(),warm_up_segments=n-1)

plot = color_regime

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
