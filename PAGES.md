# Publishing 7earth on GitHub Pages

The site is static: `python -m app.build` makes every page as an HTML file, and GitHub Pages serves them.
No server runs; the domain is 7earth.xyz.

7earth is a project site: its Pages belong to the repository <https://github.com/SzieberthAdam/7earth>, not to the profile site of the account (that would be a repository named `SzieberthAdam.github.io`).
The custom domain is set on this repository, so 7earth.xyz serves this repository's site and nothing else.

## What is already set up

- The repository is public, because on the free plan Pages works only from public repositories.
- `.github/workflows/pages.yml` runs the tests, builds the site and publishes it after every push to `main`.
  It can also be started by hand: Actions → Pages → Run workflow.
- The repository's Pages settings (Settings → Pages): Source is GitHub Actions, Custom domain is 7earth.xyz.
- The build also writes a `CNAME` file with `7earth.xyz` and a `.nojekyll` file, so GitHub does not run the files through Jekyll.

Until the domain points to GitHub, the site is not reachable: <https://szieberthadam.github.io/7earth/> already redirects to 7earth.xyz.

## What is left to do

### 1. The domain

Register 7earth.xyz with a registrar, if it is not yours yet.

### 2. DNS records at the registrar

The root of the domain (`7earth.xyz`, often written `@` at the registrar) needs these records:

| Type | Name | Value |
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

These are the addresses of the GitHub Pages servers, the same for every Pages site.
The `www` record points to `szieberthadam.github.io` because that is the host name GitHub gives to all Pages sites of the account, project sites included.
It does not turn 7earth into the profile site: GitHub picks the site by the domain, and 7earth.xyz is claimed by this repository.
With it, www.7earth.xyz works too, and GitHub redirects it to 7earth.xyz.

Delete any other A, AAAA or CNAME records the registrar put on the root or on `www` (a parking page, for example).

A name can have either a CNAME record or A/AAAA records, never both.
If the registrar says it "cannot set CNAME Record and A Record together", one of two things is wrong:

- the CNAME was entered for the root (`@`) instead of `www`: the root takes only the A and AAAA records;
- `www` still has an A record of its own (often the parking page's): delete it, then add the CNAME.

If the registrar still refuses, leave out the CNAME and give `www` the same four A records as the root.
The site works without `www` at all; only www.7earth.xyz would not.

### 3. HTTPS

Once the DNS records are in place, GitHub asks for a certificate by itself; this takes from a few minutes to a few hours.
When it is ready, turn on Enforce HTTPS in the repository's Settings → Pages.
If the checkbox is greyed out, the certificate is not ready yet.

### 4. Check

```bash
nslookup 7earth.xyz
```

The answer should list the four 185.199.x.153 addresses.
Then both <https://7earth.xyz/> and <https://7earth.xyz/legacy/> should load.

### Optional: verifying the domain

GitHub can also verify that the domain is yours, so that no one else can claim it for a Pages site of their own, for example while it is not attached to this repository.
Domain verification is done at the account level, because domains are owned by an account, but it only proves ownership: it does not attach the domain to the profile site or change which repository serves it.

1. Account settings → Pages → Add a domain → `7earth.xyz`.
2. GitHub gives a TXT record, such as `_github-pages-challenge-SzieberthAdam.7earth.xyz` with a code.
3. Add the TXT record at the registrar, then press Verify.

## Everyday use

After writing an article or updating the palette data:

```bash
python tools/import_cvdpal.py
python -m unittest
git add -A
git commit -m "..."
git push
```

The first line is needed only when the data of the cvd-palette project has changed.
A minute or two after the push the new version is online; the Actions tab shows whether it worked.

For a local preview while writing:

```bash
python -m app --dev --port 8137
```

This needs aiohttp (`pip install -r requirements.txt`); the build and the GitHub workflow do not.

## How the static site differs from a server

- Text browsers get the modern page at the ordinary address, not the legacy one, because a static host cannot choose by the browser.
  The modern HTML reads well in text browsers too, and the legacy form is linked from the top left of the front page.
- The dark or light mode of the modern pages is kept in the browser (`localStorage`); there are no cookies.
- The light issue of the legacy pages has its own addresses: `/legacy/light/…`.
