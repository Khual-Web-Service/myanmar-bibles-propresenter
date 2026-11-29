#!/usr/bin/env python3
"""Convert Lai Siangtho JSON bibles into ProPresenter bundles under bibles/.

Source: https://github.com/laisiangtho/bible (json/<identify>.json, MIT).

For each entry in IMPORTS this writes bibles/<CODE>/ with metadata.xml
(DBL 1.2, the same shape as the existing bundles), rvmetadata.xml, USX/ and
USX_1/, and adds or updates the entry in bibles.json. Verse text only:
section titles in the source are dropped so they never land on a slide.

Bibles whose laisiangtho copy is broken, or which laisiangtho lacks, come from
eBible.org's USFM downloads instead (https://ebible.org/Scriptures/<id>_usfm.zip,
unzipped one folder per id). Matu: the laisiangtho file has its New Testament
books shifted under the wrong numbers, so it is taken from eBible's Matupi Chin
Standard Bible (hltmcsb), the same text, public domain.

Read the USFM, not the BibleNLP/ebible corpus: the corpus is aligned to the
Hebrew ("org") versification, which moves Joel 2:28-3:21, Malachi 4,
Numbers 16:36-50 and more to chapters ProPresenter does not expect, and it
drops Malachi 4 for these three Bibles outright. The USFM keeps the numbering
the translators published, which is the English one ProPresenter uses.

Usage:
  python3 tools/import_laisiangtho.py <laisiangtho/bible> [--ebible <usfm dir>] [CODE ...]

  <usfm dir> holds one unzipped folder per eBible id, e.g. <usfm dir>/hltmcsb/:
    for id in hltmcsb cekak cth; do
      curl -sLO https://ebible.org/Scriptures/${id}_usfm.zip
      unzip -oq ${id}_usfm.zip -d <usfm dir>/$id
    done
"""
import json
import re
import sys
import uuid
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent

BOOKS = """GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB
PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC
MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB
JAS 1PE 2PE 1JN 2JN 3JN JUD REV""".split()

# code, source file, ProPresenter name, language name, script
IMPORTS = [
    ("ZBI", "1065", "Lai Siengthou (Zou 1992)", "Zou", "Latin"),
    ("ZBM", "2486", "Zo Bible (Zou 2018)", "Zou", "Latin"),
    ("PAITE", "paite1971", "Paite Bible (1971)", "Paite", "Latin"),
    ("SIZANG", "sizang1932", "Lai Siangtho (Sizang 1932)", "Chin: Siyin", "Latin"),
    ("FALAM", "falam1973", "Baibal Thianghlim (Falam 1973)", "Chin: Falam", "Latin"),
    ("HAKHA", "hakha1920", "Baibal Thiang (Hakha 1920)", "Chin: Hakha", "Latin"),
    ("MIZO", "mizo1917", "Pathian Lehkhabu Thianghlim (Mizo 1917)", "Mizo", "Latin"),
    ("MIZOCL", "1048", "Common Language Bible (Mizo 1995)", "Mizo", "Latin"),
    ("MARA", "mara2011", "Khazopa Chabu Pathaipa (Mara 2011)", "Chin: Mara", "Latin"),
    ("THADOU", "1879", "Pathen Thutheng Bu (Thadou 2015)", "Thadou", "Latin"),
    # 1391 is YouVersion's Myanmar Standard Bible (MSBU), not a 2005 Bible
    # Society text: laisiangtho's year, publisher and Burmese shortname for it
    # (and for mcl2005) are crossed over. Its license line is set in LICENSES.
    ("MSB", "1391", "Myanmar Standard Bible", "Burmese", "Myanmar"),
    ("MNWT", "jwmynwt", "New World Translation (Burmese 2010)", "Burmese", "Myanmar"),
    ("JCLB", "348", "Jinghpaw Common Language Bible (2009)", "Jinghpaw", "Latin"),
    ("JHVB", "2647", "Jinghpaw Hanson Version Bible (2009)", "Jinghpaw", "Latin"),
]

