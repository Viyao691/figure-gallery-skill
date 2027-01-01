"""将自行取得且获准使用的 2026_MCM_Problem_C_Data.csv 放在 inputs 目录，按 prepare.py 的筛选和聚合规则制表。
python prepare.py --root "./inputs" --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def dance(root,uid):
    import pandas as pd
    df=pd.read_csv(root/'2026_MCM_Problem_C_Data.csv',encoding='utf8',encoding_errors='replace')
    if uid=='M09333':
        return dict(seasons=sorted(map(int,df.season.unique())),
                    ages=[g.celebrity_age_during_season.astype(int).tolist() for _,g in df.groupby('season')])
    if uid=='M09378':
        out=[]; nums=[]
        for season,g in df.groupby('season'):
            scores=g.filter(regex=r'^week\d+_judge\d+_score$').to_numpy(dtype=float).reshape(len(g),11,4)
            counts=(np.nansum(scores,axis=2)>0).sum(axis=0)
            eliminated=[int((g.results=='Eliminated Week '+str(w)).sum())for w in range(1,12)]
            nums.append(int(season));out.append(dict(active=counts.tolist(),eliminated=eliminated))
        return dict(seasons=nums,weeks=out)
    if uid in ('M09152','M09185'):
        score=df.filter(regex=r'^week\d+_judge\d+_score$').to_numpy(dtype=float).reshape(len(df),11,4)
        active=(np.nansum(score,axis=2)>0)
        first=score[:,0]
        ranks=1-(df.placement-1)/(df.groupby('season').season.transform('size')-1)
        return dict(age=df.celebrity_age_during_season.astype(int).tolist(),season=df.season.astype(int).tolist(),
                    first_mean=np.nanmean(first,axis=1).round(5).tolist(),first_sd=np.nanstd(first,axis=1).round(5).tolist(),
                    first_judges=np.isfinite(first).sum(axis=1).tolist(),active=active.sum(axis=1).tolist(),
                    final_percentile=(100*ranks).round(5).tolist(),first_share=(100*pd.Series(np.nanmean(first,axis=1))/pd.Series(np.nanmean(first,axis=1)).groupby(df.season).transform('sum')).round(5).tolist())
    rows=[]
    short={'Actor/Actress':'Actor','Athlete':'Athlete','TV Personality':'Reality TV','Singer/Rapper':'Musician',
           'Musician':'Musician','Model':'Model','Comedian':'Comedian'}
    for season,g in df.groupby('season'):
        for week in range(1,12):
            a=g.filter(regex='^week'+str(week)+'_judge').mean(axis=1)
            mask=a>0
            scores=a[mask]
            if len(scores)<2 or scores.std(ddof=0)==0: continue
            z=(scores-scores.mean())/scores.std(ddof=0)
            for i,v in z.items():
                r=df.loc[i]
                rows.append([int(season),week,short.get(r.celebrity_industry,'Other'),int(r.celebrity_age_during_season),
                             round(float(v),6),round(float(100*scores[i]/scores.sum()),6),int(r.placement)])
    return dict(columns=['season','week','industry','age','z','share_pct','placement'],observations=rows)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M09333 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M09333', '_demo': False, '_source': 'attachment', 'canvas_in': [10.12, 4.84]},**dance(opt.root,'M09333')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
