🌍 [English](README.md) · [Română](README.ro.md) · [Français](README.fr.md) · [Italiano](README.it.md) · **Türkçe**

# 🎅🏻 Secret Santa

Arkadaşlar, iş arkadaşları veya aile arasında Secret Santa (Yılbaşı Hediyeleşmesi) düzenlemek için bir web uygulaması. Ayrıca Noel filmlerinden oluşan bir advent takvimi ve Dirty Santa parti oyunu içerir.

- **Organizatör** grubu oluşturur; gizli bir yönetici bağlantısı ve diğerleri için bir davet bağlantısı alır.
- **Katılımcılar** adları, e-postaları ve bir dilek listesiyle kaydolur.
- **Çekilişte** herkes, hediye alacağı kişiyi ve o kişinin dilek listesini içeren bir e-posta alır.
- **Eşleşmeleri kimse göremez, organizatör bile**; böylece o da katılabilir.

E-postalar, bir uygulama şifresi (App Password) ile doğrudan organizatörün **Gmail veya Yahoo** hesabından gönderilir.

## Özellikler

- 🔒 **Her şey gizli kalır:** eşleşmeler ve dilek listeleri yalnızca e-postayla, herkese ayrı ayrı gider.
- 🎲 **Adil çekiliş:** kimse kendini çekmez ve her geçerli kombinasyonun şansı eşittir.
- 📬 **Güvenilir e-postalar:** veritabanında saklanan bir kuyruktan arka planda gönderilir. Sunucu durursa gönderim kaldığı yerden, tekrar olmadan devam eder.
- 🧹 **Kişisel veriler silinir:** herkes e-postasını aldıktan sonra (bkz. [Kişisel veriler](#kişisel-veriler)).
- ⏳ **Yönetici bağlantısının süresi dolar:** herkes e-postasını aldıktan sonra.
- 🎬 **Advent takvimi:** 1–25 Aralık arasında her kapının arkasında bir Noel filmi, ayrıca 26'sında bir bonus kapı (bkz. [Advent takvimi](#advent-takvimi)).
- 😈 **Dirty Santa:** büyük bir ekranda ve misafirlerin telefonlarında oynanan, hediyelerin açılıp çalındığı canlı bir parti oyunu (bkz. [Dirty Santa](#dirty-santa)).
- 🎄 **İki tema:** klasik (Noel Baba, süsler) ve 🐱 kediler (Noel Baba ve elf kılığında kediler, yün yumakları).
- 🌍 **Beş dil:** İngilizce (varsayılan), Romence, Fransızca, Türkçe ve İtalyanca. Her katılımcı e-postasını kaydolduğu dilde alır.
- 📊 Kişisel veri içermeyen genel **istatistikler**.
- 📱 **Telefonda:** arayüz ekrana uyum sağlar ve "hareketi azalt" ayarına uyar.

## Teknolojiler

| Bölüm | Kullanılan |
|---|---|
| Backend | Python 3.12, Flask, SQLAlchemy, PostgreSQL 17, gunicorn |
| Frontend | React 19, TypeScript, Vite, Ant Design 6 |
| Çalıştırma | Docker ve Docker Compose |

## Geliştirme ortamı

**Docker Desktop**, **Python 3.12** ve **Node.js 22** gerekir.

**1. Yapılandırma.** `.env.example` dosyasını `.env` olarak kopyalayın ve `SECRET_KEY` ile `POSTGRES_PASSWORD` değerlerini doldurun. Dosya bunların nasıl üretileceğini açıklar.

```bash
cp .env.example .env
```

**2. Veritabanı** (Docker'da Postgres, yalnızca kendi bilgisayarınızdan erişilebilir):

```bash
docker compose up -d db
```

**3. Backend** (`localhost:5000` üzerinde):

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python run.py
```

macOS veya Linux'ta `.venv/Scripts/` yerine `.venv/bin/` kullanın.

**4. E-posta gönderen süreç**, ikinci bir terminalde. O olmadan e-postalar kuyrukta kalır:

```bash
.venv/Scripts/python email_worker.py
```

**5. Frontend** (`localhost:5173` üzerinde):

```bash
cd frontend
npm ci
npm run dev
```

### Veritabanına bağlanma (DataGrip, DBeaver…)

| Alan | Değer |
|---|---|
| Host | `127.0.0.1` |
| Port | `5432` |
| User | `santa` |
| Password | `.env` içindeki `POSTGRES_PASSWORD` |
| Database | `santa` |

Kullanıcı adı `santa`'dır, konteynerin adı değil. Programda bir URL alanı da varsa, yukarıdaki alanların yerine o geçerlidir: `jdbc:postgresql://127.0.0.1:5432/santa` yazın.

## Tamamen Docker'da çalıştırma

Frontend'i derler ve sunucuyu e-posta süreciyle birlikte, üretimdeki gibi başlatır:

```bash
docker compose -f docker-compose.yml up -d --build
```

Uygulama `http://localhost:8000` adresindedir.

## Cloudflare tüneliyle yayınlama

Uygulama, hesap gerektirmeyen ücretsiz bir Cloudflare tüneliyle internete açılabilir. Hem kendi bilgisayarınızdan hem de bir sunucudan çalışır:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml up -d --build
```

Herkese açık bağlantı (`https://….trycloudflare.com`) tünelin loglarında görünür:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml logs tunnel
```

Bilmeniz gerekenler:
- **Bağlantı yalnızca makine açıkken çalışır** ve tünel her yeniden başladığında yeni bir bağlantı alırsınız.
- **Her komutta iki dosyayı da verin** (`-f docker-compose.yml -f docker-compose.public.yml`). Yalnızca ilkiyle, `web` konteyneri tünel ayarları olmadan başlar ve Docker tüneli "orphan container" olarak bildirir. **Bu durumda asla `--remove-orphans` kullanmayın**: tüneli durdurur.

## Sunucuyu güncelleme

Her sürümün bir numarası vardır (`1.0.0`, `1.0.1`, `1.1.0`…). Aynı numara imaj adında (`secret-santa-web:1.0.0`), git etiketinde (`v1.0.0`), sunucudaki `.env` dosyasında (`APP_VERSION=1.0.0`) ve sitede `/health` adresinde görünür. Sunucuya yalnızca hazır imaj gider; orada hiçbir şey derlenmez.

**1. Kendi bilgisayarınızda**, her şey commit edilmişken:

```bash
deploy/release.sh 1.0.0
```

Testleri çalıştırır, imajı derler, git etiketini ekler ve `~/Downloads/santa-1.0.0/` klasörünü hazırlar (imaj arşivi, compose dosyaları, dağıtım betiği).

**2. Klasörün tamamını** sunucudaki ev klasörünüze yükleyin (`~/santa-1.0.0/`), SSH penceresindeki yükleme düğmesiyle ya da `scp -r` ile.

**3. Sunucuda**, uygulama klasöründe (`.env` dosyasının olduğu yerde):

```bash
bash ~/santa-1.0.0/deploy-santa.sh
```

Veritabanını `~/santa-backups/` içine yedekler, imajı yükler, `.env` dosyasına `APP_VERSION` yazar, yeni sürümü `--no-build` ile başlatır, çalıştığını ve verilerin değişmediğini kontrol eder, ardından diğer sürümlerin imajlarını siler. Veritabanı birimine asla dokunulmaz. İlk seferde `--fresh`, klasördeki tüm eski dosyaları (`.env` hariç) ayrıca `~/santa-old-<tarih>/` içine taşır. Önceki bir sürüme dönmek için betiği o sürümün klasöründen çalıştırın.

Yeni filmler: `tar czf movies.tar.gz movies`, yükleyin, sonra sunucuda:

```bash
tar xzf ~/movies.tar.gz -C ~
docker compose -f docker-compose.yml -f docker-compose.public.yml run --rm \
  -v "$HOME/movies:/movies:ro" web python advent_import.py /movies
```

**4. Her şey çalıştıktan sonra** `~/santa-backups/` içindeki yedekleri ve yüklenen dosyaları silin. Yedekler, az önce silinen kişisel verileri hâlâ içerir.

```bash
rm -r ~/santa-backups ~/santa-old-* ~/movies.tar.gz ~/movies
```

## Advent takvimi

`/advent` sayfası (menüde 🎬), 1–25 Aralık arasındaki her gün için bir tane olmak üzere 25 kapı gösterir; her kapının arkasında bir Noel filmi vardır.

- **Geçmiş günler** açıktır; **bugünün kapısı** bir tıklamayla açılır (animasyon ve konfeti); **gelecek günler** kilitlidir 🔒.
- **1 Aralık'tan önce** her şey kilitlidir ve bir geri sayım görünür; **26 Aralık'tan sonra** her şey açıktır.
- **Bonus kapı:** 25 Aralık'ta bir 🎁 kapısı belirir ve 26'sında açılır.
- **Tarihe sunucu karar verir**, Romanya saatine göre (`Europe/Bucharest`; `.env` içinde `ADVENT_TIMEZONE` ile değiştirilebilir). Gelecek günlerin filmleri tarayıcıya hiç ulaşmaz, bu yüzden bilgisayarın saatini değiştirmek hiçbir şeyi açmaz.
- **İki görünüm:** 🚪 Takvim (gerçek bir takvimdeki gibi karışık sırada kapılar) ve 🎬 Günün filmi.

### Filmleri değiştirme

Filmler, **git'te olmayan** `movies/` klasöründedir. Bir kopyasını saklayın: listenin ve orijinal afişlerin tek kopyası odur.

- `movies/christmas_movies.json`: her gün için bir tane olmak üzere 26 kayıt (`day` 1–26).
- `cover` alanının gösterdiği afişler.

Her kayıt:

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

`day`, `title` ve `cover` zorunludur; bağlantılar `https` olmalıdır. Veritabanına aktarma (veya güncelleme):

```bash
.venv/Scripts/python advent_import.py movies/ --dry-run   # yalnızca kontrol eder
.venv/Scripts/python advent_import.py movies/
```

Afişler WebP'ye dönüştürülür (en fazla 400×600) ve **veritabanında saklanır**. Aktarımdan sonra uygulamanın `movies/` klasörüne ihtiyacı kalmaz: onu sunucudan silebilirsiniz, afişler görünmeye devam eder.

## Dirty Santa

`/dirty-santa` sayfası (menüde 😈) canlı bir parti oyunudur: herkes aynı odadadır, hediyeler açılır ve çalınır, uygulama da kaydını tutar.

- **Büyük ekran** (televizyon, projektör veya dizüstü bilgisayar) oyunu oluşturur ve her şeyi animasyonlarla gösterir. Oyuncu değildir: oynamak isteyen telefonundan katılır.
- **Oyuncular** QR kod, bağlantı veya 6 karakterlik kodla katılır ve yalnızca bir ad ya da takma ad yazar. Hesap yok, e-posta yok.
- **Telefonu yok mu?** Organizatör kişiyi doğrudan büyük ekrandan ekler ve sırası geldiğinde onun yerine oynar.
- **Hediyelerin adı yoktur:** açılma sırasına göre bir numara alırlar (#1, #2…). İnsanlar ne olduğunu odada görür; uygulama her hediyenin kimde olduğunu ve kaç kez çalındığını hatırlar.
- **Cihaz oyunu hatırlar:** sayfa yenilenince telefon kaldığı yere döner. Başladıktan sonra kimse yeni katılamaz, bitince de telefon başka bir oyuna katılabilir.
- **Kendiliğinden silinir:** biten oyunlar 24 saat sonra, terk edilenler 48 saat hareketsizlikten sonra.

### Kurallar

1. Oyuncu sırası başlangıçta sunucuda Quantum Sarmale RNG ile belirlenir (aşağıya bakın).
2. Sırası gelen oyuncu yeni bir hediye açar ya da açılmış bir hediyeyi çalar.
3. Soyulan kişi hemen oynar ama **az önce elinden alınan hediyeyi geri alamaz**. Daha sonra yeniden soyulursa, o hediye dahil istediği hediyeyi alabilir.
4. Çalma zinciri biri yeni bir hediye açınca biter. Ardından sıradaki oyuncu oynar.
5. **Hediye başı sınır** (1–5, varsayılan 3): bu kadar çalındıktan sonra hediye, kimdeyse onda kilitlenir 🔒.
6. **Kişi başı sınır** (1–5, varsayılan 3): bu kadar kez soyulan kişi korunur 🛡️ ve ondan artık hediye çalınamaz.
7. **Son şans** (isteğe bağlı): herkesin bir hediyesi olunca ilk oyuncu, korunmayan birinin kilitli olmayan hediyesiyle takas yapabilir ya da kendi hediyesini tutabilir. Kendi hediyesi kilitliyse ya da kendisi korunuyorsa 🛡️, hediyesi sabittir ve bu tur atlanır.
8. Sonunda ödüller gelir: en büyük hırsız, en çok istenen hediye ve gecenin şanssızı.

Organizatör son hamleyi geri alabilir (↩️) ve telefonunu değiştiren bir oyuncuyu yeniden bağlayabilir. Sunucu her hamleyi denetler; telefonlar yalnızca gösterir ve gönderir.

### Quantum Sarmale RNG

<p align="center"><img src="frontend/src/assets/sarma.svg" alt="Sarma" width="180"></p>

Oyuncu sırası **Quantum Sarmale RNG** (`app/sarmale.py`) ile belirlenir: kaos teorisinden, bit işlemlerinden ve Romen mutfağından (sarmale, lahana sarmasıdır) esinlenen, icat edilmiş bir sözde rastgele sayı üreteci. İç durumu 128 bittir ve 64 bitlik iki yarıdan oluşur: `varza` (lahana) ve `carne` (et).

**Bir sayıyı nasıl üretir?** Tüm işlemler 64 bit üzerindedir; taşan kısım atılır.

| Adım | Ne yapar |
|---|---|
| 1. İç harç | Yalnızca bir kez, başlangıçta: `varza = seed ^ 0x9E3779B97F4A7C15`, `carne = seed ^ 0xBF58476D1CE4E5B9`. |
| 2. Sarma | `varza ^= rotire(carne, 17)`: etin bitleri 17 basamak döndürülüp XOR ile lahanaya karıştırılır. |
| 3. Kuantum kaynatma | `carne += varza * 0x94D049BB133111EB`, `carne ^= carne >> 29`: çarpma ve kaydırma karışımı doğrusal olmaktan çıkarır. |
| 4. Sarmanın çöküşü | `varza = rotire(varza, 31) ^ carne`; → `varza ^ rotire(carne, 23)`: lahana ve etten bir sayı çıkar. |
| 5. Isıtma | Durum bir sonraki sayı için saklanır. |

`rotire(x, k)` (döndürme), `x`'in bitlerini `k` basamak sola kaydırır; soldan taşan bitler sağdan geri girer.

**Sayılar nasıl sıraya dönüşür?** **Fisher–Yates** karıştırmasıyla: sondan ikinciye kadar her konum için kalan oyunculardan biri rastgele seçilip oraya konur. Her oyuncu tek bir konuma düşer ve sayılar düzgün dağıldığı sürece n! olası sıralamanın her birinin şansı eşittir.

```python
def shuffle(self, items):
    for i in range(len(items) - 1, 0, -1):
        j = self.randbelow(i + 1)          # 0 ile i arasında bir sayı
        items[i], items[j] = items[j], items[i]
```

**Orijinal C++ sürümünden farkı.** Sabitler ve adımlar aynıdır, iki düzeltme vardır:

- **Tohum** saatten değil, sistemin güvenli üreteci `secrets.randbits(64)`'ten gelir. Saat kullanılsaydı, oyunun ne zaman başladığını bilen biri sırayı yeniden oluşturabilirdi.
- **Kayırma yok:** orijinal `next() % n` kullanır; 2⁶⁴ `n`'ye tam bölünmediği için bu, küçük sayıları biraz kayırır. Burada `randbelow(n)` aralığın "kuyruğundaki" sayıları atıp yeniden çeker (reddetme örneklemesi), böylece her değerin şansı tam olarak eşittir.

**Çalıştığını nereden biliyoruz?** `security_tests/test_dirty_santa.py` içindeki testler üç şeyi denetler:
- aynı tohumla üreteç, orijinal C++ programıyla tamamen aynı sayıları verir;
- karıştırma tüm oyuncuları korur;
- 3 oyunculu 60.000 çekilişte 6 sıralamanın her biri yaklaşık 10.000 kez çıkar.

**Sınırlar.** Kanıtlanmış istatistiksel özellikleri olmayan deneysel bir üreteçtir ve fiziksel anlamda kuantum değildir. Kriptografi için uygun değildir: oyunun tokenları sarmale değil, `secrets` kullanır. Bir partide sırayı belirlemek için mükemmeldir.

> In randomness we trust, in sarmale we believe.

## Kişisel veriler

Kişisel veriler yalnızca gerektiği sürece saklanır:

- **Son e-posta başarıyla gönderildikten hemen sonra** grup anonimleştirilir: katılımcıların adları, e-postaları, dilek listeleri ve eşleşmeleri, organizatörün e-posta ayarları ve şifresi ile grubun adı ("Secret Santa" olur).
- **Bir e-posta başarısız ya da belirsizken hiçbir şey silinmez**, böylece organizatör yeniden gönderebilir.
- **1 Şubat güvenlik ağı:** önceki bir sezona ait her grup, durumu ne olursa olsun anonimleştirilir (örneğin e-postasız bir grup ya da hiç gitmemiş bir e-postası olan grup).
- Temizlik, sunucu başlarken ve e-posta sürecinde her 15 dakikada bir çalışır.
- Anonimleştirilmiş bir grup kapanır: yönetici bağlantısı "süresi doldu" yanıtı verir ve kayıtlar reddedilir.
- **Genel istatistikler doğru kalır:** satırlar durur, yalnızca kişisel veriler olmadan.

Temizlikten önce alınan veritabanı yedekleri (`pg_dump`) verileri hâlâ içerir ve elle silinmelidir.

Sunucuda kişisel bir şey kalmadığını kontrol edin:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml exec -T db psql -U santa -d santa -c "
SELECT g.id, g.name, g.personal_data_erased_at AS silinme_tarihi, count(p.id) AS katilimci,
       count(p.name) + count(p.email) + count(p.wishlist) + count(p.assigned_to_id) AS kalan_veri
FROM santa_groups g LEFT JOIN participants p ON p.group_id = g.id
GROUP BY g.id ORDER BY g.id;"
```

Anonimleştirilmiş bir grubun `silinme_tarihi` alanında bir tarih vardır ve `kalan_veri = 0` olur.

## Sayfa görüntülemeleri

Uygulama bir ziyaret sayacı tutmaz. Tek kaynak gunicorn'un istek logudur ve bu log **`web` konteyneri her yeniden oluşturulduğunda kaybolur** (yani her güncellemede). Son başlatmadan bu yana açılan sayfalar; Docker'ın otomatik sağlık kontrolü (her 30 saniyede bir), API çağrıları ve statik dosyalar hariç:

```bash
docker compose -f docker-compose.yml -f docker-compose.public.yml logs --no-log-prefix web \
  | grep -E '"GET /[^ ]* HTTP' \
  | grep -vE '^127\.0\.0\.1 |Python-urllib' \
  | grep -vE '"GET /(api|assets)/|\.(js|css|png|jpe?g|webp|svg|ico|woff2?|map|txt|json)[ ?]' \
  | wc -l
```

- 10 dakika önceki sayı için `logs` sözcüğünden sonra `--until 10m`, yalnızca son bir saat için `--since 1h` ekleyin.
- Sayfa başına sayım için `wc -l` yerine `grep -oE '"GET /[^ ?/]*' | sort | uniq -c | sort -rn` yazın.
- Bunlar kişi değil, sayfa açılışlarıdır: her yenileme sayılır ve botlar da dahildir.

## Uygulama şifresi (App Password)

Gmail ve Yahoo, hesabın normal şifresiyle e-posta gönderilmesine izin vermez; yalnızca ayrı bir **uygulama şifresiyle** gönderilebilir. Her biri için adımlar, grup oluşturma formunda "E-posta göndermek için şifreyi nasıl alırım?" altında görünür. Kısaca:

- **Gmail:** iki adımlı doğrulamayı açın, ardından şifreyi [Uygulama şifreleri](https://support.google.com/accounts/answer/185833?hl=tr) sayfasında oluşturun.
- **Yahoo:** Hesap Güvenliği → [Uygulama şifresi oluştur](https://help.yahoo.com/kb/SLN15241.html).

Şifre şifrelenmiş olarak saklanır ve tüm e-postalar gönderildikten sonra otomatik olarak silinir.

## Testler

```bash
.venv/Scripts/python -m unittest discover -s security_tests -p "test_*.py"
```

Güvenlik ve dayanıklılık denetimleri (Postgres'in çalışıyor olması gerekir):

```bash
.venv/Scripts/python security_tests/audit.py
.venv/Scripts/python security_tests/audit_robustness.py
```

## Proje yapısı

```
app/                 Flask backend: rotalar, modeller, doğrulamalar
app/advent.py        advent takvimi: hangi günün açık olduğu, film rotaları
app/dirty_santa.py   Dirty Santa: oyun rotaları (katılma, başlatma, hamleler, geri alma)
app/dirty_engine.py  Dirty Santa: veritabanı olmadan kurallar
app/sarmale.py       oyuncu sırasını belirleyen Quantum Sarmale RNG
app/services/        e-posta gönderimi, çekiliş, kişisel verilerin silinmesi
email_worker.py      kuyruktaki e-postaları gönderen süreç
advent_import.py     takvim filmlerini veritabanına aktarır
start.py             sunucuyu ve e-posta sürecini Docker'da başlatır
frontend/            React uygulaması (sayfalar, bileşenler, temalar, çeviriler)
movies/              takvimin filmleri ve afişleri (git'te değil)
security_tests/      birim testleri ve güvenlik denetimleri
```
