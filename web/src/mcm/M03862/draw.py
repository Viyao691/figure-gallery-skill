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

# Each topic is [horizontal coordinate, vertical coordinate, term count].
# Coordinates are inputs from an external projection, scaled to [-1,1].
topics,focus,terms=data["topics"],data["focus"],data["terms"]
if not 1<=focus<=len(topics) or not 1<=len(terms)<=9:
    raise ValueError("Select a topic by its 1-based index and provide 1–9 terms.")
if any(n<=0 or abs(x)>1 or abs(y)>1 for x,y,n in topics):
    raise ValueError("Topic coordinates must lie in [-1,1] with positive counts.")
if any(v<0 or v>t or t<=0 for label,v,t in terms):
    raise ValueError("Each selected count must lie between zero and the corpus count.")
if sum(v for label,v,t in terms)>topics[focus-1][2]:
    raise ValueError("The selected term count exceeds this topic's total.")
peak=max(n for x,y,n in topics)
total=sum(n for x,y,n in topics)
text(28,100,"Topic projection",20,ink,weight=700)
text(28,127,"Area represents the number of terms",16,slate)
text(510,100,f"Topic {focus}   /   {topics[focus-1][2]/total:.1%} of all terms",20,ink,weight=700)
for x,c,label in [(510,orange,"In topic"),(637,"#96bedd","In corpus")]:
    rect(x,117,18,10,c)
    text(x+27,128,label,16,slate)

line(37,318,443,318,"#bfccdb",1.5)
line(241,151,241,483,"#bfccdb",1.5)
text(431,340,"X",15,slate)
text(226,165,"Y",15,slate)
for i,(a,b,n) in enumerate(topics,1):
    x,y=241+a*146,318-b*110
    c=orange if i==focus else blue
    radius=58*sqrt(n/peak)
    circle(x,y,radius,c,opacity=.30 if i!=focus else .84)
    circle(x,y,radius,"none",stroke=c,stroke_width=1.7)
    text(x,y+6,i,19,"white" if i==focus else ink,"middle",700)

line(470,91,470,488)
peak=max(t for label,v,t in terms)
for i,(label,v,t) in enumerate(sorted(terms,key=lambda r:-r[1])):
    y=171+i*315/max(1,len(terms)-1)
    text(601,y+5,label,16,ink,"end")
    rect(615,y-10,t/peak*260,20,"#bcd9f0",rx=2)
    rect(615,y-5,v/peak*260,10,orange,rx=1)
    text(928,y+6,v,17,ink,"end",600)
text(768,523,"Term counts in selected topic",16,slate,"middle")

ElementTree(svg).write(BASE / "preview.svg", encoding="utf-8", xml_declaration=True)
