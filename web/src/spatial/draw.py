"""Rebuild editable vector figures from synthetic inputs. Python 3.10+, no packages."""
import argparse
import json
from pathlib import Path
from math import atan2, cos, exp, hypot, pi, sin, sqrt
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
INK, GRAY, GRID = "#152f43", "#475f72", "#d8e3e8"
TEAL, AMBER, AZURE = "#007675", "#bc530f", "#235899"


def element(parent, tag, **attrs):
    values = {k.replace("_", "-"): str(round(v, 2) if isinstance(v, float) else v)
              for k, v in attrs.items() if v is not None}
    return ET.SubElement(parent, tag, values)


def label(g, x, y, text, size=18, anchor="middle", color=INK, bold=False, **attrs):
    element(g, "text", x=x, y=y, font_size=size, text_anchor=anchor, fill=color,
            font_weight="bold" if bold else None, **attrs).text = str(text)


def line(g, x1, y1, x2, y2, color=GRID, width=1.3, dash=None):
    element(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color,
            stroke_width=width, stroke_dasharray=dash)


def box(g, x, y, w, h, color, **attrs):
    element(g, "rect", x=x, y=y, width=w, height=h, fill=color, **attrs)


def dot(g, x, y, r=6, color=TEAL, stroke="white"):
    element(g, "circle", cx=x, cy=y, r=r, fill=color, stroke=stroke, stroke_width=1.6)


def path(g, points, color, width=3, fill="none", dash=None):
    element(g, "polyline", points=" ".join(f"{x:.2f},{y:.2f}" for x, y in points),
            fill=fill, stroke=color, stroke_width=width, stroke_linejoin="round",
            stroke_dasharray=dash)


def figure(title):
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="800", height="500",
                      viewBox="0 0 800 500", role="img")
    root.set("font-family", "Arial, Helvetica, sans-serif")
    element(root, "title").text = title
    element(root, "desc").text = "Illustrative example with synthetic data."
    box(root, 0, 0, 800, 500, "white")
    label(root, 38, 43, title, 28, "start", bold=True)
    return root


def axis(g, left, ticks, unit, vertical_grid=False):
    right = 755
    def x(value):
        return left + (right - left) * (value - ticks[0]) / (ticks[-1] - ticks[0])

    for t in ticks:
        if vertical_grid:
            line(g, x(t), 105, x(t), 414)
        line(g, x(t), 414, x(t), 421, GRAY)
        label(g, x(t), 445, t, color=GRAY)
    line(g, left, 414, right, 414, GRAY)
    label(g, (left + right) / 2, 480, unit, 20)
    return x


def ordinate(g, ticks, unit):
    def y(value):
        return 414 - (value - ticks[0]) * 305 / (ticks[-1] - ticks[0])

    for t in ticks:
        if t != ticks[0]:
            line(g, 96, y(t), 755, y(t))
        label(g, 80, y(t) + 6, t, anchor="end", color=GRAY)
    label(g, 34, 261, unit, 20, transform="rotate(-90 34 261)")
    return y

# A fictional 60 by 40 km region. Nodes run west to east, south to north.
NODES = [
    [(4, 7), (13, 2), (28, 4), (45, 1), (54, 5)],
    [(2, 14), (17, 12), (32, 15), (44, 12), (57, 16)],
    [(5, 29), (15, 26), (27, 29), (42, 23), (59, 27)],
    [(10, 36), (18, 38), (31, 35), (42, 39), (54, 34)]
]
BLUES = ["#e4f2f3", "#aed9d9", "#64b7b6", "#267c8a", "#124062"]
ORANGE = "#e58537"


def canvas(title, caption):
    g = figure(title)
    label(g, 38, 79, caption, 18, "start", GRAY)
    return g


def point(x, y):
    return 42 + 8.45*x, 445 - 8.45*y


def districts(g, colors=None, project=point):
    centers = []
    for south, north in zip(NODES, NODES[1:]):
        for i in range(4):
            pts = [project(*p) for p in (south[i], south[i+1], north[i+1], north[i])]
            color = colors[len(centers)] if colors else "#edf3f4"
            path(g, pts + pts[:1], "white" if colors else "#a5b9c2", 2 if colors else 1.3, color)
            centers.append(tuple(sum(axis)/4 for axis in zip(*pts)))
    return centers


