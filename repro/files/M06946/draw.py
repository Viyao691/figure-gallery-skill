"""M06946  上排小提琴图，中排密度曲线，下排联合密度热图与边际直方图
2023C  2322645  Figure 10  ·  PDF 17
由同一份每日作答分布，同时读出七类比例的形状、数量差别及第四轮与第五轮的关联。
首行七把不同填色的小提琴和中位点，中排两台阶密度图分别画估计人数和比例，下排左侧深紫黄二维频数格，右侧为空心黑线直方图。边界、刻度与图例尽量细。
原图为后验抽样。本例取附件经验分布。人数由总量乘四舍五入比例估算，末窗显示在第 4 或 5 次猜中时，第 4 次所占份额。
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


ID = 'M06946'
SIZE = (7.18, 8.25)
FIELD = 'tries.6.3'
CHANGE = '+14'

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


def outcomes(d):
    z=arr(d['tries'])
    if z.shape!=(len(d['dates']),7) or np.any((z<0)|(z>100)):
        raise ValueError('每期须有七个百分数，依次为 1 到 6 次及 X')
    return z


def vector_key(fig,artist,**kwargs):
    """以矢量条带保存连续色标，便于放大或改色。"""
    cb=fig.colorbar(artist,**kwargs)
    if cb.solids is not None:
        cb.solids.set_rasterized(False)
        cb.solids.set_edgecolor('face')
        cb.solids.set_linewidth(.1)
    return cb


def distribution_board(f,d):
    z=outcomes(d)/100;y=arr(d['reports']);c=['#b285ce','#6a70aa','#e25ca7','#98bb58','#e4b829','#ad7732','#7e8590']
    ax=axis(f,[.115,.715,.84,.228])
    v=ax.violinplot(z,widths=.78,showextrema=True)
    for body,col in zip(v['bodies'],c):body.set(facecolor=col,edgecolor=INK,alpha=.66,lw=.7)
    for name in ('cbars','cmins','cmaxes'):v[name].set(color='#26333c',lw=.65)
    ax.scatter(np.arange(1,8),np.median(z,axis=0),s=10,color=INK,zorder=4)
    ax.set_xticks(range(1,8),d['names']);ax.set(ylabel='Reported share',title='Observed distribution by number of tries')
    for i,(values,label) in enumerate([(z*y[:,None],'Estimated reports'),(z,'Share of reports')]):
        a=axis(f,[.113+.481*i,.397,.352,.225])
        edges=np.linspace(0,values.max()*1.02,42)
        for j,col in enumerate(c):a.hist(values[:,j],bins=edges,density=True,histtype='step',color=col,lw=1,label=d['names'][j])
        a.tick_params(labelsize=7);a.set(xlabel=label,ylabel='Density')
        a.legend(loc='upper right',ncol=2,fontsize=6,handlelength=1.1,columnspacing=.7,labelspacing=.22)
        if not i:a.ticklabel_format(axis='y',style='sci',scilimits=(-2,2),useMathText=True)
    a=axis(f,[.113,.088,.315,.215])
    h=a.hist2d(z[:,3],z[:,4],bins=23,cmap='viridis')
    vector_key(f,h[3],cax=f.add_axes([.44,.088,.013,.215]))
    a.set(xlabel='Share in 4 tries',ylabel='Share in 5 tries')
    b=axis(f,[.594,.088,.352,.215])
    den=z[:,3]+z[:,4];ratio=z[den>0,3]/den[den>0]
    b.hist(ratio,bins=32,histtype='step',color='#202020',lw=1,density=True)
    b.set(xlabel='4 tries / (4 + 5 tries)',ylabel='Density')
    return dict(n=len(z),median=np.median(z,axis=0),joint_count=h[0].sum(),conditional_mean=ratio.mean())

plot = distribution_board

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
