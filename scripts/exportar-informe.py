"""Genera el Word editable con Pandoc y exporta su maquetación a PDF."""

import argparse
import hashlib
import shutil
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import pypandoc
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

REPORT = Path(__file__).resolve().parents[1] / "docs" / "sonarqube"
NAME = "Informe_SonarQube_MinRepo"
OFFICE_IMAGE = (
    "gotenberg/gotenberg:9-libreoffice@sha256:"
    "47e3d92917b6a9916709ce9cf1512a56739f849c87d79e9fc81795e74422a6b9"
)
PAGE_WIDTH = 176
NAVY = "143154"
INK = "1C2735"
TABLE_HEADER = "23486A"

TABLE_WIDTHS = {
    ("Elemento", "Configuración de ambas mediciones"): (32, 144),
    ("Métrica", "Inicial", "Métrica", "Inicial"): (62, 26, 62, 26),
    (
        "ID",
        "Tipo y gravedad",
        "Regla SonarQube",
        "Archivo y línea",
        "Problema identificado",
        "Acción propuesta",
    ): (11, 22, 27, 36, 40, 40),
    ("Suite", "Inicial", "Posterior"): (106, 35, 35),
    ("Métrica", "Inicial", "Posterior", "Variación"): (74, 28, 30, 44),
}

# Coordenadas de presentación. El DOCX conserva cada PNG completo, sin recomprimirlo.
CROPS = {
    "evidencias/inicial/dashboard.png": (247, 71, 1440, 802),
    "evidencias/posterior/dashboard.png": (247, 71, 1440, 802),
    "evidencias/hallazgos/H01.png": (548, 185, 1440, 655),
    "evidencias/hallazgos/H02.png": (548, 185, 1440, 655),
    "evidencias/hallazgos/H03.png": (548, 185, 1440, 631),
    "evidencias/posterior/hallazgos/H01.png": (548, 185, 1440, 605),
    "evidencias/posterior/hallazgos/H02.png": (548, 185, 1440, 605),
}


def element(name, **attributes):
    node = OxmlElement(name)
    for key, value in attributes.items():
        node.set(qn(f"w:{key}"), str(value))
    return node


def color(value):
    return RGBColor.from_string(value)


def font_name(style, name):
    style.font.name = name
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    for attribute in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        fonts.attrib.pop(qn(f"w:{attribute}"), None)


def page_format(section):
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = section.right_margin = Mm(17)
    section.top_margin = Mm(15)
    section.bottom_margin = Mm(16)
    section.footer_distance = Mm(7)


def reference_document(pandoc, path):
    template = subprocess.check_output(
        [pandoc, "--print-default-data-file=reference.docx"]
    )
    path.write_bytes(template)
    document = Document(path)
    page_format(document.sections[0])
    styles = document.styles
    normal = styles["Normal"]
    font_name(normal, "Arial")
    normal.font.size = Pt(10)
    normal.font.color.rgb = color(INK)
    normal.paragraph_format.line_spacing = 1.16
    normal.paragraph_format.space_after = Pt(6)
    footer_style = styles.add_style("Footer", WD_STYLE_TYPE.PARAGRAPH)
    footer_style.base_style = normal
    font_name(footer_style, "Arial")
    footer_style.font.size = Pt(8)
    footer_style.font.color.rgb = color("43586D")
    for name, size, before, after in (
        ("Title", 29, 43, 16),
        ("Heading 1", 18, 13, 6),
        ("Heading 2", 12, 9, 4),
    ):
        style = styles[name]
        font_name(style, "Arial")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color(NAVY)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.line_spacing = 1.11
    for style in styles:
        if style.name not in {"Image Caption", "Table Caption", "Caption"}:
            continue
        font_name(style, "Arial")
        style.font.size = Pt(9)
        style.font.color.rgb = color("43586D")
        style.font.italic = False
        style.paragraph_format.space_before = Pt(3)
        style.paragraph_format.space_after = Pt(6)
    styles.add_style("Source Code", WD_STYLE_TYPE.PARAGRAPH).base_style = normal
    for name in ("Source Code", "Verbatim Char"):
        font_name(styles[name], "Courier New")
        styles[name].font.size = Pt(8.7)
        styles[name].font.color.rgb = color(INK)
    code = styles["Source Code"].paragraph_format
    code.space_before = Pt(4)
    code.space_after = Pt(6)
    code.line_spacing = 1.06
    code.keep_together = True
    code.left_indent = Mm(2)
    code.right_indent = Mm(2)
    styles["Source Code"].element.get_or_add_pPr().append(
        element("w:shd", fill="EEF3F7")
    )
    document.save(path)


def footer(section):
    paragraph = section.footer.paragraphs[0]
    paragraph.clear()
    paragraph.style = "Footer"
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Mm(PAGE_WIDTH), WD_TAB_ALIGNMENT.RIGHT
    )
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.add_run("Universidad de La Frontera · Pruebas de Software\t")
    paragraph._p.append(element("w:fldSimple", instr="PAGE"))
    paragraph.add_run(" / ")
    paragraph._p.append(element("w:fldSimple", instr="NUMPAGES"))


def set_language(document):
    defaults = document.styles.element.find(qn("w:docDefaults"))
    default_run = defaults.find(qn("w:rPrDefault")).find(qn("w:rPr"))
    normal_run = document.styles["Normal"].element.get_or_add_rPr()
    for properties in (default_run, normal_run):
        current = properties.find(qn("w:lang"))
        if current is not None:
            properties.remove(current)
        properties.append(
            element("w:lang", val="es-CL", eastAsia="es-CL", bidi="es-CL")
        )
    document.core_properties.language = "es-CL"


