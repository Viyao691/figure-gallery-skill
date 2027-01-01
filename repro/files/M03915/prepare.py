"""将自行取得且获准使用的 2020_Problem_D_DATA.zip 放在 inputs 目录，按 prepare.py 的筛选和聚合规则制表。
python prepare.py --root "./inputs" --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def passing(root,uid):
    import pandas as pd
    with zipfile.ZipFile(root/'2020_Problem_D_DATA.zip') as z:
        raw=z.read(next(p for p in z.namelist() if p.endswith('fullevents.csv' if uid=='M03919' else 'passingevents.csv')))
    t=pd.read_csv(io.BytesIO(raw))
    df=t[t.TeamID=='Huskies'].copy()
    df['sender']=df.OriginPlayerID.str.replace('Huskies_','',regex=False)
    df['receiver']=df.DestinationPlayerID.str.replace('Huskies_','',regex=False)
    if uid=='M03919':
        groups=[]
        for role,name in zip(('G','D','M','F'),('Goalkeepers','Defenders','Midfielders','Forwards')):
            g=df[df.sender.str.startswith(role,na=False)]
            top=g.EventSubType.value_counts().index[:8].tolist()
            cm=pd.crosstab(g.sender,g.EventSubType).reindex(columns=top,fill_value=0)
            cm=cm.reindex(index=sorted(cm.index,key=lambda s:int(s[1:])))
            groups.append(dict(title=name,players=cm.index.tolist(),events=top,counts=cm.values.tolist()))
        return dict(groups=groups)
    if uid=='M03915':
        mat=df.groupby('MatchID').agg(a=('EventDestination_x','mean'),b=('EventOrigin_x','mean'))
        return dict(match=mat.index.tolist(),attack=(mat.a/100).tolist(),defence=(1-mat.b/100).tolist())
    if uid=='M03905':
        df=df[df.MatchID==1].copy()
        pos=df.groupby('sender')[['EventOrigin_x','EventOrigin_y']].mean()
        top=df.sender.value_counts().index[:11].tolist()
        sub=df[df.sender.isin(top)&df.receiver.isin(top)]
        cm=pd.crosstab(sub.sender,sub.receiver).reindex(index=top,columns=top,fill_value=0)
        return dict(players=top,points=pos.loc[top].round(3).values.tolist(),passes=cm.values.tolist(),threshold=4)
    players=sorted(set(df.sender.dropna())|set(df.receiver.dropna()),key=lambda k:(k[0],int(k[1:])))
    cm=pd.crosstab(df.sender,df.receiver).reindex(index=players,columns=players,fill_value=0)
    return dict(players=players,passes=cm.values.tolist())

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M03915 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M03915', '_demo': False, '_source': 'attachment', 'canvas_in': [6.53, 6.02]},**passing(opt.root,'M03915')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
