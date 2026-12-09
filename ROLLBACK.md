# ROLLBACK — Cardiac Rhythm Management (CRM) guide

Current known-good live state is tagged **`stable`** (also `stable-2026-10-14`). List tags: `git tag -l`.

```bash
cd /workspace/crm-compare-site
git checkout stable -- index.html data favicon.svg sw.js manifest.webmanifest   # or any vX.Y tag
sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js           # new cache name so phones refresh
git add -A && git commit -qm "Rollback to stable" && git push -q
```
Without the box: on GitHub, open the repo → Tags → `stable` → browse files; or `git revert` the bad commit from any clone. Older per-version one-liners: `/workspace/crm-specs/app/ROLLBACK.md`.

Verify: open https://cardiocrossreference.com (refresh once), check the version/pass label in the header.

---

## Latest release: v1.8.37 (LIVE 2026-12-08, Jeff "push live"; Pass 126 gap fill: +259 cells, Abbott blanket review retired) → rollback target v1.8.36 = `0d6ff1a`

What changed: 259 blank feature cells filled (Medtronic 20, Boston Scientific 8, Abbott 231), data/core.json + index.html + sw.js + preview rebuilt; PWA cache id `crm-root-v1.8.37-7aba6b26`. Tag `v1.8.37` = `847d4d3`. No UI change.

```bash
cd /workspace/crm-compare-site
git checkout 0d6ff1a -- index.html data sw.js preview
sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js   # (or the C="crm-root-..." form) new cache name so phones refresh
git add -A && git commit -qm "Rollback to v1.8.36 (0d6ff1a)" && git push -q
```
Also restore `/workspace/crm-specs/app/VERSION` to v1.8.36 and the `*.pre-pass126.csv` backups (crm-features-verified, crm-all-verified, crm-longevity-scenarios) before the next build. Rules/scripts/pipeline files are not public and need no rollback.

---

## Previous release: v1.8.36 (hides internal files from the public site; UI/data unchanged) → previous v1.8.35 (ad46f8a)

What changed: new `.assetsignore` (Cloudflare Workers static assets skips those files, they stay in git), `.gitignore` gets `__pycache__/` and `*.pyc`, version bumped to v1.8.36 (PWA cache id `crm-root-v1.8.36-90a397c2`, built date 2026-12-08). Data rows identical to v1.8.35 (only `meta.built` changed).

```bash
cd /workspace/crm-compare-site
git checkout ad46f8a -- index.html data sw.js preview .assetsignore .gitignore ROLLBACK.md HANDOFF.md 2>/dev/null || git checkout ad46f8a -- index.html data sw.js preview
git rm -q --cached .assetsignore 2>/dev/null; rm -f .assetsignore     # ONLY if you really want the internal files public again (not recommended)
sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js
git add -A && git commit -qm "Rollback to v1.8.35 (ad46f8a)" && git push -q
```
Safer partial rollback (keep the files hidden, only revert the UI/version): `git checkout ad46f8a -- index.html data sw.js preview`, keep `.assetsignore`, then bump the sw.js cache name as above. To undo only the hiding: delete `.assetsignore` (HANDOFF.md etc. become public again on the next deploy). Verify: https://cardiocrossreference.com/HANDOFF.md must return 404; the footer shows the version.
Also restore `/workspace/crm-specs/app/VERSION` to the target version before the next build (`/workspace/crm-specs/app/build_app.py --out root` reads it).

---

## Previous release: v1.8.35 (Privacy Policy wording softened, UI only) → previous v1.8.34 (c43deb4)

```bash
cd /workspace/crm-compare-site
git checkout c43deb4 -- index.html data sw.js preview manifest.webmanifest HANDOFF.md ROLLBACK.md
sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js
git add -A && git commit -qm "Rollback to v1.8.34 (c43deb4)" && git push -q
```
Also restore the templates `/workspace/crm-specs/app/template_v12.html` and `template_img.html` from the v1.8.34 state (`git show c43deb4` has the built copies; or replace the XG-SHARED block with `/workspace/xguide-layout/shared/xg_shared.pre-softprivacy.html` via reinject.py) and set `app/VERSION` back to v1.8.34.

---

## Latest release: v1.8.34 (UI only, data pass 125 unchanged) → previous v1.8.33 (d3978a1)

```bash
cd /workspace/crm-compare-site
git checkout d3978a1 -- index.html data sw.js preview manifest.webmanifest HANDOFF.md ROLLBACK.md
sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js
git add -A && git commit -qm "Rollback to v1.8.33 (d3978a1)" && git push -q
```
Also restore the templates so a later rebuild does not re-apply the change: `cp /workspace/crm-specs/app/template_v12.pre-xg.html /workspace/crm-specs/app/template_v12.html`, `cp /workspace/crm-specs/app/template_img.pre-xg.html /workspace/crm-specs/app/template_img.html`, and set `app/VERSION` back to v1.8.33.
v1.8.34 = cross-guide full-width Table layout, legal footer, Terms/Privacy modals, View dropdown hidden (`FEATURES.altViews=false`). No data change.

---

## Latest release: v1.8.33 (UI only, data pass 125 unchanged) → previous v1.8.32 (3063435)

