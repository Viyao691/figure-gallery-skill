"""M07115  困难模式百分比的填色时间曲线
2023C  2311035  图17  ·  PDF 16
用每天困难模式人数除以当天报告数。找出局部异常，同时读出其余时间的缓慢变化。
细橄榄绿折线配逐日半透明竖线。共享横轴，在窄顶栏保留原始极值，双斜杠指明断轴，下栏放大主体分布，最高点带日期与百分比直标。
分母为每日总数。按全部有效比例确定纵轴上下限，检查断轴没有藏起任何观测。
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


ID = 'M07115'
SIZE = (9.2, 3.7)
FIELD = 'hard.115'
CHANGE = '*1.65'

def arr(value):
    x=np.asarray(value,dtype=float)
    if x.size<1 or not np.all(np.isfinite(x)):
        raise ValueError('数列不能为空，缺测需按该图说明显式处理')
    return x


def axis(fig,rect,grid=None,frame=True,**kwargs):
    ax=fig.add_axes(rect,**kwargs)
    if not frame and ax.name=='rectilinear':ax.spines[['top','right']].set_visible(False)
    if grid:ax.grid(True,axis=grid,color='#dde2e7',lw=.6,alpha=.8)
    return ax


def date_axis(ax,n=6):
    auto=mdates.AutoDateLocator(minticks=3,maxticks=n)
    ax.xaxis.set_major_locator(auto)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(auto))


def time_rows(data,field):
    t=np.array(data['dates'],dtype='datetime64[D]')
    v=arr(data[field])
    if len(t)!=len(v) or np.isnat(t).any() or not (np.diff(t).astype(int)>0).all():
        raise ValueError('日期必须递增、无重复，并逐行对应数值')
    return t,v


def hard_share(f,d):
    t,y=time_rows(d,'reports')
    h=arr(d['hard'])
    if len(y)!=len(h) or np.any(y<=0) or np.any(h<0) or np.any(h>y):raise ValueError('分子或分母错误')
    ratio=h/y
    mx=ratio.argmax()
    green='#60954a'
    top=np.ceil(np.quantile(ratio,.99)*1.48*10)/10
    split=ratio[mx]>2.2*top
    ax=axis(f,[.079,.18,.897,.535 if split else .74],None,False)
    ax.vlines(t,0,ratio,color='#86aa70',alpha=.53,lw=.6)
    ax.plot(t,ratio,color=green,lw=.8)
    ax.set(xlim=(t[0],t[-1]),ylim=(0,top if split else 1.05*ratio.max()),ylabel='Hard-mode share')
    date_axis(ax,9)
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(1,0))
    if split:
        hi=axis(f,[.079,.785,.897,.15],None,False)
        hi.spines['bottom'].set_visible(False)
        hi.xaxis.set_visible(False)
        hi.set(xlim=ax.get_xlim(),ylim=(max(top,ratio[mx]-.08),min(1.05,ratio[mx]+.073)))
        hi.set_yticks([round(ratio[mx],1)])
        hi.yaxis.set_major_formatter(ticker.PercentFormatter(1,0))
        mask=ratio>top
        hi.scatter(t[mask],ratio[mask],s=16,c=green)
        hi.annotate(f'{str(t[mx])}   {ratio[mx]:.1%}',(t[mx],ratio[mx]),xytext=(-12,0) if mx>len(t)//2 else (12,0),
                    ha='right' if mx>len(t)//2 else 'left',va='center',textcoords='offset points',fontsize=8,color='#345925')
        for a,y0 in [(hi,0),(ax,1)]:
            a.plot([-.005,.005],[y0-.016,y0+.016],transform=a.transAxes,c=INK,lw=1,clip_on=False)
    return dict(highest=ratio[mx],day=str(t[mx]),median=np.median(ratio),count=len(t))

plot = hard_share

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