# License lines where laisiangtho's publisher/year are wrong.
LICENSES = {
    "MSB": "Myanmar Standard Bible © 2013, 2017 Global Bible Initiative",
}

# code, eBible id, ProPresenter name, language name, ISO 639-3, license, book names
# (None: take each book's names from its USFM \\toc1/\\toc2/\\toc3 lines)
EBIBLE_IMPORTS = [
    ("MATU", "hltmcsb", "Baibal Olcim (Matu Chin)", "Chin: Matu", "hlt",
     "Matupi Chin Standard Bible, public domain (CC BY-SA 4.0 in Myanmar), via eBible.org",
     """Suencuek|Sunglat|Thothueng|Lampah|Olrhaepnah|Joshua|Laitloek|Ruth|1 Samuel|
     2 Samuel|1 Manghai|2 Manghai|1 Khokhuen|2 Khokhuen|Ezra|Nehemiah|Esther|Joba|
     Tingtoeng|Olcueih|Thuituen|Solomon|Isaiah|Jeremiah|Rhaengsae|Ezekiel|Daniel|
     Hosea|Joel|Amos|Obadiah|Jonah|Maikah|Nahum|Habakkuk|Zephaniah|Haggai|Zekhariah|
     Malakhi|Matthai|Marku|Luka|Johan|Caeltueih|Rom|1 Korin|2 Korin|Galati|Ephesa|
     Philipi|Kolosa|1 Thessalonika|2 Thessalonika|1 Timothy|2 Timothy|Titus|Philemon|
     Hebrew|James|1 Peter|2 Peter|1 Johan|2 Johan|3 Johan|Jude|Olphong"""),
    ("KHUMI", "cekak", "Asang Khongca Bible (Eastern Khumi 2019)", "Chin: Eastern Khumi", "cek",
     "Asang Khongca Bible, public domain, via eBible.org",
     """Genesis|Exodus|Levitikas|Nambar|Deuteronomy|Joshua|Lokcaekkung|Ruth|1 Samuel|
     2 Samuel|1 Siangpahrang|2 Siangpahrang|1 Dungkrhoekhaih|2 Dungkroekhaih|Ezra|
     Nehemiah|Esther|Job|Saam|Palungha Lok|Patukkung|Solomon Laa|Isaiah|Jeremiah|
     Oihaih Laa|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Mikah|Nahum|Habakkuk|
     Zephaniah|Haggai|Zekariah|Malakhi|Mathai|Marka|Luka|Johan|Toksahkungnawk|Rom|
     1 Korin|2 Korin|Kalati|Efisa|Filipi|Kolosa|1 Thesalonika|2 Thesalonika|1 Timote|
     2 Timote|Titu|Felemon|Hebru|Jakob|1 Peter|2 Piter|1 Johan|2 Johan|3 Johan|Juda|
     Lokphong"""),
    ("THAIPHUM", "cth", "Thai Phum Holy Bible (2020)", "Chin: Thaiphum", "cth",
     "Thai Phum Holy Bible © 2020 Batupuei Christian Fellowship, CC BY-SA 4.0, via eBible.org",
     """Kamtawngnae|Tâconae|Bawknae|Milu Pareinae|Kâboutpoenae|Joshua|Lawkcengkung|Ruth|
     1 Samuel|2 Samuel|1 Siangpahrang|2 Siangpahrang|1 Setouknae|2 Setouknae|Ezra|
     Nehemiah|Esta|Job|Sam|Cingthuilawk|Phungdeikung|Solomon La|Isaiah|Jeremiah|Khuinae|
     Ezekiel|Daniel|Hosi|Joel|Amos|Obadiah|Jonah|Mikah|Nahum|Habakkuk|Zephaniah|Haggai|
     Zekhariah|Malakhi|Matthai|Mark|Luk|Jawhan|Guncei|Rom|1 Kawrin|2 Kawrin|Galati|
     Efisa|Filippi|Kolosa|1 Thesalon|2 Thesalon|1 Timote|2 Timote|Titu|Filemon|Hebru|
     Jem|1 Piter|2 Piter|1 Jawhan|2 Jawhan|3 Jawhan|Judah|Papholawk"""),
    # The Myanmar Common Language Bible (laisiangtho's mcl2005 is the same text,
    # but has Genesis 1 in place of Proverbs 25 and Habakkuk 3 and drops every
    # table). eBible's copy leaves Habakkuk 3 empty: there is no source for it.
    ("MCL", "mya", "Myanmar Common Language Bible (2005)", "Burmese", "mya",
     "Common Language Bible © 2005 Bible Society of Myanmar, via eBible.org", None),
]


