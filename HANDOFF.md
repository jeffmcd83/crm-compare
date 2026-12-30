# HANDOFF — Cardiac Rhythm Management (CRM) guide
Live: https://cardiocrossreference.com  ·  Written 2026-10-14 (domain updated 2026-12-06)

## STANDING DEPLOYMENT RULE (Jeff, 2026-12-07)

> STANDING DEPLOYMENT RULE (ALL 5 REPOS: crm, ep, coronary, structural, endovascular):
> - Never push or merge changes directly to `main` (live) unless I explicitly say "push live" or "merge to main" in that turn.
> - Always stage code, rule, and data updates on a feature branch or `/preview/` first, summarize the exact changes and row counts, and wait for my explicit go-ahead before deploying to production.
> - Record this rule in `HANDOFF.md` across all five repositories.

- This rule wins over any older note in this file or in release scripts that allows going live without Jeff's explicit "push live" / "merge to main".

Latest release: **v1.8.36** (2026-12-08, internal files hidden from the public site, see the 2026-12-08 live-push log at the end). Earlier: **v1.8.34** (2026-12-07, UI only: cross-guide full-width table layout, legal footer + Terms/Privacy modals, View dropdown hidden behind `FEATURES.altViews`, see below). Previous: v1.8.33 (Export slides hidden behind a feature flag). Latest data pass: **125** (v1.8.32, 2026-12-07) — all-vendor OUS-source rule: 14 cells reverted (OUS sources on US/dual-market devices) and 20 re-sourced to US citations; Adapta kept. See `/workspace/crm-specs/sources/pass125/FILL_LOG.md`. Prior: pass 124 / v1.8.31 (4976db1).

## How it's built
- **Source data:** `/workspace/crm-specs/` (verified CSVs, `sources/` manuals + per-pass logs, `sources/STANDING_DECISIONS.md`, `recalls/`, `refresh/`).
- **Build:** `python3 /workspace/crm-specs/app/build_app.py --out root` (and `--out preview`) writes `index.html`, `data/`, `sw.js`, `manifest.webmanifest` into this repo (`/workspace/crm-compare-site`).
- **Hosting:** Cloudflare Workers & Pages at https://cardiocrossreference.com (custom domain). Each push to `main` auto-deploys. The site is static files only — it keeps working if the bot's computer is down. Cross-guide links always use the cardiocrossreference.com URLs in `/workspace/guides.json` (short slugs: ep, ci, sh, evar) — never github.io or the long subdomain names (coronary, structural, endovascular).
- **Offline:** `sw.js` (network-first, cache fallback; cache name changes each release) + `manifest.webmanifest` (installable to home screen).

## Export slides feature flag (v1.8.33, Jeff 2026-12-07)
Jeff: "Remove export slides option for now but keep option for me to turn back on in future".
- **State:** `exportSlides: false`. The "Export slides" button and its "+ summary slide" checkbox are hidden on the live site and in preview. All export code (`exportSlides()`, `xLib()`, `vendor/pptxgen.bundle.js`) is kept unchanged. The button markup stays in the page with the `hidden` attribute; the CSS rule `.xg[hidden]{display:none!important}` is needed because `.xg{display:flex}` would otherwise override `hidden`. The click/checkbox handlers are only attached when the flag is true.
- **To turn it back on:** change `const FEATURES={exportSlides:false};` to `const FEATURES={exportSlides:true};` in both templates:
  - `/workspace/crm-specs/app/template_v12.html` line 216 (live root)
  - `/workspace/crm-specs/app/template_img.html` line 217 (preview)
  Then rebuild (`python3 /workspace/crm-specs/app/build_app.py --out root` and `--out preview`), bump the version, run `app/gate.sh`, commit and push. Do not edit only the built `index.html` in this repo: the next rebuild regenerates it from the templates.
- The built copies carry the same line: `index.html` line 216 and `preview/index.html` line 217 (since v1.8.34 the object is `{exportSlides:false,altViews:false}`).

## Cross-guide layout + legal footer (v1.8.34, Jeff 2026-12-07)
- **Shared block** `<!-- XG-SHARED:BEGIN v1 (2026-12-07) … XG-SHARED:END -->` is byte-identical in all five guides (CRM, EP, Coronary, Structural Heart, Endovascular). It holds: full-width layout CSS (`main` width/max-width 100%, page padding 14px, 6px at ≤700px; `body{overflow-x:hidden}`; table wrapper `.xg-tw` overflow-x auto; sticky first Attribute column; device columns min-width 240px), the legal footer ("Catalog Verified: December 2026", Terms of Use, Privacy Policy, © line, Disclaimer), and the Terms of Use / Privacy Policy `<dialog>` modals (Esc, Close button, focus returns to the link, `#terms` / `#privacy` deep links). Edit it in all five repos together (master copy: `/workspace/xguide-layout/shared/xg_shared.html`, re-inject with `/workspace/xguide-layout/reinject.py`).
- **`FEATURES.altViews:false`** = one full-width Table view only: the View dropdown is hidden and Compact/Stacked are not reachable (old `&v=c|s` links fall back to Table); all Compact/Stacked code is kept. Flip to `true` in the source template, rebuild, release to restore the dropdown and the old phone default (Compact <600px).
- No device data, dropdown options or filter logic changed.
- CRM: flag in the same `FEATURES` object, `/workspace/crm-specs/app/template_v12.html` line 216 and `template_img.html` line 217 (`{exportSlides:false,altViews:false}`). Table wrapper `.wrap.xg-tw#cmp`. The existing version/pass stamp (`#ft`) and the "hidden rows" note stay above the legal block.

