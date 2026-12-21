#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "${1:-${IMB_REPO:-.}}" && pwd)
# Accept a checkout or a directory containing a checkout named repo.
if ! git -C "$repo" rev-parse --git-dir >/dev/null 2>&1; then
    repo="$repo/repo"
fi
cd "$(dirname "$0")"
work=$(mktemp -d "${TMPDIR:-$PWD}/joint-cover.XXXXXXXX")
export TMPDIR="$work" TMP="$work" TEMP="$work"
trap 'rm -rf -- "$work"' EXIT
pr=0b581c4f538423fbe2a9d59beb8d2a21f494905c
export GIT_NO_REPLACE_OBJECTS=1
if ! git -C "$repo" cat-file -e "$pr^{commit}"; then
    echo "Missing pinned predecessor commit $pr" >&2
    exit 1
fi
for path in check.py results.json carried/check.py carried/results.json; do
    git -C "$repo" show "$pr:research/masked-rectangles/$path" > "$work/${path//\//-}"
done
(cd "$work" && sha256sum -c - <<'HASHES'
b465a75c3e690c39a9e0a56dca2173d1bfbe2bb17a0d2249e9dfc2f98c9efec6  check.py
658498c0b516ed5e6e93fdcd571de2132508ad92b2c7bd3e5c6cc76118c2c166  results.json
ab8b7f72489e88a9c14eac75d15f94487bcd15cc06603a9abc7f4da1ccac4261  carried-check.py
7a9dff40ba12ae18cfb362aa8d08bace1c4b8a87148e819237532e18343df7cf  carried-results.json
HASHES
)
python3 --version
for mode in plain optimized warnings; do
    case "$mode" in
        plain) args=(-I -B) ;;
        optimized) args=(-I -O -B) ;;
        warnings) args=(-I -B -W error) ;;
    esac
    echo "python3 ${args[*]}"
    python3 "${args[@]}" "$work/check.py" | cmp - "$work/results.json"
    python3 "${args[@]}" "$work/carried-check.py" | cmp - "$work/carried-results.json"
    {
        python3 "${args[@]}" verify.py "$repo" --emit
        python3 "${args[@]}" obstruction.py
        python3 "${args[@]}" dual.py
    } > "$work/$mode"
    sha256sum -c --ignore-missing <(grep "  transitions.bin$" SHA256SUMS)
    cmp "$work/plain" "$work/$mode"
    echo "upstream and local checks passed"
done
cat "$work/plain"
lean +leanprover/lean4:v4.34.1 --version
for file in Joint.lean Residual.lean; do
    lean +leanprover/lean4:v4.34.1 -DwarningAsError=true "$file" | tee "$work/axioms"
    if grep -E 'sorryAx|native_decide|_native|ofReduceBool|admit' "$work/axioms"; then exit 1; fi
done
echo "All checks passed"
