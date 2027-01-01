"""M09023  蒙特卡洛续航分布的直方图与箱线图
2026A  2608797  Figure 9  ·  PDF 18
比较两个模拟情景中续航时间的偏态、中心和低分位数。两列内部箱线和密度共用同一横轴。
左列冷环境为暖红，右列室温为浅蓝。各列顶部放横箱线，下方放归一化直方和同色核密度曲线，均值、下侧分位各用一种虚线标记，图例写明数字。
两组各 10000 个正数来自指定示例分布。原队仿真没有执行，不复制原可靠性结论。左右横轴独立，单位均为分钟。
独立重绘。先运行 python prepare.py --root . --out data.json，再运行 python draw.py。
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


ID = 'M09023'
SIZE = (8.17, 4.93)
FIELD = 'q'
CHANGE = '=0.18'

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


def density(values,grid,bw=None):
    a=arr(values).ravel()
    h=bw or max(1.06*a.std()*len(a)**(-.2),np.ptp(grid)/500,1e-9)
    return sum(np.exp(-.5*((grid[:,None]-b[None,:])/h)**2).sum(axis=1)
               for b in np.array_split(a,max(1,len(a)//800)))/(len(a)*h*np.sqrt(2*np.pi))


def monte_carlo(f,d):
    out={}
    for i,(field,title,c)in enumerate([('cold','Cold scenario','#cd583d'),('normal','Room temperature','#2c8bc3')]):
        v=arr(d[field]);low=np.quantile(v,d['q']);mean=np.mean(v)
        left=.096+.484*i
        top=axis(f,[left,.74,.377,.106])
        a=axis(f,[left,.16,.377,.542])
        top.boxplot(v,orientation='horizontal',patch_artist=True,widths=.63,boxprops={'fc':c,'alpha':.19,'lw':1},
            medianprops={'color':c,'lw':1.35},flierprops={'marker':'.','ms':1,'alpha':.22,'mec':c})
        top.set_title(title,weight='bold',fontsize=10,pad=8)
        top.axis('off')
        x=np.linspace(v.min(),v.max(),260)
        a.hist(v,bins=d['bins'],density=True,color=c,alpha=.32,edgecolor='white',lw=.25)
        a.plot(x,density(v,x),color=c,lw=1.43)
        a.axvline(mean,c='#282e2e',ls='--',lw=1,label=f'Mean {mean:.1f}')
        a.axvline(low,c='#af7028',ls=':',lw=1.4,label=f'P{d["q"]*100:g}  {low:.1f}')
        a.set(ylabel='Density',xlabel='Time to empty (min)',xlim=(v.min()-.018*np.ptp(v),v.max()+.034*np.ptp(v)))
        top.set_xlim(a.get_xlim())
        a.set_ylim(0,a.get_ylim()[1]*1.24)
        a.yaxis.set_major_formatter(ticker.FormatStrFormatter('%.3f'))
        a.legend(loc='upper right',fontsize=7.2,labelspacing=.3)
        out[field]=dict(n=len(v),mean=mean,quantile=low,median=np.median(v))
    return out

plot = monte_carlo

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