def _kjv_last() -> dict:
    last = {}
    for f in (ROOT / "bibles" / "KJV" / "USX").glob("*.usx"):
        chapter = None
        for m in re.finditer(r'<chapter number="(\d+)"|<verse number="([\d-]+)"', f.read_text(encoding="utf-8")):
            if m.group(1):
                chapter = int(m.group(1))
            else:
                last[(f.stem, chapter)] = int(m.group(2).split("-")[-1])
    return last


KJV_LAST = _kjv_last()


def clean(s: str) -> str:
    return " ".join(str(s or "").replace("​", "").split())


def usx(code: str, name: str, short: str, chapters: dict) -> str:
    out = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<usx version="2.0">',
        f'  <book code="{code}" style="id">{escape(name)}</book>',
        f'  <para style="h">{escape(short)}</para>',
        f'  <para style="toc1">{escape(name)}</para>',
        f'  <para style="toc2">{escape(short)}</para>',
        f'  <para style="mt">{escape(name)}</para>',
    ]
    for cnum in sorted(chapters, key=int):
        out.append(f'  <chapter number="{int(cnum)}" style="c" />')
        verses = sorted(((k, v) for k, v in chapters[cnum]["verse"].items() if v and clean(v.get("text"))),
                        key=lambda kv: int(str(kv[0]).split("-")[0]))
        for i, (vnum, verse) in enumerate(verses):
            text = clean(verse.get("text"))
            first = int(str(vnum).split("-")[0])
            label = vnum if "-" in str(vnum) else first
            if verse.get("merge"):
                # laisiangtho's "merge" only flags a bridge (its value is always first+1);
                # the bridge really runs up to the verse before the next one present,
                # or to the end of the chapter (KJV numbering) for the last verse.
                end = (int(str(verses[i + 1][0]).split("-")[0]) - 1 if i + 1 < len(verses)
                       else KJV_LAST.get((code, int(cnum)), first))
                if end > first:
                    label = f"{first}-{end}"
            out.append('  <para style="p">')
            out.append(f'    <verse number="{label}" style="v" />{escape(text)}')
            out.append("  </para>")
    out.append("</usx>")
    return "\n".join(out) + "\n"


def metadata(code, name, iso, lang, script, license_, names) -> str:
    rows = []
    for c in BOOKS:
        long_, short, abbr = (escape(x) for x in names[c])
        rows.append(
            f'      <book code="{c}">\n         <long>{long_}</long>\n'
            f'         <short>{short}</short>\n         <abbr>{abbr}</abbr>\n      </book>'
        )
    books = "\n".join(f'            <book code="{c}" />' for c in BOOKS)
    n, lic = escape(name), escape(license_)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<DBLMetadata id="{uuid.uuid5(uuid.NAMESPACE_URL, 'laisiangtho:' + code).hex[:16]}" revision="2" type="text" typeVersion="1.2">
   <identification>
      <name>{n}</name>
      <nameLocal>{n}</nameLocal>
      <abbreviation>{code}</abbreviation>
      <abbreviationLocal>{code}</abbreviationLocal>
      <scope>Old and New Testament</scope>
      <description>{lic}. Old and New Testament</description>
      <dateCompleted></dateCompleted>
      <bundleProducer></bundleProducer>
   </identification>
   <agencies>
      <etenPartner>NON-DBL</etenPartner>
      <creator>HolySpirit</creator>
   </agencies>
   <language>
      <iso>{iso}</iso>
      <name>{escape(lang)}</name>
      <script>{script}</script>
      <scriptDirection>LTR</scriptDirection>
   </language>
   <bookNames>
{chr(10).join(rows)}
   </bookNames>
   <contents>
      <bookList id="1" default="yes">
         <name>{n}</name>
         <nameLocal>{n}</nameLocal>
         <abbreviation>{code}</abbreviation>
         <abbreviationLocal>{code}</abbreviationLocal>
         <description>null</description>
         <range>Old and New Testament</range>
         <tradition />
         <books>
{books}
         </books>
      </bookList>
   </contents>
