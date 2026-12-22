"""Publicera webbplatsen: (bygg) -> kopiera in i docs/ -> kontrollera -> commit -> push.

    py -X utf8 publicera.py            kopiera färdiga sidor, kontrollera, visa ändringar, fråga, pusha
    py -X utf8 publicera.py --bygg     kör först varje verktygs byggskript (tar några minuter)
    py -X utf8 publicera.py --torrt    allt utom commit och push (för att se vad som skulle hända)
    py -X utf8 publicera.py --ja       fråga inte före push

Kopierar bara filerna i KARTA nedan (samma som mappkartan i README.md). Stoppar innan något
committas om docs/ innehåller en fil som inte står i kartan, eller om något privat hittas:
TimeEdit-länken, lärarnamn ur TimeEdit, Journalmeningar, Med 1-övningstentan eller egen registreringsstatus.
"""
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent          # D:\Fysio\Resources\Webbplats
ROOT = HERE.parents[1]                          # D:\Fysio
DOCS = HERE / "docs"
DATUM = ROOT / "Resources" / "Datum"

# (källmapp under D:\Fysio, filmönster, mål i docs/, nytt namn eller None)
KARTA = [
    ("Fysioterapi/lathund", "index.html", "lathund", None),
    ("Fysioterapi/lathund", "LICENSE", "lathund", "LICENSE.txt"),
    ("Fysioterapi/Slutenvård/Journal", "Journallexikon.html", "journal", "index.html"),
    ("Resources/Datum/ut/datum", "index.html", "datum", None),
    ("Resources/Datum/ut/datum", "datum.js", "datum", None),
    ("Fysioterapi/Fysioterapi 3/Interaktiva", "index.html", "kurser/1fy026", None),
    ("Fysioterapi/Fysioterapi 3/Interaktiva", "datum.html", "kurser/1fy026", None),
    ("Fysioterapi/Fysioterapi 3/Interaktiva", "modul[1-6].html", "kurser/1fy026", None),
    ("Fysioterapi/Slutenvård/Interaktiva/site", "*.html", "kurser/1fy027", None),
    ("Fysioterapi/Slutenvård/Interaktiva/site", "*.ics", "kurser/1fy027", None),
    ("Medicin/Medicinska ämnen 1/Revision guides/Interaktiva/webb", "*.html", "kurser/1fy030", None),
    # Söksträngsbyggaren (MeSH) sparas till forskningskurserna och publiceras inte ännu. Se README.md.
    # ("Resources/Söksträng/ut", "index.html", "sok", None),
    ("Resources/Webbplats/assets", "start.css", "assets", None),
    ("Resources/Webbplats/assets/fonts", "*.woff2", "assets/fonts", None),
]
# Mappar i docs/ som får ligga kvar lokalt men aldrig committas eller laddas upp.
# mini: Miniverktyg är nedlagt (användaren, 2026-12-22). Raden kan tas bort när docs/mini/ är raderad.
PAUSADE = ("mini",)

# Får aldrig publiceras, även om en fil med namnet dyker upp i en källmapp.
# Övningstentan innehåller riktiga tentafrågor (användaren, 2026-12-21).
ALDRIG = {"med1-ovningstenta.html", "Meningar.html"}

# Filer i docs/ som inte kopieras men får finnas. .genererad (gamla skriptet) står i .gitignore.
# fysio-lathund/ skickar den gamla adressen (eget repo) vidare till lathund/. Ska ligga kvar.
EGNA = {"index.html", ".nojekyll", ".genererad", "fysio-lathund/index.html"}

# (arbetsmapp under D:\Fysio, kommando).
BYGG = [
    ("Fysioterapi/lathund", ["build.py"]),
    ("Fysioterapi/Slutenvård/Journal", ["build.py"]),
    ("Fysioterapi/Fysioterapi 3/Interaktiva", ["build.py"]),
    ("Fysioterapi/Slutenvård/Interaktiva/bygg", ["build.py"]),
    ("Medicin/Medicinska ämnen 1/Revision guides/Interaktiva/källa", ["build.py"]),
    ("Resources/Datum", ["build.py"]),
    # ("Resources/Söksträng", ["build.py"]),  # sparad, inte publicerad, se KARTA
]


def stopp(msg, efter="Inget har committats."):
    sys.exit(f"\nSTOPP: {msg}\n{efter}")


