#!/usr/bin/env bash
# Face o versiune nouă, gata de urcat pe server.  Rulare, pe calculatorul tău:
#   deploy/release.sh 1.0.0
#
# Ce face: verifică că totul e commis și că testele trec, construiește imaginea
# secret-santa-web:1.0.0, pune tagul git v1.0.0 și pregătește folderul
#   ~/Downloads/santa-1.0.0/   (arhiva imaginii + fișierele compose + scriptul de deploy)
# Folderul acesta se urcă întreg pe server.
set -euo pipefail

VERSION=${1:-}
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Folosire: deploy/release.sh 1.2.3"; exit 1; }
cd "$(dirname "$0")/.."

[ -z "$(git status --porcelain)" ] || { echo "EROARE: ai modificări necommise:"; git status --short; exit 1; }
if git rev-parse -q --verify "refs/tags/v$VERSION" >/dev/null; then
  [ "$(git rev-parse "v$VERSION^{commit}")" = "$(git rev-parse HEAD)" ] \
    || { echo "EROARE: tagul v$VERSION există deja, pe alt commit. Alege alt număr."; exit 1; }
fi

echo "== Teste"
RESULT=$(.venv/bin/python -m unittest discover -s security_tests -p 'test_*.py' 2>&1) \
  || { echo "$RESULT" | tail -30; echo "EROARE: testele nu trec."; exit 1; }
echo "$RESULT" | grep -E '^(Ran|OK)'

echo "== Imagine secret-santa-web:$VERSION"
APP_VERSION="$VERSION" docker compose -f docker-compose.yml build -q web
ID=$(docker image inspect "secret-santa-web:$VERSION" --format '{{.Id}}' | cut -c8-19)

OUT=~/Downloads/santa-$VERSION
rm -rf "$OUT"; mkdir -p "$OUT"
docker save "secret-santa-web:$VERSION" | gzip > "$OUT/santa-web-$VERSION.tar.gz"
cp docker-compose.yml docker-compose.public.yml deploy/deploy-santa.sh "$OUT/"
echo "$VERSION $ID" > "$OUT/VERSION"

git tag -f -a "v$VERSION" -m "Versiunea $VERSION" >/dev/null
echo
echo "GATA: versiunea $VERSION (imaginea $ID, tag git v$VERSION)"
ls -lh "$OUT"
echo
echo "Urcă pe server tot folderul $OUT, apoi acolo, din folderul aplicației:"
echo "  bash ~/santa-$VERSION/deploy-santa.sh"
