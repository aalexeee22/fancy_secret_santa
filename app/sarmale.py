"""Quantum Sarmale RNG 🥬: generatorul care trage ordinea jucătorilor la Dirty Santa.

E un generator pseudoaleatoriu inventat, inspirat de teoria haosului, de
operațiile pe biți și de bucătăria românească. Are o stare internă de 128 de biți,
în două jumătăți de câte 64: `varza` și `carne`. Fiecare număr nou trece prin
cinci etape:

1. Umplutura: starea pornește dintr-un seed amestecat cu două constante.
2. Împachetarea: `varza` primește biții din `carne`, rotiți (XOR + rotație).
3. Fierberea cuantică: o înmulțire pe 64 de biți și o deplasare fac amestecul neliniar.
4. Colapsul sarmalei: din cele două jumătăți iese numărul.
5. Reîncălzirea: starea rămâne pentru numărul următor.

Ordinea jucătorilor se trage cu amestecul Fisher–Yates: fiecare jucător apare o
singură dată, iar fiecare ordine posibilă are aceeași șansă, cât timp numerele
generate sunt uniforme.

Față de varianta originală (C++), aici:
- seed-ul vine din `secrets` (generatorul sigur al sistemului), nu din ceas, ca
  ordinea să nu poată fi ghicită de cineva care știe ora la care a pornit jocul;
- `randbelow` aruncă numerele din „coada” intervalului (eșantionare cu respingere),
  în loc de un simplu `next() % n`, care ar favoriza puțin numerele mici.

Nu e un generator cu proprietăți statistice demonstrate și nu e cuantic în sens
fizic. E potrivit pentru o petrecere, nu pentru criptografie.
In randomness we trust, in sarmale we believe.
"""
import secrets

_MASK = (1 << 64) - 1


def _rotire(x, k):
    """Rotește la stânga cei 64 de biți ai lui x cu k poziții."""
    return ((x << k) | (x >> (64 - k))) & _MASK


class QuantumSarmale:
    def __init__(self, seed=None):
        if seed is None:
            seed = secrets.randbits(64)
        seed &= _MASK
        # 1. Umplutura
        self.varza = seed ^ 0x9E3779B97F4A7C15
        self.carne = seed ^ 0xBF58476D1CE4E5B9

    def next(self):
        """Un număr nou pe 64 de biți."""
        # 2. Împachetarea sarmalei
        self.varza ^= _rotire(self.carne, 17)
        # 3. Fierberea cuantică
        self.carne = (self.carne + self.varza * 0x94D049BB133111EB) & _MASK
        self.carne ^= self.carne >> 29
        # Amestecarea umpluturii
        self.varza = _rotire(self.varza, 31) ^ self.carne
        # 4. Colapsul sarmalei (5. Reîncălzirea: starea rămâne în obiect)
        return self.varza ^ _rotire(self.carne, 23)

    def randbelow(self, n):
        """Un număr uniform între 0 și n - 1."""
        if n <= 0:
            raise ValueError('n trebuie să fie pozitiv')
        # Cel mai mare multiplu de n care încape în 64 de biți: ce trece de el se aruncă.
        limit = ((1 << 64) // n) * n
        while True:
            value = self.next()
            if value < limit:
                return value % n

    def random(self, low, high):
        """Un număr uniform între low și high, inclusiv."""
        return low + self.randbelow(high - low + 1)

    def shuffle(self, items):
        """Amestecă lista pe loc (Fisher–Yates)."""
        for i in range(len(items) - 1, 0, -1):
            j = self.randbelow(i + 1)
            items[i], items[j] = items[j], items[i]
