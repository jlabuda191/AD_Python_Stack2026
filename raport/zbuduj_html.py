"""Buduje raport HTML z notatnika notebooks/00_raport_koncowy.ipynb.

Użycie (z katalogu repozytorium):
    python raport/zbuduj_html.py              # renderuje zapisane wyniki notatnika
    python raport/zbuduj_html.py --wykonaj    # najpierw uruchamia notatnik od zera (Run All)

Wynik: docs/index.html, jeden samodzielny plik (wykresy wbudowane w HTML).

Znaczniki komórek (Jupyter Lab: Property Inspector; VS Code: „Add Cell Tag”):
    show          kod widoczny od razu (domyślnie kod jest zwinięty pod przyciskiem „Kod”)
    setup         komórka techniczna: kod zwinięty, bez wyników
    summary       ramka „Najważniejsze wyniki” pod tytułem
    note          drobna notka pod streszczeniem
    tab:<nazwa>   kolejne komórki z tym znacznikiem tworzą zakładki
"""
import argparse
import datetime as dt
import html
import re
import subprocess
import sys
from pathlib import Path

import nbformat
from nbconvert.filters.markdown_mistune import markdown2html_mistune
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

ROOT = Path(__file__).resolve().parents[1]
NOTATNIK = ROOT / "notebooks" / "00_raport_koncowy.ipynb"
WYJSCIE = ROOT / "docs" / "index.html"
SZABLON = Path(__file__).with_name("szablon.html")

MIESIACE = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca",
            "sierpnia", "września", "października", "listopada", "grudnia"]


def slug(tekst):
    tekst = re.sub(r"<[^>]+>", "", tekst).lower()
    tabela = str.maketrans("ąćęłńóśźż", "acelnoszz")
    return re.sub(r"[^a-z0-9]+", "-", tekst.translate(tabela)).strip("-")


class Numeracja:
    """Numeruje nagłówki ## i ### i zbiera spis treści."""

    def __init__(self):
        self.h2 = self.h3 = 0
        self.spis = []

    def __call__(self, m):
        poziom, tresc = int(m.group(1)), m.group(2)
        if poziom == 2:
            self.h2, self.h3 = self.h2 + 1, 0
            nr = f"{self.h2}"
        else:
            self.h3 += 1
            nr = f"{self.h2}.{self.h3}"
        ident = f"s{nr.replace('.', '-')}-{slug(tresc)}"[:60]
        self.spis.append((poziom, nr, tresc, ident))
        return f'<h{poziom} id="{ident}"><span class="nr">{nr}</span>{tresc}</h{poziom}>'


def markdown(tekst, numeracja=None):
    kod = markdown2html_mistune(tekst)
    kod = re.sub(r'<a class="anchor-link"[^>]*>.*?</a>', "", kod)
    kod = kod.replace("<table>", '<div class="scroll"><table class="md">').replace("</table>", "</table></div>")
    if numeracja:
        kod = re.sub(r"<h([23])[^>]*>(.*?)</h\1>", numeracja, kod)
    return kod


def kod_html(zrodlo, widoczny, etykieta="Kod"):
    pod = highlight(zrodlo, PythonLexer(), HtmlFormatter(nowrap=True))
    otwarty = " open" if widoczny else ""
    return (f'<details class="kod"{otwarty}><summary><span>{etykieta}</span></summary>'
            f'<pre><code>{pod}</code></pre></details>')


def wyniki_html(komorka):
    czesci = []
    for out in komorka.get("outputs", []):
        typ = out.get("output_type")
        if typ == "stream":
            czesci.append(f'<pre class="konsola">{html.escape(out["text"].rstrip())}</pre>')
        elif typ in ("display_data", "execute_result"):
            dane = out.get("data", {})
            if "image/png" in dane:
                png = dane["image/png"].replace("\n", "")
                meta = out.get("metadata", {}).get("image/png", {})
                szer = meta.get("width")
                styl = f' style="width:{szer}px"' if szer else ""
                czesci.append(f'<figure><img src="data:image/png;base64,{png}" alt="Wykres"{styl} '
                              f'loading="lazy"></figure>')
            elif "text/html" in dane:
                czesci.append(f'<div class="scroll wynik">{dane["text/html"]}</div>')
            elif "text/plain" in dane:
                czesci.append(f'<pre class="konsola">{html.escape(dane["text/plain"])}</pre>')
        elif typ == "error":
            raise RuntimeError(f"Notatnik ma błąd w komórce:\n{''.join(komorka['source'])[:300]}")
    return "".join(czesci)