</DBLMetadata>
"""


def rvmetadata(code, name, license_) -> str:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<RVBibleMetdata>
    <name>{escape(name)}</name>
    <abbreviation>{code}</abbreviation>
    <displayAbbreviation>{code}</displayAbbreviation>
    <version>2.1</version>
    <revision>4</revision>
    <licenseType>0</licenseType>
    <license>{escape(license_)}</license>
</RVBibleMetdata>
"""


def convert(src: Path, code, ident, name, lang, script) -> dict:
    data = json.loads((src / "json" / f"{ident}.json").read_text(encoding="utf-8"))
    info = data["info"]
    iso = info["language"]["name"]
    publisher = clean(info.get("publisher")) or "the copyright holder"
    year = clean(info.get("year"))
    license_ = LICENSES.get(code) or (
        f"{name} © {publisher}" + (f", {year}" if year and year not in name else ""))

    out = ROOT / "bibles" / code
    for sub in ("USX", "USX_1"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    names = {}
    for i, c in enumerate(BOOKS, 1):
        book = data["book"][str(i)]
        b = book["info"]
        long_ = clean(b.get("name")) or c
        abbr = clean((b.get("abbr") or [""])[0]) or clean(b.get("shortname")) or long_
        names[c] = (long_, long_, abbr)
        text = usx(c, long_, long_, book["chapter"])
        for sub in ("USX", "USX_1"):
            (out / sub / f"{c}.usx").write_text(text, encoding="utf-8")
    (out / "metadata.xml").write_text(
        metadata(code, name, iso, lang, script, license_, names), encoding="utf-8")
    (out / "rvmetadata.xml").write_text(rvmetadata(code, name, license_), encoding="utf-8")
    return {
        "uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, "laisiangtho:" + code)),
        "abbreviation": code,
        "name": name,
        "language": iso,
        "license": license_,
        "source": f"laisiangtho/bible json/{ident}.json",
    }


_USFM_NOTE = re.compile(r"\\(f|fe|x|fig|va|vp|ca|cp)\s.*?\\\1\*", re.S)
_USFM_WORD = re.compile(r"\\\+?w\s+([^|\\]*?)(?:\|[^\\]*)?\\\+?w\*")
_USFM_HEADING = re.compile(r"\\(?:s\d?|ms\d?|mr|r|d|sp|sr|h|toc\d|mt\d?|mte\d?|ide|rem|cl|is\d?|ip|imt\d?|io\d?|iot)\b")


def usfm_text(raw: str) -> str:
    raw = _USFM_NOTE.sub("", raw)
    raw = _USFM_WORD.sub(r"\1", raw)
    raw = re.sub(r"\\[A-Za-z0-9+]+\*", "", raw)  # closing character markers
    raw = re.sub(r"\\[A-Za-z0-9+]+", " ", raw)  # any opening marker left
    return clean(raw)


def read_usfm_book(path: Path):
    """Return (book code, {chapter: {"verse": {number: {"text": ...}}}})."""
    text = path.read_text(encoding="utf-8-sig")
    m = re.search(r"^\\id\s+(\w+)", text, re.M)
    code = m.group(1).upper() if m else None
    chapters: dict = {}
    raw: dict = {}
    chapter = verse = None
    for line in text.splitlines():
        mc = re.match(r"\\c\s+(\d+)", line)
        if mc:
            chapter, verse = mc.group(1), None
            continue
        if _USFM_HEADING.match(line):
            continue  # a heading inside a verse leaves the verse open
        for part in re.split(r"(?=\\v\s+\d)", line):
            mv = re.match(r"\\v\s+(\d+(?:-\d+)?)\s?(.*)", part, re.S)
            if mv and chapter:
                verse = (chapter, mv.group(1))
                raw[verse] = mv.group(2)
            elif verse:
                raw[verse] += " " + part
    for (c, v), body in raw.items():
        body = usfm_text(body)
        if body:
            chapters.setdefault(c, {"verse": {}})["verse"][v] = {"text": body}
    return code, chapters


def usfm_book_names(path: Path) -> tuple:
    """(long, short, abbreviation) from a USFM book's \\toc1/\\toc2/\\toc3 or \\h."""
    found = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"\\(toc1|toc2|toc3|h)\s+(.*)", line)
        if m and clean(m.group(2)):
            found.setdefault(m.group(1), clean(m.group(2)))
    short = found.get("toc2") or found.get("h") or found.get("toc1") or path.stem
    return (found.get("toc1") or short, short, found.get("toc3") or short)


