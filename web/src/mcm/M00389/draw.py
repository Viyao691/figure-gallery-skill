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

# Each record describes one equally weighted observation.
values=sorted(data["values"])
total,n=sum(values),len(values)
if n<10 or total<=0 or not all(isfinite(v) and v>=0 for v in values):
    raise ValueError("Provide at least ten nonnegative observations with a positive sum.")
shares=[0.0]
for value in values:
    shares.append(shares[-1]+value/total)
gini=1-sum(x+y for x,y in zip(shares,shares[1:]))/n

def at(q):
    # Linear interpolation permits nonintegral quantile boundaries.
    i=q*n
    low,high=floor(i),ceil(i)
    return shares[low]+(i-low)*(shares[high]-shares[low])

def x(q):return 91+457*q
def y(q):return 448-336*q

for k in range(6):
    q=k/5
    line(x(q),y(0),x(q),y(1))
    line(x(0),y(q),x(1),y(q))
    text(x(q),475,f"{q:.0%}",15,slate,"middle")
    text(78,y(q)+5,f"{q:.0%}",15,slate,"end")
line(x(0),y(0),x(1),y(0),slate)
line(x(0),y(0),x(0),y(1),slate)
text(319,513,"Population share, lowest first",17,ink,"middle")
text(22,280,"Cumulative value share",17,ink,"middle",transform="rotate(-90 22 280)")
coords="M"+" L".join(f"{x(i/n):.2f} {y(q):.2f}" for i,q in enumerate(shares))
path(coords+" Z",fill="#d2eaff",opacity=.88)
line(x(0),y(0),x(1),y(1),"#506986",2.5,stroke_dasharray="9 6")
path(coords,blue,4)
for i in range(1,10):
    circle(x(i/10),y(at(i/10)),4.8,blue,stroke="white",stroke_width=1.4)
text(111,139,f"Gini = {gini:.3f}",20,weight=700)
text(111,165,f"{n} observations",16,slate)
line(91,84,124,84,blue,3.5)
text(138,89,"Observed share",16)
line(321,84,356,84,"#506986",2.5,stroke_dasharray="8 6")
text(368,89,"Equal share",16)

text(607,111,"Share by decile",20,weight=700)
vals=[at((i+1)/10)-at(i/10) for i in range(10)]
for i,share in enumerate(vals):
    cy=149+i*32
    text(640,cy+6,f"D{i+1}",15,ink,"end")
    rect(651,cy-9,202*share/max(vals),18,orange if i==9 else blue,rx=2)
    text(923,cy+6,f"{share:.1%}",16,ink,"end",600)
equal_x=651+202*.10/max(vals)
line(equal_x,133,equal_x,453,slate,1.6,stroke_dasharray="4 3")
text(607,488,"Dashed line marks the 10% share",16,slate)
text(607,512,"under equal allocation.",16,slate)

ElementTree(svg).write(BASE / "preview.svg", encoding="utf-8", xml_declaration=True)
