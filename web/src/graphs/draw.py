"""Editable network and process diagrams. Python 3.10+, standard library only.

Run python draw.py --out figures. To redraw one example add --only graph-matching.
Edit the matching record in data.json to change values, labels and captions.
The layouts are designed for the example sizes. Recheck spacing if adding nodes.
"""
import argparse
import itertools
import json
import math
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK, MUTED, HAIR, PALE = "#173247", "#496375", "#cfdee5", "#f0f5f7"
TEAL, BLUE, RUST, GOLD = "#087b74", "#345d99", "#bd512d", "#b48022"
MINT, SKY, PEACH = "#d9efea", "#e3ecfb", "#fae7db"
PALETTE = [TEAL, BLUE, RUST, GOLD, MUTED]
WHITE = "#ffffff"


def polar(center, radius, angle):
    return center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle)


def pt(xy):
    return f"{xy[0]:.2f},{xy[1]:.2f}"


def move(a, b, dist):
    scale = dist / math.dist(a, b)
    return tuple(x + (y - x) * scale for x, y in zip(a, b))


class Canvas:
    def __init__(self, data):
        self.lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" '
                      'width="800" height="500" font-family="Arial, Helvetica, sans-serif">',
                      '<title>' + escape(data["title"]) + '</title>']
        self.box(0, 0, 800, 500, WHITE)
        self.box(31, 27, 6, 47, TEAL)
        self.text(52, 46, data["title"], 26, INK, "start", True)
        self.text(52, 73, data["subtitle"], 16, MUTED, "start")
        self.line((32, 457), (768, 457), HAIR, 1)
        self.text(32, 483, data["note"], 15, MUTED, "start")

    def text(self, x, y, label, size=16, color=INK, align="middle", bold=False):
        self.lines.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" '
                          f'fill="{color}" font-size="{size}" font-weight="{700 if bold else 400}">'
                          f'{escape(str(label))}</text>')

    def box(self, x, y, w, h, fill=PALE, stroke="none", radius=0):
        self.lines.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                          f'rx="{radius}" fill="{fill}" stroke="{stroke}"/>')

    def path(self, points, stroke=INK, width=2, fill="none", dash=False, opacity=1):
        dotted = ' stroke-dasharray="6 5"' if dash else ''
        self.lines.append(f'<path d="{points}" stroke="{stroke}" stroke-width="{width:.2f}" '
                          f'fill="{fill}" opacity="{opacity:.3f}" stroke-linejoin="round"{dotted}/>')

    def tip(self, prev, end, color, size=10):
        x, y = move(end, prev, size)
        dx, dy = (x-end[0])*.48, (y-end[1])*.48
        self.path(f"M{pt((x-dy, y+dx))}L{pt(end)}L{pt((x+dy, y-dx))}Z", "none", 0, color)

    def line(self, a, b, color=MUTED, width=2, arrow=False, dash=False, trim=0):
        if trim:
            a, b = move(a, b, trim), move(b, a, trim)
        stop = move(b, a, 3) if arrow else b
        self.path(f"M{pt(a)}L{pt(stop)}", color, width, dash=dash)
        if arrow:
            self.tip(a, b, color, max(10, width*3))

    def route(self, *coords, color=MUTED, dash=False):
        self.path("M" + "L".join(map(pt, coords)), color, dash=dash)
        self.tip(*coords[-2:], color)

    def circle(self, xy, r, fill, stroke="none", width=1):
        self.lines.append(f'<circle cx="{xy[0]:.2f}" cy="{xy[1]:.2f}" r="{r}" '
                          f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def node(self, xy, label, fill=TEAL, r=18):
        self.circle(xy, r, fill, WHITE, 2)
        self.text(xy[0], xy[1]+5, label, 15, WHITE, bold=True)

    def card(self, x, y, label, w=120, h=44, fill=MINT, color=TEAL, size=16):
        self.box(x-w/2, y-h/2, w, h, fill, color, 5)
        self.text(x, y+size*.34, label, size, color, bold=True)

    def panel(self, x, name):
        self.text(x, 125, name, 18, INK, bold=True)

    def save(self, path):
        path.write_text("\n".join(self.lines + ["</svg>", ""]), encoding="utf-8", newline="\n")


def grid(s, x, y, step, rows, cols, values, colors=None, decimals=0):
    high = max(abs(v) for row in values for v in row) or 1
    for j, label in enumerate(cols):
        s.text(x+step*(j+.5), y-13, label, 15, MUTED, bold=True)
    for i, (label, row) in enumerate(zip(rows, values)):
        s.text(x-12, y+step*(i+.5)+6, label, 15, MUTED, "end", True)
        for j, v in enumerate(row):
            strong = abs(v) / high >= .68
            fill = (RUST if v < 0 else TEAL) if strong else (PEACH if v < 0 else MINT if v else PALE)
            if colors is not None:
                fill = colors[i][j]
            s.box(x+step*j+1, y+step*i+1, step-2, step-2, fill)
            s.text(x+step*(j+.5), y+step*(i+.5)+6, f"{v:.{decimals}f}", 16,
                   WHITE if fill in PALETTE else INK, bold=True)


def matching(s, d):
    people, jobs, cost = d["crews"], d["jobs"], d["cost"]
    def total(order):
        return sum(cost[i][j] for i, j in enumerate(order))
    best = min(itertools.permutations(range(len(jobs))), key=total)
    s.panel(205, "A    Travel time (min)")
    s.panel(580, f"B    Minimum total    {total(best)} min")
    grid(s, 129, 183, 56, people, jobs, cost,
         [[TEAL if j == b else PALE for j in range(len(jobs))] for b in best])
    for i, j in enumerate(best):
        s.line((511, 212+56*i), (647, 212+56*j), TEAL if i%2==0 else BLUE, 3, True)
    for i in range(len(best)):
        s.card(466, 212+56*i, people[i], 90, 35)
        s.card(692, 212+56*i, jobs[i], 90, 35, SKY, BLUE)


def correlation(s, d):
    names, matrix = d["labels"], d["r"]
    pts = [polar((206, 272), 124, -math.pi/2+i*math.tau/len(names)) for i in range(len(names))]
    for i, j in itertools.combinations(range(len(names)), 2):
        v = matrix[i][j]
        if abs(v) >= d["cutoff"]:
            s.line(pts[i], pts[j], RUST if v < 0 else TEAL, abs(v)*9, dash=v < 0)
    for p, name in zip(pts, names):
        s.node(p, name, INK, 23)
    grid(s, 461, 157, 54, names, names, matrix, decimals=2)
    s.text(206, 428, f"Absolute r ≥ {d['cutoff']}", 16, MUTED)


def alluvial(s, x1, x2, top, height, rows, cols, values, unit=""):
    totals = [list(map(sum, values)), list(map(sum, zip(*values)))]
    gap = 24
    scale = (height-gap*(max(len(rows), len(cols))-1))/sum(totals[0])
    offsets = []
    for side, (labels, groups, x) in enumerate(zip([rows, cols], totals, [x1, x2])):
        y = top+(max(len(rows), len(cols))-len(labels))*gap/2
        offsets.append([])
        for j, (name, value) in enumerate(zip(labels, groups)):
            offsets[-1].append(y)
            h = value*scale
            s.box(x-8 if not side else x, y, 8, h, PALETTE[j] if not side else INK)
            s.text(x+17 if side else x-17, y+h/2+5, f"{name}  {value}{unit}",
                   15, INK, "start" if side else "end", True)
            y += h+gap
    mid = (x1+x2)/2
    for i, row in enumerate(values):
        for j, value in enumerate(row):
            if not value:
                continue
            a, b, h = offsets[0][i], offsets[1][j], value*scale
            s.path(f"M{x1},{a:.2f}C{mid},{a:.2f} {mid},{b:.2f} {x2},{b:.2f}v{h:.2f}"
                   f"C{mid},{b+h:.2f} {mid},{a+h:.2f} {x1},{a+h:.2f}Z", "none", 0, PALETTE[i], opacity=.53)
            offsets[0][i] += h
            offsets[1][j] += h


def budget(s, d):
    s.panel(185, "Sources")
    s.panel(620, "Programmes")
    alluvial(s, 190, 601, 159, 258, d["sources"], d["targets"], d["flows"])


def itinerary(s, d):
    points = d["visits"]
    x = lambda t: 140+600*(t-points[0][0])/(points[-1][1]-points[0][0])
    for i, stop in enumerate(d["stops"]):
        y = 394-77*i
        s.text(118, y+5, stop, 16, INK, "end")
        s.line((135, y), (746, y), HAIR, 1)
    for i, (enter, leave, stop) in enumerate(points):
        y = 394-stop*77
        if i:
            s.line((x(prev), 394-last*77), (x(enter), y), BLUE, 3)
        s.line((x(enter), y), (x(leave), y), TEAL, 10)
        s.text((x(leave)+x(enter))/2, y-15, f"{leave-enter} min", 15, TEAL, bold=True)
        prev, last = leave, stop
    for t in range(points[0][0], points[-1][1]+1, 30):
        s.text(x(t), 431, f"{t//60:02}:{t%60:02}", 15, MUTED)


def communities(s, d):
    for panel, (label, groups) in enumerate(zip(d["stages"], d["clusters"])):
        x = 213 + panel*374
        s.panel(x, label)
        pts = [polar((x+dx, y), 56, math.tau*i/4) for dx, y in [(-83, 226), (83, 336)] for i in range(4)]
        for i, j in d["edges"]:
            color = PALETTE[groups[i]] if groups[i]==groups[j] else MUTED
            s.line(pts[i], pts[j], color, 2.5, dash=groups[i]!=groups[j])
        for i, p in enumerate(pts):
            s.node(p, d["labels"][i], PALETTE[groups[i]], 19)


def crossflow(s, d):
    s.panel(224, "A    Entry to exit")
    s.panel(615, "B    Count table")
    a, b, m = d["sources"], d["targets"], d["flows"]
    alluvial(s, 118, 336, 178, 221, a, b, m)
    grid(s, 533, 196, 64, a, b, m)


def dendrogram(s, d):
    # Complete linkage on a single continuous measurement.
    vals = d["values"]
    leaves = [[i] for i in sorted(range(len(vals)), key=vals.__getitem__)]
    def gap(pair):
        a, b = pair
        return max(abs(vals[i]-vals[j]) for i in a for j in b)
    width = max(vals)-min(vals) or 1
    loc = lambda h: 186+h*536/width
    for i in range(5):
        x = loc(width*i/4)
        s.line((x, 135), (x, 422), HAIR, 1)
        s.text(x, 121, f"{width*i/4:g}", 15, MUTED)
    points = []
    for k, (i, ) in enumerate(leaves):
        y = 152+k*248/(len(vals)-1)
        s.text(144, y+5, f"{d['labels'][i]}    {vals[i]}", 16, INK, "end")
        points.append((186, y))
        s.circle((186, y), 5, TEAL)
    while len(points)>1:
        k = min(range(len(points)-1), key=lambda i: gap(leaves[i:i+2]))
        a, b = points[k:k+2]
        h = gap(leaves[k:k+2])
        x = loc(h)
        s.path(f"M{pt(a)}H{x:.2f}V{b[1]:.2f}H{b[0]:.2f}",
               TEAL if h<=d["cut"] else INK, 2.5)
        leaves[k:k+2] = [leaves[k]+leaves[k+1]]
        points[k:k+2] = [(x, (a[1]+b[1])/2)]
    x = loc(d["cut"])
    s.line((x, 133), (x, 423), RUST, 2, dash=True)
    s.text(x, 445, f"Cut at {d['cut']}", 15, RUST, bold=True)


def chords(s, d, center, radius, directed):
    # Every flow reserves an interval of equal angular width at both endpoints.
    labels, edges = d["labels"], d["edges"]
    totals = [sum(w for a, b, w in edges if i in (a, b)) for i in range(len(labels))]
    unit = (math.tau-.06*len(labels))/sum(totals)
    cursor, start = [], -math.pi*.75
    def at(angle, r=radius):
        return pt(polar(center, r, angle))
    for i, (name, value) in enumerate(zip(labels, totals)):
        end = start+value*unit
        cursor.append(start)
        s.path(f"M{at(start)}A{radius},{radius} 0 0 1 {at(end)}", PALETTE[i], 14)
        x, y = polar(center, radius+29, (start+end)/2)
        s.text(x, y+5, name, 16, PALETTE[i], bold=True)
        start = end+.06
    r = radius-10
    for a, b, w in edges:
        da, db, span = cursor[a], cursor[b], w*unit
        dest = (f"L{at(db+span/2, r+7)}L{at(db+span, r)}" if directed
                else f"A{r},{r} 0 0 1 {at(db+span, r)}")
        s.path(f"M{at(da, r)}A{r},{r} 0 0 1 {at(da+span, r)}"
               f"Q{pt(center)} {at(db, r)}{dest}Q{pt(center)} {at(da, r)}Z",
               WHITE, 1, PALETTE[a] if directed else TEAL, opacity=.60)
        cursor[a] += span
        cursor[b] += span


def directed(s, d):
    chords(s, d, (209, 271), 129, True)
    labels = d["labels"]
    table = [[0]*len(labels) for _ in labels]
    for a, b, w in d["edges"]:
        table[a][b] += w
    grid(s, 489, 176, 59, labels, labels, table)
    s.text(607, 129, "From row to column", 16, MUTED)


def energy(s, d):
    amounts = d["amounts"]
    total = sum(amounts)
    y, scale = 139, 217/total
    s.text(38, 239, d["input"], 18, TEAL, "start", True)
    s.text(38, 268, f"{total} MWh", 17, INK, "start")
    s.box(145, y, 12, 217, TEAL)
    s.box(157, y, 127, 217, MINT)
    s.box(284, y, 12, 217, INK)
    target = y
    for i, (value, name) in enumerate(zip(amounts, d["uses"])):
        h = value*scale
        s.path(f"M296,{y}C464,{y} 454,{target} 589,{target}v{h}"
               f"C454,{target+h} 464,{y+h} 296,{y+h}Z", "none", 0, PALETTE[i], opacity=.6)
        s.box(589, target, 10, h, PALETTE[i])
        s.text(613, target+h/2+5, f"{name}   {value}", 16, INK, "start", True)
        y += h
        target += h+29
    s.text(221, 388, d["process"], 16, INK, bold=True)


def chord(s, d):
    chords(s, d, (252, 274), 135, False)
    order = sorted(d["edges"], key=lambda e:-e[2])
    s.panel(610, "Largest exchanges")
    for i, (a, b, w) in enumerate(order[:5]):
        y = 166+i*55
        s.text(508, y+5, d["labels"][a]+" – "+d["labels"][b], 15, INK, "end")
        s.box(526, y-9, 177*w/order[0][2], 18, TEAL)
        s.text(738, y+5, w, 16, INK, "end", True)


def causal(s, d):
    pos = [(147, 271), (400, 151), (653, 271), (400, 394)]
    for i, sign in enumerate(d["signs"]):
        a, b = pos[i], pos[(i+1)%4]
        c = TEAL if sign=="+" else RUST
        s.line(a, b, c, 3, True, trim=68)
        s.node(((a[0]+b[0])/2, (a[1]+b[1])/2), sign, c, 14)
    for p, name in zip(pos, d["names"]):
        s.card(*p, name, 164, 51, SKY, BLUE)
    label = "Balancing" if d["signs"].count("−")%2 else "Reinforcing"
    s.text(400, 281, label, 24, INK, bold=True)


def food(s, d):
    positions = []
    for level, names in enumerate(d["levels"]):
        y = 392-121*level
        s.text(35, y+5, d["labels"][level], 15, MUTED, "start")
        for i, name in enumerate(names):
            positions.append((148+609*(i+.5)/len(names), y))
    for a, b, v in d["flows"]:
        p, q = positions[a], positions[b]
        s.line(move(p, q, math.dist(p, q)*23/121), move(q, p, math.dist(p, q)*23/121),
               MUTED, math.sqrt(v)*1.6, True)
    for i, (p, name) in enumerate(zip(positions, itertools.chain(*d["levels"]))):
        s.card(*p, name, 126, 44, MINT if p[1]==392 else SKY, TEAL if p[1]==392 else BLUE)


def temporal(s, d):
    for i, (time, edges) in enumerate(zip(d["periods"], d["edges"])):
        x = 153+i*247
        s.panel(x, time)
        pts = [polar((x, 281), 93, -math.pi/2+j*math.tau/5) for j in range(5)]
        for a, b in edges:
            new = i and [a, b] not in d["edges"][i-1]
            s.line(pts[a], pts[b], RUST if new else MUTED, 4 if new else 2)
        for p, name in zip(pts, d["labels"]):
            s.node(p, name)
        s.text(x, 430, f"{len(edges)} links", 16, INK)


def organization(s, d):
    loc = [(400, 134), (221, 242), (579, 242), (121, 372), (300, 372), (500, 372), (679, 372)]
    for i, p in enumerate(loc[1:]):
        x, y = loc[i//2]
        s.route((x, y+23), (x, y+54), (p[0], y+54), (p[0], p[1]-23))
    for a, b in d["partners"]:
        x, y = loc[a]
        t, u = loc[b]
        s.path(f"M{x},{y+22}V{y+55}H{t}V{u+22}", RUST, 2.5, dash=True)
    for i, (p, name) in enumerate(zip(loc, d["labels"])):
        s.card(*p, name, 150, 44, *((SKY, BLUE) if i in (1, 2) else (MINT, TEAL)))


def multilayer(s, d):
    base = [(143, 190), (358, 126), (631, 161), (419, 231)]
    bottom = [(x+46, y+163) for x, y in base]
    for i, plane in enumerate([bottom, base]):
        s.path("M"+"L".join(map(pt, plane))+"Z", "none", 0, MINT if i==0 else SKY)
        s.text(43, plane[0][1]-42, d["layers"][1-i], 17, INK, "start", True)
        for a, b in d["edges"][1-i]:
            s.line(plane[a], plane[b], TEAL if i==0 else BLUE, 3)
    for i in d["couplings"]:
        s.line(base[i], bottom[i], RUST, 2, True, True, 20)
    for plane, color in [(base, BLUE), (bottom, TEAL)]:
        for p, name in zip(plane, d["labels"]):
            s.node(p, name, color)


def ego(s, d):
    center = (325, 275)
    nodes = [center]
    for k, (radius, count) in enumerate([(83, len(d["first"])), (150, len(d["second"]))]):
        s.circle(center, radius, "none", HAIR, 1.5)
        nodes += [polar(center, radius, i*math.tau/count) for i in range(count)]
    for i, p in enumerate(nodes[1:1+len(d["first"])]):
        s.line(center, p, TEAL, 3)
    for i, indices in enumerate(d["parents"]):
        for j in indices:
            s.line(nodes[1+j], nodes[1+len(d["first"])+i], MUTED, 1.6)
    for i, (p, name) in enumerate(zip(nodes, [d["ego"]]+d["first"]+d["second"])):
        s.node(p, name, INK if not i else TEAL if i<=len(d["first"]) else BLUE)
    for i, (color, label) in enumerate([(INK, "Focal node"), (TEAL, "Direct contact"), (BLUE, "Two hops away")]):
        s.circle((565, 216+i*55), 8, color)
        s.text(589, 221+i*55, label, 17, INK, "start")


def stages(s, d):
    totals = list(map(sum, d["flows"]))
    for j, (name, values) in enumerate(zip(d["stages"], d["flows"])):
        y = 164+106*j
        s.text(178, y+7, name, 16, INK, "end", True)
        x = 202
        for i, v in enumerate(values):
            w = 450*v/max(totals)
            s.box(x, y-25, w, 50, PALETTE[i])
            s.text(x+w/2, y+6, v, 16, WHITE, bold=True)
            x += w
        s.text(x+13, y+6, sum(values), 16, MUTED, "start")
        if j:
            s.line((202, y-81), (202, y-25), HAIR)
            s.line((202+450*totals[j-1]/max(totals), y-81), (x, y-25), MUTED, 1.5, dash=True)
    for i, l in enumerate(d["types"]):
        s.box(202+157*i, 101, 13, 13, PALETTE[i])
        s.text(221+157*i, 114, l, 15, INK, "start")


def petri(s, d):
    before = d["tokens"]
    after = [n+c for n, c in zip(before, d["change"])]
    if min(after)<0:
        raise ValueError("Not enough tokens to fire")
    for k, (state, counts) in enumerate(zip(["Before firing", "After firing"], [before, after])):
        x = 210+380*k
        s.panel(x, state)
        loc = [(x-91, 208), (x-91, 354), (x+108, 280)]
        for i, ((a, b), n, label) in enumerate(zip(loc, counts, d["labels"])):
            s.circle((a, b), 39, WHITE, TEAL, 2)
            for j in range(n):
                s.circle(polar((a, b), 15 if n>1 else 0, j*math.tau/n), 6, INK)
            s.text(a, b+64, label)
            if i<2:
                s.route((a+39, b), (x, b), (x, 280-39*(1-2*i)))
        s.box(x-7, 242, 14, 76, BLUE)
        s.line((x+7, 280), (x+69, 280), BLUE, 2, True)
        s.text(x+15, 339, d["transition"], 15, BLUE, "start", True)


def decisions(s, d):
    expected = [sum(p*v for p, v in zip(d["p"], out)) for out in d["outcomes"]]
    for i, name in enumerate(d["options"]):
        y = 189+171*i
        c = TEAL if expected[i]==max(expected) else MUTED
        s.line((118, 275), (277, y), c, 2.5, True)
        s.card(349, y, name, 141, 44, WHITE, c)
        s.text(349, y+49, f"Mean {expected[i]:.1f}", 16, c, bold=True)
        for j, (event, p, v) in enumerate(zip(d["events"], d["p"], d["outcomes"][i])):
            h = y-44+88*j
            s.line((420, y), (520, h), c, 2, True)
            s.text(534, h+5, f"{event}  ({p:.0%})", 16, INK, "start")
            s.text(733, h+6, f"{v:+}", 18, c, "end", True)
    s.node((99, 275), "?", INK, 24)


def queues(s, d):
    rate = d["rate"]
    s.card(107, 273, f"{rate} / h", 115, 52, SKY, BLUE)
    for i, (name, p, capacity) in enumerate(zip(d["channels"], d["split"], d["capacity"])):
        y = 161+i*112
        utilization = rate*p/capacity
        s.route((165, 273), (210, 273), (210, y), (288, y))
        s.text(249, y-11, f"{p:.0%}", 15, MUTED)
        s.card(356, y, name, 134, 46)
        s.box(452, y-10, 166, 20, PALE)
        s.box(452, y-10, min(1, utilization)*166, 20, TEAL if utilization<.8 else RUST)
        s.text(628, y+6, f"{utilization:.0%}", 16, INK, "start", True)
        s.text(538, y+33, f"Capacity {capacity} / h", 15, MUTED)
    s.text(531, 114, "Utilization", 17, INK, bold=True)


def removal(s, d):
    for i, missing in enumerate([None, d["remove"]]):
        offset = 377*i
        nodes = [(x+offset, y) for x, y in [(75, 238), (156, 189), (130, 338), (219, 265), (299, 201), (348, 297), (274, 367)]]
        edges = [(a, b) for a, b in d["edges"] if missing not in (a, b)]
        groups = components(len(nodes), edges)
        n = len(groups)-i
        s.panel(207+offset, f"{'After' if i else 'Before'}    {n} component{'s' if n>1 else ''}")
        for a, b in edges:
            s.line(nodes[a], nodes[b], MUTED, 2)
        for j, (p, label) in enumerate(zip(nodes, d["labels"])):
            if j==missing:
                s.circle(p, 20, WHITE, HAIR, 2)
                s.text(p[0], p[1]+6, "×", 21, RUST)
            else:
                index = next(k for k, g in enumerate(groups) if j in g)
                s.node(p, label, PALETTE[index])


def components(n, edges):
    groups = [{i} for i in range(n)]
    for a, b in edges:
        u, v = (next(g for g in groups if k in g) for k in [a, b])
        if u is not v:
            u.update(v)
            groups.remove(v)
    return sorted(groups, key=len, reverse=True)


def citations(s, d):
    pts = [(96+150*(y-min(d["years"])), level) for y, level in zip(d["years"], d["lanes"])]
    for y in sorted(set(d["years"])):
        x = 96+150*(y-min(d["years"]))
        s.line((x, 155), (x, 417), HAIR, 1)
        s.text(x, 132, y, 16, MUTED)
    for a, b in d["cites"]:
        s.line(pts[a], pts[b], TEAL if a==d["focus"] else MUTED, 2.5, True, trim=21)
    for i, (p, label) in enumerate(zip(pts, d["papers"])):
        s.node(p, label, TEAL if i==d["focus"] else INK, 21)


def compare_paths(s, d, cases):
    for i, (title, selected, blocked) in enumerate(cases):
        offset = 376*i
        s.panel(210+offset, title)
        pts = [(x+offset, y) for x, y in [(62, 271), (153, 190), (145, 367), (270, 213), (252, 361), (351, 289)]]
        for j, (a, b, w) in enumerate(d["edges"]):
            c = TEAL if j in selected else RUST if j==blocked else HAIR
            s.line(pts[a], pts[b], c, 5 if j in selected else 2.5, dash=j==blocked)
            x, y = ((u+v)/2 for u, v in zip(pts[a], pts[b]))
            s.circle((x, y), 12, WHITE)
            s.text(x, y+5, "×" if j==blocked else w, 15, RUST if j==blocked else INK, bold=True)
        for p, label in zip(pts, d["labels"]):
            s.node(p, label, INK, 17)


def shortest(s, d):
    cases = []
    for blocked in [None, d["block"]]:
        # Relax all undirected edges, keeping each improved path's edge IDs.
        cost = [0]+[math.inf]*(len(d["labels"])-1)
        routes = [[] for _ in cost]
        for _ in cost:
            for i, (a, b, w) in enumerate(d["edges"]):
                if i==blocked:
                    continue
                for u, v in [(a, b), (b, a)]:
                    if cost[v]>cost[u]+w:
                        cost[v], routes[v] = cost[u]+w, routes[u]+[i]
        cases.append((f"{'Detour' if blocked is not None else 'Open'}    {cost[-1]} min", routes[-1], blocked))
    compare_paths(s, d, cases)


def spanning(s, d):
    tree = []
    for i, (a, b, w) in sorted(enumerate(d["edges"]), key=lambda pair:pair[1][2]):
        groups = components(len(d["labels"]), [d["edges"][j][:2] for j in tree])
        if not any(a in g and b in g for g in groups):
            tree.append(i)
    length = sum(d["edges"][j][2] for j in tree)
    compare_paths(s, d, [("Candidate links", [], None), (f"Minimum tree    {length} km", tree, None)])


def stock(s, d):
    series = [d["start"]]
    for a, b in zip(d["in"], d["out"]):
        series.append(series[-1]+a-b)
    s.card(115, 159, f"+{sum(d['in'])} received", 159)
    s.card(400, 159, f"{series[0]} → {series[-1]} stored", 177, 54, SKY, BLUE)
    s.card(685, 159, f"{sum(d['out'])} shipped", 159, 44, PEACH, RUST)
    s.line((195, 159), (311, 159), TEAL, 4, True)
    s.line((489, 159), (605, 159), RUST, 4, True)
    for f in [0, .5, 1]:
        y = 397-163*f
        s.line((102, y), (734, y), HAIR, 1)
        s.text(90, y+5, f"{f*max(series):g}", 15, MUTED, "end")
    for i, n in enumerate(series):
        x = 108+i*614/(len(series)-1)
        y = 397-163*n/max(series)
        if i:
            s.line(prev, (x, y), BLUE, 3)
        s.circle((x, y), 5, BLUE)
        s.text(x, 424, "Start" if not i else f"D{i}", 15, MUTED)
        prev = x, y


def transition(s, d):
    names, matrix = d["labels"], d["p"]
    pts = [(224, 161), (101, 360), (347, 360)]
    for i, (x, y) in enumerate(pts):
        for j, q in enumerate(pts):
            if j==i:
                continue
            a, b = move((x, y), q, 24), move(q, (x, y), 24)
            ctrl = ((a[0]+b[0])/2+(b[1]-a[1])*.27, (a[1]+b[1])/2-(b[0]-a[0])*.27)
            s.path(f"M{pt(a)}Q{pt(ctrl)} {pt(b)}", TEAL, 1+matrix[i][j]*12)
            s.tip(ctrl, b, TEAL, 11)
        s.circle((x, y), 30, "none", HAIR, 3)
        s.node((x, y), names[i], INK, 21)
    grid(s, 505, 182, 70, names, names, matrix, decimals=2)
    s.text(610, 132, "Transition probability", 17, INK, bold=True)


def diamond(s, x, y, w, h, label):
    s.path(f"M{x-w},{y}l{w},-{h} {w},{h} -{w},{h}Z", BLUE, 1.6, SKY)
    s.text(x, y+5, label, 16, BLUE, bold=True)


def algorithm(s, d):
    s.card(114, 231, d["input"], 137, 52, PALE, INK)
    s.line((183, 231), (239, 231), MUTED, 2, True)
    s.card(314, 231, d["step"], 147, 52)
    s.line((388, 231), (439, 231), MUTED, 2, True)
    diamond(s, 527, 231, 87, 53, d["test"])
    s.line((615, 231), (656, 231), TEAL, 2, True)
    s.text(636, 219, "Yes", 15, TEAL)
    s.card(711, 231, d["output"], 108)
    s.route((527, 284), (527, 369), (394, 369), color=RUST)
    s.text(547, 329, "No", 15, RUST)
    s.card(314, 369, d["update"], 159, 47, PEACH, RUST)
    s.line((314, 345), (314, 257), RUST, 2, True)
    s.text(314, 155, d["rule"], 17, INK, bold=True)


def calibration(s, d):
    s.panel(191, "A    Update loop")
    s.panel(574, "B    Validation error")
    for i, step in enumerate(d["steps"]):
        y = 188+i*95
        s.card(174, y, step, 193)
        if i:
            s.line((174, y-73), (174, y-22), TEAL, 2, True)
    s.route((271, 378), (319, 378), (319, 188), (271, 188), color=RUST, dash=True)
    vals = d["error"]
    for i, v in enumerate(vals):
        x, y = 431+i*294/(len(vals)-1), 384-209*v/max(vals)
        if i:
            s.line(last, (x, y), TEAL, 3)
        s.circle((x, y), 5, TEAL)
        s.text(x, y+(21 if v<d["target"] else -12), f"{v:g}", 15, TEAL)
        s.text(x, 416, f"R{i+1}", 15, MUTED)
        last = (x, y)
    y = 384-209*d["target"]/max(vals)
    s.line((396, y), (751, y), RUST, 2, dash=True)
    s.text(410, y-10, "Target", 15, RUST, "start")


def feedback(s, d):
    for i, mode in enumerate(d["modes"]):
        x = 205+391*i
        s.panel(x, mode["name"])
        s.card(x, 187, mode["state"], 175, 45)
        s.card(x, 357, mode["action"], 175, 45, SKY, BLUE)
        s.route((x+88, 187), (x+132, 187), (x+132, 357), (x+88, 357), color=TEAL)
        s.route((x-88, 357), (x-132, 357), (x-132, 187), (x-88, 187), color=RUST if i else TEAL)
        s.node((x+132, 273), "+", TEAL, 14)
        s.node((x-132, 273), "−" if i else "+", RUST if i else TEAL, 14)
        s.text(x, 279, mode["effect"], 18, INK, bold=True)


def branch(s, d):
    diamond(s, 182, 174, 126, 55, d["tests"][0])
    diamond(s, 414, 322, 112, 53, d["tests"][1])
    s.line((308, 174), (577, 174), TEAL, 2, True)
    s.text(446, 160, "Yes", 16, TEAL)
    s.route((182, 229), (182, 322), (302, 322))
    s.text(204, 277, "No", 16, MUTED)
    s.route((526, 322), (555, 322), (555, 270), (577, 270), color=TEAL)
    s.text(522, 264, "Yes", 16, TEAL)
    s.route((414, 375), (414, 414), (577, 414))
    s.text(510, 402, "No", 16, MUTED)
    for pos, name in zip([174, 270, 414], d["actions"]):
        s.card(666, pos, name, 175)


def merge(s, d):
    active = {name:(102, 145+52*i) for i, name in enumerate(d["leaves"])}
    for name, (x, y) in active.items():
        s.node((x, y), name, BLUE)
    for j, (a, b, name) in enumerate(d["joins"]):
        x = 231+119*j
        u, v = active.pop(a), active.pop(b)
        y = (u[1]+v[1])/2
        s.text(x, 114, f"Step {j+1}", 15, MUTED)
        for p in (u, v):
            s.route((p[0]+18, p[1]), (x, p[1]), (x, y+18*(1 if p[1]>y else -1)))
        active[name] = x, y
        s.node((x, y), name, TEAL)


def layers(s, d):
    for i, (name, fields) in enumerate(zip(d["layers"], d["items"])):
        y = 152+i*115
        s.text(138, y+6, name, 17, INK, "end", True)
        w = 560/len(fields)
        s.box(172, y-38, 573, 76, PALE, "none", 7)
        for j, label in enumerate(fields):
            s.card(179+w*(j+.5), y, label, w-14, 44, WHITE, PALETTE[i])
        if i:
            s.line((456, y-77), (456, y-38), MUTED, 2, True)


def questions(s, d):
    for i, name in enumerate(d["questions"]):
        s.text(279+i*96, 137, name, 16, INK, bold=True)
    for i, (name, row) in enumerate(zip(d["models"], d["roles"])):
        y = 187+65*i
        s.text(207, y+6, name, 16, INK, "end")
        s.line((226, y), (619, y), HAIR, 1)
        for j, role in enumerate(row):
            x = 279+j*96
            if role:
                s.circle((x, y), 14 if role==2 else 9, TEAL if role==2 else WHITE, TEAL, 2)
        s.box(648, y-9, 22*sum(r>0 for r in row), 18, BLUE)
    s.text(686, 137, "Use count", 16, INK, bold=True)


def neighbors(s, d):
    n = d["size"]
    for i, (label, offsets) in enumerate(zip(d["cases"], d["offsets"])):
        cx = 151+249*i
        s.panel(cx, label)
        for u, v in itertools.product(range(-n, n+1), repeat=2):
            color = INK if not (u or v) else TEAL if [u, v] in offsets else PALE
            s.box(cx+41*u-19, 267+41*v-19, 38, 38, color)
        s.text(cx, 414, f"{len(offsets)} neighbours", 17, TEAL, bold=True)


def parallel(s, d):
    unit = 544/sum(d["durations"])
    for i, (label, starts) in enumerate(zip(d["plans"], d["starts"])):
        y = 141+167*i
        finish = max(a+b for a, b in zip(starts, d["durations"]))
        s.text(42, y-18, label, 17, INK, "start", True)
        s.text(734, y-18, f"Finish at {finish} min", 16, INK, "end", True)
        for j, (name, start, dt) in enumerate(zip(d["jobs"], starts, d["durations"])):
            v = y+34*j
            s.text(160, v+18, name, 15, MUTED, "end")
            s.box(181, v, 544, 25, PALE)
            s.box(181+start*unit, v, dt*unit, 25, PALETTE[j])
            s.text(181+(start+dt/2)*unit, v+18, dt, 15, WHITE, bold=True)
        x = 181+finish*unit
        s.line((x, y-8), (x, y+100), INK, 1.6, dash=True)


def objectives(s, d):
    s.panel(211, "A    Causes")
    s.panel(592, "B    Interventions")
    for i, (issue, action) in enumerate(zip(d["causes"], d["actions"])):
        y = 177+73*i
        s.card(160, y, issue, 218, 42, PEACH, RUST)
        s.card(640, y, action, 218, 42)
        s.line((269, y), (530, y), HAIR, 1.5, True, True)
        s.line((160, y+21), (160, y+38), RUST, 2, True)
        s.line((640, y+38), (640, y+21), TEAL, 2, True)
    s.card(160, 396, d["issue"], 250, 50, WHITE, INK)
    s.card(640, 396, d["objective"], 250, 50, WHITE, INK)
    s.line((285, 396), (515, 396), BLUE, 2, True)
    s.text(400, 383, "Target", 16, BLUE, bold=True)


def machine(s, d):
    for i, label in enumerate(d["states"]):
        x = 145+250*i
        s.card(x, 254, label, 146, 54, SKY, BLUE)
        if i:
            s.line((x-177, 254), (x-73, 254), TEAL, 2.5, True)
            s.text(x-125, 240, d["triggers"][i-1], 15, TEAL)
    s.circle((40, 254), 7, INK)
    s.line((47, 254), (72, 254), INK, 2, True)
    s.route((395, 227), (395, 141), (145, 141), (145, 227), color=RUST)
    s.text(270, 129, d["cancel"], 16, RUST)
    s.route((645, 281), (645, 380), (145, 380), (145, 281), color=TEAL)
    s.text(395, 404, d["reset"], 16, TEAL)
    s.route((645, 227), (645, 157), (745, 157), (745, 254), (718, 254), dash=True)
    s.text(695, 139, d["repeat"], 15, MUTED)


def records(s, d):
    s.panel(184, "A    Observation log")
    s.panel(578, "B    Co-occurrences")
    for x, label in zip([86, 190, 276], ["Time", "Site 1", "Site 2"]):
        s.text(x, 165, label, 15, MUTED, bold=True)
    counts = {}
    for i, (time, a, b) in enumerate(d["events"]):
        y = 200+35*i
        if i%2==0:
            s.box(39, y-22, 281, 33, PALE)
        for x, label in zip([86, 190, 276], [time, a, b]):
            s.text(x, y, label, 16, INK)
        pair = tuple(sorted((a, b)))
        counts[pair] = counts.get(pair, 0)+1
    s.line((338, 278), (393, 278), MUTED, 2, True)
    positions = dict(zip(d["sites"], [(490, 196), (665, 196), (665, 360), (490, 360)]))
    for (a, b), n in counts.items():
        p, q = positions[a], positions[b]
        s.line(p, q, TEAL, 4*n)
        x, y = [(u+v)/2 for u, v in zip(p, q)]
        s.circle((x, y), 14, WHITE)
        s.text(x, y+5, n, 16, INK, bold=True)
    for name, p in positions.items():
        s.node(p, name, INK, 22)


def main():
    charts = [matching, correlation, budget, itinerary, communities, crossflow, dendrogram,
              directed, energy, chord, causal, food, temporal, organization, multilayer, ego,
              stages, petri, decisions, queues, removal, citations, shortest, spanning, stock,
              transition, algorithm, calibration, feedback, branch, merge, layers, questions,
              neighbors, parallel, objectives, machine, records]
    renderers = {"graph-"+fn.__name__:fn for fn in charts}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=renderers)
    parser.add_argument("--out", type=Path, default=HERE/"figures")
    args = parser.parse_args()
    data = json.loads((HERE/"data.json").read_text(encoding="utf-8"))
    args.out.mkdir(exist_ok=True, parents=True)
    for key in [args.only] if args.only else renderers:
        canvas = Canvas(data[key])
        renderers[key](canvas, data[key])
        canvas.save(args.out/(key+".svg"))


if __name__ == "__main__":
    main()
