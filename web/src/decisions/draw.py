"""Editable decision analysis examples. Python 3.10+, standard library only.

Run python draw.py --out figures. To redraw one example add --only decision-costs.
Edit the corresponding record in data.json to change values, labels and captions.
The layouts are designed for the example sizes. Recheck spacing if resizing labels.
"""
import argparse
import json
import math
import statistics
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK, MUTED, HAIR, PALE = "#173247", "#496375", "#cfdee5", "#f0f5f7"
TEAL, BLUE, RUST, GOLD = "#087b74", "#345d99", "#bd512d", "#b48022"
MINT, SKY, PEACH = "#d9efea", "#e3ecfb", "#fae7db"
PALETTE = [TEAL, BLUE, RUST, GOLD, MUTED]
WHITE = "#ffffff"


def pt(xy):
    return f"{xy[0]:.2f},{xy[1]:.2f}"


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

    def line(self, a, b, color=MUTED, width=2, dash=False):
        self.path(f"M{pt(a)}L{pt(b)}", color, width, dash=dash)

    def circle(self, xy, r, fill, stroke="none", width=1):
        self.lines.append(f'<circle cx="{xy[0]:.2f}" cy="{xy[1]:.2f}" r="{r}" '
                          f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def save(self, path):
        path.write_text("\n".join(self.lines + ["</svg>", ""]), encoding="utf-8", newline="\n")

    def poly(self, points, fill, stroke="none", width=1, opacity=1):
        self.path("M"+"L".join(map(pt, points))+"Z", stroke, width, fill, opacity=opacity)

    def lineplot(self, points, color=INK, width=2.5, dash=False):
        self.path("M"+"L".join(map(pt, points)), color, width, dash=dash)


def axis(s, x, w, xs, ys, labels):
    def project(a, b):
        return (x+w*(a-xs[0])/(xs[-1]-xs[0]), 383-229*(b-ys[0])/(ys[-1]-ys[0]))
    s.text(x, 129, labels[1], 16, INK, "start", True)
    for u in xs:
        s.text(project(u, 0)[0], 407, f"{u:g}", 14, MUTED)
    for v in ys:
        y = project(0, v)[1]
        s.line((x, y), (x+w, y), HAIR, 1)
        s.text(x-12, y+5, f"{v:g}", 14, MUTED, "end")
    s.lineplot([(x, 154), (x, 383), (x+w, 383)], MUTED, 1.5)
    s.text(x+w/2, 436, labels[0], 16, INK)
    return project


def costs(s, d):
    p = axis(s, 88, 471, d["demand"], d["limits"], ("Demand (units)", "Cost ($)"))
    supply = d["tariffs"]
    fixed = supply[d["fixed_index"]]
    cost = lambda tariff, q:tariff[0]+tariff[1]*q
    steps = list(d["demand"])
    # Include tariff intersections for an exact lower envelope.
    for a, b in supply:
        for c, e in supply:
            if b!=e and min(steps)<(c-a)/(b-e)<max(steps):
                steps.append((c-a)/(b-e))
    q = sorted(set(steps))
    locked = [p(n, cost(fixed, n)) for n in q]
    best = [p(n, min(cost(t, n) for t in supply)) for n in q]
    s.poly(locked+best[::-1], MINT)
    s.lineplot(best, TEAL, 3.5)
    s.lineplot(locked, RUST, 2.5, True)
    for i, (name, c) in enumerate(zip(d["names"], [RUST, TEAL])):
        y = 190+i*52
        s.line((590, y), (623, y), c, 3, not i)
        s.text(635, y+5, name, 16, c, "start", True)
    s.text(591, 309, "Peak saving", 16, MUTED, "start")
    saving = max(cost(fixed, n)-min(cost(t, n) for t in supply) for n in q)
    s.text(591, 347, "$"+f"{saving:g}", 26, INK, "start", True)


def sensitivity(s, d):
    # Hold other inputs at baseline for the joint response.
    base = d["base"]
    factors = list(d["inputs"].items())
    scale = 125/max(abs(v) for _, v in factors)
    s.text(243, 125, "A    One factor at a time", 17, INK, bold=True)
    for i, (name, v) in enumerate(sorted(factors, key=lambda z:-abs(z[1]))):
        y = 165+i*45
        s.text(114, y+5, name, 15, INK, "end")
        for j in [-1, 1]:
            x = 273+v*scale*j
            s.box(min(x, 273), y-11, abs(v*scale), 22, TEAL if j>0 else BLUE)
            s.text(x+7*(1 if x>273 else -1), y+5, base+j*v, 14, INK, "start" if x>273 else "end")
    s.line((273, 143), (273, 409), MUTED, 1.4, True)
    s.text(273, 435, f"Baseline score    {base}", 15, MUTED)
    s.text(628, 125, "B    Joint score", 17, INK, bold=True)
    levels = [-1, -.5, 0, .5, 1]
    (first, u), (second, v) = factors[:2]
    for i, a in enumerate(levels):
        for j, b in enumerate(reversed(levels)):
            score = base+a*u+b*v+d["interaction"]*a*b
            x, y = 526+46*i, 153+46*j
            color = TEAL if score>base else BLUE
            t = abs(score-base)/(abs(u)+abs(v)+abs(d["interaction"]))
            s.box(x, y, 45, 45, PALE)
            s.poly([(x, y), (x+45, y), (x+45, y+45), (x, y+45)], color, opacity=t)
            s.text(x+22, y+28, f"{score:g}", 14, WHITE if t>.59 else INK, bold=True)
        s.text(548+46*i, 405, f"{a:g}", 14, MUTED)
        s.text(515, 365-46*i, f"{a:g}", 14, MUTED, "end")
    s.text(640, 435, first, 16, INK)
    s.text(509, 145, second, 14, MUTED, "end")


def boundary(s, d):
    # A fixed premium eliminates the loss if an event occurs.
    premium = d["premium"]
    p = axis(s, 86, 272, d["loss"], d["risk"], ("Loss per event ($)", "Event probability"))
    xmin, xmax = d["loss"][0], d["loss"][-1]
    ymax = d["risk"][-1]
    x0 = max(xmin, premium/ymax)
    if x0<xmax:
        curve = [p(x, premium/x) for x in [x0+(xmax-x0)*k/80 for k in range(81)]]
        s.poly(curve+[p(xmax, ymax), p(x0, ymax)], TEAL, opacity=.17)
        s.lineplot(curve, TEAL, 3)
    s.text(286, 192, "Cover", 16, TEAL, bold=True)
    s.text(177, 333, "Retain risk", 16, INK, bold=True)
    q = axis(s, 477, 267, d["budget"], [0, 25, 50, 75, 100], ("Budget ($)", "Eligible sites covered (%)"))
    sites = sum(prob*loss>premium for prob, loss in d["sites"])
    total = d["budget"][-1]
    steps = [q(0, 0)]
    for k in range(1, sites+1):
        if k*premium<=total:
            steps.extend([q(k*premium, 100*(k-1)/sites), q(k*premium, 100*k/sites)])
    steps.append((q(total, 0)[0], steps[-1][1]))
    s.lineplot(steps, BLUE, 3)
    for prob, loss in d["sites"]:
        s.circle(p(loss, prob), 5, TEAL if prob*loss>premium else INK, WHITE, 1)
    for xy in steps[2:-1:2]:
        s.circle(xy, 4, BLUE)
    s.text(506, 188, "$"+str(premium)+" per site", 16, BLUE, "start", True)


def morris(s, d):
    p = axis(s, 91, 550, d["x_ticks"], d["y_ticks"],
             ("Mean absolute elementary effect (μ*)", "Standard deviation of elementary effects (σ)"))
    for name, values in d["effects"].items():
        mu = statistics.fmean(map(abs, values))
        sd = statistics.stdev(values)
        x, y = p(mu, sd)
        color = TEAL if mu>=d["cutoff"] else MUTED
        s.circle((x, y), 7, color, WHITE, 1)
        s.text(x+12, y+5, name, 15, color, "start", True)
    x, _ = p(d["cutoff"], 0)
    s.line((x, 154), (x, 383), RUST, 1.6, True)
    s.text(x+10, 177, "Screen", 15, RUST, "start")


def reversal(s, d):
    a, b = d["scores"]
    p = axis(s, 86, 514, [0, .25, .5, .75, 1], d["limits"],
             ("Weight on speed", "Weighted score"))
    # Each pair holds the quality and speed score for one alternative.
    gap = b[0]-a[0]
    w = gap/(a[1]-b[1]+gap)
    if not 0<w<1:
        raise ValueError("Use alternatives with one interior crossing")
    for i, (name, (u, v)) in enumerate(zip(d["names"], [a, b])):
        c = [BLUE, TEAL][i]
        s.line(p(0, u), p(1, v), c, 3.2)
        for pos in [p(0, u), p(1, v)]:
            s.circle(pos, 5, c)
        s.text(614, p(1, v)[1]+5, name, 16, c, "start", True)
    cross = p(w, a[0]*(1-w)+a[1]*w)
    s.line(cross, p(w, d["limits"][0]), RUST, 1.6, True)
    s.circle(cross, 7, RUST, WHITE, 2)
    s.text(cross[0], 169, f"Tie at w = {w:.2f}", 16, RUST, bold=True)


def ranks(s, d):
    phases = d["phases"]
    x = lambda i:158+475*i/(len(phases)-1)
    y = lambda rank:181+55*(rank-1)
    for i, phase in enumerate(phases):
        s.text(x(i), 128, phase, 16, INK, bold=True)
        s.line((x(i), 150), (x(i), 421), HAIR, 1.5)
    for i, (name, row) in enumerate(d["scores"].items()):
        rank = [1+sum(other[j]>v for other in d["scores"].values()) for j, v in enumerate(row)]
        points = [(x(j), y(k)) for j, k in enumerate(rank)]
        c = PALETTE[i]
        s.lineplot(points, c, 3)
        s.text(128, y(rank[0])+6, name, 16, c, "end", True)
        s.text(663, y(rank[-1])+6, name, 16, c, "start", True)
        for k, xy in zip(rank, points):
            s.circle(xy, 14, c, WHITE, 2)
            s.text(xy[0], xy[1]+5, k, 15, WHITE, bold=True)


def bifurcation(s, d):
    p = axis(s, 84, 263, d["r_ticks"], d["x_ticks"], ("Parameter r", "Equilibrium x"))
    left, right = d["r_ticks"][0], d["r_ticks"][-1]
    s.line(p(left, 0), p(0, 0), TEAL, 3)
    s.line(p(0, 0), p(right, 0), RUST, 2.4, True)
    for sign in [-1, 1]:
        s.lineplot([p(right*(i/60)**2, sign*math.sqrt(right)*i/60) for i in range(61)], TEAL, 3)
    r = d["r"]
    s.line(p(r, d["x_ticks"][0]), p(r, d["x_ticks"][-1]), MUTED, 1.4, True)
    for root in [-math.sqrt(r), 0, math.sqrt(r)]:
        s.circle(p(r, root), 5, RUST if root==0 else TEAL, WHITE)
    q = axis(s, 477, 265, d["x_ticks"], d["v_ticks"], ("State x", f"dx/dt at r = {r:g}"))
    speed = lambda z:r*z-z**3
    s.line(q(d["x_ticks"][0], 0), q(d["x_ticks"][-1], 0), MUTED, 1.4)
    xs = [d["x_ticks"][0]+i*(d["x_ticks"][-1]-d["x_ticks"][0])/160 for i in range(161)]
    s.lineplot([q(z, speed(z)) for z in xs], BLUE, 2.8)
    for u in [-1.1, -.55, .55, 1.1]:
        a, b = q(u, speed(u))
        dx = .02 if speed(u)>0 else -.02
        x, y = q(u+dx, speed(u+dx))
        length = math.dist((a, b), (x, y))
        vx, vy = (x-a)/length, (y-b)/length
        s.poly([(a+8*vx, b+8*vy), (a-6*vx+5*vy, b-6*vy-5*vx), (a-6*vx-5*vy, b-6*vy+5*vx)], BLUE)
    for root in [-math.sqrt(r), 0, math.sqrt(r)]:
        s.circle(q(root, 0), 5, RUST if root==0 else TEAL, WHITE)


def paired(s, d):
    pairs = sorted((a-b, name) for name, a, b in d["pairs"])
    n = len(pairs)
    x = lambda v:206+v*13
    s.text(195, 128, "A    Score difference", 16, INK, bold=True)
    s.line((206, 147), (206, 383), MUTED, 1.5)
    for i, (delta, name) in enumerate(pairs):
        y = 160+i*211/(n-1)
        c = TEAL if delta>0 else RUST if delta<0 else MUTED
        s.text(73, y+5, name, 14, INK, "end")
        s.line((206, y), (x(delta), y), c, 3)
        s.circle((x(delta), y), 5, c)
    for k in d["ticks"]:
        s.text(x(k), 407, k, 14, MUTED)
    s.text(206, 436, "Score A − score B", 16, INK)
    q = axis(s, 465, 279, d["threshold"], [0, 25, 50, 75, 100],
             ("Required lead", "B    Win rate (%)"))
    gains = sorted({value for value, _ in pairs if value>0})
    rate = lambda u:100*sum(v>u for v, _ in pairs)/n
    data = [q(0, rate(0))]
    for v in gains:
        point = q(v, rate(v))
        data.extend([(point[0], data[-1][1]), point])
    data.append(q(d["threshold"][-1], 0))
    s.lineplot(data, TEAL, 3)
    for xy in data[:-1:2]:
        s.circle(xy, 4.5, TEAL)


def variance(s, d):
    p = axis(s, 96, 496, d["periods"], [0, 25, 50, 75, 100],
             ("Forecast horizon (months)", "Share of total variance (%)"))
    totals = list(map(sum, zip(*d["components"].values())))
    for i, (name, values) in enumerate(d["components"].items()):
        points = [p(t, 100*v/total) for t, v, total in zip(d["periods"], values, totals)]
        color = PALETTE[i]
        s.lineplot(points, color, 3)
        for xy in points:
            s.circle(xy, 4.7, WHITE, color, 2)
        s.text(608, points[-1][1]+6, name, 16, color, "start", True)


def main():
    charts = [costs, sensitivity, boundary, morris, reversal, ranks, bifurcation, paired, variance]
    renderers = {"decision-"+fn.__name__:fn for fn in charts}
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