def git(*args, check=True, efter="Inget har committats."):
    r = subprocess.run(["git", *args], cwd=HERE, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode:
        stopp(f"git {' '.join(args)} misslyckades:\n{r.stderr.strip()}", efter)
    return r.stdout.strip()


def ej_uppladdade():
    """Antal lokala commits som inte finns på GitHub än."""
    if git("rev-parse", "--verify", "-q", "HEAD", check=False) == "":
        return 0
    if git("rev-parse", "--verify", "-q", "origin/main", check=False) == "":
        return int(git("rev-list", "--count", "HEAD"))
    return int(git("rev-list", "--count", "origin/main..HEAD"))


def pusha():
    print("Pushar …")
    r = subprocess.run(["git", "push", "-u", "origin", "main"], cwd=HERE, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        hjalp = ""
        if "GH007" in r.stderr:
            hjalp = ("\nGitHub stoppar uppladdningar som visar en privat e-postadress. Använd din noreply-adress\n"
                     "(GitHub > Settings > Emails), skriv om den sparade ändringen och kör skriptet igen:\n"
                     '  git config --global user.email "DIN-NOREPLY-ADRESS"\n'
                     "  git commit --amend --reset-author --no-edit")
        stopp(f"uppladdningen misslyckades:\n{r.stderr.strip()}{hjalp}",
              "Ändringarna är sparade lokalt (committade) men inte uppladdade. Kör skriptet igen när felet är åtgärdat.")
    print("Klart. GitHub Pages uppdaterar webbplatsen inom någon minut: https://fysio-ht25.github.io/")


def bygg():
    for mapp, cmd in BYGG:
        print(f"Bygger {mapp} …")
        r = subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=ROOT / mapp)
        if r.returncode and mapp == "Resources/Datum":  # utan nät: använd senast hämtade TimeEdit
            print("  TimeEdit gick inte att hämta; bygger med senast hämtade.")
            r = subprocess.run([sys.executable, "-X", "utf8", *cmd, "--offline"], cwd=ROOT / mapp)
        if r.returncode:
            stopp(f"bygget i {mapp} misslyckades")


def kopiera():
    tillatna = set(EGNA)
    for kalla, monster, mal, namn in KARTA:
        filer = sorted((ROOT / kalla).glob(monster))
        if not filer:
            stopp(f"hittade inga filer {monster} i {kalla}")
        (DOCS / mal).mkdir(parents=True, exist_ok=True)
        for f in filer:
            if f.name in ALDRIG:
                continue
            dst = DOCS / mal / (namn or f.name)
            if not dst.exists() or dst.read_bytes() != f.read_bytes():  # orörda filer behåller sin tidsstämpel
                shutil.copyfile(f, dst)
            tillatna.add(dst.relative_to(DOCS).as_posix())
    return tillatna


def kontrollera(tillatna):
    fel = []
    for f in DOCS.rglob("*"):
        if f.is_file():
            rel = f.relative_to(DOCS).as_posix()
            if rel.split("/")[0] in PAUSADE:
                continue
            if rel not in tillatna:
                fel.append(f"okänd fil i docs/: {rel} (finns inte i kartan; ta bort den eller lägg till den i KARTA)")
            if "meningar" in rel.lower():
                fel.append(f"Journalmeningar är privat: {rel}")
            if f.name in ALDRIG or "ovningstenta" in rel.lower():
                fel.append(f"får inte publiceras: {rel}")

    start = (DOCS / "index.html").read_text(encoding="utf-8")
    for p in PAUSADE:
        if f'href="{p}/' in start:
            fel.append(f"startsidan länkar till {p}/, som inte publiceras")

    privat = []
    te = DATUM / "timeedit.txt"
    if te.exists():
        url = te.read_text(encoding="utf-8").strip()
        privat.append(("TimeEdit-länken", url.rsplit("/", 1)[-1].split(".")[0]))
    cache = DATUM / "cache" / "timeedit.ics"
    if cache.exists():
        t = cache.read_text(encoding="utf-8").replace("\r\n ", "").replace("\n ", "")
        for falt in re.findall(r"(?:Lärare|Föreläsare|Handledare|Examinator)[^:\\]*:\s*([^\\\n]+)", t):
            for namn in re.split(r",| och ", falt):
                namn = namn.strip()
                if re.fullmatch(r"[A-ZÅÄÖ][\wåäöé-]+(?: [A-ZÅÄÖ][\wåäöé-]+)+", namn):
                    privat.append(("lärarnamn ur TimeEdit", namn))
    privat.append(("registreringsstatus ur Ladok", "Inte registrerad"))
    privat.append(("länk till övningstentan", "med1-ovningstenta"))

    for f in DOCS.rglob("*"):
        if f.suffix in (".html", ".js", ".ics", ".txt", ".css"):
            s = f.read_text(encoding="utf-8", errors="ignore")
            for vad, strang in privat:
                if strang and strang in s:
                    fel.append(f"{vad} finns i {f.relative_to(DOCS).as_posix()}")
    if fel:
        stopp("\n  " + "\n  ".join(fel))
    print(f"Kontroll OK: {len(tillatna)} tillåtna filer, inget privat hittat "
          f"({sum(1 for v, _ in privat if v.startswith('lärar'))} lärarnamn kontrollerade).")


def main():
    a = set(sys.argv[1:])
    if a - {"--bygg", "--torrt", "--ja"}:
        sys.exit(__doc__)
    if "--bygg" in a:
        bygg()
    kontrollera(kopiera())

    urval = ["--", ".", *(f":(exclude)docs/{p}" for p in PAUSADE)]
    andrat = git("status", "--short", "--untracked-files=all", *urval)
    vantar = ej_uppladdade() if git("remote", check=False) else 0
    if not andrat and not vantar:
        print("Inget har ändrats sedan förra publiceringen.")
        return
    if andrat:
        print("\nÄndringar:\n" + andrat)
    if vantar:
        print(f"\n{vantar} sparad(e) ändring(ar) väntar på att laddas upp.")
    if "--torrt" in a:
        print("\n--torrt: inget committat eller uppladdat.")
        return
    if not git("remote", check=False):
        stopp("repot har ingen GitHub-adress. Kör en gång:\n"
              "  git remote add origin https://github.com/Fysio-ht25/Fysio-ht25.github.io.git")
    fraga = "Committa och pusha?" if andrat else "Ladda upp?"
    if "--ja" not in a and input(f"\n{fraga} [j/N] ").strip().lower() != "j":
        print("Avbrutet; inget committat eller uppladdat.")
        return
    if andrat:
        git("add", "-A", *urval)
        # Git kan visa en fil som ändrad fast bara radsluten skiljer; då finns inget att committa.
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=HERE).returncode:
            git("commit", "-q", "-m", f"Uppdatera webbplatsen {date.today().isoformat()}")
    if ej_uppladdade():
        pusha()
    else:
        print("Inget att ladda upp.")


if __name__ == "__main__":
    main()