## Data rules
Verified sources only, naming the exact model/catalog number; every value links to its source; blanks stay blank; conflicts are logged, never overwritten. International-only models stay blank unless verified from an official manufacturer source; third-party mirrors (e.g., silo.tips) are not acceptable (Jeff, 2026-11-18). Jeff is fine with legacy/older models having some blanks (Jeff, 2026-11-20); routines should not keep re-searching blanks on legacy models. See STANDING_DECISIONS.md.

**OUS vs US sources (all vendors, Jeff 2026-12-07):** An OUS-only source (an OUS manual or sheet, a sheet footed "approved for OUS only", or an OUS-region library edition) may fill cells only on devices sold outside the US. Every cell on a US-marketed or dual-market device must come from a US source (US manual edition, US product page, or FDA). Do not use a GB/CA/DE or EU/India edition on a US row, even if the same wording appears, unless you also have a US citation. Dual-market devices (FDA name "OUS/US" or "GLOB", or a US PMA that lists the exact model) follow the US-source rule.

## How it's updated (deploy safety)
- **Data pass deploy:** `/workspace/crm-specs/sources/deploy_pass.sh N TAG "message"` — rebuilds, serves locally, runs `app/test_v11.py`; any failure/crash/server-not-ready => exit 1, nothing committed or pushed.
- **Weekly recall refresh (Mon):** `python3 /workspace/crm-specs/refresh/weekly_refresh.py` — pushes only if `app/gate.sh` (same tests) passes; otherwise reverts `index.html` and reports `ABORTED`.
- **Daily gap fill (2:07 PM ET):** goes through `deploy_pass.sh`.

## How to roll back
See ROLLBACK.md. Tag `stable` = last known-good live state (2026-10-14).

## Backups
Off-box backup of working files (CSVs, scripts, logs, STANDING_DECISIONS, PDF manifest): private repo `jeffmcd83/device-guides-backup`, refreshed by `bash /workspace/backup_guides.sh`.

## If the bot is gone
The site keeps serving as-is from Cloudflare. To maintain: clone this repo, restore working files from the backup repo into `/workspace/`, run the build + gate commands above (needs Python 3, openpyxl, playwright + Chrome).

## Device photos (2026-11-20 / scrubbed 2026-11-25) — built, NOT live; all vendors withheld on terms
- Wiring only is in this repo (preview template). build_v11 adds rows[]._im + core.im and copies/precaches img/ only when the template contains `data-img-on` (app/template_img.html). app/PREVIEW_TPL (= template_img.html) makes preview builds (incl. deploy_pass/daily routine) use it; root still uses template_v12.html.
- app/IMG_WITHHOLD lists vendors whose photos are excluded. Currently all four (Abbott, Boston Scientific, Biotronik, Medtronic): their site terms allow only personal/informational/non-commercial use and forbid reposting/modifying or using graphics apart from their text without written permission. Remove a vendor line only after written permission.
- Thumbnails and the per-model source CSV were removed from this public repo's history on 2026-11-25 (Jeff: "Yea remove pics"). They are kept only in the private box folder `/workspace/crm-images-private/` (thumbnails + crm-device-images.csv). Working notes remain in `/workspace/crm-specs/sources/images/IMAGES_LOG.md` (script assign.py). Paths `preview/img/`, `img/`, and `*.webp` are gitignored.
- History rewrite backup (untouched mirror of the pre-scrub public repo, including the old bfa5236 blobs): `/workspace/crm-compare-mirror-2026-11-25`.
- To go live later: after written permission, copy approved thumbs from `/workspace/crm-images-private/` into `crm-specs/app/img`, remove those vendor(s) from IMG_WITHHOLD, switch the root template to template_img.html in build_app.py, run deploy_pass.sh + app/gate.sh.
- Rollback of the template: delete app/PREVIEW_TPL (preview back to v12) and rebuild; build_app.pre-images.py / build_v11.pre-images.py are the pre-change backups.
- Do not restore the thumbnails into this public repo or into a public backup without written permission. The weekly private backup repo `jeffmcd83/device-guides-backup` still has a Nov 20 working-tree copy under crm-specs/app/img (private, not rewritten).

