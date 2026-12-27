"""Editable scientific mechanisms and schematics. Python 3.10+, standard library only.

Run python draw.py --out figures. To redraw one example add --only mech-hysteresis.
Edit the corresponding record in data.json to change values, labels and captions.
The layouts are designed for the example sizes. Recheck spacing if resizing labels.
"""
import argparse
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

    def card(self, x, y, label, w=120, h=44, fill=MINT, color=TEAL, size=16):
        self.box(x-w/2, y-h/2, w, h, fill, color, 5)
        self.text(x, y+size*.34, label, size, color, bold=True)

    def panel(self, x, name):
        self.text(x, 125, name, 18, INK, bold=True)

    def save(self, path):
        path.write_text("\n".join(self.lines + ["</svg>", ""]), encoding="utf-8", newline="\n")

    def poly(self, points, fill, stroke="none", width=1, opacity=1):
        self.path("M"+"L".join(map(pt, points))+"Z", stroke, width, fill, opacity=opacity)

    def lineplot(self, points, color=INK, width=2.5, dash=False):
        self.path("M"+"L".join(map(pt, points)), color, width, dash=dash)

    def oval(self, x, y, rx, ry, fill, stroke="none", width=1.5):
        self.lines.append(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" '
                          f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')


def plot(s, x, y, w, h, xmax, ymax, xunit, yunit):
    s.text(x, y-19, yunit, 15, MUTED, "start", True)
    for i in range(5):
        t = i/4
        u, v = x+w*t, y+h*(1-t)
        s.line((x, v), (x+w, v), HAIR, 1)
        s.text(x-12, v+5, f"{ymax*t:.3g}", 14, MUTED, "end")
        s.text(u, y+h+24, f"{xmax*t:.3g}", 14, MUTED)
    s.text(x+w/2, y+h+52, xunit, 16, INK)
    s.lineplot([(x, y), (x, y+h), (x+w, y+h)], MUTED, 1.5)
    return lambda a, b:(x+w*a/xmax, y+h*(1-b/ymax))


def hysteresis(s, d):
    # Integrate the signed gap with the trapezoidal rule. 1 N mm = 1 mJ.
    x, up, down = d["mm"], d["loading"], d["unloading"]
    gap = [a-b for a, b in zip(up, down)]
    area = sum((b-a)*(u+v)/2 for a, b, u, v in zip(x, x[1:], gap, gap[1:]))
    for y in [223, 350]:
        s.box(61, y, 194, 16, MUTED)
    s.box(88, 239, 140, 111, MINT, TEAL)
    s.path("M88 292Q158 261 228 292V350H88Z", "none", 0, TEAL, opacity=.33)
    s.line((158, 138), (158, 219), RUST, 4, True)
    s.text(158, 123, "Applied load", 16, RUST, bold=True)
    s.line((62, 185), (254, 185), MUTED, 1.5, dash=True)
    s.line((268, 185), (268, 222), BLUE, 2, True)
    s.text(280, 208, "Δx", 16, BLUE, "start")
    s.text(158, 399, f"Loop area   {area:g} mJ", 18, INK, bold=True)
    p = plot(s, 375, 160, 362, 222, max(x), max(up+down), "Compression (mm)", "Force (N)")
    a = list(map(p, x, up))
    b = list(map(p, x, down))
    s.poly(a+b[::-1], PEACH)
    for pts, color, flip in [(a, RUST, False), (b, BLUE, True)]:
        s.lineplot(pts, color, 3)
        k = len(x)//2
        s.tip(pts[k+int(flip)], pts[k+int(not flip)], color, 14)
    s.text(538, 208, "Load", 16, RUST, bold=True)
    s.text(686, 318, "Release", 16, BLUE, bold=True)


def contact(s, d):
    s.oval(222, 197, 113, 79, SKY, BLUE, 2)
    s.box(63, 261, 318, 109, PALE)
    s.line((63, 261), (381, 261), MUTED, 3)
    s.line((156, 261), (288, 261), TEAL, 7)
    s.line((222, 98), (222, 186), RUST, 4, True)
    s.text(242, 164, "Load", 16, RUST, "start", True)
    s.text(222, 331, "Support", 16, INK, bold=True)
    for x in (156, 288):
        s.line((x, 266), (x, 403), MUTED, 1, dash=True)
    for x in (156, 288):
        s.line((222, 392), (x, 392), MUTED, 1.6, True)
    s.text(222, 423, f"Contact width   {2*d['a']} mm", 16)
    peak, a = d["peak"], d["a"]
    s.text(590, 125, "Normal pressure", 18, INK, bold=True)
    curve = [(593+143*i/40, 343-153*math.sqrt(1-(i/40)**2)) for i in range(-40, 41)]
    s.poly(curve, MINT)
    s.lineplot(curve, TEAL, 3)
    for x, y in curve[5:-1:5]:
        s.line((x, y), (x, 342), TEAL, 1.6, True)
    s.line((431, 345), (752, 345), INK, 2)
    s.text(593, 178, f"Peak   {peak} kPa", 16, TEAL, bold=True)
    for i in [-1, 0, 1]:
        s.text(593+143*i, 372, f"{a*i:g}", 15, MUTED)
    s.text(593, 412, "Offset (mm)", 16)


def timing(s, d):
    t = lambda u:160+572*u/d["seconds"]
    bands = [(a, b) for a, b in d["pulses"]]
    for a, b in bands:
        s.box(t(a), 131, t(b)-t(a), 246, SKY)
    pts = [(160, 203)]
    for a, b in bands:
        pts.extend([(t(a), 203), (t(a), 139), (t(b), 139), (t(b), 203)])
    s.lineplot(pts+[(732, 203)], BLUE, 3)
    for y, name in [(176, "Stimulus"), (276, "Sampling"), (355, "Analysis")]:
        s.text(131, y+6, name, 16, INK, "end", True)
    s.line((160, 276), (732, 276), HAIR)
    for u in d["samples"]:
        s.line((t(u), 276), (t(u), 244), TEAL, 2)
        s.circle((t(u), 244), 5, TEAL)
    for a, b in d["windows"]:
        s.box(t(a), 337, t(b)-t(a), 36, MINT, TEAL, 3)
        s.text((t(a)+t(b))/2, 360, f"{b-a} s", 15, TEAL, bold=True)
    for u in range(0, d["seconds"]+1, 10):
        s.text(t(u), 405, u, 15, MUTED)
    s.text(447, 438, "Elapsed time (s)")


def circuit(s, d):
    voltage = d["V"]
    tau = d["kOhm"]*d["uF"]*.001
    s.lineplot([(79, 266), (79, 198), (145, 198)])
    coil = [(145, 198)]+[(151+i*11, 198+(-1)**i*11) for i in range(8)]+[(235, 198)]
    s.lineplot(coil, RUST, 2.5)
    s.lineplot([(235, 198), (300, 198), (300, 263)])
    s.lineplot([(300, 281), (300, 353), (79, 353), (79, 279)])
    for y, x in [(266, 55), (279, 68)]:
        s.line((x, y), (158-x, y), INK, 3)
    for y in (263, 281):
        s.line((271, y), (329, y), TEAL, 4)
    s.text(189, 160, f"R = {d['kOhm']} kΩ", 16, RUST, bold=True)
    s.text(183, 288, f"C = {d['uF']} μF", 16, TEAL, bold=True)
    s.text(46, 279, f"{voltage} V", 16, INK, "end")
    s.text(194, 404, f"Time constant   {tau:g} s", 17, INK, bold=True)
    p = plot(s, 417, 151, 327, 234, 4*tau, voltage, "Time (s)", "Capacitor voltage (V)")
    s.lineplot([p(i*tau/30, voltage*(1-math.exp(-i/30))) for i in range(121)], TEAL, 3)
    mark = p(tau, voltage*(1-math.exp(-1)))
    s.lineplot([p(tau, 0), mark, p(0, voltage*(1-math.exp(-1)))], MUTED, 1.5, True)
    s.circle(mark, 6, RUST)
    s.text(mark[0]+14, mark[1]+26, "63.2%", 15, RUST, "start", True)


def tree(s, x, y, h, color=TEAL):
    s.line((x, y), (x, y-.7*h), MUTED, max(2, h/17))
    for i in (0, .17, .34):
        w = (.19+i*.15)*h
        s.poly([(x-w, y-h*(.62-i)), (x, y-h*(1-i)), (x+w, y-h*(.62-i))], color)


def grass(s, x, y, h):
    for i in (-1, 0, 1):
        s.path(f"M{x},{y}q{5*i},-{.75*h} {i*h*.34},-{h*(1-.3*abs(i))}", TEAL, 2)


def ecosystem(s, d):
    s.box(40, 138, 720, 284, SKY)
    s.circle((684, 192), 25, "#e9b55b")
    s.path("M40 227Q87 147 181 205T343 222Q490 197 619 262L760 251V422H40Z", "none", 0, "#afc9c4")
    s.path("M40 278Q180 203 376 301T760 281V422H40Z", "none", 0, "#709f85")
    s.path("M40 294Q195 246 303 351T760 308V422H40Z", "none", 0, "#efd5aa")
    s.path("M40 336Q174 312 258 375T572 391L760 339V422H40Z", "none", 0, "#c39868")
    s.path("M229 266Q315 251 310 302T495 334Q646 285 760 329V422H393Q266 410 358 369T288 303Q264 268 229 266Z", "none", 0, "#75b8d7")
    for x, y, h in d["trees"]:
        tree(s, x, y, h)
    for x, y in d["reeds"]:
        grass(s, x, y, 29)
    s.route((168, 322), (223, 338), (324, 387), color=INK, dash=True)
    s.text(77, 367, d["ground"], 15, INK, "start", True)
    s.route((421, 375), (509, 370), (595, 361), color=BLUE)
    s.text(609, 366, d["water"], 15, INK, "start", True)
    for x, caption in zip((150, 400, 646), d["zones"]):
        s.text(x, 121, caption, 17, INK, bold=True)


def cutaway(s, d):
    # Oblique projection of a block with a notched corner.
    xy = [(73, 214), (247, 123), (676, 123), (676, 205), (549, 205), (475, 251), (73, 251)]
    s.poly(xy, "#a4ccb0", INK)
    layers = d["layers"]
    total = sum(z for name, z in layers)
    y = 0
    for k, (name, dz) in enumerate(layers):
        h = 160*dz/total
        for i in (3, 4, 5):
            p, q = xy[i], xy[i+1]
            corners = [(a, b+y+c) for (a, b), c in [(p, 0), (q, 0), (q, h), (p, h)]]
            s.poly(corners, [PEACH, SKY, PALE][k], INK)
            if i==4:
                s.poly(corners, INK, opacity=.18)
        s.text(275, 256+y+h/2, f"{name}   {dz} m", 16, INK, bold=True)
        y += h
    for x, v in [(205, 214), (287, 191), (398, 215), (430, 173)]:
        tree(s, x, v, 62)
    s.line((708, 205), (708, 365), INK)
    for y in (205, 365):
        s.line((697, y), (719, y), INK)
    s.text(722, 290, f"{total} m", 15, INK, "start")


def threshold(s, d):
    n = d["pixels"]
    def signal(i, j):
        return sum(amp*math.exp(-((x-i)**2+(y-j)**2)/(2*sd*sd)) for x, y, sd, amp in d["spots"])
    for k, name in enumerate(d["labels"]):
        cx = 155+244*k
        s.panel(cx, name)
        for i in range(n):
            for j in range(n):
                v = signal(i, j)
                on = v>=d["cut"]
                color = f"rgb({int(min(1, v)*200+34)}, {int(min(1, v)*185+53)}, {int(min(1, v)*180+62)})"
                if k==1 and on:
                    color = "#ee8d31"
                elif k==2:
                    color = TEAL if on else PALE
                step = 210/n
                s.box(cx-105+i*step, 169+j*step, step+.1, step+.1, color)
        s.text(cx, 415, ["Normalized intensity", f"Cutoff    {d['cut']}", "Binary mask"][k], 15, MUTED)


def balance(s, d):
    delta = sum(d["inputs"])-sum(d["outputs"])
    s.path("M204 259L255 383H552L603 259Z", BLUE, 2, "#9ecde2")
    s.lineplot([(34, 236), (191, 236), (248, 391), (559, 391), (617, 236), (760, 236)], MUTED, 5)
    s.line((221, 287), (590, 287), BLUE, 1.6, dash=True)
    s.text(405, 338, f"Storage change    {delta:+} mm", 18, INK, bold=True)
    for x, name, n in zip([272, 503], d["labels"][:2], [d["inputs"][0], d["outputs"][0]]):
        s.text(x, 125, name, 16, INK, bold=True)
        s.text(x, 149, f"{n} mm", 16, MUTED)
    s.line((272, 164), (272, 254), TEAL, 5, True)
    s.line((503, 254), (503, 164), RUST, 5, True)
    s.route((48, 215), (165, 215), (233, 257), color=TEAL)
    s.route((570, 257), (644, 215), (750, 215), color=RUST)
    for x, label, n in [(111, d["labels"][2], d["inputs"][1]), (688, d["labels"][3], d["outputs"][1])]:
        s.text(x, 181, label, 16, INK, bold=True)
        s.text(x, 203, f"{n} mm", 16, MUTED)


def quadrats(s, d):
    side = 48
    n = d["n"]
    for i in range(n):
        for j in range(n):
            chosen = [i, j] in d["selected"]
            s.box(88+side*i, 119+side*j, side, side, MINT if chosen else WHITE, TEAL if chosen else HAIR)
    counts = [0]*len(d["selected"])
    for a, b in d["points"]:
        cell = [int(a), int(b)]
        if cell in d["selected"]:
            counts[d["selected"].index(cell)] += 1
        s.circle((88+side*a, 119+side*b), 4, TEAL if cell in d["selected"] else MUTED)
    s.panel(585, "Sample counts")
    for i, ((x, y), v) in enumerate(zip(d["selected"], counts)):
        yy = 165+i*44
        s.text(495, yy+5, f"({x}, {y})", 15, MUTED, "end")
        s.box(515, yy-11, 40*v, 22, TEAL)
        s.text(530+40*v, yy+5, v, 16, INK, "start", True)
    for i in range(n):
        s.text(112+side*i, 431, i, 15, MUTED)
        s.text(68, 148+side*i, i, 15, MUTED)
    s.text(589, 432, f"Mean    {sum(counts)/len(counts):.2f} per cell", 17, INK, bold=True)


def hull(s, d):
    def turn(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def chain(seq):
        points = []
        for p in seq:
            while len(points)>=2 and turn(points[-2], points[-1], p)<=0:
                points.pop()
            points.append(p)
        return points[:-1]
    outline = d["outline"]
    vs = sorted(outline)
    boundary = chain(vs)+chain(reversed(vs))
    for i, (name, points) in enumerate([("A    Measured outline", outline), ("B    Convex envelope", boundary)]):
        offset = i*373
        s.panel(213+offset, name)
        shift = lambda arr:[(x+offset, y) for x, y in arr]
        if i:
            s.poly(shift(points), PEACH, RUST, 2)
        s.poly(shift(outline), MINT, TEAL, 2)
        for xy in shift(points):
            s.circle(xy, 4, RUST if i else TEAL)


def choice(s, d):
    n = d["side"]
    scores = {}
    for i, row in enumerate(d["values"]):
        for j, v in enumerate(row):
            x, y = 77+n*j, 131+n*i
            near = sum(abs(u-w) for u, w in zip([j, i], d["origin"]))==1
            if near:
                scores[d["moves"][j-d["origin"][0]+2*(i-d["origin"][1])+2]]=v
            s.box(x, y, n-2, n-2, MINT if near else PALE)
            if [j, i]==d["origin"]:
                s.circle((x+n/2, y+n/2), 18, INK)
                s.text(x+n/2, y+n/2+5, "S", 16, WHITE, bold=True)
            else:
                s.text(x+n/2, y+n/2+5, v, 16, TEAL if near else MUTED, bold=near)
    s.panel(578, "Reachable cells")
    for i, (name, score) in enumerate(sorted(scores.items(), key=lambda a:-a[1])):
        y = 178+62*i
        s.text(493, y+6, name, 16, INK, "end")
        s.box(515, y-12, 19*score, 24, TEAL if not i else HAIR)
        s.text(530+19*score, y+6, score, 16, INK, "start", True)


def cutoff(s, d):
    x0, y0 = 108, 271
    stop = d["stop_x"]
    low, high = d["opening"]
    screen = 698
    extend = lambda y: y0+(y-y0)*(screen-x0)/(stop-x0)
    edges = [(screen, extend(y)) for y in (low, high)]
    s.poly([(x0, y0)]+edges, "#faeac4")
    s.line((x0, y0), (screen, y0), MUTED, 1, False, True)
    for a in d["angles"]:
        slope = math.tan(math.radians(a))
        y = y0+(stop-x0)*slope
        if low<=y<=high:
            s.line((x0, y0), (screen, extend(y)), GOLD, 2, True)
        else:
            s.line((x0, y0), (stop, y), RUST, 2, True)
            s.circle((stop, y), 4, RUST)
    for y, h in [(146, low-146), (high, 394-high)]:
        s.box(stop, y, 13, h, INK)
    s.box(screen, 129, 8, 276, HAIR)
    s.line(*edges, GOLD, 6)
    s.circle((x0, y0), 15, "#f4c162", GOLD, 2)
    for x, name in zip((x0, stop, screen), d["labels"]):
        s.panel(x, name)
    s.text(242, 386, "Blocked", 16, RUST, bold=True)
    s.text(576, 410, "Transmitted", 16, GOLD, bold=True)


def framing(s, d):
    # Transform a subset of the same scene. All detail is drawn as vector shapes.
    x, y, w, h = d["window"]
    z = d["zoom"]
    def scene(x0, y0, k, subset):
        for a, b, r in d["particles"]:
            if subset and not (x<=a<=x+w and y<=b<=y+h):
                continue
            p = (x0+a*k, y0+b*k)
            s.circle(p, k*r, MINT, TEAL, 1.5)
            s.circle((p[0]+.2*r*k, p[1]-.15*r*k), .4*r*k, TEAL)
    s.panel(237, "A    Full field")
    s.panel(616, f"B    Detail    ×{z}")
    s.box(49, 157, 369, 236, PALE)
    scene(49, 157, 1, False)
    s.box(496, 160, z*w, z*h, PALE, RUST)
    scene(496-z*x, 160-z*y, z, True)
    s.box(49+x, 157+y, w, h, "none", RUST)
    for dy in (0, h):
        s.line((49+x+w, 157+y+dy), (496, 160+dy*z), RUST, 1.5, dash=True)
    for x0, y0, k in [(75, 370, 1), (516, 378, z)]:
        n = d["scale"]
        s.line((x0, y0), (x0+n*k, y0), INK, 4)
        s.text(x0+n*k+9, y0+5, f"{n} μm", 15, INK, "start")


def fish(s, x, y, size, heading, color):
    k = heading*size
    s.poly([(x-.4*k, y), (x-.8*k, y+.24*k), (x-.8*k, y-.24*k)], color)
    s.poly([(x-.32*k, y), (x-.2*k, y-.3*size), (x+.21*k, y)], color)
    s.oval(x, y, .53*size, .2*size, color)
    s.circle((x+.29*k, y-.04*size), size*.05, WHITE)


def predation(s, d):
    s.box(45, 147, 710, 254, "#deedf4")
    s.path("M45 312Q166 285 307 361T638 369L755 333V401H45Z", "none", 0, "#eddabc")
    for x, y, h in d["reeds"]:
        for i in range(3):
            cy = y-i*.27*h
            s.oval(x+(-1)**i*6, cy-10, 8, h*.17, "#8cb4a2")
        grass(s, x, y, h)
    for x, y, k in d["prey"]:
        fish(s, x, y, k, -1, BLUE)
    a, b = d["predator"]
    fish(s, a, b, 87, -1, RUST)
    s.route((a-58, b), (a-119, b-26), d["target"], color=RUST, dash=True)
    s.panel(190, d["zones"][0])
    s.panel(575, d["zones"][1])
    for x, col, name in zip([192, 398, 616], [TEAL, BLUE, RUST], d["legend"]):
        s.circle((x-48, 432), 6, col)
        s.text(x-31, 437, name, 16, INK, "start")


def projection(s, d):
    # Orthographic projection of two vertical screens onto the floor.
    run = d["run"]
    spans = []
    for i, (x, h) in enumerate(d["blocks"]):
        top = (x, 373-h)
        end = (x+run*h, 373)
        spans.append((x, end[0]))
        color = [TEAL, BLUE][i]
        s.poly([top, (x, 373), end], color, opacity=.21)
        s.line((x-58*run, top[1]-58), end, color, 1.7, dash=True)
        s.line((x-58*run, top[1]-58), top, color, 2.2, True)
        s.line(top, (x, 373), color, 9)
        s.line((x, 387+i*22), (end[0], 387+i*22), color, 9)
        s.text(x+21, top[1]+5, f"{d['names'][i]}   {h} cm", 16, color, "start", True)
    start, end = max(a for a, b in spans), min(b for a, b in spans)
    s.line((52, 373), (752, 373), INK, 2)
    if end>start:
        s.box(start, 381, end-start, 34, RUST)
    s.text(406, 439, f"Shared footprint    {max(0, end-start):.1f} cm", 16, RUST, bold=True)


def velocity(s, d):
    scale = d["px_per_unit"]
    a, b = d["vA"], d["vB"]
    relative = [i-j for i, j in zip(a, b)]
    p = (122, 360)
    vector = lambda v:(p[0]+scale*v[0], p[1]-scale*v[1])
    s.line((65, 360), (475, 360), HAIR, 2, True)
    s.line((122, 406), (122, 112), HAIR, 2, True)
    s.text(462, 387, "East", 15, MUTED)
    s.text(102, 120, "North", 15, MUTED, "end")
    for i, (u, v, components, label) in enumerate([
            (p, vector(a), a, "A"), (p, vector(b), b, "B"),
            (vector(b), vector(a), relative, "A − B")]):
        c = PALETTE[i]
        s.line(u, v, c, 4, True)
        x, y = move(u, v, math.dist(u, v)/2)
        s.text(x+[11, -29, 0][i], y+[26, 0, -19][i], label, 16, c, bold=True)
        s.text(528, 166+86*i, label, 18, c, "start", True)
        s.text(528, 195+86*i, f"({components[0]}, {components[1]}) m/s", 16, INK, "start")
    s.circle(p, 5, INK)
    s.text(530, 408, f"Relative speed   {math.hypot(*relative):.2f} m/s", 16, RUST, "start", True)


def terrain(s, d):
    # For each point, keep the highest light-blocking ray from the left.
    z = d["elevation"]
    step = d["spacing"]
    drop = math.tan(math.radians(d["altitude"]))*step
    p = lambda i, h:(56+i*688/(len(z)-1), 389-h*688/((len(z)-1)*step))
    surface = [p(i, v) for i, v in enumerate(z)]
    s.poly([p(0, 0)]+surface+[p(len(z)-1, 0)], MINT)
    roof = z[0]
    for i, (a, b) in enumerate(zip(z, z[1:])):
        next_ray = roof-drop
        # Split the span exactly where the terrain meets a descending ray.
        f = (roof-a)/(roof-a+b-next_ray) if b>next_ray else 1
        if f>0:
            end = p(i+f, a+f*(b-a))
            s.poly([p(i, a), p(i, roof), p(i+f, roof-f*drop), end], SKY)
            s.line(p(i, roof), p(i+f, roof-f*drop), BLUE, 1.8)
            s.line(p(i, a), end, BLUE, 5)
        if f<1:
            s.line(p(i+f, a+f*(b-a)), p(i+1, b), TEAL, 5)
        roof = max(next_ray, b)
    s.circle((110, 144), 21, "#e7b452")
    s.text(153, 148, f"Sun altitude    {d['altitude']}°", 16, GOLD, "start", True)
    for x, c, word in [(502, TEAL, "Sunlit"), (637, BLUE, "Shaded")]:
        s.line((x-24, 144), (x, 144), c, 5)
        s.text(x+10, 149, word, 16, INK, "start", True)
    s.line((56, 389), (744, 389), INK, 1.5)
    for i in range(0, len(z), 4):
        s.text(p(i, 0)[0], 414, f"{i*step} m", 15, MUTED)


def intervention(s, d):
    for k, (name, heights) in enumerate(zip(d["phases"], d["heights"])):
        x = 50+240*k
        s.panel(x+104, name)
        s.box(x, 156, 212, 184, SKY)
        s.box(x, 340, 212, 24, "#e1c799")
        for j, h in enumerate(heights):
            cx = x+30+j*38
            if h:
                tree(s, cx, 341, h, TEAL if h>80 else "#689453")
            else:
                s.box(cx-6, 330, 12, 11, "#ab7b44")
        number = sum(h>0 for h in heights)
        s.text(x+105, 396, f"{number} live stems", 17, INK, bold=True)
        s.text(x+105, 426, f"Year {d['years'][k]}", 15, MUTED)


def vessel(s, d):
    h = d["height_m"]
    floor = 395
    to_y = lambda depth:floor-depth*210/h
    top = to_y(h)
    s.box(122, top, 220, 210, "#b9d9ec")
    s.lineplot([(119, 127), (119, floor), (345, floor), (345, 127)], MUTED, 6)
    s.line((122, top), (342, top), BLUE, 3)
    s.line((75, top), (75, floor), MUTED, 1.5)
    for y in [top, floor]:
        s.line((63, y), (87, y), MUTED, 1.5)
    s.text(75, 287, f"{h} m", 15, INK, "end")
    s.text(232, 164, "Open surface", 16, BLUE, bold=True)
    s.panel(577, "Gauge pressure")
    for depth in d["depths_m"]:
        p = d["density"]*d["g"]*depth/1000
        y = to_y(h-depth)
        s.circle((289, y), 6, BLUE)
        s.line((298, y), (435, y), MUTED, 1, dash=True)
        s.box(435, y-10, 205*depth/h, 20, BLUE)
        s.text(445+205*depth/h, y+5, f"{p:.1f} kPa", 15, INK, "start", True)
        s.text(155, y+5, f"{depth} m", 15, INK, "start")
    s.text(561, 439, f"Density    {d['density']} kg/m³", 16, MUTED)


def profile(s, d):
    p = plot(s, 100, 157, 612, 222, d["spacing"]*(len(d["height"])-1), d["limit"], "Offset (m)", "Elevation (m)")
    points = [p(i*d["spacing"], v) for i, v in enumerate(d["height"])]
    baseline = p(0, d["reference"])[1]
    for (a, b), (c, e) in zip(points, points[1:]):
        cuts = [(a, b)]
        if (b-baseline)*(e-baseline)<0:
            cuts.append((a+(c-a)*(baseline-b)/(e-b), baseline))
        cuts.append((c, e))
        for u, v in zip(cuts, cuts[1:]):
            color = PEACH if u[1]+v[1]<2*baseline else SKY
            s.poly([u, v, (v[0], baseline), (u[0], baseline)], color)
    s.lineplot(points, INK, 2.8)
    s.line((100, baseline), (712, baseline), MUTED, 2, False, True)
    for xy in points:
        s.circle(xy, 4, WHITE, INK, 2)
    for x, c, label in [(338, RUST, "Cut"), (451, BLUE, "Fill"), (555, MUTED, f"Grade    {d['reference']} m")]:
        s.line((x, 132), (x+25, 132), c, 4, False, c==MUTED)
        s.text(x+35, 137, label, 15, INK, "start", True)


def apparatus(s, d):
    capacity = d["capacity_l"]
    rate = d["liters_per_min"]
    minutes = d["minutes"]
    level = min(capacity, minutes*rate)
    s.box(72, 286, 161, 103, SKY)
    s.lineplot([(71, 247), (71, 389), (234, 389), (234, 247)], MUTED, 4)
    s.lineplot([(152, 358), (152, 160), (382, 160), (382, 239)], TEAL, 5)
    s.tip((382, 192), (382, 239), TEAL, 14)
    s.circle((254, 160), 27, WHITE, TEAL, 3)
    s.poly([(244, 145), (268, 160), (244, 175)], TEAL)
    s.text(254, 115, f"Pump    {rate} L/min", 16, TEAL, bold=True)
    s.box(313, 389-159*level/capacity, 140, 159*level/capacity, "#9ecde2")
    s.lineplot([(312, 218), (312, 389), (454, 389), (454, 218)], MUTED, 4)
    s.line((315, 230), (452, 230), RUST, 2, dash=True)
    s.text(152, 422, "Feed tank", 16, INK, bold=True)
    s.text(383, 422, "Receiver", 16, INK, bold=True)
    for i, (name, value) in enumerate([("Usable volume", f"{capacity} L"), ("Collected", f"{level:g} L"), ("Remaining", f"{capacity-level:g} L")]):
        s.text(544, 159+91*i, name, 16, MUTED, "start")
        s.text(544, 195+91*i, value, 25, TEAL if i==1 else INK, "start", True)
    s.text(544, 424, f"Elapsed    {minutes} min", 16, INK, "start", True)


def main():
    charts = [hysteresis, contact, timing, circuit, ecosystem, cutaway, threshold, balance, quadrats,
              hull, choice, cutoff, framing, predation, projection, velocity, terrain, intervention,
              vessel, profile, apparatus]
    renderers = {"mech-"+fn.__name__:fn for fn in charts}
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
