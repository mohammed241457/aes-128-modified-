"""Build a project presentation PPTX for the AES-128 round modification project."""

from __future__ import annotations

from datetime import date
from html import escape
from pathlib import Path
import re
import zipfile

TEMPLATE_PATH = Path(r"E:\Research Proposal Presentation.pptx")
OUTPUT_PATH = Path(r"E:\codex projects\aes128_rounds_project\AES_128_Project_Presentation.pptx")


def paragraph_xml(text: str, *, break_after: bool = False) -> str:
    """Create one DrawingML paragraph."""
    safe = escape(text)
    if break_after:
        return (
            "<a:p>"
            f"<a:r><a:rPr lang=\"en-US\" dirty=\"0\"/><a:t>{safe}</a:t></a:r>"
            "<a:br><a:rPr lang=\"en-US\" dirty=\"0\"/></a:br>"
            "<a:endParaRPr lang=\"en-US\" dirty=\"0\"/>"
            "</a:p>"
        )
    return (
        "<a:p>"
        f"<a:r><a:rPr lang=\"en-US\" dirty=\"0\"/><a:t>{safe}</a:t></a:r>"
        "</a:p>"
    )


def title_slide(title: str, subtitle_lines: list[str]) -> str:
    """Build the title slide XML."""
    subtitle_xml = "".join(paragraph_xml(line) for line in subtitle_lines)
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="2" name="Title 1"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="ctrTitle"/></p:nvPr></p:nvSpPr>
        <p:spPr/>
        <p:txBody><a:bodyPr/><a:lstStyle/>{paragraph_xml(title)}</p:txBody>
      </p:sp>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="3" name="Subtitle 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="subTitle" idx="1"/></p:nvPr></p:nvSpPr>
        <p:spPr/>
        <p:txBody><a:bodyPr/><a:lstStyle/>{subtitle_xml}</p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>"""


def content_slide(title: str, bullets: list[str]) -> str:
    """Build a title-and-content slide XML."""
    body_xml = "".join(paragraph_xml(item) for item in bullets)
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="2" name="Title 1"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr>
        <p:spPr/>
        <p:txBody><a:bodyPr/><a:lstStyle/>{paragraph_xml(title, break_after=True)}</p:txBody>
      </p:sp>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="3" name="Content Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph idx="1"/></p:nvPr></p:nvSpPr>
        <p:spPr/>
        <p:txBody><a:bodyPr/><a:lstStyle/>{body_xml}</p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>"""


def slide_rel_xml(layout_target: str) -> str:
    """Build the relationships file for one slide."""
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="{layout_target}"/>
</Relationships>"""


def core_xml() -> str:
    """Build updated core document properties."""
    today = date.today().isoformat()
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>AES-128 Round Modification Project Presentation</dc:title>
  <dc:subject>Cryptography project presentation</dc:subject>
  <dc:creator>OpenAI Codex</dc:creator>
  <cp:lastModifiedBy>OpenAI Codex</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">{today}T00:00:00Z</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{today}T00:00:00Z</dcterms:modified>
</cp:coreProperties>"""


def build_slides() -> list[str]:
    """Return the full slide set for the project presentation."""
    return [
        title_slide(
            "AES-128 Round Modification Project",
            [
                "Algorithm: AES-128",
                "Enhancement: Increase rounds from 10 to 14",
                "Student Name(s): ____________________",
                "Cryptography Project Presentation",
            ],
        ),
        content_slide(
            "Project Overview",
            [
                "• Layer 1: mathematical analysis of AES-128",
                "• Layer 2: modify round count and measure the effect",
                "• Layer 3: build a working live application in Python",
                "• Paired comparison algorithm: DES / 3DES",
            ],
        ),
        content_slide(
            "How AES-128 Works",
            [
                "• Symmetric block cipher with 128-bit key and 128-bit block",
                "• Standard AES-128 uses 10 rounds",
                "• Main steps: SubBytes, ShiftRows, MixColumns, AddRoundKey",
                "• Key schedule expands one key into round keys",
            ],
        ),
        content_slide(
            "Chosen Enhancement",
            [
                "• Original version: AES-128 with 10 rounds",
                "• Enhanced version: AES-128 with 14 rounds",
                "• Extra comparison version: AES-128 with 6 rounds",
                "• Goal: compare diffusion and speed after changing rounds",
            ],
        ),
        content_slide(
            "Implementation Structure",
            [
                "• aes_core.py: shared AES engine and transformations",
                "• cipher.py: standard 10-round AES-128",
                "• enhanced.py: modified 6-round and 14-round AES",
                "• tests.py: correctness, avalanche, and benchmark tests",
                "• app/gui_app.py: desktop live application",
            ],
        ),
        content_slide(
            "Avalanche Effect Results",
            [
                "• AES-128 (10 rounds): mean 63.23 changed bits",
                "• AES-128 (6 rounds): mean 64.25 changed bits",
                "• AES-128 (14 rounds): mean 63.20 changed bits",
                "• All versions stayed close to the ideal 64-bit average",
            ],
        ),
        content_slide(
            "Speed Benchmark Results",
            [
                "• 10 rounds: 1.936241 seconds for 10,000 encryptions",
                "• 6 rounds: 1.098248 seconds for 10,000 encryptions",
                "• 14 rounds: 2.769559 seconds for 10,000 encryptions",
                "• Conclusion: 14 rounds kept strong diffusion but reduced speed",
            ],
        ),
        content_slide(
            "Live Application",
            [
                "• Desktop GUI built with Tkinter",
                "• Encrypts and decrypts both general files and photos",
                "• Uses the enhanced 14-round AES implementation underneath",
                "• Demo flow: choose file, enter password, encrypt, decrypt, verify",
            ],
        ),
        content_slide(
            "Conclusion",
            [
                "• AES-128 was implemented from scratch in Python",
                "• The 14-round modification did not greatly change avalanche effect",
                "• The enhanced version was slower than standard AES-128",
                "• The project ends with a real GUI encryption application",
                "• Thank you - Questions?",
            ],
        ),
    ]


def build_presentation() -> None:
    """Create the PPTX by reusing a template package and replacing slide content."""
    slides = build_slides()
    slide_rels = [slide_rel_xml("../slideLayouts/slideLayout1.xml")] + [
        slide_rel_xml("../slideLayouts/slideLayout2.xml") for _ in range(len(slides) - 1)
    ]

    with zipfile.ZipFile(TEMPLATE_PATH, "r") as source, zipfile.ZipFile(
        OUTPUT_PATH, "w", compression=zipfile.ZIP_DEFLATED
    ) as target:
        source_entries = {name: source.read(name) for name in source.namelist()}

        for name, data in source_entries.items():
            if name == "docProps/core.xml":
                target.writestr(name, core_xml())
            elif name.startswith("ppt/slides/slide") and name.endswith(".xml"):
                slide_index = int(re.search(r"slide(\d+)\.xml$", name).group(1))
                if 1 <= slide_index <= len(slides):
                    target.writestr(name, slides[slide_index - 1])
                else:
                    target.writestr(name, data)
            elif name.startswith("ppt/slides/_rels/slide") and name.endswith(".xml.rels"):
                slide_index = int(re.search(r"slide(\d+)\.xml\.rels$", name).group(1))
                if 1 <= slide_index <= len(slides):
                    target.writestr(name, slide_rels[slide_index - 1])
                else:
                    target.writestr(name, data)
            else:
                target.writestr(name, data)


if __name__ == "__main__":
    build_presentation()
    print(f"Created {OUTPUT_PATH}")
