🌍 **English** · [Română](README.ro.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Türkçe](README.tr.md)

# 🎅🏻 Secret Santa

A web app for organising a Secret Santa gift exchange between friends, colleagues or family, plus a Christmas movie advent calendar and the Dirty Santa party game.

- **The organiser** creates the group and gets a secret admin link, plus an invitation link for everyone else.
- **Participants** sign up with their name, email and a wishlist.
- **At the draw**, everyone gets an email with the person they give a gift to and that person's wishlist.
- **Nobody sees the pairs, not even the organiser**, so they can take part too.

Emails are sent straight from the organiser's **Gmail or Yahoo** account, using an App Password.

## Features

- 🔒 **Everything stays secret:** pairs and wishlists only travel by email, to each person separately.
- 🎲 **Fair draw:** nobody gets themselves, and every valid combination is equally likely.
- 📬 **Reliable emails:** sent in the background from a queue stored in the database. If the server stops, sending resumes where it left off, without duplicates.
- 🧹 **Personal data is erased** once everyone has received their email (see [Privacy](#privacy)).
- ⏳ **The admin link expires** once everyone has received their email.
- 🎬 **Advent calendar:** a Christmas movie behind each door, from 1 to 25 December, plus a bonus door on the 26th (see [Advent calendar](#advent-calendar)).
- 😈 **Dirty Santa:** a live party game on a big screen and the guests’ phones, where gifts get unwrapped and stolen (see [Dirty Santa](#dirty-santa)).
- 🎄 **Two themes:** classic (Santa, baubles) and 🐱 cats (cats dressed as Santa and elves, balls of yarn).
- 🌍 **Five languages:** English (default), Romanian, French, Turkish and Italian. Each participant gets their email in the language they signed up in.
- 📊 **Statistics** in aggregate, with no personal data.
- 📱 **Works on phones:** the layout adapts to the screen and respects the "reduce motion" setting.

## Tech stack

| Part | Uses |
|---|---|
| Backend | Python 3.12, Flask, SQLAlchemy, PostgreSQL 17, gunicorn |
| Frontend | React 19, TypeScript, Vite, Ant Design 6 |
| Running | Docker and Docker Compose |

## Development setup

You need **Docker Desktop**, **Python 3.12** and **Node.js 22**.

**1. Configuration.** Copy `.env.example` to `.env` and fill in `SECRET_KEY` and `POSTGRES_PASSWORD`. The file explains how to generate them.

```bash
cp .env.example .env
```

**2. The database** (Postgres in Docker, reachable only from your computer):

```bash
docker compose up -d db
```

**3. The backend** (on `localhost:5000`):

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python run.py
```

On macOS or Linux, replace `.venv/Scripts/` with `.venv/bin/`.

**4. The email worker**, in a second terminal. Without it, emails stay in the queue:

```bash
.venv/Scripts/python email_worker.py
```

**5. The frontend** (on `localhost:5173`):

```bash
cd frontend
npm ci
npm run dev
```

### Connecting to the database (DataGrip, DBeaver…)

| Field | Value |
|---|---|
| Host | `127.0.0.1` |
| Port | `5432` |
| User | `santa` |
| Password | `POSTGRES_PASSWORD` from `.env` |
| Database | `santa` |

The username is `santa`, not the container name. If the tool also has a URL field, it overrides the fields above: use `jdbc:postgresql://127.0.0.1:5432/santa`.

## Full run in Docker

Builds the frontend and starts the server together with the email worker, as in production:

```bash
docker compose -f docker-compose.yml up -d --build
```

The app is at `http://localhost:8000`.

## Publishing through a Cloudflare tunnel

The app can be made reachable on the internet through a free Cloudflare tunnel, with no account. This works both from your own computer and from a server:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml up -d --build
```

The public link (`https://….trycloudflare.com`) appears in the tunnel's logs:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml logs tunnel
```

Good to know:
- **The link only works while the machine is on**, and you get a new one every time the tunnel restarts.
- **Always pass both files** (`-f docker-compose.yml -f docker-compose.public.yml`), for every command. With only the first one, the `web` container starts without the tunnel settings, and Docker reports the tunnel as an "orphan container". **Never use `--remove-orphans` then**: it stops the tunnel.

## Updating a server

Each version has a number (`1.0.0`, `1.0.1`, `1.1.0`…). The same number is in the image name (`secret-santa-web:1.0.0`), the git tag (`v1.0.0`), the server's `.env` (`APP_VERSION=1.0.0`) and on the site at `/health`. The server only gets the built image, never builds anything itself.

**1. On your computer**, with everything committed:

```bash
deploy/release.sh 1.0.0
```

It runs the tests, builds the image, adds the git tag and prepares the folder `~/Downloads/santa-1.0.0/` (image archive, compose files, deploy script).

**2. Upload** the whole folder to your home folder on the server (`~/santa-1.0.0/`), with the SSH window's upload button or with `scp -r`.

**3. On the server**, in the app folder (the one with `.env`):

```bash
bash ~/santa-1.0.0/deploy-santa.sh
```

It backs up the database to `~/santa-backups/`, loads the image, writes `APP_VERSION` into `.env`, starts the new version with `--no-build`, checks that it runs and that the data is unchanged, then removes the images of other versions. The database volume is never touched. The first time, `--fresh` also moves every old file in the folder (except `.env`) to `~/santa-old-<date>/`. To go back to an earlier version, run the script from that version's folder.

New movies: `tar czf movies.tar.gz movies`, upload it, then on the server:

```bash
tar xzf ~/movies.tar.gz -C ~
docker compose -f docker-compose.yml -f docker-compose.public.yml run --rm \
  -v "$HOME/movies:/movies:ro" web python advent_import.py /movies
```

**4. Once everything works**, delete the backups in `~/santa-backups/` and the uploaded files. The backups still hold the personal data that was just erased.

```bash
rm -r ~/santa-backups ~/santa-old-* ~/movies.tar.gz ~/movies
```

## Advent calendar

The `/advent` page (🎬 in the menu) shows 25 doors, one per day from 1 to 25 December, each with a Christmas movie behind it.

- **Past days** are open; **today's door** opens with a click (animation and confetti); **future days** are locked 🔒.
- **Before 1 December** everything is locked and a countdown is shown; **after 26 December** everything is open.
- **Bonus door:** on 25 December a 🎁 door appears, which opens on the 26th.
- **The server decides the date**, in Romania's time zone (`Europe/Bucharest`, configurable with `ADVENT_TIMEZONE` in `.env`). The movies of future days never reach the browser, so changing your computer's clock does not open anything.
- **Two views:** 🚪 Calendar (doors in shuffled order, like a real calendar) and 🎬 Movie of the day.

### Changing the movies

The movies live in a `movies/` folder, which is **not in git**. Keep a copy of it: it is the only copy of the list and the original posters.

- `movies/christmas_movies.json`: 26 entries, one per day (`day` 1–26).
- The posters, which the `cover` field points to.

Each entry:

```json
{
  "day": 15,
  "title": "Tom & Jerry: A Nutcracker Tale",
  "url_IMDB": "https://www.imdb.com/title/tt1114698",
  "cover": "Tom_and_Jerry_A_Nutcracker_Tale_cover.jpg",
  "trailer_link": "https://www.youtube.com/...",
  "movie_link": "https://tv.apple.com/..."
}
```

`day`, `title` and `cover` are required; links must be `https`. Import (or update) them into the database:

```bash
.venv/Scripts/python advent_import.py movies/ --dry-run   # only checks
.venv/Scripts/python advent_import.py movies/
```

Posters are converted to WebP (at most 400×600) and **stored in the database**. After the import, the app no longer needs the `movies/` folder: you can delete it from the server, and the posters still show.

## Dirty Santa

The `/dirty-santa` page (😈 in the menu) is a live party game: everyone is in the same room, gifts get unwrapped and stolen, and the app keeps track.

- **The big screen** (TV, projector or laptop) creates the game and shows everything, with animations. It isn’t a player: anyone who wants to play joins from their phone.
- **Players** join with the QR code, the link or the 6-character code, and only type a name or nickname. No accounts, no emails.
- **No phone?** The host adds the person straight from the big screen and plays for them when it’s their turn.
- **Gifts have no names:** they get a number (#1, #2…) in the order they’re opened. People see what’s inside in the room; the app remembers who holds each gift and how many times it was stolen.
- **The device remembers the game:** after a refresh, the phone goes back where it was. Nobody new can join after the start, and after the end the phone can join another game.
- **It deletes itself:** finished games after 24 hours, abandoned ones after 48 hours without activity.

### Rules

1. The player order is drawn at the start, on the server, with Quantum Sarmale RNG (see below).
2. On their turn, a player opens a new gift or steals one that’s already open.
3. Whoever gets robbed plays right away, but **can’t take back the gift that was just taken from them**. If they get robbed again later, they can take any gift, including that one.
4. The chain of steals ends when someone opens a new gift. Then the next player in the order goes.
5. **Per-gift limit** (1–5, default 3): after that many steals, the gift locks 🔒 with whoever holds it.
6. **Per-person limit** (1–5, default 3): anyone robbed that many times is protected 🛡️ and nobody can steal from them anymore.
7. **Last chance** (optional): once everyone has a gift, the first player can swap for an unlocked gift held by someone who isn’t protected, or keep their own. If their own gift is locked or they are protected 🛡️, their gift is fixed and the round is skipped.
8. At the end come the awards: biggest thief, most wanted gift and unluckiest of the night.

The host can undo the last move (↩️) and reconnect a player who switched phones. The server checks every move; the phones only display and send.

### Quantum Sarmale RNG

<p align="center"><img src="frontend/src/assets/sarma.svg" alt="Sarma" width="180"></p>

The player order is drawn with **Quantum Sarmale RNG** (`app/sarmale.py`), an invented pseudo-random generator inspired by chaos theory, bitwise operations and Romanian cooking (sarmale are cabbage rolls). Its internal state has 128 bits, in two 64-bit halves: `varza` (cabbage) and `carne` (meat).

**How it makes a number.** Every operation is on 64 bits; anything that overflows is dropped.

| Step | What it does |
|---|---|
| 1. The filling | Once, at the start: `varza = seed ^ 0x9E3779B97F4A7C15`, `carne = seed ^ 0xBF58476D1CE4E5B9`. |
| 2. The wrapping | `varza ^= rotire(carne, 17)`: the meat’s bits, rotated by 17 places, are mixed into the cabbage with XOR. |
| 3. Quantum boiling | `carne += varza * 0x94D049BB133111EB`, `carne ^= carne >> 29`: the multiplication and the shift make the mix non-linear. |
| 4. The sarma collapse | `varza = rotire(varza, 31) ^ carne`; → `varza ^ rotire(carne, 23)`: a number comes out of the cabbage and the meat. |
| 5. Reheating | The state stays for the next number. |

`rotire(x, k)` (rotate) shifts the bits of `x` left by `k` places, and the bits that fall off the left come back in on the right.

**How the numbers become an order.** With the **Fisher–Yates** shuffle: for every position, from the last down to the second, one of the remaining players is picked at random and put there. Every player lands in exactly one position and, as long as the numbers are uniform, each of the n! possible orders is equally likely.

```python
def shuffle(self, items):
    for i in range(len(items) - 1, 0, -1):
        j = self.randbelow(i + 1)          # a number from 0 to i
        items[i], items[j] = items[j], items[i]
```

**What differs from the original C++ version.** Same constants and same steps, with two fixes:

- **The seed** comes from `secrets.randbits(64)`, the system’s secure generator, not from the clock. With the clock, anyone who knows when the game started could rebuild the order.
- **No favourites:** the original does `next() % n`, which slightly favours small numbers, because 2⁶⁴ isn’t evenly divisible by `n`. Here, `randbelow(n)` throws away the numbers in the “tail” of the range and draws again (rejection sampling), so every value has exactly the same chance.

**How we know it works.** The tests in `security_tests/test_dirty_santa.py` check three things:
- for the same seed, the generator returns exactly the same numbers as the original C++ program;
- the shuffle keeps every player;
- over 60,000 draws with 3 players, each of the 6 orders comes up about 10,000 times.

**Limits.** It’s an experimental generator with no proven statistical properties, and it isn’t quantum in any physical sense. It isn’t fit for cryptography: the game’s tokens use `secrets`, not sarmale. For drawing the order at a party, it’s perfect.

> In randomness we trust, in sarmale we believe.

## Privacy

Personal data is kept only as long as it is needed:

- **Right after the last email has been sent successfully**, the group is anonymised: participants' names, emails, wishlists and pairs, the organiser's email settings and password, and the group's name (which becomes "Secret Santa").
- **Nothing is erased while an email has failed or is uncertain**, so the organiser can still resend.
- **Safety net on 1 February:** every group from a previous season is anonymised, whatever its state (for example a group without email, or with an email that never went out).
- The cleanup runs on server startup and every 15 minutes in the email worker.
- An anonymised group is closed: the admin link replies "expired" and sign-ups are refused.
- **Public statistics stay correct:** the rows remain, just without personal data.

Database backups (`pg_dump`) made before the cleanup still contain the data and have to be deleted by hand.

Check on the server that nothing personal is left:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml exec -T db psql -U santa -d santa -c "
SELECT g.id, g.name, g.personal_data_erased_at AS erased_at, count(p.id) AS participants,
       count(p.name) + count(p.email) + count(p.wishlist) + count(p.assigned_to_id) AS data_left
FROM santa_groups g LEFT JOIN participants p ON p.group_id = g.id
GROUP BY g.id ORDER BY g.id;"
```

An anonymised group has a date in `erased_at` and `data_left = 0`.

## Page views

The app does not keep a visit counter. The only source is gunicorn's request log, which is **lost every time the `web` container is recreated** (so on every update). Page opens since the last start, without Docker's health check (every 30 seconds) and without API calls and static files:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml logs --no-log-prefix web \
  | grep -E '"GET /[^ ]* HTTP' \
  | grep -vE '^127\.0\.0\.1 |Python-urllib' \
  | grep -vE '"GET /(api|assets)/|\.(js|css|png|jpe?g|webp|svg|ico|woff2?|map|txt|json)[ ?]' \
  | wc -l
```

- Add `--until 10m` after `logs` for the count as it was 10 minutes ago, or `--since 1h` for the last hour only.
- Replace `wc -l` with `grep -oE '"GET /[^ ?/]*' | sort | uniq -c | sort -rn` for a count per page.
- These are page opens, not people: every refresh counts, and bots are included.

## App Password

Gmail and Yahoo do not allow sending email with the account's normal password, only with a separate **App Password**. The steps for each appear in the group creation form, under "How do I get the password for sending emails?". In short:

- **Gmail:** turn on 2-Step Verification, then generate the password under [App passwords](https://support.google.com/accounts/answer/185833).
- **Yahoo:** Account Security → [Generate app password](https://help.yahoo.com/kb/SLN15241.html).

The password is stored encrypted and deleted automatically once all emails have been sent.

## Tests

```bash
.venv/Scripts/python -m unittest discover -s security_tests -p "test_*.py"
```

Security and robustness audits (need Postgres running):

```bash
.venv/Scripts/python security_tests/audit.py
.venv/Scripts/python security_tests/audit_robustness.py
```

## Project structure

```
app/                 Flask backend: routes, models, validation
app/advent.py        advent calendar: which day is open, the movie routes
app/dirty_santa.py   Dirty Santa: the game routes (join, start, moves, undo)
app/dirty_engine.py  Dirty Santa: the rules, without a database
app/sarmale.py       Quantum Sarmale RNG, which draws the player order
app/services/        sending emails, the draw, erasing personal data
email_worker.py      the process that sends emails from the queue
advent_import.py     imports the advent movies into the database
start.py             starts the server and the email worker in Docker
frontend/            the React app (pages, components, themes, translations)
movies/              advent movies and posters (not in git)
security_tests/      unit tests and security audits
```
