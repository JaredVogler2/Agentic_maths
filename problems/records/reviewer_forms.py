"""Build the fillable review sheets. Tested with ReportLab 4.4.9."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT_DIR = Path("/usr/share/fonts/truetype/liberation")
for alias, name in (("Body", "Sans-Regular"), ("Bold", "Sans-Bold"), ("Title", "Serif-Bold")):
    pdfmetrics.registerFont(TTFont(alias, str(FONT_DIR / ("Liberation"+name+".ttf"))))
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4

ROOT = Path(__file__).resolve().parent.parent
STUDIES = {
    "09-five-stage-designs": (
        "Five-look Bernoulli tests", "Sequential analysis", "#006B64",
        "Does every optimum require the three specified calendars?",
        "Check Sections 4-5 and 8. Compare unconditional error limits with error control by calendar.",
        "Can the search exclude a valid procedure? Are all the equality cases justified?",
        "Do the tiny omission costs affect the interpretation of the result?"),
    "10-neural-operator-transfer": (
        "Randomized model selection", "Robust optimization", "#8B411D",
        "When do endpoint tests miss a loss inside a score interval?",
        "Check the clipping proof, the smallest counterexample and the polytope dual in Sections 2-4.",
        "Are any minimizing tables missing? Are the LP normalization and signs valid?",
        "Which conclusions depend on the score set or on keeping systems independent?"),
    "11-crystal-grid": (
        "A periodic crystal energy gap", "Mathematical materials science", "#254F7C",
        "Does the certificate cover every commensurate period?",
        "Check the physical conventions in Section 2 and the interval proof in Sections 4–7.",
        "Audit the exact zeros, the corner Hessians and the use of the auxiliary planes.",
        "Does the block argument justify the tolerance in Section 8 for all permitted local terms?"),
}


def render(folder, spec):
    title, topic, accent, lead, context, proof, scope = spec
    code = folder[:2]
    target = ROOT / folder / "external" / "REPORT.pdf"
    c = Canvas(str(target), pagesize=A4, invariant=True, pageCompression=1)
    c.setTitle("Review report | "+title)
    c.setAuthor("")
    c.setSubject("External mathematical review. 28 December 2026 draft.")
    W, H = A4
    x, width = 40, W-80
    ink, shade = "#172F42", "#385368"

    def label(at, msg, size=10, face="Body", color=ink, dx=0):
        assert c.stringWidth(msg, face, size) <= width-dx, msg
        c.setFillColor(HexColor(color))
        c.setFont(face, size)
        c.drawString(x+dx, H-at, msg)

    def box(key, at, height, prompt, short=False):
        c.acroForm.textfield(
            name=code+"_"+key, tooltip=prompt, x=x, y=H-at-height,
            width=width, height=height, borderStyle="solid", borderWidth=0.7,
            borderColor=HexColor("#A5BAC3"), fillColor=HexColor("#F6F9FA"),
            textColor=HexColor(ink), fontSize=10, fontName="Helvetica",
            maxlen=90 if short else 1500, fieldFlags="" if short else "multiline")

    c.setFillColor(HexColor(accent))
    c.rect(x, H-37, width, 3, fill=1, stroke=0)
    label(59, "REVIEW REPORT    /    "+code+"    /    "+topic.upper(), 10, "Bold", accent)
    label(59, "28 DEC 2026", 9, "Bold", shade, 450)
    label(91, title, 26, "Title")
    label(116, lead, 13, "Bold")
    label(134, context, 10, color=shade)
    label(157, "Reviewer or initials (optional), date, expertise and relevant interests", 10, "Bold")
    box("reviewer", 164, 25, "Reviewer, date, expertise and relevant interests", True)

    sections = [
        ("argument", 210, "01   Proof and possible counterexamples", proof, 99),
        ("evidence", 364, "02   Computational checks", "Name the files or commands you checked and report any mismatch or missing evidence.", 77),
        ("novelty", 494, "03   Prior work and significance", "Give the closest citation and identify exactly which result it covers or leaves open.", 77),
        ("scope", 624, "04   Scope and interpretation", scope, 65),
        ("decision", 743, "05   Recommendation and essential revisions", None, 48),
    ]
    for key, top, heading, hint, height in sections:
        label(top, heading, 11, "Bold", accent)
        if hint:
            label(top+16, hint, 10, color=shade)
        box(key, top+(23 if hint else 7), height, hint or heading)
    label(816, "Save a copy and return it directly to the requester. Attach longer comments separately.", 9, color=shade)
    c.showPage()
    c.save()


if __name__ == "__main__":
    for folder, spec in STUDIES.items():
        render(folder, spec)
