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

# Positions use metres from the upper left of a 105 × 68 m pitch.
scale, left, top = 6.0, 30, 96
pos = {p: (left + x*scale, top + y*scale) for p, (x, y) in data["positions_m"].items()}
passes = data["passes"]  # [sender, receiver, completed passes]
if not passes or any(a == b or n <= 0 or not isinstance(n, int) for a,b,n in passes):
    raise ValueError("Each directed pair must have a positive integer count.")
if len({(a,b) for a,b,n in passes}) != len(passes):
    raise ValueError("Aggregate duplicate directed pairs before plotting.")
if any(not (0 <= x <= 105 and 0 <= y <= 68) for x,y in data["positions_m"].values()):
    raise ValueError("Position outside the pitch.")

text(30, 84, "Mean player positions", 16, slate)
text(660, 84, "Direction of play  →", 16, slate, "end")
grass = "#b6d4d8"
rect(left, top, 630, 408, "#eef8f8")
for i in range(0, 10, 2):
    rect(left + i*63, top, 63, 408, "#e5f3f4")
rect(left, top, 630, 408, "none", stroke=grass, stroke_width=2)
line(345, top, 345, top + 408, grass, 2)
circle(345, 300, 54.9, "none", stroke=grass, stroke_width=2)
circle(345, 300, 3, grass)
for goal, side in ((30, 1), (660, -1)):
    for depth, half in ((99, 120.96), (33, 54.96)):
        rect(min(goal, goal + side*depth), 300 - half, depth, half*2,
             "none", stroke=grass, stroke_width=2)
    circle(goal + 66*side, 300, 3, grass)
    path(f"M{goal+99*side} 256.13 Q{goal+142*side} 300 {goal+99*side} 343.87",grass,2)

peak = max(n for a,b,n in passes)
involved = {p: sum(n for a,b,n in passes if p in (a,b)) for p in pos}
radius = {p: sqrt(12**2 + 20**2*n/max(involved.values())) for p,n in involved.items()}
for a,b,n in sorted(passes, key=lambda item:item[2]):
    x1,y1 = pos[a]
    x2,y2 = pos[b]
    length = hypot(x2-x1,y2-y1)
    if length <= radius[a]+radius[b]+16:
        raise ValueError("Player positions too close. Spread the nodes.")
    dx,dy = (x2-x1)/length,(y2-y1)/length
    offset = 6 if any((s,t)==(b,a) for s,t,_ in passes) else 0
    width = 9*n/peak
    color = orange if n==peak else "#246baa"
    head = width*.5 + 4

    def pt(distance, shift=0):
        return x1+distance*dx-(offset+shift)*dy,y1+distance*dy+(offset+shift)*dx

    end = length-radius[b]-4
    line(*pt(0), *pt(end-1.4*head), color, width, opacity=.80)
    arr = [pt(end),pt(end-1.45*head,-head),pt(end-1.45*head,head)]
    shape("polygon",points=" ".join(f"{x:.2f},{y:.2f}" for x,y in arr), fill=color)
for p,(x,y) in pos.items():
    circle(x,y,radius[p],ink,stroke="white",stroke_width=2.6)
    text(x,y+5.5,p,16,"white","middle",700)

text(698, 128, "Leading links", 21, weight=700)
text(698, 157, "Completed passes", 17, slate)
for row,(a,b,n) in enumerate(sorted(passes,key=lambda r:-r[2])[:4]):
    y = 202+row*58
    text(698,y,f"{a}  →  {b}",19,weight=600)
    text(930,y,n,19,ink,"end",700)
    rect(698,y+10,232,8,"#e9f0f7",rx=3)
    rect(698,y+10,232*n/peak,8,orange if n==peak else blue,rx=3)
line(698,428,934,428)
text(698,457,"Wider arrows show more",16,slate)
text(698,480,"passes. Larger circles mark",16,slate)
text(698,503,"more sent or received.",16,slate)

ElementTree(svg).write(BASE / "preview.svg", encoding="utf-8", xml_declaration=True)
