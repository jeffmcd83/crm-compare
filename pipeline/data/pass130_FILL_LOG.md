# Pass 130: AVEIR hysteresis pacing_algorithms (Jeff approval 2026-12-23 8:08 PM ET, t265u). STAGED on ai/fill-pass-130 (off main 91d4997), NOT live (proposed v1.8.41)

3 cells filled, all Abbott US (AVEIR LSP201A, LSP112V, LSP202V); 0 already-filled cells changed. Rules engine post-check (rules/crm.yaml via scripts/extract_fill.py --import-manual --scope raw against pre-Pass-130 data): 3/3 EX accepted, 0 review, 0 blocked. (Default report scope skips these rows, so the raw scope was used.)

## Source
- FDA PMA P150035S003D physician labeling (US), Aveir DR, 214 pp: /workspace/cardio-sources/crm/fda/P150035S003D.pdf (md5 6b022980a5712b9a760dcb43452dd54c); https://www.accessdata.fda.gov/cdrh_docs/pdf15/P150035S003D.pdf
- Aveir Help Manual cover (PDF p.149): "Aveir Leadless Pacemaker LSP112V, LSP201A, LSP202V".
- Table 21. "Single-chamber programmable parameters and standard (nominal) settings: RA LP — Model LSP201A" (PDF p.207).
- Table 22. "Single-chamber programmable parameters and standard (nominal) settings: RV LP — Models LSP112V, LSP202V" (PDF p.208).
- Both tables, Hysteresis section: "Hysteresis Rate Delta (min-1): Off; -20; -15; -10; -5 min-1"; "Hysteresis Search Interval (min): 1; 5; 10; 15; 30 min"; "Hysteresis Cycle Count (cycles): 1; 2; ... 8 cycles".
- Help manual printed p.24 defines Hysteresis Rate Delta as "a rate below the Base Rate setting that is used when the patient's intrinsic rhythm is preferred to pacing."

## Cells (model | market | field | value)
- LSP201A | US | pacing_algorithms | Rate Hysteresis (Table 21, PDF p.207)
- LSP112V | US | pacing_algorithms | Rate Hysteresis (Table 22, PDF p.208)
- LSP202V | US | pacing_algorithms | Rate Hysteresis (Table 22, PDF p.208)

## Decision
- Jeff approved (2026-12-23 8:08 PM ET, t265u) counting the Tables 21-22 hysteresis parameters as "Rate Hysteresis" under pacing_algorithms for these 3 models. This overturns the Pass96 ruling ("AVEIR x5 pacing_algorithms: no named algorithm stated per model") for these 3 cells only. LSP203A and LSP203V pacing_algorithms stay NULL (not in these tables, not approved).

## Checked earlier in this pass and rejected (0 fills)
- Medtronic Adapta ADDR01/ADDR03/ADDR06/ADSR01/ADSR03/ADSR06/ADVDD01 remote_monitoring: the US CareLink Express Mobile compatibility page lists all 7 models, but CareLink Express Mobile is a clinician in-clinic/hospital interrogation app, not home remote monitoring (consistent with Jeff 2026-11-20 Reveal XT 9529 decision). Left NULL.
- AVEIR LSP112V/LSP201A/LSP202V capture_management: P150035S003D describes only a manual programmer "Capture Test" (PDF p.169) and Capture & Sense parameters (PDF p.179); no automatic capture management. Left NULL.
- AVEIR LSP112V/LSP201A/LSP202V af_detection_therapy: "AT/AF Detection & Response" (PDF p.177) names no model and is conditioned on mode DDD(R)/VDD(R); Table 21 (LSP201A) lists no AT/AF parameters; Table 23 is the dual-chamber system table. Left NULL.

## Counts
Queue 1,175 -> 1,172 (Abbott 517 -> 514; BSC 514; Medtronic 93; Biotronik 51). Fill rate overall 66.4% -> 66.5% (3,043 of 4,578); Abbott 56.9% -> 57.1% (841 of 1,474); BSC 57.0%; Medtronic 78.6%; Biotronik 87.6%.
Header label "Data pass 128" -> "Data pass 130" (exports/crm-bundle-manifest.json pass 128 -> 130). Footer v1.8.40 -> v1.8.41.
Tests: 26 unit tests OK (python3 -m unittest tests/test_extract_fill.py; pytest is not installed on the box). app/gate.sh: GATE PASSED, sample-20 mismatches 0 desktop + mobile, ERRORS [].
