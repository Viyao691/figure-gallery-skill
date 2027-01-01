"""M07121  报告数量趋势、75% 区间及局部放大图
2023C  2311717  图5  ·  PDF 10
同一条报告量曲线放大峰值期与尾段，检查固定纵轴上被压缩的波动。
浅天蓝带取 21 日滑窗 12.5% 到 87.5% 分位，青色点是逐日记录，深色曲线是中位数。左上与中右嵌入两扇共用数据的局部窗，源框以细虚线相连。
原页画未来预测，本例只画回顾性居中滑窗，明确标为观测分布区间。窗口端部按可用天数重算，不能解释为置信区间。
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


ID = 'M07121'
SIZE = (8.45, 5.15)
FIELD = 'reports.31'
CHANGE = '*1.2'

def axis(fig,rect,grid=None,frame=True,**kwargs):
    ax=fig.add_axes(rect,**kwargs)
    if not frame and ax.name=='rectilinear':ax.spines[['top','right']].set_visible(False)
    if grid:ax.grid(True,axis=grid,color='#dde2e7',lw=.6,alpha=.8)
    return ax


def arr(value):
    x=np.asarray(value,dtype=float)
    if x.size<1 or not np.all(np.isfinite(x)):
        raise ValueError('数列不能为空，缺测需按该图说明显式处理')
    return x


def time_rows(data,field):
    t=np.array(data['dates'],dtype='datetime64[D]')
    v=arr(data[field])
    if len(t)!=len(v) or np.isnat(t).any() or not (np.diff(t).astype(int)>0).all():
        raise ValueError('日期必须递增、无重复，并逐行对应数值')
    return t,v


def detail(f,d):
    t,y=time_rows(d,'reports');x=np.arange(1,len(y)+1);w=int(d['window'])//2
    lo,mid,hi=np.array([np.quantile(y[max(0,i-w):i+w+1],[.125,.5,.875]) for i in range(len(y))]).T
    a=axis(f,[.102,.15,.869,.772])
    for j,ax in enumerate([a,a.inset_axes([.315,.592,.235,.346]),a.inset_axes([.652,.331,.316,.355])]):
        ax.fill_between(x,lo,hi,color='#aed8f2',lw=.2,label='Central 75% of observations')
        ax.scatter(x,y,s=12 if j==0 else 11,c='#16acac',lw=0,label='Daily reports')
        ax.plot(x,mid,c='#195759',lw=1,label='Moving median')
        if j:
            k,l=d['detail'][j-1];mask=(x>=k)&(x<=l)
            yl=min(lo[mask].min(),y[mask].min());yh=max(hi[mask].max(),y[mask].max())
            ax.set(xlim=(k,l),ylim=(yl-.1*(yh-yl),yh+.1*(yh-yl)))
            ax.tick_params(labelsize=6.2,length=2,pad=1.2,direction='in')
            ax.xaxis.set_major_locator(ticker.MaxNLocator(3,integer=True))
            ax.yaxis.set_major_locator(ticker.MaxNLocator(3))
            ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v,i:f'{v/1000:g}k'))
            a.indicate_inset_zoom(ax,edgecolor='#3b5664',lw=.8,ls='--',alpha=.72)
    a.set(ylabel='Reports per day',xlabel='Day since 7 January',xlim=(0,len(y)+3),ylim=(0,y.max()*1.07))
    a.ticklabel_format(axis='y',style='sci',scilimits=(5,5),useMathText=True)
    a.legend(loc='upper right',fontsize=7.8)
    return dict(window=int(2*w+1),outside=int(((y<lo)|(y>hi)).sum()),peak=np.max(y),peak_median=mid.max())

plot = detail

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
