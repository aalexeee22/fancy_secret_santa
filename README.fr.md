🌍 [English](README.md) · [Română](README.ro.md) · **Français** · [Italiano](README.it.md) · [Türkçe](README.tr.md)

# 🎅🏻 Secret Santa

Une application web pour organiser un échange de cadeaux Secret Santa entre amis, collègues ou en famille, avec en plus un calendrier de l'Avent de films de Noël et le jeu de soirée Dirty Santa.

- **L'organisateur** crée le groupe et reçoit un lien d'administration secret, ainsi qu'un lien d'invitation pour les autres.
- **Les participants** s'inscrivent avec leur nom, leur email et une liste de souhaits.
- **Au tirage**, chacun reçoit un email avec la personne à qui il offre un cadeau et sa liste de souhaits.
- **Personne ne voit les paires, pas même l'organisateur**, qui peut donc participer lui aussi.

Les emails partent directement du compte **Gmail ou Yahoo** de l'organisateur, avec un mot de passe d'application (App Password).

## Fonctionnalités

- 🔒 **Tout reste secret :** les paires et les listes de souhaits ne circulent que par email, à chacun séparément.
- 🎲 **Tirage équitable :** personne ne tombe sur soi-même, et chaque combinaison valide a la même chance.
- 📬 **Emails fiables :** envoyés en arrière-plan depuis une file d'attente enregistrée dans la base de données. Si le serveur s'arrête, l'envoi reprend là où il s'était arrêté, sans doublons.
- 🧹 **Les données personnelles sont effacées** une fois que tout le monde a reçu son email (voir [Données personnelles](#données-personnelles)).
- ⏳ **Le lien d'administration expire** une fois que tout le monde a reçu son email.
- 🎬 **Calendrier de l'Avent :** un film de Noël derrière chaque porte, du 1er au 25 décembre, plus une porte bonus le 26 (voir [Calendrier de l'Avent](#calendrier-de-lavent)).
- 😈 **Dirty Santa :** un jeu de soirée en direct, sur un grand écran et les téléphones des invités, où les cadeaux se déballent et se volent (voir [Dirty Santa](#dirty-santa)).
- 🎄 **Deux thèmes :** classique (Père Noël, boules) et 🐱 chats (chats déguisés en Père Noël et en lutins, pelotes de laine).
- 🌍 **Cinq langues :** anglais (par défaut), roumain, français, turc et italien. Chaque participant reçoit son email dans la langue dans laquelle il s'est inscrit.
- 📊 **Statistiques** globales, sans données personnelles.
- 📱 **Sur mobile :** l'interface s'adapte à l'écran et respecte le réglage « réduire les animations ».

## Technologies

| Partie | Utilise |
|---|---|
| Backend | Python 3.12, Flask, SQLAlchemy, PostgreSQL 17, gunicorn |
| Frontend | React 19, TypeScript, Vite, Ant Design 6 |
| Exécution | Docker et Docker Compose |

## Installation pour le développement

Il vous faut **Docker Desktop**, **Python 3.12** et **Node.js 22**.

**1. La configuration.** Copiez `.env.example` vers `.env` et remplissez `SECRET_KEY` et `POSTGRES_PASSWORD`. Le fichier explique comment les générer.

```bash
cp .env.example .env
```

**2. La base de données** (Postgres dans Docker, accessible uniquement depuis votre ordinateur) :

```bash
docker compose up -d db
```

**3. Le backend** (sur `localhost:5000`) :

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python run.py
```

Sous macOS ou Linux, remplacez `.venv/Scripts/` par `.venv/bin/`.

**4. Le processus d'envoi des emails**, dans un deuxième terminal. Sans lui, les emails restent dans la file :

```bash
.venv/Scripts/python email_worker.py
```

**5. Le frontend** (sur `localhost:5173`) :

```bash
cd frontend
npm ci
npm run dev
```

### Se connecter à la base de données (DataGrip, DBeaver…)

| Champ | Valeur |
|---|---|
| Host | `127.0.0.1` |
| Port | `5432` |
| User | `santa` |
| Password | `POSTGRES_PASSWORD` dans `.env` |
| Database | `santa` |

L'utilisateur est `santa`, pas le nom du conteneur. Si l'outil a aussi un champ URL, celui-ci remplace les champs ci-dessus : mettez `jdbc:postgresql://127.0.0.1:5432/santa`.

## Exécution complète dans Docker

Construit le frontend et démarre le serveur avec le processus d'envoi des emails, comme en production :

```bash
docker compose -f docker-compose.yml up -d --build
```

L'application est sur `http://localhost:8000`.

## Publication via un tunnel Cloudflare

L'application peut être rendue accessible sur internet via un tunnel Cloudflare gratuit, sans compte. Cela fonctionne depuis votre ordinateur comme depuis un serveur :

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml up -d --build
```

Le lien public (`https://….trycloudflare.com`) apparaît dans les logs du tunnel :

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml logs tunnel
```

À savoir :
- **Le lien ne fonctionne que tant que la machine est allumée**, et vous en recevez un nouveau à chaque redémarrage du tunnel.
- **Passez toujours les deux fichiers** (`-f docker-compose.yml -f docker-compose.public.yml`), pour chaque commande. Avec le premier seul, le conteneur `web` démarre sans les réglages du tunnel, et Docker signale le tunnel comme « orphan container ». **N'utilisez alors jamais `--remove-orphans`** : cela arrête le tunnel.

## Mettre à jour un serveur

Chaque version a un numéro (`1.0.0`, `1.0.1`, `1.1.0`…). Le même numéro figure dans le nom de l'image (`secret-santa-web:1.0.0`), le tag git (`v1.0.0`), le `.env` du serveur (`APP_VERSION=1.0.0`) et sur le site, à `/health`. Le serveur reçoit seulement l'image déjà construite ; il ne construit rien lui-même.

**1. Sur votre ordinateur**, avec tout commité :

```bash
deploy/release.sh 1.0.0
```

Il lance les tests, construit l'image, ajoute le tag git et prépare le dossier `~/Downloads/santa-1.0.0/` (archive de l'image, fichiers compose, script de déploiement).

**2. Envoyez** tout le dossier dans votre dossier personnel sur le serveur (`~/santa-1.0.0/`), avec le bouton d'envoi de la fenêtre SSH ou avec `scp -r`.

**3. Sur le serveur**, dans le dossier de l'application (celui avec `.env`) :

```bash
bash ~/santa-1.0.0/deploy-santa.sh
```

Il sauvegarde la base dans `~/santa-backups/`, charge l'image, écrit `APP_VERSION` dans `.env`, démarre la nouvelle version avec `--no-build`, vérifie qu'elle tourne et que les données sont inchangées, puis supprime les images des autres versions. Le volume de la base n'est jamais touché. La première fois, `--fresh` déplace aussi tous les anciens fichiers du dossier (sauf `.env`) dans `~/santa-old-<date>/`. Pour revenir à une version précédente, lancez le script depuis son dossier.

Nouveaux films : `tar czf movies.tar.gz movies`, envoyez-le, puis sur le serveur :

```bash
tar xzf ~/movies.tar.gz -C ~
docker compose -f docker-compose.yml -f docker-compose.public.yml run --rm \
  -v "$HOME/movies:/movies:ro" web python advent_import.py /movies
```

**4. Une fois que tout fonctionne**, supprimez les sauvegardes de `~/santa-backups/` et les fichiers envoyés. Les sauvegardes contiennent encore les données personnelles qui viennent d'être effacées.

```bash
rm -r ~/santa-backups ~/santa-old-* ~/movies.tar.gz ~/movies
```

## Calendrier de l'Avent

La page `/advent` (🎬 dans le menu) affiche 25 portes, une par jour du 1er au 25 décembre, chacune avec un film de Noël derrière.

- **Les jours passés** sont ouverts ; **la porte du jour** s'ouvre d'un clic (animation et confettis) ; **les jours à venir** sont verrouillés 🔒.
- **Avant le 1er décembre** tout est verrouillé et un compte à rebours s'affiche ; **après le 26 décembre** tout est ouvert.
- **Porte bonus :** le 25 décembre apparaît une porte 🎁, qui s'ouvre le 26.
- **C'est le serveur qui décide de la date**, à l'heure de la Roumanie (`Europe/Bucharest`, modifiable avec `ADVENT_TIMEZONE` dans `.env`). Les films des jours à venir n'arrivent jamais dans le navigateur : changer l'horloge de l'ordinateur n'ouvre rien.
- **Deux affichages :** 🚪 Calendrier (portes dans un ordre mélangé, comme un vrai calendrier) et 🎬 Le film du jour.

### Changer les films

Les films se trouvent dans un dossier `movies/`, qui **n'est pas dans git**. Gardez-en une copie : c'est la seule copie de la liste et des affiches originales.

- `movies/christmas_movies.json` : 26 entrées, une par jour (`day` 1–26).
- Les affiches, vers lesquelles pointe le champ `cover`.

Chaque entrée :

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

`day`, `title` et `cover` sont obligatoires ; les liens doivent être en `https`. Import (ou mise à jour) dans la base de données :

```bash
.venv/Scripts/python advent_import.py movies/ --dry-run   # vérifie seulement
.venv/Scripts/python advent_import.py movies/
```

Les affiches sont converties en WebP (400×600 au maximum) et **enregistrées dans la base de données**. Après l'import, l'application n'a plus besoin du dossier `movies/` : vous pouvez le supprimer du serveur, les affiches s'affichent toujours.

## Dirty Santa

La page `/dirty-santa` (😈 dans le menu) est un jeu de soirée en direct : tout le monde est dans la même pièce, les cadeaux se déballent et se volent, et l’application tient les comptes.

- **Le grand écran** (télé, projecteur ou ordinateur portable) crée la partie et montre tout, avec des animations. Ce n’est pas un joueur : qui veut jouer rejoint depuis son téléphone.
- **Les joueurs** rejoignent avec le QR code, le lien ou le code à 6 caractères, et écrivent seulement un prénom ou un pseudo. Pas de compte, pas d’e-mail.
- **Pas de téléphone ?** L’organisateur ajoute la personne directement depuis le grand écran et joue pour elle quand vient son tour.
- **Les cadeaux n’ont pas de nom :** ils reçoivent un numéro (#1, #2…) dans l’ordre d’ouverture. Les gens voient dans la pièce ce que c’est ; l’application retient qui a chaque cadeau et combien de fois il a été volé.
- **L’appareil se souvient de la partie :** après un rafraîchissement, le téléphone revient où il en était. Personne de nouveau ne peut entrer après le départ, et après la fin le téléphone peut rejoindre une autre partie.
- **Elle s’efface toute seule :** les parties terminées après 24 heures, les parties abandonnées après 48 heures sans activité.

### Règles

1. L’ordre des joueurs est tiré au départ, sur le serveur, avec Quantum Sarmale RNG (voir plus bas).
2. À son tour, le joueur ouvre un nouveau cadeau ou vole un cadeau déjà ouvert.
3. La personne volée joue tout de suite, mais **ne peut pas reprendre le cadeau qu’on vient de lui prendre**. Si elle est volée à nouveau plus tard, elle peut prendre n’importe quel cadeau, y compris celui-là.
4. La chaîne de vols s’arrête quand quelqu’un ouvre un nouveau cadeau. Ensuite, c’est au joueur suivant dans l’ordre.
5. **Limite par cadeau** (1–5, 3 par défaut) : après autant de vols, le cadeau se verrouille 🔒 chez celui qui l’a.
6. **Limite par personne** (1–5, 3 par défaut) : qui a été volé autant de fois est protégé 🛡️ et plus personne ne peut le voler.
7. **Dernière chance** (optionnelle) : quand tout le monde a un cadeau, le premier joueur peut échanger contre un cadeau non verrouillé d’une personne non protégée, ou garder le sien. Si son cadeau est verrouillé ou s’il est protégé 🛡️, son cadeau est fixé et le tour est sauté.
8. À la fin, les prix : le plus grand voleur, le cadeau le plus convoité et le malchanceux de la soirée.

L’organisateur peut annuler le dernier coup (↩️) et reconnecter un joueur qui a changé de téléphone. Le serveur vérifie chaque coup ; les téléphones ne font qu’afficher et envoyer.

### Quantum Sarmale RNG

<p align="center"><img src="frontend/src/assets/sarma.svg" alt="Sarma" width="180"></p>

L’ordre des joueurs est tiré avec **Quantum Sarmale RNG** (`app/sarmale.py`), un générateur pseudo-aléatoire inventé, inspiré de la théorie du chaos, des opérations sur les bits et de la cuisine roumaine (les sarmale sont des choux farcis). Son état interne fait 128 bits, en deux moitiés de 64 : `varza` (le chou) et `carne` (la viande).

**Comment il produit un nombre.** Toutes les opérations se font sur 64 bits ; ce qui dépasse est perdu.

| Étape | Ce qu’elle fait |
|---|---|
| 1. La farce | Une seule fois, au départ : `varza = seed ^ 0x9E3779B97F4A7C15`, `carne = seed ^ 0xBF58476D1CE4E5B9`. |
| 2. L’emballage | `varza ^= rotire(carne, 17)` : les bits de la viande, tournés de 17 positions, se mélangent au chou par XOR. |
| 3. La cuisson quantique | `carne += varza * 0x94D049BB133111EB`, `carne ^= carne >> 29` : la multiplication et le décalage rendent le mélange non linéaire. |
| 4. L’effondrement de la sarma | `varza = rotire(varza, 31) ^ carne`; → `varza ^ rotire(carne, 23)` : un nombre sort du chou et de la viande. |
| 5. Le réchauffage | L’état reste pour le nombre suivant. |

`rotire(x, k)` (rotation) décale les bits de `x` de `k` positions vers la gauche, et les bits qui sortent à gauche reviennent à droite.

**Comment les nombres deviennent un ordre.** Avec le mélange de **Fisher–Yates** : pour chaque position, de la dernière à la deuxième, on choisit au hasard un des joueurs restants et on le place là. Chaque joueur arrive à une seule position et, tant que les nombres sont uniformes, chacun des n! ordres possibles a la même chance.

```python
def shuffle(self, items):
    for i in range(len(items) - 1, 0, -1):
        j = self.randbelow(i + 1)          # un nombre entre 0 et i
        items[i], items[j] = items[j], items[i]
```

**Ce qui change par rapport à la version C++ d’origine.** Mêmes constantes et mêmes étapes, avec deux corrections :

- **La graine** vient de `secrets.randbits(64)`, le générateur sûr du système, et non de l’horloge. Avec l’horloge, quelqu’un qui connaît l’heure du départ pourrait reconstituer l’ordre.
- **Pas de favoris :** l’original fait `next() % n`, ce qui favorise un peu les petits nombres, car 2⁶⁴ n’est pas divisible exactement par `n`. Ici, `randbelow(n)` jette les nombres de la « queue » de l’intervalle et retire (échantillonnage par rejet) : chaque valeur a exactement la même chance.

**Comment on sait que ça marche.** Les tests de `security_tests/test_dirty_santa.py` vérifient trois choses :
- pour la même graine, le générateur donne exactement les mêmes nombres que le programme C++ d’origine ;
- le mélange garde tous les joueurs ;
- sur 60 000 tirages avec 3 joueurs, chacun des 6 ordres sort environ 10 000 fois.

**Limites.** C’est un générateur expérimental, sans propriétés statistiques démontrées, et il n’a rien de quantique au sens physique. Il ne convient pas à la cryptographie : les jetons du jeu utilisent `secrets`, pas les sarmale. Pour tirer l’ordre lors d’une soirée, il est parfait.

> In randomness we trust, in sarmale we believe.

## Données personnelles

Les données personnelles ne sont conservées que le temps nécessaire :

- **Juste après l'envoi réussi du dernier email**, le groupe est anonymisé : noms, emails, listes de souhaits et paires des participants, réglages email et mot de passe de l'organisateur, et nom du groupe (qui devient « Secret Santa »).
- **Rien n'est effacé tant qu'un email a échoué ou est incertain**, pour que l'organisateur puisse le renvoyer.
- **Filet de sécurité le 1er février :** tout groupe d'une saison précédente est anonymisé, quel que soit son état (par exemple un groupe sans email, ou avec un email qui n'est jamais parti).
- Le nettoyage s'exécute au démarrage du serveur et toutes les 15 minutes dans le processus d'envoi des emails.
- Un groupe anonymisé est fermé : le lien d'administration répond « expiré » et les inscriptions sont refusées.
- **Les statistiques publiques restent justes :** les lignes restent, simplement sans données personnelles.

Les sauvegardes de la base (`pg_dump`) faites avant le nettoyage contiennent encore les données et doivent être supprimées à la main.

Vérifier sur le serveur qu'il ne reste rien de personnel :

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml exec -T db psql -U santa -d santa -c "
SELECT g.id, g.name, g.personal_data_erased_at AS efface_le, count(p.id) AS participants,
       count(p.name) + count(p.email) + count(p.wishlist) + count(p.assigned_to_id) AS donnees_restantes
FROM santa_groups g LEFT JOIN participants p ON p.group_id = g.id
GROUP BY g.id ORDER BY g.id;"
```

Un groupe anonymisé a une date dans `efface_le` et `donnees_restantes = 0`.

## Pages vues

L'application ne tient pas de compteur de visites. La seule source est le journal des requêtes de gunicorn, qui **est perdu chaque fois que le conteneur `web` est recréé** (donc à chaque mise à jour). Pages ouvertes depuis le dernier démarrage, sans la vérification automatique de Docker (toutes les 30 secondes) et sans les appels à l'API ni les fichiers statiques :

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml logs --no-log-prefix web \
  | grep -E '"GET /[^ ]* HTTP' \
  | grep -vE '^127\.0\.0\.1 |Python-urllib' \
  | grep -vE '"GET /(api|assets)/|\.(js|css|png|jpe?g|webp|svg|ico|woff2?|map|txt|json)[ ?]' \
  | wc -l
```

- Ajoutez `--until 10m` après `logs` pour le chiffre d'il y a 10 minutes, ou `--since 1h` pour la dernière heure seulement.
- Remplacez `wc -l` par `grep -oE '"GET /[^ ?/]*' | sort | uniq -c | sort -rn` pour un décompte par page.
- Ce sont des ouvertures de page, pas des personnes : chaque actualisation compte, et les robots sont inclus.

## Mot de passe d'application (App Password)

Gmail et Yahoo n'autorisent pas l'envoi d'emails avec le mot de passe habituel du compte, seulement avec un **mot de passe d'application** distinct. Les étapes pour chacun apparaissent dans le formulaire de création du groupe, sous « Comment obtenir le mot de passe pour l'envoi des emails ? ». En bref :

- **Gmail :** activez la validation en deux étapes, puis générez le mot de passe dans [Mots de passe des applications](https://support.google.com/accounts/answer/185833?hl=fr).
- **Yahoo :** Sécurité du compte → [Générer un mot de passe d'application](https://help.yahoo.com/kb/SLN15241.html).

Le mot de passe est enregistré chiffré et supprimé automatiquement une fois tous les emails envoyés.

## Tests

```bash
.venv/Scripts/python -m unittest discover -s security_tests -p "test_*.py"
```

Audits de sécurité et de robustesse (Postgres doit être démarré) :

```bash
.venv/Scripts/python security_tests/audit.py
.venv/Scripts/python security_tests/audit_robustness.py
```

## Structure du projet

```
app/                 backend Flask : routes, modèles, validations
app/advent.py        calendrier de l'Avent : quel jour est ouvert, les routes des films
app/dirty_santa.py   Dirty Santa : les routes du jeu (entrée, départ, coups, annulation)
app/dirty_engine.py  Dirty Santa : les règles, sans base de données
app/sarmale.py       Quantum Sarmale RNG, qui tire l'ordre des joueurs
app/services/        envoi des emails, tirage, effacement des données personnelles
email_worker.py      le processus qui envoie les emails de la file
advent_import.py     importe les films du calendrier dans la base de données
start.py             démarre le serveur et le processus d'envoi des emails dans Docker
frontend/            l'application React (pages, composants, thèmes, traductions)
movies/              films et affiches du calendrier (pas dans git)
security_tests/      tests unitaires et audits de sécurité
```
