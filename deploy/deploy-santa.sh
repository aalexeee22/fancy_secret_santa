#!/usr/bin/env bash
# Pune în producție versiunea din folderul acestui script (făcut de deploy/release.sh).
# Rulare pe server, din folderul aplicației (cel cu .env):
#   bash ~/santa-1.0.0/deploy-santa.sh            # update normal
#   bash ~/santa-1.0.0/deploy-santa.sh --fresh    # o dată: mută deoparte tot ce e vechi în folder
#
# Nu reconstruiește nimic pe server și nu atinge baza de date (volumul ei rămâne).
# Pentru a reveni la o versiune anterioară: rulezi scriptul din folderul ei.
set -euo pipefail

RELEASE_DIR=$(cd "$(dirname "$0")" && pwd)
read -r VERSION EXPECTED_ID < "$RELEASE_DIR/VERSION"
ARCHIVE="$RELEASE_DIR/santa-web-$VERSION.tar.gz"
FRESH=0; [ "${1:-}" = "--fresh" ] && FRESH=1
STAMP=$(date +%Y%m%d-%H%M%S)
BACKUPS=~/santa-backups
C="docker compose -f docker-compose.yml -f docker-compose.public.yml"

fail() { echo; echo "EROARE: $*"; echo "Trimite tot ce a afișat scriptul."; exit 1; }
[ -f .env ] || fail "rulează scriptul din folderul aplicației (cel cu fișierul .env)."
case "$RELEASE_DIR/" in "$(pwd)"/*) fail "folderul $RELEASE_DIR trebuie să fie în afara folderului aplicației (de ex. în ~).";; esac
[ -f "$ARCHIVE" ] || fail "lipsește $ARCHIVE"

counts() {
  $C exec -T db psql -U santa santa -tAc \
    "select (select count(*) from santa_groups) || ' grupuri, ' || (select count(*) from advent_movies) || ' filme, ' || (select count(poster) from advent_movies) || ' postere'" \
    2>/dev/null | tr -d '\r' || echo "necunoscut"
}

echo "== Versiunea $VERSION (imaginea $EXPECTED_ID), în $(pwd)"

echo "== 1. Baza de date"
$C up -d --no-build db >/dev/null 2>&1 || docker compose up -d db >/dev/null 2>&1 || true
for _ in $(seq 1 30); do $C exec -T db pg_isready -U santa -d santa >/dev/null 2>&1 && break; sleep 1; done
BEFORE=$(counts)
echo "conține: $BEFORE"
mkdir -p "$BACKUPS"; chmod 700 "$BACKUPS"
$C exec -T db pg_dump -U santa santa | gzip > "$BACKUPS/db-before-$VERSION-$STAMP.sql.gz"
cp .env "$BACKUPS/env-before-$VERSION-$STAMP"
echo "backup: $(ls -lh "$BACKUPS/db-before-$VERSION-$STAMP.sql.gz" | awk '{print $5, $9}')"

if [ "$FRESH" = 1 ]; then
  echo "== 2. Mut deoparte fișierele vechi din folder (tot, în afară de .env)"
  OLD=~/santa-old-$STAMP; mkdir -p "$OLD"
  find . -mindepth 1 -maxdepth 1 ! -name .env -exec mv -t "$OLD" {} +
  mv ~/santa-web*.tar.gz "$OLD/" 2>/dev/null || true
  echo "mutate în $OLD (le poți șterge după ce totul merge)"
fi

echo "== 3. Fișierele compose ale versiunii $VERSION"
cp "$RELEASE_DIR/docker-compose.yml" "$RELEASE_DIR/docker-compose.public.yml" .
if grep -q '^APP_VERSION=' .env; then sed -i "s/^APP_VERSION=.*/APP_VERSION=$VERSION/" .env
else printf '\nAPP_VERSION=%s\n' "$VERSION" >> .env; fi
echo "în .env: $(grep '^APP_VERSION=' .env)"

echo "== 4. Încarc imaginea"
gunzip -c "$ARCHIVE" | docker load | tail -1
LOADED=$(docker image inspect "secret-santa-web:$VERSION" --format '{{.Id}}' | cut -c8-19)
[ "$LOADED" = "$EXPECTED_ID" ] || fail "imaginea încărcată e $LOADED, nu $EXPECTED_ID (arhivă incompletă?)."

echo "== 5. Pornesc versiunea $VERSION (fără build)"
$C up -d --no-build 2>&1 | grep -v "Running\|Waiting\|Healthy" || true
RUNNING_VERSION=""
for _ in $(seq 1 60); do
  RUNNING_VERSION=$($C exec -T web python -c "import json,urllib.request; print(json.load(urllib.request.urlopen('http://localhost:8000/health'))['version'])" 2>/dev/null | tr -d '\r' || true)
  [ -n "$RUNNING_VERSION" ] && break; sleep 1
done

echo "== 6. Verificare"
RUNNING_ID=$(docker inspect --format '{{.Image}}' "$($C ps -q web)" | cut -c8-19)
AFTER=$(counts)
echo "rulează:    versiunea ${RUNNING_VERSION:-?} (imaginea $RUNNING_ID)"
echo "baza de date: $AFTER"
[ "$RUNNING_VERSION" = "$VERSION" ] && [ "$RUNNING_ID" = "$EXPECTED_ID" ] || fail "nu rulează versiunea $VERSION."
[ "$AFTER" = "$BEFORE" ] || fail "datele diferă față de dinainte ($BEFORE). Backup: $BACKUPS/db-before-$VERSION-$STAMP.sql.gz"

echo "== 7. Curățenie: șterg imaginile altor versiuni (baza de date nu e atinsă)"
docker images --format '{{.Repository}}:{{.Tag}}' | grep '^secret-santa-web:' | grep -vx "secret-santa-web:$VERSION" | xargs -r docker rmi >/dev/null 2>&1 || true
docker image prune -f >/dev/null; docker builder prune -f >/dev/null 2>&1 || true
docker images --format '{{.Repository}}:{{.Tag}}  {{.ID}}  {{.Size}}' | grep -E 'santa|postgres|cloudflared' || true

echo
echo "GATA: rulează versiunea $VERSION. Deschide site-ul și apasă Ctrl+Shift+R."
echo "Linkul: $($C logs tunnel 2>/dev/null | grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' | tail -1)"
echo "Verificare oricând: <link>/health arată versiunea."