def scale(g):
    line(g, 60, 466, 144.5, 466, INK, 3)
    for a in (60, 144.5):
        line(g, a, 460, a, 469, INK, 2)
    label(g, 158, 472, "10 km", 17, "start")
    label(g, 545, 126, "N", 17, bold=True)
    path(g, [(537, 152), (545, 134), (553, 152), (545, 146), (537, 152)], INK, 1, INK)


def key(g, title, entries, y=168):
    label(g, 586, y, title, 18, "start", bold=True)
    for i, (color, name) in enumerate(entries, 1):
        h = y + i*34
        box(g, 586, h-15, 27, 20, color, stroke=GRID)
        label(g, 625, h+1, name, 17, "start")


def arrow(g, p, q, color, width=2, tip=10):
    a, b = q
    angle = atan2(b-p[1], a-p[0])
    line(g, *p, a-0.7*tip*cos(angle), b-0.7*tip*sin(angle), color, width)
    sides = [(a-tip*cos(t), b-tip*sin(t)) for t in (angle-.44, angle+.44)]
    path(g, [sides[0], q, sides[1]], "none", fill=color)


def geo_cloud(d):
    g = canvas("Canopy returns", "The same points in an oblique view and an east–west profile")
    def project(x, y, z):
        return 206 + 8*(x-y), 305 + 4*(x+y) - 7*z

    for t in range(0, 21, 5):
        line(g, *project(t, 0, 0), *project(t, 20, 0))
        line(g, *project(0, t, 0), *project(20, t, 0))
    line(g, *project(0, 20, 0), *project(0, 20, 30), GRAY)
    label(g, 142, 461, "East (m)", 17, transform="rotate(26.565 142 461)")
    label(g, 271, 461, "North (m)", 17, transform="rotate(-26.565 271 461)")
    for z in range(0, 31, 10):
        label(g, 35, project(0, 20, z)[1]+6, z, 15, "end", GRAY)
        y = 403-z*9
        line(g, 451, y, 751, y)
        label(g, 438, y+6, z, anchor="end", color=GRAY)
    for t in range(0, 21, 5):
        label(g, 451+t*15, 432, t, color=GRAY)
    label(g, 601, 466, "East (m)", 19)
    label(g, 391, 265, "Height (m)", 18, transform="rotate(-90 391 265)")
    for x, y, z in d["points"]:
        color = BLUES[min(4, 1+int(z/7))]
        line(g, *project(x,y,0), *project(x,y,z), "#cedee2", 1)
        dot(g, *project(x,y,z), 5.4, color)
        dot(g, 451+x*15, 403-z*9, 5.4, color)
    return g


def geo_pies(d):
    g = canvas("Electricity mix", "Each disk represents 100% of local generation")
    palette = [AZURE, ORANGE, TEAL]
    for (a, b), shares in zip(districts(g), d["percent"], strict=True):
        angle = -pi/2
        for pct, color in zip(shares, palette, strict=True):
            arc = [angle + 2*pi*pct/100*j/40 for j in range(41)]
            pts = [(a+31*cos(t), b+31*sin(t)) for t in arc]
            path(g, [(a,b), *pts, (a,b)], "white", 1.7, color)
            angle = arc[-1]
    key(g, "Source", zip(palette, d["sources"]))
    scale(g)
    return g


def geo_vector(d):
    g = canvas("Flow and tracer paths", "Velocity vectors in km/h and three simulated paths")
    cx, cy = d["center_km"]
    def velocity(x, y):
        k = d["rotation_per_hour"]
        return d["east_drift_kmh"]-k*(y-cy), k*(x-cx)

    for x in range(3, 60, 5):
        for y in range(3, 40, 5):
            u, v = velocity(x, y)
            arrow(g, point(x,y), point(x+u,y+v), "#82a0b0", 1.7, min(7, 3*hypot(u,v)))
    for x, y in d["start_km"]:
        pts = [point(x,y)]
        for _ in range(30*d["hours"]):
            u, v = velocity(x,y)
            x, y = x+u/30, y+v/30
            if not (0 <= x <= 60 and 0 <= y <= 40):
                break
            pts.append(point(x,y))
        path(g, pts, TEAL, 3.5)
        dot(g, *pts[0], 7, AMBER)
        dot(g, *pts[-1], 7, TEAL)
    arrow(g, (587, 183), (620.8, 183), GRAY, 2)
    label(g, 637, 189, "4 km/h", anchor="start")
    for i, (name, color) in enumerate([("Release", AMBER), ("Last position", TEAL)]):
        dot(g, 602, 239+i*43, 7, color)
        label(g, 627, 245+i*43, name, anchor="start")
    line(g, 60, 466, 144.5, 466, INK, 3)
    label(g, 158, 472, "10 km", 17, "start")
    return g


