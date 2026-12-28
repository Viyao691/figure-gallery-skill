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

# Use predicted probabilities grouped by the true class. Ties enter the
# ROC path together. No classifier fitting or inference is performed.
pos,neg = data["positive_scores"],data["negative_scores"]
threshold=data["threshold"]
if not pos or not neg or not all(0<=s<=1 for s in [*pos,*neg,threshold]):
    raise ValueError("Supply both classes and probabilities in [0,1].")

def count_at(t):
    return sum(s>=t for s in pos),sum(s>=t for s in neg)

groups = {}
for k,values in enumerate([pos,neg]):
    for score in values:
        groups.setdefault(score,[0,0])[k]+=1
points=[(0,0)]
tp=fp=0
for score in sorted(groups,reverse=True):
    p,n=groups[score]
    tp+=p
    fp+=n
    points.append((fp/len(neg),tp/len(pos)))
area=sum((b-a)*(u+v)/2 for (a,u),(b,v) in zip(points,points[1:]))
tp,fp=count_at(threshold)
tn,fn=len(neg)-fp,len(pos)-tp

def xy(fpr,tpr):
    return 92+448*fpr,456-358*tpr

for k in range(6):
    u=k/5
    x,y=xy(u,u)
    line(x,98,x,456,grid,1.3)
    line(92,y,540,y,grid,1.3)
    text(x,481,f"{u:.1f}",16,slate,"middle")
    text(79,y+5,f"{u:.1f}",16,slate,"end")
line(92,98,92,456,slate,1.5)
line(92,456,540,456,slate,1.5)
text(316,518,"False positive rate",18,ink,"middle")
text(27,277,"True positive rate",18,ink,"middle",transform="rotate(-90 27 277)")
curve="M"+" L".join(f"{x:.3f} {y:.3f}" for x,y in (xy(*p) for p in points))
path(curve+" L540 456 Z",fill="#e8f3ff")
line(92,456,540,98,"#8098b2",2.2,stroke_dasharray="8 6")
path(curve,blue,4,stroke_linejoin="round")
circle(*xy(fp/len(neg),tp/len(pos)),8,orange,stroke="white",stroke_width=3)
line(341,391,378,391,blue,4)
text(389,397,f"AUC = {area:.3f}",18,weight=700)
line(341,424,378,424,"#8098b2",2.2,stroke_dasharray="8 6")
text(389,430,"Chance",17,slate)

circle(607,109,6,orange)
text(624,115,f"Threshold  {threshold:g}",20,weight=700)
text(765,164,"Predicted class",16,slate,"middle",600)
for col,t in enumerate(("Positive","Negative")):
    text(704+col*122,195,t,16,slate,"middle")
for row,t in enumerate(("Positive","Negative")):
    text(627,264+row*96,t,16,slate,"end")
text(566,304,"True class",15,slate,"middle",transform="rotate(-90 566 304)")
for k,(n,tag) in enumerate(zip([tp,fn,fp,tn],["TP","FN","FP","TN"])):
    row,col=divmod(k,2)
    x,y=646+122*col,212+96*row
    correct=row==col
    rect(x,y,116,90,"#2674bc" if correct else "#fce9dc",rx=4)
    color="white" if correct else "#9a421a"
    text(x+58,y+42,n,28,color,"middle",700)
    text(x+58,y+68,tag,15,color,"middle",600)
for i,(t,rate) in enumerate([("Sensitivity",tp/len(pos)),("Specificity",tn/len(neg))]):
    y=447+37*i
    text(621,y,t,18)
    text(883,y,f"{rate:.1%}",19,ink,"end",700)

ElementTree(svg).write(BASE / "preview.svg", encoding="utf-8", xml_declaration=True)
