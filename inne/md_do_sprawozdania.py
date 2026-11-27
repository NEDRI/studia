"""Zamienia sprawozdanie w Markdownie na .docx i .pdf (przez LibreOffice).

Obsługuje: nagłówki, akapity, listy, tabele, bloki kodu, obrazki ![opis](ścieżka)
oraz wzory LaTeX $...$ i $$...$$ (rysowane przez matplotlib jako obrazki).

Użycie:
    python md_do_sprawozdania.py WEJSCIE.md KATALOG_WYJSCIOWY NAZWA [--pomin "Nagłówek" ...]
                                 [--tytul "Temat"] [--przedmiot "Przedmiot"]

--pomin   usuwa sekcje o podanych nagłówkach (np. "Pliki")
--zamien  zamienia tekst przed konwersją (można podać wiele razy)
--tytul   dodaje na początku tabelę tytułową (imię, album, data… do uzupełnienia)

Znacznik !RECZNIE! oznacza miejsca do zrobienia ręcznie (duży fioletowy napis RĘCZNIE):
    !RECZNIE! opis na początku akapitu  -> wyróżniony akapit z opisem
    … tekst !RECZNIE! tekst …           -> sam napis w środku zdania
Puste pola tabeli tytułowej (oprócz „Ocena”) dostają ten napis automatycznie.
"""
import argparse, base64, html, io, os, re, shutil, subprocess, tempfile

import markdown
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

FIOLET = "#7030A0"
RECZNIE = f'<font color="{FIOLET}"><span style="font-size: 20pt; color: {FIOLET}"><b>RĘCZNIE</b></span></font>'
BUILD = os.path.expanduser("~/.var/app/org.libreoffice.LibreOffice/cache/md_do_sprawozdania")
SZER_MAX = 620          # px – szerokość tekstu na stronie A4

pa = argparse.ArgumentParser()
pa.add_argument("wejscie"); pa.add_argument("katalog"); pa.add_argument("nazwa")
pa.add_argument("--pomin", nargs="*", default=[])
pa.add_argument("--zamien", nargs=2, action="append", default=[], metavar=("STARE", "NOWE"))
pa.add_argument("--tytul"); pa.add_argument("--przedmiot", default="")
args = pa.parse_args()
baza = os.path.dirname(os.path.abspath(args.wejscie))
tekst = open(args.wejscie, encoding="utf-8").read()

for stare, nowe in args.zamien:
    tekst = tekst.replace(stare, nowe)

# --- usuwanie wskazanych sekcji -------------------------------------------------
for nag in args.pomin:
    m = re.search(rf"^(#+) {re.escape(nag)}\s*$", tekst, re.M)
    if m:
        poziom = len(m.group(1))
        kon = re.search(rf"^#{{1,{poziom}}} ", tekst[m.end():], re.M)
        tekst = tekst[:m.start()] + (tekst[m.end() + kon.start():] if kon else "")


# --- wzory ----------------------------------------------------------------------
def tex_png(wzor, rozmiar=12):
    wzor = re.sub(r"\\text\{([^}]*)\}", lambda m: r"\mathrm{" + m.group(1).replace(" ", r"\ ") + "}", wzor)
    wzor = re.sub(r"\\[Bb]igg?[lr]?(?![a-zA-Z])", "", wzor)          # \big( -> (
    wzor = re.sub(r"\\le(?![a-zA-Z])", r"\\leq", wzor)
    wzor = re.sub(r"\\ge(?![a-zA-Z])", r"\\geq", wzor)
    wzor = re.sub(r"\\frac(\d)(\d)", r"\\frac{\1}{\2}", wzor)         # \frac13 -> \frac{1}{3}
    wzor = wzor.replace(r"\,", r"\ ").replace(r"\;", r"\ ").replace(r"\!", "")
    fig = plt.figure()
    fig.text(0, 0, f"${wzor}$", fontsize=rozmiar)
    b = io.BytesIO()
    try:
        fig.savefig(b, format="png", dpi=200, bbox_inches="tight", pad_inches=0.02, transparent=False,
                    facecolor="white")
    except Exception:
        plt.close(fig)
        import sys
        print("UWAGA: nie udało się narysować wzoru:", wzor, file=sys.stderr)
        return None
    plt.close(fig)
    return b.getvalue()


def img_tag(png, skala=96 / 200, srodek=False):
    w, h = Image.open(io.BytesIO(png)).size
    w, h = int(w * skala), int(h * skala)
    if w > SZER_MAX:
        w, h = SZER_MAX, int(h * SZER_MAX / w)
    tag = f'<img src="data:image/png;base64,{base64.b64encode(png).decode()}" width="{w}" height="{h}">'
    return f'<p align="center">{tag}</p>' if srodek else tag


wzory = []


def zastap_blok(m):
    tresc = m.group(1).strip()
    tresc = re.sub(r"\\begin\{aligned\}|\\end\{aligned\}", "", tresc)
    linie = [l.replace("&&", r"\qquad ").replace("&", "").strip() for l in re.split(r"\\\\", tresc) if l.strip()]
    czesci = []
    for l in linie:
        png = tex_png(l)
        czesci.append(img_tag(png) if png else f"<code>{html.escape(l)}</code>")
    wzory.append('<p align="center">' + "<br>".join(czesci) + "</p>")
    return f"\n\nWZOR{len(wzory) - 1}KONIEC\n\n"