def convert_ebible(ebible: Path, code, ident, name, lang, iso, license_, book_names) -> dict:
    names_list = [clean(n) for n in book_names.split("|")] if book_names else None
    assert names_list is None or len(names_list) == 66, f"{code}: need 66 book names"
    folder = ebible / ident
    assert folder.is_dir(), f"{code}: unzip {ident}_usfm.zip into {folder}"
    books: dict = {c: {} for c in BOOKS}
    toc: dict = {}
    for path in sorted(folder.glob("*.usfm")):
        book, chapters = read_usfm_book(path)
        if book in books:
            books[book] = chapters
            toc[book] = usfm_book_names(path)
    out = ROOT / "bibles" / code
    for sub in ("USX", "USX_1"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    names = {}
    for i, c in enumerate(BOOKS):
        assert books[c], f"{code}: {c} is empty in {ident}"
        if names_list:
            names[c] = (names_list[i],) * 3
        else:
            names[c] = toc[c]
        long_, short, _ = names[c]
        text = usx(c, long_, short, books[c])
        for sub in ("USX", "USX_1"):
            (out / sub / f"{c}.usx").write_text(text, encoding="utf-8")
    (out / "metadata.xml").write_text(
        metadata(code, name, iso, lang, "Myanmar" if iso == "mya" else "Latin", license_, names),
        encoding="utf-8")
    (out / "rvmetadata.xml").write_text(rvmetadata(code, name, license_), encoding="utf-8")
    return {
        "uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, "laisiangtho:" + code)),
        "abbreviation": code,
        "name": name,
        "language": iso,
        "license": license_,
        "source": f"ebible.org {ident}_usfm.zip",
    }


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    args = sys.argv[2:]
    src = Path(sys.argv[1])
    ebible = None
    if "--ebible" in args:
        i = args.index("--ebible")
        ebible = Path(args[i + 1])
        del args[i:i + 2]
    only = set(args)
    manifest_path = ROOT / "bibles.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    by_code = {e["abbreviation"]: e for e in manifest["bibles"]}
    jobs = [(c, lambda c=c, *a: convert(src, c, *a), a) for c, *a in IMPORTS]
    if ebible:
        jobs += [(c, lambda c=c, *a: convert_ebible(ebible, c, *a), a) for c, *a in EBIBLE_IMPORTS]
    for code, run, rest in jobs:
        if only and code not in only:
            continue
        entry = run(code, *rest)
        name = entry["name"]
        if code in by_code:
            entry["uuid"] = by_code[code]["uuid"]  # keep the installed folder stable
            by_code[code].update(entry)
        else:
            manifest["bibles"].append(entry)
        print(f"{code}: {name}")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
