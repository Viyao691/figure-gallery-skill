"""将自行取得且获准使用的 2025_Problem_C_Data.zip 放在 inputs 目录，按 prepare.py 的筛选和聚合规则制表。
python prepare.py --root "./inputs" --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def olympics(root,uid):
    import pandas as pd
    with zipfile.ZipFile(root/'2025_Problem_C_Data.zip') as z:
        def table(name):
            raw=z.read(next(n for n in z.namelist() if n.endswith(name+'.csv')))
            return pd.read_csv(io.BytesIO(raw),encoding='utf-8-sig',encoding_errors='replace')
        if uid=='M08522':
            a=table('summerOly_athletes')
            years=[1924,1928,1932,1936,1948,1952,1956,1960]
            return dict(years=years,teams=[int(a.loc[a.Year==y,'NOC'].nunique()) for y in years])
        if uid=='M08541':
            a=table('summerOly_athletes')
            sub=a[a.Year==2024]
            sports=['Athletics','Swimming','Judo','Weightlifting','Cycling','Shooting']
            teams=['USA','CHN','FRA']
            mat=[[int(((sub.NOC==c)&(sub.Sport.str.startswith(s) if s=='Cycling' else sub.Sport==s)).sum()) for s in sports]for c in teams]
            return dict(teams=teams,sports=sports,entries=mat)
        med=table('summerOly_medal_counts')
    med.NOC=med.NOC.str.strip()
    labels={'USA':'United States','CHN':'China','JPN':'Japan','AUS':'Australia','FRA':'France','NED':'Netherlands',
            'GBR':'Great Britain','KOR':'South Korea','ITA':'Italy','GER':'Germany','CAN':'Canada','BRA':'Brazil',
            'KEN':'Kenya','ESP':'Spain','NZL':'New Zealand','HUN':'Hungary','SWE':'Sweden','POL':'Poland'}
    def row(c,y):
        v=med.loc[(med.Year==y)&(med.NOC==labels[c]),['Gold','Silver','Bronze']]
        if len(v)!=1:
            raise ValueError(f'{c} {y} 匹配到 {len(v)} 行，不自动补零')
        return [int(x) for x in v.iloc[0]]
    if uid in ('M08686','M08444'):
        if uid=='M08686':return dict(gold=med.Gold.tolist(),total=med.Total.tolist())
        a=med.loc[med.Year==2020].set_index('NOC')
        b=med.loc[med.Year==2024].set_index('NOC')
        both=sorted(set(a.index)&set(b.index))
        return dict(countries=both,old=a.loc[both,['Gold','Total']].values.tolist(),new=b.loc[both,['Gold','Total']].values.tolist())
    if uid=='M08454':
        return dict(series=[dict(team=c,host=y,years=years,counts=[row(c,i) for i in years]) for c,y,years in [
            ('USA',1984,[1972,1976,1984,1988,1992]),('JPN',2020,[2012,2016,2020,2024])]])
    if uid in ('M08678','M08523','M08691'):
        dates=list(sorted(map(int,med.loc[med.NOC==labels['USA'],'Year'].unique())))
        if uid=='M08523':dates=[y for y in dates if y>=1952]
        return dict(years=dates,counts=[row('USA',y) for y in dates],missing=[1980],bounds=[90,100])
    targets={
        'M08689':(['USA','CHN','JPN','GBR','AUS','FRA'],[2024]),
        'M08684':(['USA','CHN','GBR','AUS','JPN','GER','FRA'],[2008,2012,2016,2020,2024]),
        'M08434':(['USA','CHN','JPN','AUS','FRA','NED','GBR','KOR','ITA','GER'],[2024]),
        'M08527':(['USA','CHN','GBR','AUS','FRA','NED'],[2012,2016,2020,2024]),
        'M08525':(['USA','CHN','GBR','AUS','FRA','NED','ITA','JPN','GER','KOR','CAN','BRA','NZL','HUN'],[2008,2012,2016,2020,2024])}
    ids,years=targets[uid]
    return dict(codes=ids,labels=[labels[c] for c in ids],years=years,counts=[[row(c,y) for y in years]for c in ids])

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M08434 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M08434', '_demo': False, '_source': 'attachment', 'canvas_in': [10.48, 4.92]},**olympics(opt.root,'M08434')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
