#!/usr/bin/env python3
"""Składa „Anatomię obłudy” do EPUB: strona tytułowa z mottem, okładka, stopka."""
import re, glob, subprocess, pathlib, zipfile, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "druk"
MOTTO = "Każdy człowiek nosi dwie twarze. Jedną pokazuje światu, drugiej czasami sam boi się zobaczyć."
TITLE = f"""# Anatomia obłudy {{.unnumbered .unlisted .tytulowa}}

::: {{.tytul-autor}}
Marek Kuć
:::

::: {{.motto}}
*{MOTTO}*
:::
"""
COLOPHON = """
# Stopka {.unnumbered .unlisted .stopka-h}

::: {.stopka}
Marek Kuć, *Anatomia obłudy*

Copyright © 2026 Marek Kuć. Wszelkie prawa zastrzeżone.

Wydanie pierwsze, elektroniczne.

Postacie i zdarzenia są fikcyjne. Wszelkie podobieństwo do prawdziwych osób jest przypadkowe.
:::
"""
CSS = """
body { font-family: serif; line-height: 1.45; }
p { margin: 0; text-indent: 1.3em; text-align: justify; }
h1 { font-weight: normal; text-align: center; font-size: 1.35em; margin: 3em 0 2em 0; page-break-before: always; break-before: page; }
h1 + p, hr + p { text-indent: 0; }
hr { border: none; text-align: center; margin: 1.2em 0; }
hr:after { content: "* * *"; }
h1.tytulowa { font-size: 2.3em; margin-top: 26vh; margin-bottom: 0.5em; letter-spacing: 0.05em; }
div.tytul-autor p { text-indent: 0; text-align: center; letter-spacing: 0.15em; }
div.motto { margin: 5em 2em 0 2em; }
div.motto p { text-indent: 0; text-align: center; }
h1.stopka-h { visibility: hidden; height: 0; margin: 0; }
div.stopka { margin-top: 35vh; font-size: 0.85em; }
div.stopka p { text-indent: 0; text-align: left; margin: 0.4em 0; }
nav#toc ol { list-style: none; }
"""
def build():
    chs = []
    for f in sorted(glob.glob(str(ROOT / "rozdzialy" / "*.md"))):
        s = open(f, encoding="utf-8").read().strip()
        if s.startswith("# Anatomia"):
            s = s[s.index("# Rozdział"):]
        chs.append(s)
    md = TITLE + "\n" + "\n\n".join(chs) + "\n" + COLOPHON
    (OUT / "Anatomia_ebook.md").write_text(md, encoding="utf-8")
    (OUT / "ebook.css").write_text(CSS, encoding="utf-8")
    (OUT / "meta.yaml").write_text("""---
title: Anatomia obłudy
creator:
- role: author
  text: Marek Kuć
lang: pl-PL
rights: © 2026 Marek Kuć. Wszelkie prawa zastrzeżone
publisher: Marek Kuć (wydanie autorskie)
subject: proza psychologiczna
description: Damian, informatyk po pięćdziesiątce, przez całe życie oceniał ludzi po twarzach. Pewnego dnia zaczyna czuć ich ukryte pragnienia, gdy tylko spojrzy komuś w oczy. Im więcej widzi w innych, tym trudniej mu nie widzieć tego, co od dziewiętnastu lat ukrywa sam.
---
""", encoding="utf-8")
    subprocess.run(["pandoc", "meta.yaml", "Anatomia_ebook.md", "-f", "markdown-smart", "-o", "ANATOMIA_OBLUDY.epub",
                    "--css", "ebook.css", "--toc-depth=1", "--split-level=1", "--epub-title-page=false",
                    "--epub-cover-image=okladka.jpg"], cwd=OUT, check=True)
    src, tmp = OUT / "ANATOMIA_OBLUDY.epub", OUT / "tmp.epub"
    zi, zo = zipfile.ZipFile(src), zipfile.ZipFile(tmp, "w")
    for it in zi.infolist():
        d = zi.read(it.filename)
        if it.filename.endswith(("nav.xhtml", "content.opf", "cover.xhtml", "toc.ncx")):
            d = (d.decode().replace(">Cover<", ">Okładka<").replace('title="Cover"', 'title="Okładka"')
                 .replace("<title>Cover</title>", "<title>Okładka</title>").replace(">Table of Contents<", ">Spis treści<")).encode()
        zo.writestr(it, d, compress_type=zipfile.ZIP_STORED if it.filename == "mimetype" else zipfile.ZIP_DEFLATED)
    zo.close(); zi.close(); shutil.move(tmp, src)
if __name__ == "__main__":
    build(); print("ok")
