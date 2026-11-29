#!/bin/bash
# Builds MyanmarBibles.pkg — the double-click installer for macOS.
#
# The pkg carries the .rvbible packages from dist/ and nothing else: it does
# not build them, and the machine it installs on never does either. Build
# dist/ on a Mac with ProPresenter first (tools/install-macos.sh, or
# tools/build_rvbible.py --template), where a real template exists.
#
# There is one component per language and the Installer opens on the list of
# them, so a church ticks only the languages it reads. The layout (payloads,
# postinstall scripts, the choice list) comes from tools/pkg_layout.py, driven
# by "languages" in bibles.json.
#
# Requires macOS: pkgbuild and productbuild ship with it and have no equivalent
# elsewhere.
#
# Usage:
#   tools/make-pkg.sh [version]     # default: the latest git tag, else 1.0
#
# TODO: sign and notarize before wider distribution —
#   productbuild --sign "Developer ID Installer: <team>" …
#   xcrun notarytool submit MyanmarBibles.pkg --keychain-profile <profile> --wait
#   xcrun stapler staple MyanmarBibles.pkg
# A Developer ID Installer certificate plus notarization is what removes the
# warning entirely: a signed and stapled pkg opens on a double-click with no
# Gatekeeper prompt at all.
# Until then the pkg is unsigned, and on current macOS Control-click > Open no
# longer offers an Open button — the dialog only has Done and Move to Trash.
# The working path, which the install instructions describe, is to click Done
# and then System Settings > Privacy & Security > "Open Anyway".

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
identifier="org.myanmarbs.bibles"

version="${1:-}"
if [ -z "$version" ]; then
    version="$(git -C "$repo_root" describe --tags --abbrev=0 2>/dev/null || true)"
    version="${version#v}"
    [ -n "$version" ] || version="1.0"
fi

for tool in pkgbuild productbuild python3; do
    command -v "$tool" >/dev/null 2>&1 || {
        echo "$tool not found — building the pkg needs macOS (and python3)." >&2
        exit 1
    }
done

work="$(mktemp -d "${TMPDIR:-/tmp}/myanmar-bibles-pkg.XXXXXX")"
trap 'rm -rf "$work"' EXIT

# Fails, naming them, if dist/ is missing a package for any Bible.
codes="$(python3 "$repo_root/tools/pkg_layout.py" "$work/layout" "$version" "$repo_root/dist")"

mkdir -p "$work/components"
for code in $codes; do
    pkgbuild \
        --root "$work/layout/pkgs/$code/root" \
        --scripts "$work/layout/pkgs/$code/scripts" \
        --identifier "$identifier.$code" \
        --version "$version" \
        --install-location / \
        "$work/components/$code.pkg" >/dev/null
done

mkdir -p "$repo_root/dist"
out="$repo_root/dist/MyanmarBibles.pkg"
productbuild \
    --distribution "$work/layout/distribution.xml" \
    --resources "$work/layout/resources" \
    --package-path "$work/components" \
    "$out" >/dev/null

echo "Built $out (version $version) with one choice per language:"
for code in $codes; do
    echo "  $code: $(ls "$work/layout/pkgs/$code/root/Library/Application Support/RenewedVision/RVBibles/v2" | tr '\n' ' ')"
done
echo
echo "It is unsigned, so the first open needs Control-click > Open, then Done,"
echo "then System Settings > Privacy & Security > Open Anyway."
