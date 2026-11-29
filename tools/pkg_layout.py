#!/usr/bin/env python3
"""Lay out the Mac installer: one component per language, one checkbox each.

tools/make-pkg.sh runs this, then pkgbuild on every folder under <work>/pkgs/
and productbuild with <work>/distribution.xml. Keeping the layout here means
everything except Apple's two tools can be checked on any machine.

For each language in bibles.json "languages" that has Bibles, writes:
  <work>/pkgs/<code>/root/Library/.../RVBibles/v2/<ABBR>.rvbible   payload
  <work>/pkgs/<code>/scripts/postinstall                          see below
and once:
  <work>/distribution.xml   the Installer choices, shown on "Installation Type"
  <work>/resources/welcome.txt, conclusion.txt and the KWS background art
  (assets/installer/background-light.png and background-dark.png)

The Installer always opens on the language list (customize="always"), with
the "default" languages ticked, so a church installs only what it reads.

Prints the language codes, one per line, for make-pkg.sh to loop over.

Usage: tools/pkg_layout.py <work dir> <version> [dist dir]
"""
import json
import shutil
import sys
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

ROOT = Path(__file__).resolve().parent.parent
INSTALL_DIR = "Library/Application Support/RenewedVision/RVBibles/v2"
IDENTIFIER = "org.myanmarbs.bibles"

POSTINSTALL = """#!/bin/bash
# Runs as root after this language's packages land in /Library.
#
# Two things the payload alone cannot do:
#   1. Some ProPresenter installs read only the per-user Bibles folder, so the
#      packages are copied there too, for the person at the Mac rather than
#      root ($USER is root here, so the console owner is who we want).
#   2. A Bible installed earlier under a different filename makes ProPresenter
#      hide the duplicate and keep showing the old text, so those older names
#      are removed. Only this language's are touched.

set -u

system_dest="/{install_dir}"
packages=({packages})
stale=({stale})

console_user="$(stat -f '%Su' /dev/console 2>/dev/null || true)"
user_dest=""
if [ -n "$console_user" ] && [ "$console_user" != "root" ]; then
    home="$(dscl . -read "/Users/$console_user" NFSHomeDirectory 2>/dev/null | awk '{{print $2}}')"
    [ -n "${{home:-}}" ] || home="/Users/$console_user"
    user_dest="$home/{install_dir}"
fi

for dir in "$system_dest" "$user_dest"; do
    [ -n "$dir" ] && [ -d "$dir" ] || continue
    for name in "${{stale[@]}}"; do
        if [ -e "$dir/$name" ]; then
            echo "Removing superseded $name from $dir"
            rm -f "$dir/$name"
        fi
    done
done

if [ -n "$user_dest" ]; then
    mkdir -p "$user_dest"
    for name in "${{packages[@]}}"; do
        cp "$system_dest/$name" "$user_dest/$name" 2>/dev/null || true
    done
    # The files were written by root; hand the folder back to its owner.
    chown -R "$console_user" "$user_dest"
fi

exit 0
"""

WELCOME = """Myanmar Bibles for ProPresenter, by Khual Web Service (khual.net).

This adds Bibles to ProPresenter 7.

On the next screens, tick the languages your church uses and untick the rest. \
Only the languages you tick are installed. You can run this installer again \
later to add more.

Quit ProPresenter before installing, and open it again afterwards.
"""

CONCLUSION = """The Bibles you chose are installed.

Quit ProPresenter completely (Cmd+Q) and open it again, then look in the Bible view. \
If a Bible is missing, quit and open ProPresenter once more.

Need another language later? Run this installer again and tick it.

Help, updates and bug reports: khual.net/myanmar-bibles

Made free for churches by Khual Web Service · khual.net
"""

# KWS branding for the Installer window, drawn in its lower-left corner.
# Each is a 2x image; scaling "proportional" shows it at 1x size, sharp on
# Retina. background-dark is the Dark Mode version.
BACKGROUNDS = ("background-light.png", "background-dark.png")


def shell_words(items) -> str:
    return " ".join("'" + i.replace("'", "'\\''") + "'" for i in items)


