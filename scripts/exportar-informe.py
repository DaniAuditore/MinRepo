"""Compone el informe Markdown del foro como PDF A4 con Chromium."""

from pathlib import Path
from tempfile import NamedTemporaryFile

import markdown
from playwright.sync_api import sync_playwright

REPORT = Path(__file__).resolve().parents[1] / "docs" / "sonarqube"

STYLE = """
@page { size: A4; }
body { font: 10pt/1.38 Arial, sans-serif; color: #1c2735; margin: 0; }
h1, h2, h3 { color: #143154; break-after: avoid; line-height: 1.16; }
h1 { font-size: 30pt; margin: 24mm 0 6mm; max-width: 155mm; }
h2 { font-size: 19pt; margin: 0 0 4mm; border-bottom: 1px solid #b8cbdc; padding-bottom: 2mm; }
h3 { font-size: 11.5pt; margin: 4mm 0 1.4mm; }
p { margin: 0 0 2.4mm; orphans: 3; widows: 3; }
ul, ol { padding-left: 6mm; margin: 0 0 3mm; }
li { margin-bottom: 1mm; }
li p { margin-bottom: 1mm; }
a { color: #174d75; }
code { font: 8.7pt Consolas, monospace; overflow-wrap: anywhere; }
pre { padding: 2mm 3mm; background: #eef3f7; white-space: pre-wrap; break-inside: avoid; margin: 2mm 0; }
table { border-collapse: collapse; margin: 3mm 0; width: 100%; font-size: 9pt; }
th { color: #fff; background: #23486a; text-align: left; }
th, td { padding: 1.35mm 2mm; border: 1px solid #ccd8e1; vertical-align: top; }
.tabla-hallazgos th:nth-child(2) { width: 13%; }
.tabla-hallazgos th:nth-child(3) { width: 31%; }
tr { break-inside: avoid; }
img { display: block; width: 100%; height: auto; max-height: 117mm; object-fit: contain; object-position: left; }
figure { margin: 3mm 0; break-inside: avoid; }
figcaption { font-size: 8.6pt; color: #3c5165; margin-top: 1.5mm; }
.salto { break-before: page; }
.portada { border-top: 3px solid #23486a; padding-top: 8mm; margin-top: 20mm; }
.portada p { margin-bottom: 3mm; }
"""

FOOTER = """
<div style="width:100%;padding:0 17mm;color:#43586d;font:8pt Arial;display:flex;justify-content:space-between">
  <span>Universidad de La Frontera · Pruebas de Software</span>
  <span><span class="pageNumber"></span> / <span class="totalPages"></span></span>
</div>
"""


def main():
    source = (REPORT / "informe.md").read_text(encoding="utf-8")
    body = markdown.markdown(source, extensions=["tables", "fenced_code", "md_in_html"])
    html = (
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        "<title>MinRepo · Evaluación de calidad con SonarQube</title>"
        f"<style>{STYLE}</style></head><body>{body}</body></html>"
    )
    with NamedTemporaryFile(dir=REPORT, suffix=".html", delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(html.encode("utf-8"))
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page()
            page.goto(temporary.as_uri(), wait_until="networkidle")
            missing = page.locator("img").evaluate_all(
                "(images) => images.filter(image => !image.complete || !image.naturalWidth).map(image => image.src)"
            )
            if missing:
                raise RuntimeError(f"Imágenes ausentes: {missing}")
            page.pdf(
                path=REPORT / "Informe_SonarQube_MinRepo.pdf",
                format="A4",
                margin={
                    "top": "15mm",
                    "bottom": "16mm",
                    "left": "17mm",
                    "right": "17mm",
                },
                print_background=True,
                display_header_footer=True,
                header_template="<span></span>",
                footer_template=FOOTER,
                outline=True,
                tagged=True,
            )
    finally:
        temporary.unlink()


if __name__ == "__main__":
    main()
