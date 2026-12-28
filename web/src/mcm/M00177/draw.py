"""Independent plotting demonstration using synthetic observations.
Edit data.json, keep its units and dimensions consistent, then run python draw.py.
Set "_demo" to false only after replacing the complete demonstration dataset.
"""
import json
from pathlib import Path
from math import *
from xml.etree.ElementTree import Element, SubElement, ElementTree

BASE = Path(__file__).resolve().parent
data = json.loads((BASE / "data.json").read_text(encoding="utf-8-sig"))
ink, slate, grid = "#162e4c", "#536b85", "#dce6f0"
blue, orange, teal = "#226aca", "#d96030", "#118981"
svg = Element("svg", xmlns="http://www.w3.org/2000/svg", width="960", height="540",
              viewBox="0 0 960 540", **{"font-family": "Arial, sans-serif"})
SubElement(svg, "title").text = data["title"]


def num(value):
    return str(round(value, 3)) if isinstance(value, float) else str(value)


def shape(tag, **attrs):
    return SubElement(svg, tag, {k.replace("_", "-"): num(v) for k, v in attrs.items()})


def rect(x, y, w, h, color, **options):
    return shape("rect", x=x, y=y, width=w, height=h, fill=color, **options)


def circle(x, y, r, color, **options):
    return shape("circle", cx=x, cy=y, r=r, fill=color, **options)


def path(d, color="none", width=1, fill="none", **options):
    return shape("path", d=d, fill=fill, stroke=color, stroke_width=width, **options)


def line(x1, y1, x2, y2, color=grid, width=1, **options):
    return shape("line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=width, **options)


def text(x, y, content, size=17, color=ink, align="start", weight=400, **options):
    shape("text", x=x, y=y, fill=color, font_size=size, text_anchor=align,
          font_weight=weight, **options).text = str(content)


rect(0, 0, 960, 540, "white")
text(26, 41, data["title"], 29, weight=700)
if data.get("_demo", True):
    text(934, 38, "SIMULATED DATA", 14, slate, "end", 600)
line(26, 60, 934, 60)

# Rows give the daily hard-mode count, then counts of players who solved
# on attempts 1..6 and those who failed. Hard mode is a subset of all plays.
rows=[]
for record in data["daily_counts"]:
    hard,*outcomes=record
    if len(outcomes)!=7 or any(x<0 for x in record) or hard>sum(outcomes):
        raise ValueError("Check the eight counts in each daily record.")
    rows.append([sum(outcomes),hard,*outcomes])
if len(rows)<2:
    raise ValueError("At least two days are required.")

def corr(a,b):
    ax, bx=sum(a)/len(a),sum(b)/len(b)
    u,v=[x-ax for x in a],[x-bx for x in b]
    denom=sqrt(sum(x*x for x in u)*sum(y*y for y in v))
    return sum(x*y for x,y in zip(u,v))/denom if denom else None

def tint(r):
    if r is None:
        return "#e6e8eb"
    end=(19,87,159) if r>=0 else (184,58,24)
    return "#"+"".join(f"{round(a+abs(r)*(b-a)):02x}" for a,b in zip((248,250,252),end))

labels=["All","Hard","1","2","3","4","5","6","Miss"]
features=list(zip(*rows))
for row,a in enumerate(features):
    y=120+43*row
    text(87,y+27,labels[row],16,ink,"end",600)
    for col,b in enumerate(features):
        x=101+65*col
        if row==0:
            text(x+32,104,labels[col],16,ink,"middle",600)
        r=corr(a,b)
        fill="white" if r is not None and abs(r)>.61 else ink
        rect(x,y,64,42,tint(r),rx=2)
        text(x+32,y+27,f"{r:.2f}" if r is not None else "–",16,fill,"middle",600)

text(725,146,"Pearson correlation",20,weight=700)
text(725,175,f"{len(rows)} days of play",17,slate)
for i in range(100):
    rect(725+i*2,204,2.05,18,tint((i-49.5)/49.5))
for x,t in [(725,"−1"),(825,"0"),(925,"+1")]:
    text(x,246,t,15,slate,"middle")
line(725,279,930,279)
for k,(label,meaning) in enumerate([("All / Hard","Total / hard-mode plays"),
                                   ("1 to 6","Solved on that attempt"),
                                   ("Miss","No solution in six tries")]):
    y=319+74*k
    text(725,y,label,18,weight=700)
    text(725,y+24,meaning,16,slate)

ElementTree(svg).write(BASE / "preview.svg", encoding="utf-8", xml_declaration=True)
