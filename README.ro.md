🌍 [English](README.md) · **Română** · [Français](README.fr.md) · [Italiano](README.it.md) · [Türkçe](README.tr.md)

# 🎅🏻 Secret Santa

Aplicație web pentru organizat un schimb de cadouri Secret Santa între prieteni, colegi sau familie, plus un calendar de advent cu filme de Crăciun și jocul de petrecere Dirty Santa.

- **Organizatorul** creează grupul și primește un link secret de admin, plus un link de invitație pentru ceilalți.
- **Participanții** se înscriu cu nume, email și o listă de dorințe.
- **La tragere**, fiecare primește un email cu persoana căreia îi face cadou și lista ei de dorințe.
- **Nimeni nu vede perechile, nici organizatorul**, așa că poate participa și el.

Emailurile pleacă direct din contul de **Gmail sau Yahoo** al organizatorului, cu o parolă de aplicație (App Password).

## Ce are

- 🔒 **Totul e secret:** perechile și listele de dorințe ajung doar pe email, fiecăruia separat.
- 🎲 **Tragere corectă:** nimeni nu se nimerește pe sine, iar orice combinație validă are aceeași șansă.
- 📬 **Emailuri sigure:** se trimit în fundal, dintr-o coadă salvată în baza de date. Dacă serverul se oprește, trimiterea continuă de unde a rămas, fără dubluri.
- 🧹 **Datele personale se șterg** după ce toți și-au primit emailul (vezi [Datele personale](#datele-personale)).
- ⏳ **Link de admin care expiră** după ce toți și-au primit emailul.
- 🎬 **Calendar de advent:** un film de Crăciun în spatele fiecărei ușițe, de pe 1 până pe 25 decembrie, plus o ușiță bonus pe 26 (vezi [Calendarul de advent](#calendarul-de-advent)).
- 😈 **Dirty Santa:** joc de petrecere live, pe un ecran mare și pe telefoanele invitaților, în care cadourile se desfac și se fură (vezi [Dirty Santa](#dirty-santa)).
- 🎄 **Două teme:** clasică (Moș Crăciun, globuri) și 🐱 cu pisici (pisici îmbrăcate în Moș și spiriduși, gheme de lână).
- 🌍 **Cinci limbi:** engleză (implicit), română, franceză, turcă și italiană. Fiecare participant primește emailul în limba în care s-a înscris.
- 📊 **Statistici** generale, fără date personale.
- 📱 **Pe telefon:** interfața se adaptează la ecran și ține cont de setarea „mai puține animații”.

## Tehnologii

| Parte | Ce folosește |
|---|---|
| Backend | Python 3.12, Flask, SQLAlchemy, PostgreSQL 17, gunicorn |
| Frontend | React 19, TypeScript, Vite, Ant Design 6 |
| Rulare | Docker și Docker Compose |

## Pornire pentru dezvoltare

Ai nevoie de **Docker Desktop**, **Python 3.12** și **Node.js 22**.

**1. Configurația.** Copiază `.env.example` în `.env` și completează `SECRET_KEY` și `POSTGRES_PASSWORD`. Fișierul explică cum le generezi.

```bash
cp .env.example .env
```

**2. Baza de date** (Postgres în Docker, accesibil doar de pe calculatorul tău):

```bash
docker compose up -d db
```

**3. Backendul** (pe `localhost:5000`):

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python run.py
```

Pe macOS sau Linux, înlocuiește `.venv/Scripts/` cu `.venv/bin/`.

**4. Procesul care trimite emailurile**, într-un al doilea terminal. Fără el, emailurile rămân în coadă:

```bash
.venv/Scripts/python email_worker.py
```

**5. Frontendul** (pe `localhost:5173`):

```bash
cd frontend
npm ci
npm run dev
```

### Conectarea la baza de date (DataGrip, DBeaver…)

| Câmp | Valoare |
|---|---|
| Host | `127.0.0.1` |
| Port | `5432` |
| User | `santa` |
| Password | `POSTGRES_PASSWORD` din `.env` |
| Database | `santa` |

Utilizatorul e `santa`, nu numele containerului. Dacă programul are și un câmp URL, acela are prioritate față de câmpurile de mai sus: pune `jdbc:postgresql://127.0.0.1:5432/santa`.

## Rulare completă în Docker

Construiește frontendul și pornește serverul împreună cu procesul de emailuri, ca în producție:

```bash
docker compose -f docker-compose.yml up -d --build
```

Aplicația e pe `http://localhost:8000`.

## Publicare printr-un tunel Cloudflare

Aplicația poate fi făcută accesibilă pe internet printr-un tunel Cloudflare gratuit, fără cont. Merge și de pe calculatorul tău, și de pe un server:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml up -d --build
```

Linkul public (`https://….trycloudflare.com`) apare în logurile tunelului:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml logs tunnel
```

De știut:
- **Linkul merge doar cât mașina e pornită**, iar la fiecare repornire a tunelului primești altul.
- **Pune mereu ambele fișiere** (`-f docker-compose.yml -f docker-compose.public.yml`), la orice comandă. Doar cu primul, containerul `web` pornește fără setările pentru tunel, iar Docker spune că tunelul e un „orphan container”. **Nu folosi atunci `--remove-orphans`**: oprește tunelul.

## Update pe server

Fiecare versiune are un număr (`1.0.0`, `1.0.1`, `1.1.0`…). Același număr apare în numele imaginii (`secret-santa-web:1.0.0`), în tagul git (`v1.0.0`), în `.env` pe server (`APP_VERSION=1.0.0`) și pe site, la `/health`. Pe server ajunge doar imaginea gata construită; acolo nu se construiește nimic.

**1. Pe calculatorul tău**, cu totul commis:

```bash
deploy/release.sh 1.0.0
```

Rulează testele, construiește imaginea, pune tagul git și pregătește folderul `~/Downloads/santa-1.0.0/` (arhiva imaginii, fișierele compose, scriptul de deploy).

**2. Urcă** tot folderul în folderul tău de acasă de pe server (`~/santa-1.0.0/`), cu butonul de upload din fereastra SSH sau cu `scp -r`.

**3. Pe server**, în folderul aplicației (cel cu `.env`):

```bash
bash ~/santa-1.0.0/deploy-santa.sh
```

Face backup bazei de date în `~/santa-backups/`, încarcă imaginea, scrie `APP_VERSION` în `.env`, pornește versiunea nouă cu `--no-build`, verifică că rulează și că datele sunt aceleași, apoi șterge imaginile altor versiuni. Volumul bazei de date nu e atins niciodată. Prima dată, `--fresh` mută în plus toate fișierele vechi din folder (în afară de `.env`) în `~/santa-old-<data>/`. Ca să revii la o versiune anterioară, rulezi scriptul din folderul ei.

Filme noi: `tar czf movies.tar.gz movies`, îl urci, apoi pe server:

```bash
tar xzf ~/movies.tar.gz -C ~
docker compose -f docker-compose.yml -f docker-compose.public.yml run --rm \
  -v "$HOME/movies:/movies:ro" web python advent_import.py /movies
```

**4. După ce totul merge**, șterge backup-urile din `~/santa-backups/` și fișierele urcate. Backup-urile încă au datele personale care tocmai s-au șters.

```bash
rm -r ~/santa-backups ~/santa-old-* ~/movies.tar.gz ~/movies
```

## Calendarul de advent

Pagina `/advent` (🎬 în meniu) arată 25 de ușițe, câte una pentru fiecare zi de pe 1 până pe 25 decembrie, fiecare cu un film de Crăciun.

- **Zilele trecute** sunt deschise; **ușița de azi** se deschide cu un click (animație și confetti); **zilele viitoare** sunt încuiate 🔒.
- **Înainte de 1 decembrie** totul e încuiat și apare o numărătoare inversă; **după 26 decembrie** totul e deschis.
- **Ușița bonus:** pe 25 decembrie apare o ușiță 🎁, care se deschide pe 26.
- **Serverul decide ce zi e**, după ora României (`Europe/Bucharest`, se poate schimba cu `ADVENT_TIMEZONE` în `.env`). Filmele zilelor viitoare nu ajung deloc în browser, deci schimbarea ceasului pe calculator nu deschide nimic.
- **Două moduri de afișare:** 🚪 Calendar (ușițe în ordine amestecată, ca la un calendar adevărat) și 🎬 Filmul zilei.

### Schimbarea filmelor

Filmele stau în folderul `movies/`, care **nu e în git**. Păstrează-i o copie: e singura copie a listei și a posterelor originale.

- `movies/christmas_movies.json`: 26 de filme, câte unul pe zi (`day` 1–26).
- Posterele, la care trimite câmpul `cover`.

Fiecare film:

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

`day`, `title` și `cover` sunt obligatorii; linkurile trebuie să fie `https`. Importul (sau actualizarea) în baza de date:

```bash
.venv/Scripts/python advent_import.py movies/ --dry-run   # doar verifică
.venv/Scripts/python advent_import.py movies/
```

Posterele sunt convertite în WebP (cel mult 400×600) și **salvate în baza de date**. După import, aplicația nu mai are nevoie de folderul `movies/`: îl poți șterge de pe server, iar pozele apar în continuare.

## Dirty Santa

Pagina `/dirty-santa` (😈 în meniu) e un joc de petrecere live: toată lumea e în aceeași cameră, cadourile se desfac și se fură, iar aplicația ține evidența.

- **Ecranul mare** (televizor, proiector sau laptop) creează jocul și arată tot, cu animații. Nu e jucător: cine vrea să joace intră de pe telefon.
- **Jucătorii** intră cu codul QR, cu linkul sau cu codul de 6 caractere și își scriu doar un nume sau un pseudonim. Fără conturi, fără emailuri.
- **Fără telefon?** Organizatorul adaugă persoana direct de pe ecranul mare și joacă pentru ea când îi vine rândul.
- **Cadourile n-au nume:** primesc un număr (#1, #2…) în ordinea deschiderii. Oamenii văd în cameră ce e; aplicația ține minte la cine e fiecare cadou și de câte ori a fost furat.
- **Dispozitivul ține minte jocul:** după refresh, telefonul revine unde era. După start nu mai intră nimeni nou, iar după final telefonul poate intra în alt joc.
- **Se șterge singur:** jocurile terminate după 24 de ore, cele abandonate după 48 de ore fără activitate.

### Regulile

1. Ordinea jucătorilor se trage la start, pe server, cu Quantum Sarmale RNG (vezi mai jos).
2. Când e rândul lui, jucătorul deschide un cadou nou sau fură unul deja desfăcut.
3. Cel păgubit trage imediat, dar **nu poate lua înapoi chiar cadoul care tocmai i-a fost luat**. Dacă mai târziu e furat din nou, poate lua orice cadou, inclusiv pe acela.
4. Lanțul de furturi se termină când cineva deschide un cadou nou. Apoi urmează următorul jucător din ordine.
5. **Limita per cadou** (1–5, implicit 3): după atâtea furturi, cadoul se blochează 🔒 la cine îl are.
6. **Limita per persoană** (1–5, implicit 3): cine a fost furat de atâtea ori e protejat 🛡️ și nu se mai fură de la el.
7. **Ultima șansă** (opțională): când toată lumea are un cadou, primul jucător poate face schimb cu un cadou neblocat al cuiva neprotejat sau poate rămâne cu al lui. Dacă propriul cadou e blocat sau el e protejat 🛡️, cadoul lui e fixat și runda nu mai are loc.
8. La final apar premiile: cel mai mare hoț, cel mai râvnit cadou și ghinionistul serii.

Organizatorul poate anula ultima mutare (↩️) și poate reconecta un jucător care și-a schimbat telefonul. Serverul verifică fiecare mutare; telefoanele doar afișează și trimit.

### Quantum Sarmale RNG

<p align="center"><img src="frontend/src/assets/sarma.svg" alt="Sarma" width="180"></p>

Ordinea jucătorilor se trage cu **Quantum Sarmale RNG** (`app/sarmale.py`), un generator pseudoaleatoriu inventat, inspirat de teoria haosului, de operațiile pe biți și de bucătăria românească. Starea lui internă are 128 de biți, în două jumătăți de câte 64: `varza` și `carne`.

**Cum produce un număr.** Toate operațiile sunt pe 64 de biți; ce depășește se pierde.

| Etapă | Ce face |
|---|---|
| 1. Umplutura | O singură dată, la pornire: `varza = seed ^ 0x9E3779B97F4A7C15`, `carne = seed ^ 0xBF58476D1CE4E5B9`. |
| 2. Împachetarea | `varza ^= rotire(carne, 17)`: biții cărnii, rotiți cu 17 poziții, se amestecă în varză prin XOR. |
| 3. Fierberea cuantică | `carne += varza * 0x94D049BB133111EB`, `carne ^= carne >> 29`: înmulțirea și deplasarea fac amestecul neliniar. |
| 4. Colapsul sarmalei | `varza = rotire(varza, 31) ^ carne`; → `varza ^ rotire(carne, 23)`: din varză și carne iese numărul. |
| 5. Reîncălzirea | Starea rămâne pentru numărul următor. |

`rotire(x, k)` mută biții lui `x` cu `k` poziții la stânga, iar biții care ies pe stânga intră înapoi pe dreapta.

**Cum devin numerele o ordine.** Cu amestecul **Fisher–Yates**: pentru fiecare poziție, de la ultima până la a doua, se alege la întâmplare unul dintre jucătorii rămași și se pune acolo. Fiecare jucător ajunge pe o singură poziție și, dacă numerele sunt uniforme, fiecare dintre cele n! ordini posibile are aceeași șansă.

```python
def shuffle(self, items):
    for i in range(len(items) - 1, 0, -1):
        j = self.randbelow(i + 1)          # un număr între 0 și i
        items[i], items[j] = items[j], items[i]
```

**Ce diferă față de varianta originală în C++.** Constantele și etapele sunt aceleași, cu două corecturi:

- **Seed-ul** vine din `secrets.randbits(64)`, generatorul sigur al sistemului, nu din ceas. Cu ceasul, cine știe ora la care a pornit jocul ar putea reface ordinea.
- **Fără favoriți:** originalul face `next() % n`, care favorizează puțin numerele mici, pentru că 2⁶⁴ nu se împarte exact la `n`. Aici, `randbelow(n)` aruncă numerele din „coada” intervalului și mai trage o dată (eșantionare cu respingere), deci fiecare valoare are exact aceeași șansă.

**De unde știm că merge.** Testele din `security_tests/test_dirty_santa.py` verifică trei lucruri:
- pentru același seed, generatorul dă exact aceleași numere ca programul C++ original;
- amestecul păstrează toți jucătorii;
- din 60 000 de trageri cu 3 jucători, fiecare dintre cele 6 ordini iese de aproximativ 10 000 de ori.

**Limite.** E un generator experimental, fără proprietăți statistice demonstrate, și nu e cuantic în sens fizic. Nu e potrivit pentru criptografie: tokenurile jocului folosesc `secrets`, nu sarmalele. Pentru tras ordinea la o petrecere e perfect.

> In randomness we trust, in sarmale we believe.

## Datele personale

Datele personale se păstrează doar cât e nevoie de ele:

- **Imediat după ce ultimul email a plecat cu succes**, grupul e anonimizat: numele, emailurile, listele de dorințe și perechile participanților, setările de email și parola organizatorului, și numele grupului (care devine „Secret Santa”).
- **Nu se șterge nimic cât timp un email a eșuat sau e nesigur**, ca organizatorul să poată retrimite.
- **Plasă de siguranță pe 1 februarie:** orice grup dintr-un sezon trecut e anonimizat, indiferent de stare (de exemplu un grup fără email, sau cu un email care n-a plecat niciodată).
- Curățarea rulează la pornirea serverului și la fiecare 15 minute în procesul de emailuri.
- Un grup anonimizat e închis: linkul de admin răspunde „expirat”, iar înscrierile sunt refuzate.
- **Statisticile publice rămân corecte:** rândurile rămân, doar fără date personale.

Backup-urile bazei de date (`pg_dump`) făcute înainte de curățare încă au datele și trebuie șterse manual.

Verificare pe server că nu a rămas nimic personal:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml exec -T db psql -U santa -d santa -c "
SELECT g.id, g.name, g.personal_data_erased_at AS sters_la, count(p.id) AS participanti,
       count(p.name) + count(p.email) + count(p.wishlist) + count(p.assigned_to_id) AS date_ramase
FROM santa_groups g LEFT JOIN participants p ON p.group_id = g.id
GROUP BY g.id ORDER BY g.id;"
```

Un grup anonimizat are o dată la `sters_la` și `date_ramase = 0`.

## Vizualizări

Aplicația nu ține un contor de vizite. Singura sursă sunt logurile de cereri ale lui gunicorn, care **se pierd de fiecare dată când containerul `web` e recreat** (deci la fiecare update). Paginile deschise de la ultima pornire, fără verificarea automată a lui Docker (la fiecare 30 de secunde) și fără cererile către API și fișierele statice:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml logs --no-log-prefix web \
  | grep -E '"GET /[^ ]* HTTP' \
  | grep -vE '^127\.0\.0\.1 |Python-urllib' \
  | grep -vE '"GET /(api|assets)/|\.(js|css|png|jpe?g|webp|svg|ico|woff2?|map|txt|json)[ ?]' \
  | wc -l
```

- Adaugă `--until 10m` după `logs` pentru numărul de acum 10 minute, sau `--since 1h` doar pentru ultima oră.
- Înlocuiește `wc -l` cu `grep -oE '"GET /[^ ?/]*' | sort | uniq -c | sort -rn` pentru numărul pe fiecare pagină.
- Sunt deschideri de pagină, nu oameni: fiecare refresh se numără, iar boții sunt incluși.

## Parola de aplicație (App Password)

Gmail și Yahoo nu permit trimiterea emailurilor cu parola obișnuită a contului, ci cu o **parolă de aplicație** separată. Pașii pentru fiecare apar în formularul de creare a grupului, la „Cum obțin parola pentru trimiterea emailurilor?”. Pe scurt:

- **Gmail:** activează verificarea în doi pași, apoi generează parola la [App passwords](https://support.google.com/accounts/answer/185833?hl=ro).
- **Yahoo:** Account Security → [Generează parolă de aplicație](https://help.yahoo.com/kb/SLN15241.html).

Parola se salvează criptat și se șterge automat după ce au plecat toate emailurile.

## Teste

```bash
.venv/Scripts/python -m unittest discover -s security_tests -p "test_*.py"
```

Auditurile de securitate și robustețe (au nevoie de Postgres pornit):

```bash
.venv/Scripts/python security_tests/audit.py
.venv/Scripts/python security_tests/audit_robustness.py
```

## Structura proiectului

```
app/                 backend Flask: rute, modele, validări
app/advent.py        calendarul de advent: ce zi e deschisă, rutele pentru filme
app/dirty_santa.py   Dirty Santa: rutele jocului (intrare, start, mutări, undo)
app/dirty_engine.py  Dirty Santa: regulile, fără bază de date
app/sarmale.py       Quantum Sarmale RNG, care trage ordinea jucătorilor
app/services/        trimiterea emailurilor, tragerea, ștergerea datelor personale
email_worker.py      procesul care trimite emailurile din coadă
advent_import.py     importă filmele calendarului în baza de date
start.py             pornește serverul și procesul de emailuri în Docker
frontend/            aplicația React (pagini, componente, teme, traduceri)
movies/              filmele și posterele calendarului (nu sunt în git)
security_tests/      teste unitare și audituri de securitate
```
