"""M03915  对手、传球及场别的联合分布
2020D  2008495  Figure 12  ·  PDF 11
把各场比赛的平均接球纵深与平均起传位置距对方底线的比例配对，检查分布形状。
深紫填色等高线置于主方图，浅色十字标出各场。顶部横向核密度、右侧竖向核密度和主图严格共轴，灰紫底板和白格线对齐。
沿用原图的二维加边际结构，横纵坐标改用可直接核算的位置均值，不是原文攻防模型。核密度仅在观测范围附近展示。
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


ID = 'M03915'
SIZE = (6.53, 6.02)
FIELD = 'attack.2'
CHANGE = '=0.66'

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


def density2(x,y,xx,yy,h=None):
    x=arr(x); y=arr(y)
    if len(x)!=len(y):raise ValueError('二维密度必须使用配对样本')
    sx,sy=h if h else (max(x.std()*len(x)**(-1/6),1e-8),max(y.std()*len(y)**(-1/6),1e-8))
    return (np.exp(-.5*((yy[:,None]-y)/sy)**2) @ np.exp(-.5*((x[:,None]-xx)/sx)**2))/(len(x)*sx*sy*2*np.pi)


def joint(f,d):
    x=arr(d['attack']);y=arr(d['defence'])
    grid=lambda a:np.linspace(max(0,a.min()-a.std()*1.22),min(1,a.max()+a.std()*1.22),144)
    gx=grid(x);gy=grid(y);den=density2(x,y,gx,gy)
    a=axis(f,[.137,.123,.663,.67]);top=axis(f,[.137,.811,.663,.151]);side=axis(f,[.817,.123,.133,.67])
    for ax in [a,top,side]:
        ax.set_facecolor('#ebebf2');ax.grid(color='white',lw=.65);ax.spines[:].set_visible(False)
    a.contourf(gx,gy,den,levels=9,cmap='Purples',alpha=.97)
    a.scatter(x,y,s=15,marker='+',c='white',linewidths=.82)
    a.set(xlabel='Mean reception depth',ylabel='Mean origin distance to far goal')
    top.fill_between(gx,0,density(x,gx),fc='#b7afd1',ec='#615688',alpha=.75)
    side.fill_betweenx(gy,0,density(y,gy),fc='#b7afd1',ec='#615688',alpha=.75)
    top.set(xlim=a.get_xlim(),yticks=[]);side.set(ylim=a.get_ylim(),xticks=[])
    for ax in [top,side]:ax.tick_params(labelleft=False,labelbottom=False,length=0)
    return dict(matches=len(x),means=[x.mean(),y.mean()],corr=np.corrcoef(x,y)[0,1])

plot = joint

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
