"""Offline SVG of the December thresholds and Pareto boundary. Uses exact inputs."""
from fractions import Fraction as F
from html import escape
from pathlib import Path
from sys import argv
if __package__:
    from . import links
else:
    import links

INK, STEEL = "#102F40", "#415F70"
BLUE, GOLD, GRAY = "#006E7B", "#A14513", "#576783"
GRID = "#D7E1E7"


def svg():
    verified = links.run()
    boundary = [(F(a, h), F(b, h))
                for h, a, b, _, _ in verified["boundary_denominator_caps_and_leads"]]
    pts = verified["scaled_leads_and_divisor"]
    assert pts["P"] == [15, 12, 1] and pts["C"] == [28, -20, 1]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="625" '
        'viewBox="0 0 1260 625" role="img" aria-labelledby="title description">',
        '<title id="title">One policy for the December voice comparison</title>',
        '<desc id="description">Without a nonresponse penalty, a missing Generation penalty '
        'above 13.11 percent allows one rule to guarantee both reversals using exact issue '
        'shares. With the full missingness penalty, the maximum overall lead compatible '
        'with a nonnegative shared-success lead is 19.875 credited successes.</desc>',
        '<rect width="1260" height="625" fill="white"/>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">']
    add = out.append

    def label(x, y, text, size=16, color=INK, align="start", bold=False):
        weight = "bold" if bold else "normal"
        add(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{align}">{escape(text)}</text>')

    def line(x, y, u, v, color=GRID, width=1.2, dash=""):
        add(f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" stroke="{color}" '
            f'stroke-width="{width}" stroke-dasharray="{dash or "none"}" fill="none"/>')

    def dot(x, y, color, r=5.5):
        add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}" stroke="white" stroke-width="2"/>')

    def path(points, color, width=3.7, dash="", fill="none"):
        s = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        add(f'<polyline points="{s}" fill="{fill}" stroke="{color}" '
            f'stroke-linejoin="round" stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>')

    label(45, 43, "One quality rule for two success comparisons", 27, bold=True)
    label(45, 74, "December 2026   /   Gemini Live 1 minus GPT Live 1.2   /   900 task pairs, 732 shared successes", 17, STEEL)
    line(45, 95, 1215, 95)
    line(626, 115, 626, 544)
    label(45, 130, "Penalty caps needed for a reversal", 20, bold=True)
    label(665, 130, "Largest simultaneous guarantees", 20, bold=True)
    label(45, 159, "Unscored Generation penalty, % of credit", 16, STEEL)
    label(665, 159, "Lead on shared successes, credits", 16, STEEL)
    X = lambda a: 114 + 470 * float(a) / 0.0065
    Y = lambda b: 494 - 298 * float(b) / .18
    for a in [0, .002, .004, .006]:
        line(X(a), 196, X(a), 494)
        label(X(a), 518, f"{100*a:g}%", 15, STEEL, "middle")
    for b in [0, .05, .10, .15]:
        line(114, Y(b), 584, Y(b))
        label(101, Y(b)+5, f"{100*b:g}%", 15, STEEL, "end")
    label(350, 547, "Nonresponse penalty, % of credit", 16, INK, "middle")

    def draw(knots):
        return [(X(a), Y(b)) for a, b in knots]

    binary = [(0, F(1, 6)), (F(3, 517), F(3, 517)), (F(1, 166), 0)]
    full = [(0, F(3, 31)), (F(1, 177), F(1, 177)), (F(1, 166), 0)]
    path(draw(binary), GRAY, 2.7, "9 5")
    path(draw(boundary[:3]) + [(X(0), Y(F(3, 31)))], "none", 0, fill="#F8E7D9")
    path(draw(full), GOLD, 3)
    path(draw(boundary), BLUE, 4)
    for knots, color in ((binary, GRAY), (full, GOLD), (boundary, BLUE)):
        dot(*draw(knots)[0], color)
    for i, (s, color, d) in enumerate((("Binary, both", GRAY, "8 5"), ("Share, both", BLUE, ""),
                                         ("Share, overall only", GOLD, ""))):
        y = 206 + 26 * i
        line(357, y, 388, y, color, 3.1, d)
        label(395, y+5, s, 15, color, bold=True)
    for a, b, s, color in ((.00013, .168, "16.67%", GRAY),
                           (.00013, .134, "13.11%", BLUE), (.00013, .071, "9.68%", GOLD)):
        label(X(a), Y(b), s, 15, color, bold=True)

    U = lambda f: 723 + (f-10) * 24.4
    V = lambda s: 494 - (s+24) * 298 / 40
    for f in [10, 15, 20, 25, 30]:
        line(U(f), 196, U(f), 494)
        label(U(f), 518, str(f), 15, STEEL, "middle")
    for s in [-20, -10, 0, 10]:
        line(U(10), V(s), U(30), V(s), INK if not s else GRID, 1.4 if not s else 1.2)
        label(U(10)-13, V(s)+5, str(s).replace("-", "−"), 15, STEEL, "end")
    label(968, 547, "Overall lead, credits", 16, INK, "middle")
    cross = (U(159/8), V(0))
    P, C = (U(15), V(12)), (U(28), V(-20))
    path([(U(10), V(0)), (U(10), V(12)), P, cross], "none", 0, fill="#E1F3F0")
    path([P, C], INK, 3.8)
    path([P, cross], BLUE, 4)
    line(cross[0], cross[1], cross[0], 494, BLUE, 1.6, "5 4")
    dot(*P, BLUE, 6.4)
    dot(*C, INK, 6.4)
    dot(*cross, BLUE, 6.4)
    label(P[0]+15, P[1]-5, "P   (15, 12)", 16, BLUE, bold=True)
    label(cross[0]+13, cross[1]-10, "Shared tie (19.875, 0)", 16, BLUE, bold=True)
    label(C[0]-12, C[1]+19, "C   (28, −20)", 16, INK, "end", True)
    label(741, 390, "Exact issue shares", 15, STEEL)
    label(741, 414, "Nonresponse cap 0%", 15, STEEL)
    label(741, 438, "Unscored cap 100%", 15, STEEL)
    line(45, 566, 1215, 566)
    label(45, 596, "A strict win requires a cap beyond the boundary. Guarantees allow all within-cell assignments of quality records.", 16, STEEL)
    add("</g></svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(argv) == 2:
        Path(argv[1]).write_text(svg(), encoding="utf-8")
    else:
        assert len(argv) == 1
        assert svg() == (links.DATA.parent / "figures" / "links.svg").read_text(encoding="utf-8")
        print("PASS regenerated penalty and simultaneous-guarantee figure")