def format_table(table):
    labels = tuple(cell.text.strip() for cell in table.rows[0].cells)
    widths = TABLE_WIDTHS[labels]
    table.autofit = False
    table.style = "Table"
    borders = element("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(element(f"w:{edge}", val="single", sz=4, color="CCD8E1"))
    table._tbl.tblPr.insert_element_before(borders, "w:shd", "w:tblLayout", "w:tblLook")
    for column, width in zip(table.columns, widths, strict=True):
        column.width = Mm(width)
    for row_index, row in enumerate(table.rows):
        properties = row._tr.get_or_add_trPr()
        if properties.find(qn("w:cantSplit")) is None:
            properties.insert_element_before(
                element("w:cantSplit"), "w:trHeight", "w:tblHeader"
            )
        if row_index == 0 and properties.find(qn("w:tblHeader")) is None:
            properties.append(element("w:tblHeader"))
        for cell_index, cell in enumerate(row.cells):
            cell.width = Mm(widths[cell_index])
            properties = cell._tc.get_or_add_tcPr()
            fill = (
                TABLE_HEADER
                if row_index == 0
                else ("F1F5F9" if row_index % 2 == 0 else "FFFFFF")
            )
            properties.insert_element_before(
                element("w:shd", fill=fill), "w:noWrap", "w:tcMar", "w:vAlign"
            )
            if labels[0] == "ID" and cell_index == 2:
                properties.insert_element_before(
                    element("w:noWrap"), "w:tcMar", "w:vAlign"
                )
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_before = Pt(2.4)
                paragraph.paragraph_format.space_after = Pt(2.4)
                paragraph.paragraph_format.keep_with_next = (
                    row_index < len(table.rows) - 1
                )
                for run in paragraph.runs:
                    run.font.size = Pt(9)
                    if row_index == 0:
                        run.font.bold = True
                        run.font.color.rgb = color("FFFFFF")


def crop_pictures(document):
    coordinates = {
        hashlib.sha256((REPORT / name).read_bytes()).digest(): bounds
        for name, bounds in CROPS.items()
    }
    for shape in document.inline_shapes:
        picture = shape._inline.graphic.graphicData.pic
        fill = picture.blipFill
        blob = document.part.related_parts[fill.blip.embed].blob
        left, top, right, bottom = coordinates[hashlib.sha256(blob).digest()]
        width, height = struct.unpack(">II", blob[16:24])
        crop = OxmlElement("a:srcRect")
        for attribute, pixels, dimension in (
            ("l", left, width),
            ("t", top, height),
            ("r", width - right, width),
            ("b", height - bottom, height),
        ):
            crop.set(attribute, str(round(100_000 * pixels / dimension)))
        fill.insert(1, crop)
        shape.height = int(shape.width * (bottom - top) / (right - left))
        picture_paragraph = shape._inline.xpath("ancestor::w:p")[0]
        picture_paragraph.get_or_add_pPr().get_or_add_keepNext()


def paginate(document):
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text.startswith("Evaluación y mejora"):
            paragraph.style = "Title"
        elif paragraph.style.name == "Heading 2":
            paragraph.style = "Heading 1"
        elif paragraph.style.name == "Heading 3":
            paragraph.style = "Heading 2"
        if text.startswith(
            (
                "1. Descripción",
                "2.1. Resultados iniciales",
                "3. Hallazgos",
                "4. Correcciones",
                "5. Resultados posteriores",
                "Anexo. Evidencias",
                "H02 · Mensaje",
            )
        ):
            paragraph.paragraph_format.page_break_before = True
        if text.startswith("Tabla "):
            paragraph.paragraph_format.keep_with_next = True
        if text.startswith(("Cobertura.", "Duplicación.")):
            paragraph.paragraph_format.keep_together = True
        if text.startswith("Figura "):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT


def make_word(pandoc, temporary):
    reference = temporary / "referencia.docx"
    word = temporary / f"{NAME}.docx"
    reference_document(pandoc, reference)
    subprocess.run(
        [
            pandoc,
            "informe.md",
            "--from=markdown",
            "--to=docx",
            "--resource-path=.",
            "--metadata=lang:es-CL",
            "--syntax-highlighting=none",
            f"--reference-doc={reference}",
            f"--output={word}",
        ],
        cwd=REPORT,
        check=True,
    )
    document = Document(word)
    for section in document.sections:
        page_format(section)
        footer(section)
    set_language(document)
    for table in document.tables:
        format_table(table)
    crop_pictures(document)
    paginate(document)
    document.save(word)


def make_pdf(temporary, use_docker):
    if use_docker:
        command = [
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--volume",
            f"{temporary}:/informe",
            "--workdir",
            "/informe",
            "--entrypoint",
            "soffice",
            OFFICE_IMAGE,
        ]
    else:
        profile = (temporary / "perfil").as_uri()
        command = ["soffice", f"-env:UserInstallation={profile}"]
    subprocess.run(
        [
            *command,
            "--headless",
            "--convert-to",
            "pdf:writer_pdf_Export",
            f"{NAME}.docx",
        ],
        cwd=temporary,
        check=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--docker", action="store_true", help="Usar LibreOffice en la imagen fijada"
    )
    args = parser.parse_args()
    pandoc = pypandoc.get_pandoc_path()
    with TemporaryDirectory(dir=REPORT) as path:
        temporary = Path(path)
        make_word(pandoc, temporary)
        make_pdf(temporary, args.docker)
        for suffix in (".docx", ".pdf"):
            output = temporary / (NAME + suffix)
            shutil.copyfile(output, REPORT / output.name)


if __name__ == "__main__":
    main()
