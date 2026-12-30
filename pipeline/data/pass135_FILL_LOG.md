# Pass 135 (proposed v1.8.45): 6 Abbott Entrant HF CRT-D CDHFA300T fills. STAGED on branch pass-135-entrant-cdhfa300t (off main 4e233d4 = v1.8.44), NOT live.

Jeff t302u "Yes" approved staging these six fills, which were re-verified against the Abbott US spec sheet MAT-2400612 v2.0.

Source: https://www.cardiovascular.abbott/content/dam/cv/cardiovascular/hcp/products/cardiac-rhythm-management/entrant/entrant-crtd/documents/Entrant-HF-DF1-CRTD-US-v2.pdf

## Cells (all 6 were NULL on main)
| model | brand | column | old | new value | source | quote |
|---|---|---|---|---|---|---|
| CDHFA300T | Entrant HF CRT-D | f_af_detection_therapy | NULL | Auto Mode Switch (AMS) | abbott_CDHFA300T_specsheet_MAT-2400612-v2_US.pdf Abbott Entrant HF CRT-D CDHFA300T US spec sheet MAT-2400612 v2.0, footer "MAT-2400612 v2.0 | Item approved for U.S. only"; sheet names CDHFA300T; PDF p.3; https://www.cardiovascular.abbott/content/dam/cv/cardiovascular/hcp/products/cardiac-rhythm-management/entrant/entrant-crtd/documents/Entrant-HF-DF1-CRTD-US-v2.pdf | "Auto Mode Switch (AMS)" |
| CDHFA300T | Entrant HF CRT-D | f_svt_discrimination | NULL | AV Rate Branch; Chamber Onset; Sudden Onset; Interval Stability; AV Association; Morphology Discrimination (Far Field MD or Original MD) | abbott_CDHFA300T_specsheet_MAT-2400612-v2_US.pdf Abbott Entrant HF CRT-D CDHFA300T US spec sheet MAT-2400612 v2.0, footer "MAT-2400612 v2.0 | Item approved for U.S. only"; sheet names CDHFA300T; PDF p.2; https://www.cardiovascular.abbott/content/dam/cv/cardiovascular/hcp/products/cardiac-rhythm-management/entrant/entrant-crtd/documents/Entrant-HF-DF1-CRTD-US-v2.pdf | "AV Rate Branch; Arrhythmia Onset (Chamber Onset or Sudden Onset); Interval Stability; AV Association Morphology; Discrimination (Far Field MD™ Morphology Discrimination or Original MD) with Automatic Template Update" |
| CDHFA300T | Entrant HF CRT-D | f_atp_during_charging | NULL | ATP While Charging; ATP Prior to Charging | abbott_CDHFA300T_specsheet_MAT-2400612-v2_US.pdf Abbott Entrant HF CRT-D CDHFA300T US spec sheet MAT-2400612 v2.0, footer "MAT-2400612 v2.0 | Item approved for U.S. only"; sheet names CDHFA300T; PDF p.3; https://www.cardiovascular.abbott/content/dam/cv/cardiovascular/hcp/products/cardiac-rhythm-management/entrant/entrant-crtd/documents/Entrant-HF-DF1-CRTD-US-v2.pdf | "ATP in VF Zone: ATP While Charging; ATP Prior to Charging; Off" |
| CDHFA300T | Entrant HF CRT-D | f_noise_oversensing_algorithms | NULL | SecureSense RV Lead Noise Discrimination; Low Frequency Attenuation | abbott_CDHFA300T_specsheet_MAT-2400612-v2_US.pdf Abbott Entrant HF CRT-D CDHFA300T US spec sheet MAT-2400612 v2.0, footer "MAT-2400612 v2.0 | Item approved for U.S. only"; sheet names CDHFA300T; PDF pp.1-3; https://www.cardiovascular.abbott/content/dam/cv/cardiovascular/hcp/products/cardiac-rhythm-management/entrant/entrant-crtd/documents/Entrant-HF-DF1-CRTD-US-v2.pdf | "SecureSense™ RV lead noise discrimination detects sustained lead noise; Low Frequency Attenuation: On; Off; SecureSense™ RV Lead Noise Discrimination Algorithm: On; On with Timeout; Passive; Off" |
| CDHFA300T | Entrant HF CRT-D | f_pacing_algorithms | NULL | Rest Rate; Rate Hysteresis with Search; PAC Response; PMT Detection/Termination | abbott_CDHFA300T_specsheet_MAT-2400612-v2_US.pdf Abbott Entrant HF CRT-D CDHFA300T US spec sheet MAT-2400612 v2.0, footer "MAT-2400612 v2.0 | Item approved for U.S. only"; sheet names CDHFA300T; PDF p.3; https://www.cardiovascular.abbott/content/dam/cv/cardiovascular/hcp/products/cardiac-rhythm-management/entrant/entrant-crtd/documents/Entrant-HF-DF1-CRTD-US-v2.pdf | "Rest Rate (bpm); Rate Hysteresis with Search; Auto PMT Detection/Termination; PAC Response: On; Off" |
| CDHFA300T | Entrant HF CRT-D | f_capture_management | NULL | ACap Confirm; RVCap Confirm; LVCap Confirm | abbott_CDHFA300T_specsheet_MAT-2400612-v2_US.pdf Abbott Entrant HF CRT-D CDHFA300T US spec sheet MAT-2400612 v2.0, footer "MAT-2400612 v2.0 | Item approved for U.S. only"; sheet names CDHFA300T; PDF p.3; https://www.cardiovascular.abbott/content/dam/cv/cardiovascular/hcp/products/cardiac-rhythm-management/entrant/entrant-crtd/documents/Entrant-HF-DF1-CRTD-US-v2.pdf | "LVCap™ Confirm Feature; RVCap™ Confirm Feature; ACap™ Confirm Feature" |