def geo_choropleth(d):
    g = canvas("Service access", "Share of households with access by district")
    values = d["access_pct"]
    levels = [min(4,int(v/20)) for v in values]
    centers = districts(g, [BLUES[j] for j in levels])
    for (a,b), v, k in zip(centers, values, levels):
        label(g, a, b+6, f"{v}%", 19, color="white" if k>=3 else INK, bold=True)
    key(g, "Access (%)", zip(BLUES, ["<20","20 to <40","40 to <60","60 to <80","80 to 100"]))
    scale(g)
    return g


def geo_area(d):
    g = canvas("Orchard footprint", "Each disk has the same map area as the orchards in its district")
    for (a,b), area in zip(districts(g), d["orchard_km2"], strict=True):
        dot(g, a, b, 8.45*sqrt(area/pi), "#9ad8c5", TEAL)
    label(g, 586, 158, "Orchards (km²)", 18, "start", bold=True)
    for y, value in zip([201, 263, 338], [10, 25, 50]):
        dot(g, 626, y, 8.45*sqrt(value/pi), "#9ad8c5", TEAL)
        label(g, 682, y+5, value, anchor="start")
    scale(g)
    return g


def geo_grid_series(d):
    g = canvas("Land cover across two decades", "Aligned 1 km cells at three survey dates")
    colors = ["#3479a5", "#258170", "#efdcad", "#9f4a2a"]
    for i, (year, rows) in enumerate(zip(d["years"],d["pixels"],strict=True)):
        left = 39+248*i
        label(g, left+114, 138, year, 21, bold=True)
        for row, values in enumerate(rows):
            for col, v in enumerate(values):
                box(g, left+19*col, 163+19*row, 18.6, 18.6, colors[int(v)])
    for i, name in enumerate(d["classes"]):
        box(g, 63+183*i, 424, 23, 23, colors[i])
        label(g, 98+183*i, 443, name, 19, "start")
    return g


def geo_bivariate(d):
    g = canvas("Survey participation", "District response rates and the number of replies")
    levels = [min(4,int(5*v/n)) for v,n in zip(d["responses"],d["invited"],strict=True)]
    centers = districts(g, [BLUES[j] for j in levels])
    for (a,b), replies in zip(centers, d["responses"]):
        dot(g, a, b, 1.22*sqrt(replies), ORANGE)
    key(g, "Response rate (%)", zip(BLUES, ["<20","20 to <40","40 to <60","60 to <80","80 to 100"]), 118)
    label(g, 586, 340, "Replies", 18, "start", bold=True)
    for x, value in zip([611, 710], [100, 500]):
        dot(g, x, 383, 1.22*sqrt(value), ORANGE)
        label(g, x, 433, value)
    scale(g)
    return g


def geo_uncertainty(d):
    g = canvas("Success rates and sampling uncertainty", "Independent binomial samples across 12 districts")
    n = d["sample_size"]
    p = [hits/total for hits,total in zip(d["successes"],n,strict=True)]
    error = [sqrt(v*(1-v)/size) for size,v in zip(n,p)]
    for left, title, vals, step in [(20, "Success (%)", p, 20), (410, "Standard error (pp)", error, 2)]:
        label(g, left+181, 139, title, 21, bold=True)
        levels = [min(4, int(v*100/step)) for v in vals]
        centers = districts(g, [BLUES[j] for j in levels], lambda x,y:(left+6*x,399-6*y))
        for (a,b), v, k in zip(centers, vals, levels):
            label(g, a, b+6, f"{100*v:.1f}", 16, color="white" if k >=3 else INK)
        for j,color in enumerate(BLUES):
            box(g, left+32+j*60, 429, 60, 16, color)
            label(g, left+32+j*60, 468, j*step, 16)
        if step == 20:
            label(g, left+332, 468, 100, 16)
    return g


