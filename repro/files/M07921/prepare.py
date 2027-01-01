"""将自行取得且获准使用的 Wimbledon_featured_matches.csv 放在 inputs 目录，按 prepare.py 的筛选和聚合规则制表。
python prepare.py --root "./inputs" --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def tennis(root,uid):
    import pandas as pd
    df=pd.read_csv(root/'Wimbledon_featured_matches.csv')
    missing=['serve_width','serve_depth','speed_mph','return_depth']
    if uid=='M07803':
        return dict(fields=missing,counts=df[missing].isna().sum().tolist(),n=len(df))
    if uid=='M07832':
        return dict(fields=missing[2:],missing=df[missing[2:]].isna().astype(int).values.tolist())
    if uid=='M07831':return dict(distance=df.p1_distance_run.to_list(),rallies=df.rally_count.to_list(),q=0.985)
    if uid in ('M07921','M07820','M07864'):
        if uid=='M07864':
            cols=['p1_distance_run','p2_distance_run','p1_break_pt','p2_break_pt','p1_break_pt_won','p2_break_pt_won','p1_break_pt_missed','p2_break_pt_missed','p1_winner','p2_winner']
        else:
            cols=['p1_distance_run','p2_distance_run','rally_count','serve_no','p1_ace','p2_ace',
                  'p1_double_fault','p2_double_fault','p1_winner','p2_winner','p1_unf_err','p2_unf_err','p1_net_pt','p2_net_pt']
            if uid=='M07820':
                cols+=['p1_net_pt_won','p2_net_pt_won','p1_break_pt','p2_break_pt','p1_break_pt_won','p2_break_pt_won','p1_break_pt_missed','p2_break_pt_missed','p1_points_won','p2_points_won']
        # Standardised sufficient statistics retain the correlation and pair counts.
        return dict(fields=cols,corr=df[cols].corr().round(8).values.tolist(),n=len(df))
    z=df.loc[df.match_id.eq('2023-wimbledon-1701')].sort_values('point_no')
    return dict(elapsed=pd.to_timedelta(z.elapsed_time).dt.total_seconds().astype(int).tolist(),
                winner=z.point_victor.tolist(),server=z.server.tolist(),sets=z.set_no.tolist(),
                game=z.game_no.tolist(),window=21)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M07921 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M07921', '_demo': False, '_source': 'attachment', 'canvas_in': [7.25, 6.58]},**tennis(opt.root,'M07921')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
