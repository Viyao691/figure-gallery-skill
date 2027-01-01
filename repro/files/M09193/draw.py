"""M09193  不同规则下结果分布的小提琴图
2026C  2608773  Figure 7  ·  PDF 14
用同一批模拟评委和观众分数分别运行排名合并和比例合并。对读两种规则下末位选手的评委和观众标准分。
两组左右半提琴，左蓝对应排名，右砖红对应比例。两半使用同一核带宽和纵尺度。短黑线标四分位，黄色虚线标均值，灰色虚线贯穿零点，底部图例解释两种规则。
两条规则都在每个模拟周内选末位。固定输入和温度，报告末位不同的周数。标准化用同组均值与标准差，不声称估计真实观众票。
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


ID = 'M09193'
SIZE = (7.25, 4.92)
FIELD = 'temperature'
CHANGE = '=0.56'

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


def keybox(ax,items,**kwargs):
    handles=[patches.Patch(facecolor=c,label=t)for t,c in items]
    return ax.legend(handles=handles,**kwargs)


def split_violin(f,d):
    a=axis(f,[.113,.221,.843,.66],'y')
    x,y=arr(d['judge']),arr(d['fan']);n=np.arange(len(x))
    if x.shape!=y.shape:raise ValueError('分数组不匹配')
    rank=lambda v:v.argsort(axis=1).argsort(axis=1)
    def share(v):
        w=np.exp((v-v.max(1,keepdims=True))/d['temperature']);return w/w.sum(1,keepdims=True)
    # Stable leftmost tie-break in rank rule.
    ids=[np.argmin(rank(x)+rank(y),1),np.argmin(share(x)+share(y),1)]
    pal=['#154c87','#c94d39'];out={}
    for i,(m,key) in enumerate([(x,'Judges'),(y,'Audience')]):
        z=(m-m.mean(1,keepdims=True))/m.std(1,keepdims=True)
        groups=[z[n,j] for j in ids];grid=np.linspace(-3.1,2.1,241)
        widths=np.array([density(v,grid,.16) for v in groups]);widths*=.422/widths.max()
        for j,(v,w,col) in enumerate(zip(groups,widths,pal)):
            sign=2*j-1
            a.fill_betweenx(grid,i,i+w*sign,fc=col,ec='#242f3d',lw=.85)
            for p in np.quantile(v,[.25,.5,.75]):
                a.plot([i,i+sign*np.interp(p,grid,w)],[p,p],color='#192534',ls=':',lw=1.17)
            av=v.mean()
            a.plot([i,i+sign*np.interp(av,grid,w)],[av,av],color='#ffdd58',ls='--',lw=1.55)
        out[key]=[group.mean() for group in groups]
    a.axhline(0,color='#53626f',ls='--',lw=.61)
    a.set_xticks([0,1],['Judge score','Audience score'])
    a.set(xlim=(-.56,1.56),ylim=(-3.12,2.13),ylabel='Within-week standard score',title='Lowest-ranked contestants under two rules')
    keybox(a,[('Rank rule',pal[0]),('Share rule',pal[1])],loc='upper center',ncol=2,bbox_to_anchor=(.5,-.136))
    return dict(weeks=len(n),different=int(np.sum(ids[0]!=ids[1])),means=out)

plot = split_violin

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