def geo_change(d):
    g = canvas("Change in transit use", "Share of trips in year 2 minus share in year 1")
    colors = ["#ad4927","#eb9d60","#f5dab2","#edf2ef","#bbdcdd","#4a97ae","#185682"]
    delta = [b-a for a,b in zip(d["before_pct"],d["after_pct"],strict=True)]
    levels = [sum(v>=t for t in [-10,-5,-2,3,6,11]) for v in delta]
    centers = districts(g, [colors[k] for k in levels])
    for (a,b), v, k in zip(centers, delta, levels):
        label(g, a, b+7, f"{v:+}", 20, color="white" if k in (0,6) else INK, bold=True)
    key(g, "Change (pp)", zip(colors, ["<−10", "−10 to −6", "−5 to −3", "−2 to +2", "+3 to +5", "+6 to +10", ">+10"]), 134)
    scale(g)
    return g

def geo_passes(d):
    g = canvas("Passing network", "Average positions on a 105 × 68 m pitch")
    def xy(x,y):
        return 39 + x*5.1, 455 - y*5.1
    box(g, *xy(0,68), 535.5, 346.8, "#edf6f1", stroke="#93b3aa", stroke_width=2)
    line(g, *xy(52.5,0), *xy(52.5,68), "#93b3aa", 2)
    dot(g, *xy(52.5,34), 9.15*5.1, "none", "#93b3aa")
    for x in (0, 88.5):
        box(g, *xy(x,54.16), 16.5*5.1, 40.32*5.1, "none", stroke="#93b3aa", stroke_width=2)
    players = {int(j):xy(*p) for j,p in d["positions_m"].items()}
    for j,k,count in d["passes"]:
        a,b = players[j]
        c,e = players[k]
        theta = atan2(e-b,c-a)
        u,v = 19*cos(theta),19*sin(theta)
        arrow(g, (a+u,b+v), (c-u,e-v), TEAL, count/2, 10+count/3)
    for j,(a,b) in players.items():
        dot(g, a,b,17,INK)
        label(g, a,b+6, j, 17, color="white",bold=True)
    label(g, 607, 163, "Pass count", 18, "start", bold=True)
    for j,v in enumerate((4,10,16)):
        y = 210+j*43
        arrow(g, (607,y), (697,y), TEAL, v/2, 10+v/3)
        label(g, 717, y+6, v, anchor="start")
    arrow(g, (609,400), (754,400), GRAY)
    label(g, 680, 385, "Attack", 18)
    return g


def geo_river(d):
    g = canvas("River long profile", "Bed and water elevations relative to the same datum")
    x = axis(g,96,range(0,61,10),"Distance downstream (km)")
    y = ordinate(g,range(0,51,10),"Elevation (m)")
    def series(field):
        return [(x(k), y(h)) for k,h in zip(d["km"],d[field],strict=True)]
    bed, water = series("bed_m"), series("surface_m")
    path(g, [(96,413),*bed,(755,413)], "none", fill="#f5e6d1")
    path(g, water+bed[::-1], "none", fill="#a7dfe3")
    path(g, water, AZURE, 3)
    path(g, bed, "#865438", 3)
    for a,b in bed:
        dot(g,a,b,4.8,"#865438")
    for i, (name, color) in enumerate([("Water surface",AZURE),("River bed","#865438")]):
        line(g, 538, 140+35*i, 582, 140+35*i, color, 3)
        label(g, 595, 146+35*i, name, anchor="start")
    return g


def geo_outline(d):
    g = canvas("Shoreline movement", "Two lake boundaries surveyed at the same water level")
    districts(g)
    for code, color, fill, dash in [("before", AMBER, "#f9e4c4", "9 5"), ("after", AZURE, "#b5d9ec", None)]:
        pts = [point(*p) for p in d[code]]
        path(g, pts+[pts[0]],color,3,fill,dash)
    for j, (year,color,dash) in enumerate([(2000, AMBER, "9 5"), (2020, AZURE, None)]):
        y = 205+j*43
        line(g, 587, y, 648, y, color, 3, dash)
        label(g, 664, y+6, year, anchor="start")
    scale(g)
    return g


def geo_coverage(d):
    g = canvas("Clinic coverage after expansion", "Straight-line service radii and newly reached households")
    districts(g)
    r = d["radius_km"]
    for center in d["existing"]+[d["proposed"]]:
        a,b = point(*center)
        color = AMBER if center==d["proposed"] else AZURE
        element(g, "circle",cx=a,cy=b,r=8.45*r,stroke=color,stroke_width=2,
                fill=color,fill_opacity=.12)
        for dx,dy in ((9,0),(0,9)):
            line(g,a-dx,b-dy,a+dx,b+dy,color,5)
    for a,b in d["homes"]:
        old = any(hypot(x-a,y-b)<=r for x,y in d["existing"])
        x,y = d["proposed"]
        new = not old and hypot(a-x,b-y)<=r
        dot(g,*point(a,b),6,AMBER if new else INK)
    label(g, 593, 175, f"Radius {r} km", 19, "start", bold=True)
    for j, (color,desc) in enumerate([(AZURE, "In use"),(AMBER,"Proposed"),(AMBER,"Newly served"),(INK,"Other homes")]):
        y = 220+j*42
        if j<2:
            dot(g,610,y,11,"none",color)
        else:
            dot(g,610,y,6,color)
        label(g,634,y+5,desc,17,"start")
    scale(g)
    return g