```bash
cd /workspace/crm-compare-site
git checkout 3063435 -- index.html data sw.js preview manifest.webmanifest HANDOFF.md ROLLBACK.md
sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js
git add -A && git commit -qm "Rollback to v1.8.32 (3063435)" && git push -q
```
Also restore the templates so a later rebuild does not re-apply the flag: `cp` the pre-change backups `/workspace/crm-specs/app/template_v12.pre-exportflag.html` → `app/template_v12.html` and `/workspace/crm-specs/app/template_img.pre-exportflag.html` → `app/template_img.html`, and set `app/VERSION` back to v1.8.32.
v1.8.33 hid the "Export slides" button behind `FEATURES.exportSlides=false` (Jeff 2026-12-07). No data change.

---

## Latest release: v1.8.32 (Data pass 125) → previous v1.8.31 (4976db1)

```bash
cd /workspace/crm-compare-site
git checkout 4976db1 -- index.html data sw.js preview manifest.webmanifest HANDOFF.md ROLLBACK.md
sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js
git add -A && git commit -qm "Rollback to v1.8.31 (4976db1)" && git push -q
```
Pass 125 applied the all-vendor OUS-source rule (14 reverts, 20 US re-cites). Re-promote with `git checkout v1.8.32 -- index.html data sw.js preview manifest.webmanifest`.

---

## Latest release: v1.8.31 (Data pass 124) → previous v1.8.30 (da6de3c)

```bash
cd /workspace/crm-compare-site
git checkout da6de3c -- index.html data sw.js preview manifest.webmanifest HANDOFF.md ROLLBACK.md
sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js
git add -A && git commit -qm "Rollback to v1.8.30 (da6de3c)" && git push -q
```
Pass 124 changed data only (79 NULL feature cells, all Medtronic); re-promote with `git checkout v1.8.31 -- index.html data sw.js preview manifest.webmanifest`.

---

## Earlier version-by-version notes

# Rollback v1.4 → v1.3 (current)

One-liner (run in /workspace/crm-compare-site):

```bash
git checkout 45d87ef -- index.html data favicon.svg sw.js && sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js && git add -A index.html data favicon.svg sw.js && git commit -qm "Rollback to v1.3 (45d87ef)" && git push -q
```

- `v1.3` = 45d87ef. The cache gets a new name (`crm-root-rb-…`), so browsers refresh.
- Re-promote: `git checkout v1.4 -- index.html data favicon.svg sw.js && git commit -qm "Re-promote v1.4" && git push -q`

---

# Rollback v1.3 → v1.2.1

One-liner (run in /workspace/crm-compare-site). Restores the live v1.2.1 build at commit 1c3406b, which includes its cache bump; the `v1.2.1` tag itself points at 5913e70:

```bash
git checkout 1c3406b -- index.html data favicon.svg sw.js && sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js && git add -A index.html data favicon.svg sw.js && git commit -qm "Rollback to v1.2.1 (1c3406b)" && git push -q
```

- Re-promote: `git checkout v1.3 -- index.html data favicon.svg sw.js && git commit -qm "Re-promote v1.3" && git push -q`

---

# Rollback v1.2.1 → v1.2

One-liner (run in /workspace/crm-compare-site):

```bash
git checkout v1.2 -- index.html data favicon.svg sw.js && sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js && git add -A index.html data favicon.svg sw.js && git commit -qm "Rollback to v1.2" && git push -q
```

- The cache gets a new name (`crm-root-rb-…`), so browsers replace their worker and delete the old cache.
- Re-promote: `git checkout v1.2.1 -- index.html data favicon.svg sw.js && git commit -qm "Re-promote v1.2.1" && git push -q`

---

# Rollback v1.2 → v1.1.1

One-liner (run in /workspace/crm-compare-site):

```bash
git checkout v1.1.1 -- index.html data favicon.svg sw.js && git rm -q --cached data/nomen.json 2>/dev/null; rm -f data/nomen.json; sed -i "s/const P='crm-root-',C=P+'/const P='crm-root-',C=P+'rb-/" sw.js && git add -A index.html data favicon.svg sw.js && git commit -qm "Rollback to v1.1.1" && git push -q
```

- Restores v1.1.1's `index.html`, `data/`, `favicon.svg` and `sw.js` and removes `data/nomen.json`.
- The `sed` gives the cache a new name (`crm-root-rb-…`), so browsers holding v1.2 replace their worker and delete the old `crm-root-*` cache. The worker is network-first anyway.
- `/preview/` is left alone.
- Re-promote afterwards: `git checkout v1.2 -- index.html data favicon.svg sw.js && git commit -qm "Re-promote v1.2" && git push -q`

---

# Rollback (live site → v1.0-stable), from any v1.x

One-liner (run in /workspace/crm-compare-site):

```bash
git checkout v1.0-stable -- index.html && git rm -rq --cached data favicon.svg sw.js && rm -rf data favicon.svg sw.js && printf "self.addEventListener('install',()=>self.skipWaiting());self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('crm-root-')).map(x=>caches.delete(x)))).then(()=>self.registration.unregister())));\n" > sw.js && git add index.html sw.js && git commit -qm "Rollback to v1.0-stable" && git push -q
```

- Restores the v1.0 single-file `index.html` (tag `v1.0-stable` = 93d6da6) and removes v1.1's `data/` and `favicon.svg`.
- Replaces `sw.js` with a self-destroying worker: browsers that visited v1.1 fetch it, delete the `crm-root-*` caches and unregister. v1.1's worker is network-first anyway, so v1.0 would show up online even without this.
- `/preview/` is left alone.
- To go back to v1.1 afterwards: `git checkout v1.1 -- index.html data favicon.svg sw.js && git commit -qm "Re-promote v1.1" && git push -q`
- Rebuild from source instead: `python3 /workspace/crm-specs/app/build_app.py --out root` (v1.1) or `--out preview` (staging).