## 2026-12-07 — Privacy Policy wording softened (Jeff: "Yes soften.")
- Shared block (all five guides, identical) Privacy Policy updated to be accurate today: the sites currently have no accounts or logins and collect no personal data, set no cookies, and use only privacy-friendly, cookie-free performance analytics (Cloudflare Web Analytics). Future accounts/team access would collect only minimal account/subscription data (e.g. email). Unchanged: no patient PHI/HIPAA data; does not sell personal information. Terms of Use and footer text unchanged.
- Source of the block: `/workspace/xguide-layout/shared/xg_shared.html` → `python3 /workspace/xguide-layout/reinject.py`. Previous block backup: `/workspace/xguide-layout/shared/xg_shared.pre-softprivacy.html`.

## 2026-12-07 — Rules engine (branch `ai/add-rules-engine` only; NOT on main, NOT live)
Jeff's request: deterministic rules before any LLM call. Staged on this branch per the standing deployment rule; merge needs Jeff's explicit "merge to main".
- `rules/crm.yaml` (yaml.safe_load): `attribute_aliases` (header_connectors -> connector_ports; mri_conditions -> mri_status + field_strength_tesla; others exact), `device_type_aliases` (Abbott "Pacemaker" rows -> PM-SR/PM-DR by chamber; ICD-VR with chamber "Single (DX)" -> ICD-VR-DX), `applicable_matrix` (12 classes), `never_propagate`, `vendor_rules` (Abbott/BSC/Biotronik/Medtronic), `ous_rule` (all suppliers: OUS-looking source on a US/dual device -> RV), `batching`.
- `scripts/extract_fill.py`: reads /workspace/crm-specs CSVs read-only; pre-filters matrix N/A in Python (0 tokens); batches the rest 25-30 per call as `row_id|vendor|class|model|mkt|attr|hint` to an injectable backend (`--backend cmd:<command>`; `stub` is dry-run only); deterministic `postcheck()` (never_propagate FP blocked; EX without the exact model in doc_ref/quote -> RV; LLM NA needs a model-naming quote; Abbott all -> RV, any Abbott FP blocked (Standing Decision 1); BSC family RGs 360196/360197/359405/359407-004 blocked for tier features; Biotronik Ilivia/Intica ATP -> RV (Pass 105); Medtronic "sensed patient activity" -> "Activity sensor" RV, SD5 Claria MRI DTMA2* MPP hold -> RV, separate Quad CRT MPP hold -> RV unless an exact-model US source states Multipoint Pacing; never overwrite a filled cell).
- Outputs go to `pipeline/data/` (NOT the site's `data/`, which is live guide JSON): `accepted_fills.csv`, `review_queue.tsv`, `blocked.tsv`, `auto_na_rows.csv`, `manual_work_queue.csv`. Nothing is applied to the guide CSVs automatically; applying accepted fills stays a separate, approved pass.
- Flags: `--dry-run` (writes nothing), `--sample N` / `--rows`, `--export-manual` (0 tokens), `--import-manual <csv|tsv|CRM_Gap_Research xlsx>`, `--scope report|raw`, `--data-dir`.
- Tests: `python3 -m unittest discover -s tests` (15 checks). Needs PyYAML.
- Counts (2026-12-07): of the 1,651 active applicable blanks, the matrix marks 158 N/A (CRT-D MPP bipolar 59, ICD-VR AF 55, PM-SR HF 25 [soft: "unless documented"], CRT-P MPP bipolar 19) -> 1,493 in the manual work queue. On all 2,833 raw active NULL cells it would mark 937.
- New vs earlier rules (Jeff's call): auto N/A (before, blanks stayed blank and n/a was display-only); Abbott base->suffix FP even review-queued (Standing Decision 1 said Q/C variants never get base features); Medtronic activity-sensor mapping (Pass124 left it NULL); quad MPP hold widened beyond SD5's Claria MRI DTMA2*.
- (Superseded 2026-12-08: after the merge these files were briefly public; v1.8.36 hides them via `.assetsignore`, see the live-push log below.)

### 2026-12-08 — Jeff's decisions on the six rules-engine questions (branch `ai/add-rules-engine` only)
1. Biotronik Ilivia/Intica ATP-during-charging hold cites **Pass 105** (not Pass 122).
2. Medtronic "sensed patient activity" -> "Activity sensor" approved by Jeff; still routed RV for his sign-off (44 active blank rows, reason MDT_RR).
3. Standing Decision 5 kept at its exact scope (Claria MRI DTMA2*, hold -> RV, no exception). Separate rule: multipoint_lv_pacing on Quad Claria/Amplia/Compia/Cobalt/Crome/Percepta/Serena/Solara -> RV unless the answer is EX, names the exact model, states Multipoint Pacing/MPP, and uses a US source (then kept EX). 13 active blank rows.
4. Abbott: Standing Decision 1 respected. Base-to-suffix FP removed; every Abbott FP is blocked. A Q/C connector variant needs a source naming that exact variant (EX), and even then goes to RV. never_propagate already lists dimensions_mm, volume_cc, weight_g, header_connectors (connector_ports) and mri_conditions.
5. Abbott matrix auto-N/A rows stay automatic N/A (0 tokens): 83 of the 180 auto-N/A rows (65 before + 18 ICD-VR HF). All other Abbott answers -> RV.
6. Matrix: svt_discrimination excluded on PM-SR (0 rows in the 1,651 list; 40 in the raw 2,833 NULLs). hf_diagnostics excluded on standard ICD-VR unless an exact-model source documents it -> RV (22 rows, soft). hf_diagnostics stays open on PM-DR, CRT-P, CRT-D, ICD-DR, ICM. Not addressed by Jeff, still open: hf_diagnostics on PM-VDDR, Leadless-PM, S-ICD, EV-ICD, ICD-VR-DX.
- Counts (2026-12-08, 1,651 active applicable blanks): auto N/A 180 (was 158): CRT-D MPP bipolar 59, CRT-P MPP bipolar 19, ICD-VR AF 55, ICD-VR HF 22 (new), PM-SR HF 25. Manual work queue 1,471 (was 1,493). Raw scope: auto N/A 999 (was 937).
- Tests: `python3 -m unittest discover -s tests` -> 23 checks. Compiled `__pycache__` files removed from the branch.
- Still staged on this branch only; merge needs Jeff's explicit "merge to main".

### 2026-12-08 — Jeff's two follow-up tweaks, then merge to main (Jeff pt224u: "Apply those two tweaks, rerun tests, and then merge `ai/add-rules-engine` to `main`.")
1. Medtronic Quad multipoint hold (Quad Claria/Amplia/Compia/Cobalt/Crome/Percepta/Serena/Solara): the exact-model-US-source exception is removed. Every answer, including EX with an exact-model US source stating Multipoint Pacing, goes to RV (review queue). 13 active blank rows.
2. hf_diagnostics stays open (not N/A) for research on PM-VDDR, Leadless-PM, S-ICD, EV-ICD and ICD-VR-DX. Now stated explicitly in a dated comment in rules/crm.yaml, with a test.
- Tests: 24 checks, all pass. Counts unchanged: auto N/A 180 of the 1,651 active applicable blanks; manual work queue 1,471.
- The rules engine is pipeline tooling only. It does not change the site, the guide data or any version string (site stays v1.8.35).

## 2026-12-08 — LIVE PUSH v1.8.36: internal/gap files hidden from the public site (Jeff approved with "push live")
- **Jeff's approval (2026-12-08, his words):** "Push live the staged change hiding the internal and gap files (HANDOFF.md, the rules file, the script, and the gap-list CSV) from public access on cardiocrossreference.com (and its subdomains)."
- **What is hidden (still in git, no longer served):** `HANDOFF.md`, `ROLLBACK.md`, `rules/` (crm.yaml), `scripts/` (extract_fill.py), `pipeline/` (manual_work_queue.csv, auto_na_rows.csv), `tests/`, `.gitignore`, `.nojekyll`, and any `*.py`, `*.sh`, `*.yaml/.yml`, `wrangler.*`, `.env*` file. NOT hidden (the UI needs them): `index.html`, `data/*.json`, `sw.js`, `manifest.webmanifest`, `favicon.svg`, `icons/`, `vendor/`, `preview/`.
- **Mechanism:** this site is a **Cloudflare Workers static-assets** project (Workers Builds, project `crm-compare`, auto-generated config `assets.directory = "."`, no wrangler file in the repo). A root-level **`.assetsignore`** makes wrangler skip the listed paths at upload, so they return 404. Tested locally with wrangler 4.171 (`wrangler dev`, same config) before merging; Cloudflare gives no preview for branch builds on this project (they report `failure`), so verification of the real host is the post-deploy check below. Needs no Cloudflare dashboard/API access.
- **Also done:** `.gitignore` now has `__pycache__/` and `*.pyc` (the earlier merge had nearly committed compiled files). Version bumped to **v1.8.36**, PWA cache id `crm-root-v1.8.36-90a397c2`; data rows identical to v1.8.35 (only `meta.built` changed to 2026-12-08). `ROLLBACK.md` updated (it is itself hidden now; the same text is in this repo).
- **Not covered:** the legacy GitHub Pages copy (https://jeffmcd83.github.io/crm-compare/ and the other repos' github.io sites) is still published by GitHub from the same branches and still serves these files. It is outside cardiocrossreference.com; closing it needs a GitHub repo Settings → Pages change (unpublish) by Jeff.
- **Rollback:** see ROLLBACK.md "v1.8.36" (revert the release merge; to un-hide only, delete `.assetsignore`).
- **Rules-engine (repo-side, not served) after this release:** `python3 -m unittest discover -s tests` → 24 pass; `python3 scripts/extract_fill.py --export-manual --dry-run` → 180 auto-N/A, 1,471 manual queue.
- **Commits:** release `f82f148` (tag `v1.8.36`, fast-forwarded to `main`; main was `ad46f8a` before). Verified live after Workers Builds: HANDOFF.md, ROLLBACK.md, rules/crm.yaml, scripts/extract_fill.py, pipeline/data/*.csv, tests/, .gitignore, wrangler.jsonc -> 404; index, data/*.json, sw.js, manifest -> 200; footer shows v1.8.36.

## 2026-12-08 — GitHub Pages shutdown recorded (Jeff: "record the GitHub Pages shutdown in the CRM and EP `HANDOFF.md` files")
- **What happened:** GitHub Pages was disabled for `jeffmcd83/crm-compare` via `gh api -X DELETE repos/jeffmcd83/crm-compare/pages` (HTTP 204). I did not run that command; it was done outside this run. I confirmed the result on 2026-12-08: the Pages API returns 404 (no Pages site), and https://jeffmcd83.github.io/crm-compare/ and https://jeffmcd83.github.io/crm-compare/HANDOFF.md both return 404.
- **Live domain:** https://cardiocrossreference.com is served by Cloudflare Workers static assets (200, footer v1.8.36). `/HANDOFF.md` on it returns 404 because of `.assetsignore`.
- **Branches:** no branches were deleted. `main` and `ai/*` branches are intact in git.
- **To re-enable:** GitHub repo → Settings → Pages → Source: Deploy from a branch → `main` / `/ (root)`. Note that this would make HANDOFF.md public again on github.io.
- HANDOFF-only change; no site or data files touched.

## 2026-12-08 — STAGED (branch `ai/fill-pass-127` off main 8ff8541, NOT on main, NOT live): Pass 127 Abbott Q-suffix equivalence, proposed v1.8.38
- Jeff pt230u ("1 yes, 2 yes, push live"): item 2 approved the Merlin help manual's NOTE "Models with the Q suffix are functionally equivalent in all respects to the same model without the Q suffix, except for the header" for filling Abbott Q-variant feature rows.
- New narrow rule `rules/crm.yaml vendor_rules.Abbott.q_equivalence` + `q_equivalent_ok()` in `scripts/extract_fill.py` + test `test_abbott_q_equivalence_narrow`: plain `^CD####-##Q$` models only, exact base = model minus trailing Q, feature fields only (physical/connector/MRI stay never_propagate), quote + both models must be in the citation. C, QC, T, D, B variants are NOT covered. All other Abbott rules (OUS, SD1, exact-model check, holds) unchanged.
- 18 cells filled: Quadra Assura MP CD3269-40Q (9) and CD3369-40Q (9): hf_diagnostics, crt_optimization, multipoint_lv_pacing, af_detection_therapy, atp_during_charging, noise_oversensing_algorithms, capture_management, remote_monitoring, other_notable (2 each). Source: Merlin PCS Help Manual ARTEN600380541 Rev A (US), "Quadra Assura and Quadra Assura MP Devices Technical Data" NOTE. Details: `pipeline/data/pass127_FILL_LOG.md`.
- Queue 1,212 -> 1,194; fill rate 65.6% -> 66.0% (3,021 of 4,578); Abbott 54.3% -> 55.6% (819 of 1,474). 19 SD1 rows (CD3369-40C/QC, CD1411-36C) stay blank. Gate PASSED, 26 tests OK. `app/VERSION` = v1.8.38.
- Go live only on Jeff's explicit "push live" / "merge to main": fast-forward `ai/fill-pass-127` into main, tag v1.8.38. Rollback target = v1.8.37 (`847d4d3`; docs commit `8ff8541`).

## 2026-12-08 — LIVE v1.8.37 (Jeff "push live" 9:56 PM ET; fast-forward of ai/fill-pass-126, main 847d4d3, tag v1.8.37; rollback target 0d6ff1a = v1.8.36): Pass 126 gap fill
- Jeff: "run a fill". 24 blank cells filled from US-edition official manufacturer documents only (Medtronic US manual library `manuals.medtronic.com` device/implant manuals; Boston Scientific US LUX-Dx spec sheets). No filled cell changed. Citations (doc, section, quote) in `pipeline/data/pass126_FILL_LOG.md`; rules-engine post-check result in `pipeline/data/pass126_accepted_fills.csv` (24 EX) and `pipeline/data/pass126_review_queue.tsv` (4 RV, not applied).
- By vendor: Medtronic 16 (`other_notable`: Azure XT SR W1SR01; Percepta/Serena/Solara CRT-P W1TR01/02/03 + Quad W4TR01/02/03; Attesta ATDR01/ATDRL1/ATDRS1/ATSR01; Adapta ADDR01/ADSR01/ADVDD01; Sensia SEDR01/SESR01); Boston Scientific 8 (LUX-Dx M301/M302/M312 ICMs: `af_detection_therapy` 3, `other_notable` 3, `remote_monitoring` 2).
- Manual work queue 1,471 -> 1,447 rows; auto-N/A still 180; applicable-cell fill rate 59.9% -> 60.5% (2,744 -> 2,768 of 4,578).
- Abbott: nothing filled. 785 queue rows listed in `pipeline/data/pass126_abbott_review_list.csv` for Jeff's decision (SD1 sibling values shown as candidates only).
- **Phase 2 (Jeff 2026-12-08 9:08 PM ET, pt229u: "ADDR01 yes, abbott shouldn't be a hard don't fill rule but follow other rules")**, same branch, same v1.8.37:
  - Adapta ADDR03/ADDR06/ADSR03/ADSR06 `other_notable` = "Rate Profile Optimization; Lead Monitor" applied (US Implant Manuals CONTRIB_244799 "ADDR01/03/06" / CONTRIB_244798 "ADSR01/03/06", §11.5). Engine: `model_named()` expands cover slash shorthand; test `test_slash_cover_names_each_model`.
  - Rules: `vendor_rules.Abbott.route_all_fills_to_review: false` (blanket Abbott review retired). Kept: `block_all_fp` (SD1, no base-to-variant copying), connector regex, all-supplier OUS rule, exact-model EX check, Quad MPP / SD5 / MDT activity-sensor / BIO ATP / hf_diagnostics soft-N/A holds. Tests updated (`test_abbott_follows_standard_rules`, d4).
  - Abbott +231 cells: 221 from the US Merlin PCS Help Manual Art 60064014/A (Apr 2015, US eIFU) capability tables, which list Q/C/QC variants by exact model number (Ellipse, Fortify/Fortify Assura, Unify/Unify Assura/Unify Quadra, Quadra Assura, Promote/Promote Accel, Current+, Assurity+); 10 ICM cells from FDA K163407 (Confirm Rx DM3500), K253516 (Assert-IQ DM5000/DM5500) and the Jot Dx DM4500 US user's manual. 2 held (apparent typo in the manual's LFA table: CD1377-36C / CD1411-36C).
  - Engine postcheck: 259/259 Pass-126 cells EX accepted. Queue 1,447 -> 1,212. Fill rate 60.5% -> 65.6% (3,003 of 4,578); Abbott 38.7% -> 54.3% (801 of 1,474).
  - Remaining 554 Abbott rows with reasons: `pipeline/data/pass126_abbott_review_list.csv` (remaining_category). The 44 Medtronic ICD/CRT-D rate_response_sensor "sensed patient activity" rows are untouched, pending Jeff.
- **Released 2026-12-08 ~9:58 PM ET** (Jeff pt230u "1 yes, 2 yes, push live"). Verified at https://cardiocrossreference.com: header "v1.8.37 / Data pass 126", PWA cache `crm-root-v1.8.37-7aba6b26`, no console/page errors, new cells present (CD2357-40Q, CD2411-36Q, CD3365-40QC, ADDR03, ADSR06, M312, M301); HANDOFF.md, ROLLBACK.md, rules/, scripts/, tests/, pipeline/ return 404. Rollback: see ROLLBACK.md (target `0d6ff1a`).
- Jeff also approved (pt230u): Merlin Help Manual 60064014/A is a valid source; its "Q-suffix models are functionally equivalent" statement may fill Abbott Q-variant feature rows (staged separately on ai/fill-pass-127, proposed v1.8.38, NOT live).

## 2026-12-15 — STAGED (branch `ai/fill-pass-128` off `ai/fill-pass-127` 6b0c62c, NOT on main, NOT live): Pass 128 new Jeff Drive sources, proposed v1.8.39
- Jeff pt246u "Give crm a live pass" — staged only; going live needs Jeff's explicit "push live" / "merge to main" after he sees the summary.
- 13 cells filled, all Abbott, from the US Merlin/Merlin 2 PCS Help Manual for Tachycardia Devices ARTEN600344369 Rev A (2024-12), "Feature Capabilities Lists" Tables 41-52 (exact model numbers listed): Entrant DR CDDRA300Q hf_diagnostics; Entrant HF CDHFA300T hf_diagnostics + crt_optimization; Neutrino NxT HF CDHFA600B and CDHFA600D (US) hf_diagnostics + crt_optimization + af_detection_therapy; Neutrino NxT HF CDHFA600T (OUS) the same + multipoint_lv_pacing. Details: `pipeline/data/pass128_FILL_LOG.md`, `pipeline/data/pass128_accepted_fills.csv` (13 EX).
- Other 30 new docs gave no fills (BSC INTUA/INVIVE PTM is a PTM with "may not apply to all models" and no feature-by-model table; MRI-Ready B/C revisions only change MRI wording; OUS Verity manual cannot fill US Verity rows; Medtronic docs have no per-model features). 44 Medtronic rate_response_sensor rows untouched.
- Queue 1,194 -> 1,181; fill rate 66.0% -> 66.3% (3,034 of 4,578); Abbott 55.6% -> 56.4% (832 of 1,474). Rules unchanged. 26 tests OK, gate PASSED. Cache `crm-root-v1.8.39-28683660`.
- Go live only on Jeff's explicit "push live": fast-forward `ai/fill-pass-128` into main (includes Pass 126 phase 2, Pass 127 and Pass 128), tag v1.8.39. Rollback target = live v1.8.37 (`847d4d3`; docs commit `8ff8541`).

## 2026-12-21 — STAGED on ai/fill-pass-129 (proposed v1.8.40, NOT live): Pass 129 gap fill (Drive 2026-12-20 sync)
- 14 new CRM Drive PDFs indexed into /workspace/cardio-sources/crm/ (docs indexed: 1245).
- 6 cells filled on Abbott CDHFA600Q (Neutrino NxT HF CRT-D, Active OUS): svt_discrimination, atp_during_charging, noise_oversensing_algorithms, pacing_algorithms, rate_response_sensor, capture_management. Source: Abbott official OUS spec sheet MAT-2204444 v1.0 (abbott_neutrino-nxt-cdhfa600q_spec-sheet_MAT-2204444-v1.0_OUS.pdf). Rules engine post-check: 6/6 EX accepted, 0 review, 0 blocked.
- Remaining 13 new CRM PDFs yielded 0 new fills (BSC PTM/RGs carry "Some model numbers may contain fewer features" caveat with no feature-by-model table; HeartLogic PTG models already filled; Aveir accessory/PSA/clinical docs have no open-gap model feature specs).
- Queue 1,181 -> 1,175; fill rate 66.3% -> 66.4% (3,040 of 4,578); Abbott 56.4% -> 56.9% (838 of 1,474). Details: pipeline/data/pass129_FILL_LOG.md.
- Go live only on Jeff's explicit "push live" / "merge to main": fast-forward ai/fill-pass-129 into main, tag v1.8.40. Rollback target = v1.8.39 (5200475).

## 2026-12-23: STAGED on ai/fill-pass-130 (proposed v1.8.41, NOT live): Pass 130 AVEIR hysteresis pacing_algorithms
- 3 cells filled on Abbott AVEIR LSP201A, LSP112V, LSP202V: pacing_algorithms = "Rate Hysteresis". Source: FDA PMA P150035S003D (US) Aveir Help Manual Table 21 (RA LP, Model LSP201A; PDF p.207) and Table 22 (RV LP, Models LSP112V, LSP202V; PDF p.208), Hysteresis Rate Delta / Search Interval / Cycle Count. Jeff approved 2026-12-23 (t265u), overturning the Pass96 ruling for these 3 cells only.
- Earlier in Pass 130, rejected: 7 Adapta remote_monitoring (CareLink Express Mobile is in-clinic interrogation), 3 AVEIR capture_management (manual Capture Test only), 3 AVEIR af_detection_therapy (no exact-model statement).
- Queue 1,175 -> 1,172; fill rate 66.4% -> 66.5% (3,043 of 4,578); Abbott 56.9% -> 57.1% (841 of 1,474). Header "Data pass 130". 26 tests OK, gate PASSED.
- Details: pipeline/data/pass130_FILL_LOG.md. Go live only on Jeff's explicit "push live" / "merge to main": fast-forward ai/fill-pass-130 into main, tag v1.8.41. Rollback target = v1.8.40 (91d4997).

## 2026-12-25: Pass 132 (proposed v1.8.42): Biotronik 429561 multipoint_lv_pacing = N/A
- 1 cell: Biotronik Rivacor 5 HF-T QP DF4 IS4 ProMRI 429561 multipoint_lv_pacing NULL -> N/A (MultiPole Pacing not supported). Source: Biotronik US Rivacor ProMRI Family Technical Manual M4217-F 03/26, §7.9.7 p.137 "MultiPole Pacing (MPP) for HF-T QP Only (Not applicable in Rivacor 5)". Jeff approved recording unsupported features as N/A (2026-12-25, t279u) and said "Push live whatever our convention is" (t280u).
- 429571 (Rivacor 3) multipoint_lv_pacing stays NULL (Rivacor 3 not named).
- Queue 1,172 -> 1,171; fill rate 66.5% (3,044 of 4,578); Biotronik 87.7%. 26 tests OK, gate PASSED. Details: pipeline/data/pass132_FILL_LOG.md.
- Rollback target = v1.8.41 (49b49be).

## 2026-12-25: Pass 133 (v1.8.43): 7 Biotronik fills — approved live by Jeff (t285u)
- BIOMONITOR III 436066, IIIm 450218, IV 471155 hf_diagnostics NULL -> HRV (US manuals M4220-C p.32, M4224-B p.36, M4235-C p.36: "Heart rate variability is calculated using SDANN.").
- BIOMONITOR III 436066, IIIm 450218 other_notable NULL -> Asystole detection (M4220-C / M4224-B Ch.2 Indications p.3).
- Amvia Sky HF-T QP 460158, Amvia Edge HF-T QP 460162 multipoint_lv_pacing NULL -> Single-pole LV pacing only (M4245-A 02/26: single LV pacing polarity, 20 QP vectors, no MPP text). Staged as N/A; changed to "Single-pole LV pacing only" per Jeff t285u.
- Queue 1,171 -> 1,164; fill rate 66.5% -> 66.6%; Biotronik 87.7% -> 88.5%. 26 tests OK, gate PASSED. Details: pipeline/data/pass133_FILL_LOG.md.
- Rollback target = v1.8.42 (09d2b8b).

## 2026-12-28: Pass 134 (v1.8.44): 19 Gemini-review fills — approved live by Jeff (t301u "Push live")
- multipoint_lv_pacing NULL -> Multiple Point Pacing (MPP): Cobalt XT DTPA2Q1 (M046402C001A p.12), DTPA2QQ (M046396C001A p.12); Cobalt DTPB2QQ (M046412C001A p.12), DTPB2Q1 (M046413C001A p.12; cover says "Investigational device"); Crome DTPC2Q1 (M046419C001A p.12), DTPC2QQ (M046418C001A p.12); Percepta W4TR01 (M985588A001B p.8); Serena W4TR02 (M985592A001B p.8). Solara W4TR03 not filled.
- remote_monitoring NULL -> MyCareLink; CareLink: Adapta ADDR01, ADDR03, ADDR06, ADSR01, ADSR03, ADSR06, ADVDD01 (FDA review memo P090013S107M p.1 model list, p.2 MyCareLink description).
- af_detection_therapy NULL -> Auto Mode Switch (AMS): Entrant CDDRA300T (MAT-2400589 v3.0), CDHFA300B (MAT-2408762 v3.0), CDHFA300D (MAT-2408767 v4.0), CDHFA300Q (MAT-2511911 v1.0). CDDRA300Q and CDHFA300T not filled.
- Jeff t299u "I kike them all actually", then t300u "Live" (staged only). Jeff t301u "Push live" approved the live release.
- Queue 1,164 -> 1,145; fill rate 66.6% -> 67.1%; Medtronic 78.6% -> 80.6%; Abbott 57.1% -> 57.3%. 26 tests OK, gate PASSED. Details: pipeline/data/pass134_FILL_LOG.md.
- Released live 2026-12-28 on Jeff t301u "Push live". Rollback target = v1.8.43 (43c0990).

## 2026-12-29: Pass 135 (proposed v1.8.45): 6 Abbott Entrant CDHFA300T fills — STAGED on pass-135-entrant-cdhfa300t, NOT live
- CDHFA300T f_af_detection_therapy NULL -> Auto Mode Switch (AMS) (Abbott US spec sheet MAT-2400612 v2.0, p.3).
- CDHFA300T f_svt_discrimination NULL -> AV Rate Branch; Chamber Onset; Sudden Onset; Interval Stability; AV Association; Morphology Discrimination (Far Field MD or Original MD) (Abbott US spec sheet MAT-2400612 v2.0, p.2).
- CDHFA300T f_atp_during_charging NULL -> ATP While Charging; ATP Prior to Charging (Abbott US spec sheet MAT-2400612 v2.0, p.3).
- CDHFA300T f_noise_oversensing_algorithms NULL -> SecureSense RV Lead Noise Discrimination; Low Frequency Attenuation (Abbott US spec sheet MAT-2400612 v2.0, pp.1-3).
- CDHFA300T f_pacing_algorithms NULL -> Rest Rate; Rate Hysteresis with Search; PAC Response; PMT Detection/Termination (Abbott US spec sheet MAT-2400612 v2.0, p.3).
- CDHFA300T f_capture_management NULL -> ACap Confirm; RVCap Confirm; LVCap Confirm (Abbott US spec sheet MAT-2400612 v2.0, p.3).
- Jeff t302u "Yes" approved staging.
- Queue 1,145 -> 1,139; fill rate 67.1% -> 67.2%; Abbott 57.3% -> 57.7%. 26 tests OK, test_v11 ERRORS [] / mismatches 0, gate PASSED. Details: pipeline/data/pass135_FILL_LOG.md.
- Go live only on Jeff's explicit "push live" / "merge to main". Rollback target = v1.8.44 (4e233d4).