def geo_sampling(d):
    g = canvas("Field sampling design", "Sites grouped by line transect")
    districts(g)
    for name, pts in d["transects"].items():
        a,b = point(*pts[0])
        c,e = point(*pts[-1])
        line(g, a,b,c,e,TEAL,2.5)
        for p in pts:
            dot(g,*point(*p),7,TEAL)
        label(g,c-8,e-16,name,18,bold=True)
    label(g,600,170,"Site count",19,"start",bold=True)
    for j,(name,pts) in enumerate(d["transects"].items()):
        y = 216+j*41
        label(g,600,y,name,18,"start",GRAY)
        box(g,630,y-15,13*len(pts),17,TEAL)
        label(g,738,y,len(pts),18)
    scale(g)
    return g


def geo_bars(d):
    g = canvas("Rainfall by station", "Both quarters share one vertical scale and a zero baseline")
    for (a,b),v,w in zip(districts(g),d["quarter_1"],d["quarter_2"],strict=True):
        z = b+21
        for i,(value,color) in enumerate([(v,AZURE),(w,ORANGE)]):
            box(g,a-17+18*i,z-value*.86,16,value*.86,color)
        line(g,a-22,z,a+22,z,GRAY,1.7)
    key(g, "Quarter", [(AZURE,"First"),(ORANGE,"Second")],140)
    for v in [0,40,80]:
        y = 373-.86*v
        line(g,600,y,617,y,GRAY)
        label(g,630,y+6,f"{v} mm",17,"start")
    line(g,610,304.2,610,373,GRAY)
    scale(g)
    return g


def field(g, f, edges, cell, levels=()):
    """Fill cells at their centers. Interpolate contour crossings along each edge."""
    for x in range(0,60,cell):
        for y in range(0,40,cell):
            value = f(x+cell/2,y+cell/2)
            box(g,*point(x,y+cell),cell*8.45+.22,cell*8.45+.22,BLUES[sum(value>=t for t in edges)])
    if levels:
        halo = element(g,"path",fill="none",stroke="white",stroke_width=3.4,opacity=.6)
        contour = element(g,"path",fill="none",stroke="#092138",stroke_width=1.65)
        segments = []
        for x in range(60):
            for y in range(40):
                corners = [(x,y),(x+1,y),(x+1,y+1),(x,y+1)]
                values = [f(a,b) for a,b in corners]
                for t in levels:
                    hits = []
                    for j,(a,b) in enumerate(corners):
                        low,high = values[j-1],values[j]
                        if (low<t) != (high<t):
                            u,v = corners[j-1]
                            k = (t-low)/(high-low)
                            hits.append(point(u+k*(a-u),v+k*(b-v)))
                    for (a,b),(c,e) in zip(hits[::2],hits[1::2]):
                        segments.append(f"M{a:.2f},{b:.2f}L{c:.2f},{e:.2f}")
        contour.set("d"," ".join(segments))
        halo.set("d",contour.get("d"))
    for x in range(0,61,10):
        label(g,*point(x,-2.6),x,15,color=GRAY)
    label(g,298,490,"East (km)",17)
    label(g,14,275,"North (km)",15,transform="rotate(-90 14 275)")
    for y in range(0,41,10):
        a,b = point(0,y)
        label(g,a-6,b+5,y,15,"end",GRAY)


def geo_stations(d):
    g = canvas("Temperature from station readings", "Inverse-distance weighting with power 2 on a 2 km grid")
    def estimate(x,y):
        total = weights = 0
        for a,b,v in d["stations"]:
            r2 = (a-x)**2 + (b-y)**2
            if not r2:
                return v
            total += v/r2
            weights += 1/r2
        return total/weights

    field(g,estimate,[20,22,24,26],2)
    for x,y,z in d["stations"]:
        a,b = point(x,y)
        dot(g,a,b,17,"white",INK)
        label(g,a,b+5,z,16,bold=True)
    key(g,"Temperature (°C)",zip(BLUES,["<20","20 to <22","22 to <24","24 to <26","≥26"]),134)
    label(g,586,367,"Circles show",17,"start",GRAY)
    label(g,586,391,"observations.",17,"start",GRAY)
    return g