def layout(work: Path, version: str, dist: Path) -> list:
    manifest = json.loads((ROOT / "bibles.json").read_text(encoding="utf-8"))
    groups = []
    for lang in manifest["languages"]:
        bibles = [b for b in manifest["bibles"] if b["language"] == lang["code"]]
        if bibles:
            groups.append((lang, bibles))
    listed = {lang["code"] for lang in manifest["languages"]}
    orphans = [b["abbreviation"] for b in manifest["bibles"] if b["language"] not in listed]
    if orphans:
        sys.exit(f"bibles.json: no entry in 'languages' for {', '.join(orphans)}")

    missing = [f"{b['abbreviation']}.rvbible" for _, bibles in groups for b in bibles
               if not (dist / f"{b['abbreviation']}.rvbible").is_file()]
    if missing:
        sys.exit(f"Missing from {dist}: {', '.join(missing)}\n"
                 "Build them on a Mac with ProPresenter first (tools/install-macos.sh).")

    if work.exists():
        shutil.rmtree(work)
    outline, choices, refs = [], [], []
    for lang, bibles in groups:
        code = lang["code"]
        base = work / "pkgs" / code
        payload = base / "root" / INSTALL_DIR
        payload.mkdir(parents=True)
        names = [f"{b['abbreviation']}.rvbible" for b in bibles]
        for name in names:
            shutil.copy2(dist / name, payload / name)
        stale = [s for b in bibles for s in b.get("replaces", [])]
        script = base / "scripts" / "postinstall"
        script.parent.mkdir(parents=True)
        script.write_text(POSTINSTALL.format(
            install_dir=INSTALL_DIR, packages=shell_words(names), stale=shell_words(stale)))
        script.chmod(0o755)

        pkg_id = f"{IDENTIFIER}.{code}"
        detail = "; ".join(
            f"{b['name']}" + (f" – {b['local_name']}" if b.get("local_name") else "")
            + f" ({b['abbreviation']})" for b in bibles)
        selected = "true" if lang.get("default") else "false"
        outline.append(f'        <line choice="{code}"/>')
        choices.append(
            f'    <choice id="{code}" title={quoteattr(lang["name"])}\n'
            f'            description={quoteattr(detail)} start_selected="{selected}">\n'
            f'        <pkg-ref id="{pkg_id}"/>\n'
            f'    </choice>')
        refs.append(f'    <pkg-ref id="{pkg_id}" version={quoteattr(version)} '
                    f'onConclusion="none">{escape(code)}.pkg</pkg-ref>')

    (work / "resources").mkdir()
    (work / "resources" / "welcome.txt").write_text(WELCOME, encoding="utf-8")
    (work / "resources" / "conclusion.txt").write_text(CONCLUSION, encoding="utf-8")
    for name in BACKGROUNDS:
        source = ROOT / "assets" / "installer" / name
        if not source.is_file():
            sys.exit(f"Missing installer artwork: {source}")
        shutil.copy2(source, work / "resources" / name)
    (work / "distribution.xml").write_text("\n".join([
        '<?xml version="1.0" encoding="utf-8"?>',
        '<installer-gui-script minSpecVersion="2">',
        '    <title>Myanmar Bibles for ProPresenter</title>',
        '    <welcome file="welcome.txt" mime-type="text/plain"/>',
        '    <conclusion file="conclusion.txt" mime-type="text/plain"/>',
        '    <background file="background-light.png" mime-type="image/png" alignment="bottomleft" scaling="proportional"/>',
        '    <background-darkAqua file="background-dark.png" mime-type="image/png" alignment="bottomleft" scaling="proportional"/>',
        '    <options customize="always" require-scripts="false" hostArchitectures="x86_64,arm64"/>',
        '    <domains enable_anywhere="false" enable_currentUserHome="false" enable_localSystem="true"/>',
        '    <choices-outline>',
        *outline,
        '    </choices-outline>',
        *choices,
        *refs,
        '</installer-gui-script>',
        '',
    ]), encoding="utf-8")
    return [lang["code"] for lang, _ in groups]


def main() -> int:
    if len(sys.argv) not in (3, 4):
        print(__doc__, file=sys.stderr)
        return 2
    dist = Path(sys.argv[3]) if len(sys.argv) == 4 else ROOT / "dist"
    for code in layout(Path(sys.argv[1]), sys.argv[2], dist):
        print(code)
    return 0


if __name__ == "__main__":
    sys.exit(main())