def zastap_inline(m):
    png = tex_png(m.group(1))
    wzory.append(img_tag(png) if png else f"<code>{html.escape(m.group(1))}</code>")
    return f"WZOR{len(wzory) - 1}KONIEC"


# lista zaraz pod akapitem (bez pustej linii) – Markdown wymaga odstępu
tekst = re.sub(r"^([^\s|#>*\-][^\n]*)\n(?=[-*] |\d+\. )", r"\1\n\n", tekst, flags=re.M)

# bloki kodu chronimy przed zamianą $…$
kody = []
tekst = re.sub(r"```.*?```", lambda m: (kody.append(m.group(0)), f"KOD{len(kody)-1}KONIEC")[1], tekst, flags=re.S)
tekst = re.sub(r"\$\$(.+?)\$\$", zastap_blok, tekst, flags=re.S)
tekst = re.sub(r"(?<![\\$])\$([^$\n]+?)\$", zastap_inline, tekst)
tekst = re.sub(r"KOD(\d+)KONIEC", lambda m: kody[int(m.group(1))], tekst)

# --- Markdown -> HTML -------------------------------------------------------------
tresc_html = markdown.markdown(tekst, extensions=["tables", "fenced_code", "sane_lists"])
tresc_html = re.sub(r"<p>WZOR(\d+)KONIEC</p>", lambda m: wzory[int(m.group(1))], tresc_html)
tresc_html = re.sub(r"WZOR(\d+)KONIEC", lambda m: wzory[int(m.group(1))], tresc_html)


def obrazek(m):
    sciezka = os.path.join(baza, html.unescape(m.group(2)))
    png = open(sciezka, "rb").read()
    if not sciezka.lower().endswith(".png"):
        b = io.BytesIO(); Image.open(sciezka).save(b, "PNG"); png = b.getvalue()
    w, _ = Image.open(io.BytesIO(png)).size
    return img_tag(png, skala=min(1.0, SZER_MAX / w), srodek=True)


tresc_html = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" ?/?></p>', obrazek, tresc_html)
tresc_html = re.sub(r'<img alt="([^"]*)" src="(?!data:)([^"]+)" ?/?>', obrazek, tresc_html)
tresc_html = tresc_html.replace("<table>", '<table border="1" cellpadding="4" cellspacing="0" width="100%">')
tresc_html = tresc_html.replace("</table>", "</table><p></p>")
tresc_html = re.sub(r"<p>!RECZNIE!\s*(.*?)</p>",
                    lambda m: f'<p>{RECZNIE}&nbsp;&nbsp;<font color="{FIOLET}"><b>{m.group(1)}</b></font></p>',
                    tresc_html, flags=re.S)
tresc_html = tresc_html.replace("!RECZNIE!", RECZNIE)

naglowek = ""
if args.tytul:
    pola = ["Temat", "Imię i nazwisko", "Nr albumu", "Grupa dziekańska", "Kierunek oraz rok", "Data zajęć", "Prowadzący", "Ocena"]
    wiersze = "".join(
        f'<tr><td width="30%" bgcolor="#EAF0FA"><b>{p}</b></td><td>{html.escape(args.tytul) if p == "Temat" else ("&nbsp;" if p == "Ocena" else RECZNIE)}</td></tr>'
        for p in pola)
    naglowek = (f'<p align="center"><b>{html.escape(args.przedmiot)}</b></p>'
                f'<table border="1" cellpadding="6" cellspacing="0" width="100%">{wiersze}</table><p>&nbsp;</p>')

dokument = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{html.escape(args.nazwa)}</title>
<style>
body {{ font-family: Carlito, Calibri, sans-serif; font-size: 11pt; }}
h1, h2, h3 {{ font-family: Carlito, Calibri, sans-serif; color: #1F3864; }}
h1 {{ font-size: 18pt; }} h2 {{ font-size: 14pt; margin-top: 18pt; }} h3 {{ font-size: 12pt; }}
pre, code {{ font-family: 'Liberation Mono', monospace; font-size: 9pt; }}
th {{ background: #EAF0FA; }}
</style></head><body>{naglowek}{tresc_html}</body></html>"""

# --- LibreOffice: HTML -> DOCX -> PDF ---------------------------------------------
os.makedirs(BUILD, exist_ok=True)
roboczy = tempfile.mkdtemp(dir=BUILD)
plik_html = os.path.join(roboczy, args.nazwa + ".html")
open(plik_html, "w", encoding="utf-8").write(dokument)
lo = ["flatpak", "run", "org.libreoffice.LibreOffice", "--headless"]
subprocess.run(lo + ["--infilter=HTML (StarWriter)", "--convert-to", "docx", "--outdir", roboczy, plik_html],
               check=True, capture_output=True)
plik_docx = os.path.join(roboczy, args.nazwa + ".docx")
subprocess.run(lo + ["--convert-to", "pdf", "--outdir", roboczy, plik_docx], check=True, capture_output=True)
os.makedirs(args.katalog, exist_ok=True)
for roz in ("docx", "pdf"):
    shutil.copy(os.path.join(roboczy, f"{args.nazwa}.{roz}"), args.katalog)
shutil.rmtree(roboczy)
print("zapisano:", os.path.join(args.katalog, args.nazwa) + ".docx / .pdf")