def renderuj(nb):
    meta = nb.metadata.get("raport", {})
    numeracja = Numeracja()
    tresc, streszczenie, notka = [], "", ""
    zakladki = []          # (nazwa, html) dla bieżącej grupy zakładek
    po_wykresie = False

    def zamknij_zakladki():
        if not zakladki:
            return
        nr = len(re.findall("tabset", "".join(tresc)))
        przyciski = "".join(
            f'<button role="tab" aria-selected="{str(i == 0).lower()}" data-i="{i}">{html.escape(n)}</button>'
            for i, (n, _) in enumerate(zakladki))
        panele = "".join(f'<div role="tabpanel" class="panel"{"" if i == 0 else " hidden"}>{h}</div>'
                         for i, (_, h) in enumerate(zakladki))
        tresc.append(f'<div class="tabset" id="tabset{nr}"><div role="tablist">{przyciski}</div>{panele}</div>')
        zakladki.clear()

    for komorka in nb.cells:
        tagi = set(komorka.metadata.get("tags", []))
        zrodlo = komorka.source
        if komorka.cell_type == "markdown":
            zamknij_zakladki()
            if "summary" in tagi:
                streszczenie = markdown(zrodlo)
                continue
            if "note" in tagi:
                notka = markdown(zrodlo)
                continue
            h = markdown(zrodlo, numeracja)
            if po_wykresie:
                h = re.sub(r"^<p>", '<p class="wniosek">', h, count=1)
            tresc.append(f'<div class="md">{h}</div>')
            po_wykresie = False
            continue

        if not zrodlo.strip():
            continue
        if "setup" in tagi:
            zamknij_zakladki()
            tresc.append(kod_html(zrodlo, False, "Kod: ustawienia i funkcje pomocnicze"))
            continue
        blok = kod_html(zrodlo, "show" in tagi) + wyniki_html(komorka)
        po_wykresie = any("image/png" in o.get("data", {}) or "text/html" in o.get("data", {})
                          for o in komorka.get("outputs", []))
        tab = next((t[4:] for t in tagi if t.startswith("tab:")), None)
        if tab:
            zakladki.append((tab, blok))
        else:
            zamknij_zakladki()
            tresc.append(f'<div class="komorka">{blok}</div>')
    zamknij_zakladki()

    spis = "".join(
        f'<li class="poz{p}"><a href="#{i}"><span class="nr">{nr}</span>{re.sub(r"<[^>]+>", "", t)}</a></li>'
        for p, nr, t, i in numeracja.spis)
    dzis = dt.date.today()
    szablon = SZABLON.read_text(encoding="utf-8")
    podstawienia = {
        "TYTUL": meta.get("tytul", "Raport"),
        "PODTYTUL": meta.get("podtytul", ""),
        "AUTORZY": meta.get("autorzy", ""),
        "PRZEDMIOT": meta.get("przedmiot", ""),
        "DATA": f"{dzis.day} {MIESIACE[dzis.month - 1]} {dzis.year}",
        "STRESZCZENIE": streszczenie,
        "NOTKA": notka,
        "SPIS": spis,
        "TRESC": "\n".join(tresc),
    }
    for klucz, wartosc in podstawienia.items():
        szablon = szablon.replace("{{" + klucz + "}}", wartosc)
    return szablon


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--wykonaj", action="store_true", help="uruchom notatnik przed renderowaniem")
    args = parser.parse_args()
    if args.wykonaj:
        subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                        "--inplace", str(NOTATNIK)], check=True, cwd=NOTATNIK.parent)
    nb = nbformat.read(NOTATNIK, as_version=4)
    WYJSCIE.parent.mkdir(exist_ok=True)
    WYJSCIE.write_text(renderuj(nb), encoding="utf-8")
    print(f"Zapisano {WYJSCIE.relative_to(ROOT)} ({WYJSCIE.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
