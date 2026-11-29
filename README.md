# Myanmar Bibles for ProPresenter

Free Bibles for **ProPresenter 7** on **Mac and Windows**, for churches from
Myanmar (Burma) and the Chin–Mizo–Kuki hills: 22 Bibles in 15 languages, and
you pick the languages your church uses when you install.

The languages are **Tedim (Zolai)** — *Lai Siangtho* — **Zo / Zou** (*Lai
Siengthou*), **Paite**, **Sizang (Siyin)**, **Thadou (Kuki)** (*Pathen Thutheng
Bu*), **Falam** and **Hakha (Lai)** (*Baibal Thianghlim*, *Baibal Thiang*),
**Mara**, **Matu**, **Thaiphum** and **Eastern Khumi** Chin, **Mizo** (*Pathian
Lehkhabu Thianghlim*), **Jinghpaw (Kachin)**, **Burmese** (သမ္မာကျမ်းစာ —
Judson, Myanmar Standard and Common Language Bibles) and **English** (King
James Version). Each one shows up in ProPresenter's Bible view with its own
book names, ready to put verses on screen.

**Easiest download, step by step:** [khual.net/myanmar-bibles](https://khual.net/myanmar-bibles).
The steps below do the same thing from this page.

## Install (Mac)

1. Open the
   [Releases page](https://github.com/Khual-Web-Service/myanmar-bibles-propresenter/releases/latest).
2. Scroll to the **Assets** list near the bottom of that page.
3. Click **MyanmarBibles.pkg** to download it.
4. Open your Downloads folder and find **MyanmarBibles.pkg**.
5. Hold Control, click the file, and choose **Open**.
6. If your Mac says it cannot check the file for harmful software, click
   **Done**. Do **not** click **Move to Trash**.
7. Open **System Settings**, click **Privacy & Security**, and scroll all the
   way to the bottom.
8. Next to the message about **MyanmarBibles.pkg**, click **Open Anyway**.
9. Click **Open Anyway** once more in the box that appears, then type your Mac
   password. This warning is normal for free software that does not come from
   Apple, and you only see it the first time.
10. Click **Continue** until you see the list of languages. Tick the
    languages your church uses and untick the rest. Tedim and English are
    ticked to start with.
11. Click **Continue**, then **Install**, and type your Mac password when asked.
12. Quit ProPresenter completely with **Cmd+Q**.
13. Open ProPresenter again and look in the Bible view.
14. Repeat steps 12 and 13 once more if a bible is still missing.

## Install (Windows)

1. Open the
   [Releases page](https://github.com/Khual-Web-Service/myanmar-bibles-propresenter/releases/latest).
2. Scroll to the **Assets** list near the bottom of that page.
3. Click **MyanmarBibles-windows.zip** to download it.
4. Right-click the download and choose **Extract All**, then **Extract**.
5. Open the folder that appears.
6. Double-click **Install.bat**.
7. Click **Yes** when Windows asks for permission to make changes.
8. Click **More info**, then **Run anyway**, if a blue warning box appears.
9. The black window lists the languages with a number beside each. Type the
   numbers your church needs with spaces between them (for example `1 15`)
   and press Enter. Type `A` for all of them, or just press Enter for Tedim
   and English.
10. Wait for the window to say it is finished, then press any key.
11. Close ProPresenter completely, open it again, and look in the Bible view.

## Problems?

- **I need another language later.** Run the installer again and choose
  just that language. The Bibles you already have stay installed.
- **A bible is missing.** Quit ProPresenter and open it again, twice. It looks
  for new bibles only when it starts.
- **Still missing, or the words look old.** An older copy of a bible may already be
  installed. On a Mac, delete any `.rvbible` files with old Tedim names from
  both `/Library/Application Support/RenewedVision/RVBibles/v2` and
  `~/Library/Application Support/RenewedVision/RVBibles/v2`. On Windows, delete
  the old translation folders from
  `C:\ProgramData\RenewedVision\ProPresenter\Bibles`. Then install again.
- **Book names show in English.** Install the newest version from the Releases
  page again.

## What's included

| Code | Translation | Language |
| --- | --- | --- |
| `TDB` | Tedim (Chin) Bible | Tedim |
| `TB77` | Chin 1977 (Tedim Bible) | Tedim |
| `SIZANG` | Lai Siangtho (Sizang 1932) | Sizang (Siyin) |
| `ZBI` | Lai Siengthou (Zou 1992) | Zo / Zou |
| `ZBM` | Zo Bible (Zou 2018) | Zo / Zou |
| `PAITE` | Paite Bible (1971) | Paite |
| `THADOU` | Pathen Thutheng Bu (Thadou 2015) | Thadou (Kuki) |
| `FALAM` | Baibal Thianghlim (Falam 1973) | Falam |
| `HAKHA` | Baibal Thiang (Hakha 1920) | Hakha (Lai) |
| `MARA` | Khazopa Chabu Pathaipa (Mara 2011) | Mara |
| `MATU` | Baibal Olcim (Matu Chin) | Matu |
| `THAIPHUM` | Thai Phum Holy Bible (2020) | Thaiphum Chin |
| `KHUMI` | Asang Khongca Bible (Eastern Khumi 2019) | Eastern Khumi Chin |
| `MIZO` | Pathian Lehkhabu Thianghlim (Mizo 1917) | Mizo |
| `MIZOCL` | Common Language Bible (Mizo 1995) | Mizo |
| `JCLB` | Jinghpaw Common Language Bible (2009) | Jinghpaw (Kachin) |
| `JHVB` | Jinghpaw Hanson Version Bible (2009) | Jinghpaw (Kachin) |
| `BJB` | Judson Bible – သမ္မာကျမ်း (ယုဒသန်) | Burmese |
| `MSB` | Myanmar Standard Bible – သမ္မာကျမ်း (မြန်မာ့စံမီ) | Burmese |
| `MCL` | Myanmar Common Language Bible (2005) – သမ္မာကျမ်း (ခေတ်သုံး) | Burmese |
| `MNWT` | New World Translation (Burmese 2010) – ကမ္ဘာသစ်ဘာသာပြန်ကျမ်း (နေ့စဉ်သုံး) | Burmese |
| `KJV` | King James Version | English |

These translations are copyrighted by the **Bible Society of Myanmar**, the
**Bible Society of India** and other respective copyright holders; each
bundle's license line names its publisher. Contact the publisher (for example
the [Bible Society of Myanmar](https://www.myanmarbs.org/)) for permission to
reproduce or distribute them.

## For developers

**Languages.** `languages` in [`bibles.json`](bibles.json) is the list both
installers offer, in order, and `default: true` marks the ones ticked to start
with. Each Bible's `language` code puts it under one of them. Add a language
there when adding a Bible in a new one.

**Layout.** `bibles/<CODE>/` holds one bundle per translation — `metadata.xml`
(DBL 1.2), `rvmetadata.xml`, `USX/` and the legacy `USX_1/`, plus a
`SearchIndex/` where one exists. [`bibles.json`](bibles.json) maps each code to
the UUID folder name ProPresenter requires, with its name, language and
license. [`tools/`](tools) holds the build, install and validation scripts.

**macOS.** [`tools/install-macos.sh`](tools/install-macos.sh) builds the
`.rvbible` packages and copies them into both
`/Library/Application Support/RenewedVision/RVBibles/v2` and the same path under
`~`. It needs a Bible ProPresenter installed itself (the public-domain American
Standard Version) as a DBL 2.x metadata template — ProPresenter silently
rejects anything else. Both DBL 2 header shapes are accepted: the older
`<DBLMetadata id="…" revision="…" version="2.1">` and the
`<DBLMetadata version="2.2.1" id="…" revision="11">` that ProPresenter
downloads today; attribute order is never assumed. DBL 1.x is still rejected.
`DRY_RUN=1` shows what it would do, `RVBIBLE_TEMPLATE` names a template
instead of searching, and `RVBIBLE_DIST` builds somewhere other than `dist/`.
[`tools/build_rvbible.py`](tools/build_rvbible.py) does the same packaging in
Python; pass `--template <a .rvbible ProPresenter installed>`. A valid package
has its books under `release/USX_1/`.

**Windows.** [`tools/install-windows.ps1`](tools/install-windows.ps1) copies the
bundles into `C:\ProgramData\RenewedVision\ProPresenter\Bibles` and *merges*
entries into `InstalledBiblesNew` in `BibleData.proPref` (backing it up), rather
than replacing the file. With no `-Languages` it shows a numbered language
menu; `-Languages ctd,eng` (or `all`) skips it. `-WhatIf` and `-BiblesPath`
are supported.
[`tools/Install.bat`](tools/Install.bat) is the double-click wrapper.

**Book names.** The template's metadata names the template's books, so both
build paths rewrite `<names>` from the bundle's own `<bookNames>`, falling back
to `\toc1`/`\toc2`/`\toc3`/`\h` in the USX headers. Those rules live only in
[`tools/localize-book-names.sh`](tools/localize-book-names.sh); the shell
installer sources it and `build_rvbible.py` runs it.

**Checks.** [`tools/check-build-parity.sh`](tools/check-build-parity.sh) builds
both ways and diffs the `<names>` sections; pass a real `.rvbible`, or let it
use the synthetic templates from
[`tools/make-test-template.sh`](tools/make-test-template.sh).
[`tools/test-metadata.sh`](tools/test-metadata.sh) runs those synthetic
templates — 2.1 and 2.2.1 headers, plus a 1.2 one that must be rejected —
through both build paths and asserts the bundle id is replaced, every other
`id` and the publication `<content>` map are left alone, and the book names are
localized in each `<names>` entry shape.
[`tools/validate.py`](tools/validate.py) checks structure, XML, book and
chapter coverage, and that every Bible's language is one the installers offer. All three run in CI.

**Releases.** Build the `.rvbible` files on a Mac with ProPresenter and commit
`dist/`. Push a `v*` tag:
[`.github/workflows/release.yml`](.github/workflows/release.yml) runs
[`tools/make-pkg.sh`](tools/make-pkg.sh) to wrap the committed `dist/` as
`MyanmarBibles.pkg` — one component per language, offered as checkboxes on the
Installer's "Installation Type" page, laid out by
[`tools/pkg_layout.py`](tools/pkg_layout.py) — zips the Windows layout as `MyanmarBibles-windows.zip`, and
attaches both plus the raw `.rvbible` files to the release. The pkg is unsigned;
`make-pkg.sh` carries a TODO with the signing and notarization commands.
Without a terminal, run the **Release** workflow by hand from the Actions tab
(or the API) and type the new tag, e.g. `v1.1.0`: it creates that tag on the
chosen branch and publishes the same release. Left empty, a manual run only
builds and checks the installers.

## Credits

Original Tedim package by
[peterlianpi/Tedim-Chin-Bible](https://github.com/peterlianpi/Tedim-Chin-Bible).
The other translations come from
[laisiangtho/bible](https://github.com/laisiangtho/bible) and are converted with
[`tools/import_laisiangtho.py`](tools/import_laisiangtho.py):

```
git clone --depth 1 https://github.com/laisiangtho/bible ../laisiangtho-bible
python3 tools/import_laisiangtho.py ../laisiangtho-bible   # rewrites bibles/<CODE>/ and bibles.json
```

Matu, Thaiphum, Eastern Khumi and the Myanmar Common Language Bible come from
eBible.org's USFM downloads instead (Matu because the laisiangtho copy has its
New Testament books misnumbered; the Common Language Bible because laisiangtho's
`mcl2005` has Genesis 1 in place of Proverbs 25 and Habakkuk 3 and drops its
tables). Unzip `https://ebible.org/Scriptures/<id>_usfm.zip` for `hltmcsb`,
`cekak`, `cth` and `mya` into one folder each and pass `--ebible <that folder>`. The importer
reads USFM rather than the BibleNLP corpus, because the corpus uses Hebrew
verse numbering and drops Malachi 4.

laisiangtho's labels for its two "2005" Burmese Bibles are crossed: `mcl2005`
is the Common Language Bible (2005), and `1391` is the Myanmar Standard Bible
(Global Bible Initiative, 2013/2017), imported here as `MSB`.

Known gaps in the sources: the Common Language Bible has no Habakkuk 3 (listed
as `known_gaps` in `bibles.json`), and its source uses Judson's text for Job,
Proverbs and Ecclesiastes.