## Notes
- The sheet names CDHFA300T and its footer reads "MAT-2400612 v2.0 | Item approved for U.S. only." All six values were re-verified with pdftotext -layout. No cells skipped.
- AF detection & therapy: the sheet lists "Auto Mode Switch (AMS)" under Bradycardia Pacing; it does not use the words "AF detection". Same mapping as the other Abbott Entrant rows in Pass 134.
- SVT discrimination p.2 prints "Morphology; Discrimination (Far Field MD™ Morphology Discrimination or Original MD)" with an apparent stray semicolon; p.1 describes "Far Field MD™ morphology discrimination". The approved value recorded is "Morphology Discrimination (Far Field MD or Original MD)".
- Pacing algorithms: the sheet prints "Auto PMT Detection/Termination"; recorded as "PMT Detection/Termination" in the approved value.
- CDHFA300T multipoint_lv_pacing and rate_response_sensor were not touched and remain in the manual work queue.
- Provenance: /workspace/crm-specs/crm-features-verified.csv feature_source has one appended entry per fill, same pattern as Pass 134. The site shows only the first 4 parts of the row source list, so these new citations are hidden behind the existing "…" in the CDHFA300T source popup. Full citations are in the source CSV, this log, and pass135_accepted_fills.csv.
- data/nomen.json and preview/data/nomen.json did not change.

## Counts
- 6 cells changed, all on CDHFA300T and all from NULL; 0 other data cells changed. Rows: 1,216. Root and preview data/core.json are identical.
- Queue 1,145 -> 1,139 (Abbott 510 -> 504).
- Fill rate overall 67.1% -> 67.2% (3,070 -> 3,076 of 4,578); Abbott 57.3% -> 57.7% (845 -> 851 of 1,474); Medtronic 80.6%; BSC 57.0%; Biotronik 88.5% (incremented from the Pass 134 counts; all six are applicable active Abbott CRT-D cells).
- Current US blanks (Current-tier families, non-OUS rows): 436 -> 430; Abbott 147 -> 141.
- Header "Data pass 135 · updated 2026-12-29"; footer v1.8.45.
- 26 unit tests OK; test_v11.py ERRORS [] and mismatches 0; app/gate.sh GATE PASSED.
- deploy_pass.sh was NOT run.

Go live only on Jeff's explicit "push live" / "merge to main". Rollback target = v1.8.44 (4e233d4).