def geo_isolines(d):
    g = canvas("Sound level contours", "Modeled levels and three thresholds on a local grid")
    def sound(x,y):
        return d["background_db"] + x*d["east_gain_db"] + d["north_wave_db"]*sin(2*pi*y/d["period_km"])

    field(g,sound,[50,55,65,70],4,d["levels_db"])
    key(g,"Level (dB)",zip(BLUES,["<50","50 to <55","55 to <65","65 to <70","≥70"]),134)
    for t in d["levels_db"]:
        x = (t-sound(0,21))/d["east_gain_db"]
        a,b = point(x,21)
        box(g,a-14,b-12,28,24,"white")
        label(g,a,b+6,t,16,bold=True)
    return g


def geo_topography(d):
    g = canvas("Land elevation", f"Two model peaks with contours every {d['contour_step_m']} m")
    def elevation(x,y):
        return sum(h*exp(-((x-a)**2+(y-b)**2)/(2*s**2)) for a,b,h,s in d["peaks"])

    field(g,elevation,[100,200,350,500],1,range(d["contour_step_m"],801,d["contour_step_m"]))
    key(g,"Elevation (m)",zip(BLUES,["<100","100 to <200","200 to <350","350 to <500","≥500"]),134)
    return g


def geo_distance(d):
    g = canvas("Train movements", "Horizontal segments show station dwell time")
    x = axis(g,96,range(0,91,15),"Time from first departure (min)")
    y = ordinate(g,d["stations_km"],"Distance (km)")
    for i,trip in enumerate(d["trips"]):
        color = [AZURE,AMBER,TEAL][i]
        pts = [(x(a),y(b)) for a,b in trip]
        path(g,pts,color,3.5)
        for a,b in pts:
            dot(g,a,b,4.4,color)
        line(g,468+i*101,74,502+i*101,74,color,3.5)
        label(g,514+i*101,80,f"T{i+1}",18,"start")
    return g


def geo_track(d):
    g = canvas("Survey flight path", "Numbered waypoints connect the route and its elevation profile")
    def project(x,y):
        return 24+6*x,379-6*y

    label(g,205,132,"Plan view",20,bold=True)
    label(g,593,132,"Elevation (m)",20,bold=True)
    districts(g,project=project)
    route = d["route"]
    points = [project(x,y) for x,y,z in route]
    path(g,points,TEAL,3)
    distance = [0]
    for (x,y,z),(a,b,c) in zip(route,route[1:]):
        distance.append(distance[-1]+hypot(x-a,y-b))
    for z in range(0,251,50):
        line(g,448,383-.85*z,752,383-.85*z)
        label(g,438,389-.85*z,z,16,"end",GRAY)
    for t in range(0,101,20):
        label(g,448+t*3.04,412,t,16,color=GRAY)
    profile = [(448+t*3.04,383-.85*z) for t,(_,_,z) in zip(distance,route)]
    path(g,profile,TEAL,3)
    for pts in (profile,points):
        for i,(a,b) in enumerate(pts):
            if i%4 == 0:
                dot(g,a,b,13,INK)
                label(g,a,b+5,i//4+1,15,color="white",bold=True)
            else:
                dot(g,a,b,4.6,TEAL)
    line(g,114,439,174,439,INK,3)
    label(g,187,445,"10 km",17,"start")
    label(g,600,451,"Distance traveled (km)",18)
    return g


DRAW = {f.__name__.replace("_", "-"): f for f in (
    geo_cloud, geo_pies, geo_vector, geo_choropleth, geo_area, geo_grid_series,
    geo_bivariate, geo_uncertainty, geo_change, geo_passes, geo_river, geo_outline,
    geo_coverage, geo_sampling, geo_bars, geo_stations, geo_isolines, geo_topography,
    geo_distance, geo_track
)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "figures")
    parser.add_argument("--only", choices=DRAW)
    options = parser.parse_args()
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    options.out.mkdir(parents=True, exist_ok=True)
    for name, draw in DRAW.items():
        if options.only and name != options.only:
            continue
        svg = draw(data[name])
        ET.indent(svg)
        ET.ElementTree(svg).write(options.out / f"{name}.svg", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
