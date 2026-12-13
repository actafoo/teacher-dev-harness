#!/bin/sh
set -eu
cd "$(git rev-parse --show-toplevel)" || exit 1
if git config --get core.hooksPath >/dev/null; then
    echo '별도 훅 경로를 사용 중입니다. 기존 pre-commit에 점검 명령을 직접 추가하세요.' >&2
    exit 1
fi
test -f scripts/check_before_share.py || { echo '앱 루트에 scripts 폴더를 복사하세요.' >&2; exit 1; }
command -v python3 >/dev/null
hooks=$(git rev-parse --git-path hooks)
mkdir -p "$hooks"
tmp=$(mktemp "$hooks/.share-check.XXXXXX")
trap 'rm -f "$tmp"' EXIT
cat > "$tmp" <<'HOOK'
#!/bin/sh
exec python3 scripts/check_before_share.py --staged
HOOK
chmod 755 "$tmp"
hook="$hooks/pre-commit"
if [ -e "$hook" ] || [ -L "$hook" ] || ! ln "$tmp" "$hook"; then
    echo '훅을 설치하지 않았습니다. 기존 pre-commit 또는 쓰기 권한을 확인하세요.' >&2
    exit 1
fi
echo '커밋 전 점검을 설치했습니다.'
