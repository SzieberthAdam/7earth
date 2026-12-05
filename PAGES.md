# A 7earth közzététele GitHub Pagesen

Az oldal statikus: a `python -m app.build` minden oldalt HTML-fájlként állít elő, ezeket a GitHub Pages szolgálja ki.
Szerver nem fut, a domain 7earth.xyz.

## Ami már be van állítva

- A repó: <https://github.com/SzieberthAdam/7earth> (nyilvános, mert az ingyenes csomagban a Pages csak nyilvános repóból működik).
- A `.github/workflows/pages.yml` minden `main`-re küldött push után lefuttatja a teszteket, felépíti az oldalt, és közzéteszi.
  Kézzel is indítható: Actions → Pages → Run workflow.
- A repó Pages-beállítása: Source = GitHub Actions, Custom domain = 7earth.xyz.
- A build a `CNAME` fájlt is megírja `7earth.xyz` tartalommal, és egy `.nojekyll` fájlt is, hogy a GitHub ne futtassa át Jekyllen.

## Amit neked kell elvégezned

### 1. A domain

A 7earth.xyz domaint egy regisztrátornál kell megvenni, ha még nincs meg.

### 2. A domain igazolása a GitHub-fiókban (ajánlott)

Ez megakadályozza, hogy más is a domainedre állíthassa a saját Pages-oldalát.

1. GitHub → Settings (a profilé, nem a repóé) → Pages → Add a domain → `7earth.xyz`.
2. A GitHub egy TXT rekordot ad meg, például `_github-pages-challenge-SzieberthAdam.7earth.xyz` névvel és egy kóddal.
3. Ezt a TXT rekordot vedd fel a regisztrátor DNS-beállításaiban, majd kattints a Verify gombra.

### 3. DNS-rekordok a regisztrátornál

A domain gyökeréhez (`7earth.xyz`, a regisztrátornál gyakran `@`) ezek kellenek:

| Típus | Név | Érték |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| AAAA | @ | 2606:50c0:8000::153 |
| AAAA | @ | 2606:50c0:8001::153 |
| AAAA | @ | 2606:50c0:8002::153 |
| AAAA | @ | 2606:50c0:8003::153 |
| CNAME | www | szieberthadam.github.io. |

A `www` rekorddal a www.7earth.xyz is működik, a GitHub automatikusan átirányítja a 7earth.xyz címre.
Ha a regisztrátor alapból tett be más A, AAAA vagy CNAME rekordot a gyökérre vagy a www-re (parkoló oldal), azokat töröld.

### 4. HTTPS

A DNS beállítása után a GitHub magától kér tanúsítványt; ez néhány perctől néhány óráig tart.
Ha elkészült, a repó Settings → Pages oldalán kapcsold be az Enforce HTTPS beállítást.
Ha a jelölőnégyzet szürke, a tanúsítvány még nincs kész: később nézz vissza.

### 5. Ellenőrzés

```bash
nslookup 7earth.xyz
```

A válaszban a négy 185.199.x.153 címnek kell szerepelnie.
Ezután a <https://7earth.xyz/> és a <https://7earth.xyz/legacy/> címnek is be kell töltődnie.

## Napi használat

Egy cikk megírása vagy a palettaadatok frissítése után:

```bash
python tools/import_cvdpal.py
python -m unittest
git add -A
git commit -m "..."
git push
```

Az első sor csak akkor kell, ha a cvd-palette projekt adatai változtak.
A push után egy-két perc, és az új változat kint van; az Actions fülön látszik, hogy sikerült-e.

Írás közben a helyi előnézet:

```bash
python -m app --dev --port 8137
```

Ehhez kell az aiohttp (`pip install -r requirements.txt`), a buildhez és a GitHub Actionshöz nem.

## Amiben a statikus oldal más, mint a szerveres volt

- A szöveges böngészők a szokásos címen a modern oldalt kapják, nem a legacy változatot, mert statikus tárhelyen nem lehet a böngésző szerint választani.
  A modern HTML szöveges böngészőben is olvasható, és a főoldal bal felső sarkából elérhető a legacy változat.
- A modern oldalak sötét vagy világos módja a böngészőben tárolódik (`localStorage`), sütit nem használunk.
- A legacy oldalak világos változata külön címen van: `/legacy/light/…`.
