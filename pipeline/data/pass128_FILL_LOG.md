# Pass 128 — new Jeff Drive sources (2026-12-15) — STAGED on ai/fill-pass-128 (off ai/fill-pass-127 6b0c62c), NOT live (proposed v1.8.39)
13 cells filled, all Abbott; 0 already-filled cells changed. Rules engine post-check (rules/crm.yaml via scripts/extract_fill.py --import-manual, against the pre-Pass-128 data): 13/13 EX accepted, 0 review, 0 blocked. 26 tests OK; gate PASSED.
Source for all 13: Abbott Merlin/Merlin 2 Patient Care System Help Manual, Tachycardia Devices (Avant, Gallant, Entrant, Neutrino NxT), ARTEN600344369 Rev A, 2024-12 (US, "CAUTION: Federal (USA) law"), section "Feature Capabilities Lists", Tables 41-52 (PDF pp.142-144). Each table is titled "Devices with <feature> capability" and lists exact model numbers including the B/D/T connector variants. Abbott Merlin PCS Help Manual (Avant/Gallant/Entrant/Neutrino NxT; device.report 1c92f54b) capability tables were already accepted as exact-model sources in earlier passes; that earlier copy (ARTEN100171834 Rev B) lists only the Q models.
## Cells (model | market | field | value | table)
- CDDRA300Q | US | hf_diagnostics | CorVue | Table 43 (CorVue Thoracic Impedance Monitoring)
- CDHFA300T | US | hf_diagnostics | CorVue | Table 43
- CDHFA300T | US | crt_optimization | Quadripolar Programming (nominal); SyncAV CRT | Tables 45 (Nominal Quadripolar Programming), 51 (SyncAV)
- CDHFA600B | US | hf_diagnostics | CorVue | Table 43
- CDHFA600B | US | af_detection_therapy | AF Suppression | Table 41
- CDHFA600B | US | crt_optimization | LV-Only Pacing; SyncAV Plus CRT | Tables 49, 52
- CDHFA600D | US | hf_diagnostics | CorVue | Table 43
- CDHFA600D | US | af_detection_therapy | AF Suppression | Table 41
- CDHFA600D | US | crt_optimization | LV-Only Pacing; SyncAV Plus CRT | Tables 49, 52
- CDHFA600T | OUS | hf_diagnostics | CorVue | Table 43
- CDHFA600T | OUS | af_detection_therapy | AF Suppression | Table 41
- CDHFA600T | OUS | crt_optimization | Extended Quadripolar Programming; LV-Only Pacing; SyncAV Plus CRT | Tables 44, 49, 52
- CDHFA600T | OUS | multipoint_lv_pacing | MultiPoint Pacing | Table 50
Wording follows the existing sibling cells (CDHFA300Q crt "Quadripolar Programming (nominal); SyncAV CRT"; CDHFA600Q crt/hf/af/mpp). CDHFA600B/D are not in Table 44 (Extended Quadripolar), 50 (MultiPoint) or 42 (BiV pacing during MRI), so those items are not recorded for them.
## Other new documents checked — no fills
- BSC US CRT-P PTM 51897536-001 (VISIONIST, VALITUDE, INTUA, INVIVE): INTUA V272/V273 and INVIVE V172/V173 are named by model number only on the cover and in the mechanical tables (physical fields already filled). It carries "Specific features discussed in this manual may not apply to all models" and has no feature-by-model table, so under the Pass 101/103 PTM rule it cannot fill feature cells. "LATITUDE NXT is available for the following devices: VISIONIST, VALITUDE, INTUA, INVIVE" is family-level and followed by "availability varies by region", so remote_monitoring stays blank. INTUA/INVIVE stay at 32 open cells.
- Abbott MRI-Ready systems manuals ARTEN600381891 Rev B and ARTEN600393873 Rev C: same model lists as Rev A / Rev B already in the library; only MRI scan-condition wording changed.
- Abbott Ellipse/Fortify Assura/Quadra Assura/Unify Assura manual ARTEN600240027 Rev A: near-duplicate of library ARTEN600176076 Rev C; model description tables list QC variants but no feature-by-model capability tables; SD1 C/QC rows stay blank.
- Abbott Aveir leadless manual ARTEN600406580 Rev A: capture tests are manual; no automatic capture, pacing-algorithm or AF statement per model for the open Aveir cells.
- Abbott OUS Verity ADx XL manual: every Verity row in the open queue is US (5356, 5456, 5456i, 5156, 5056, 5256); the OUS-status rows 5357M/S and 5157M/S are not in the active queue. Not used.
- Abbott Merlin PCS 3650 / Merlin 2 PCS / Merlin@home manuals, lead manuals (Quartet, UltiSynQ), clinical summaries, AVEIR coding guide, 2006 PPR: no exact-model feature statements for open gap models.
- BSC "A Closer Look" references (safety mode, magnet, stylet guide, X-ray ID): family-level behaviour/identification, not feature lists.
- Medtronic EMI guidance M987654A001B and Cobalt XT TriageHF PAS summary: no per-model feature statements for open gaps. 44 Medtronic rate_response_sensor rows left untouched (waiting on Jeff).
- Entrant af_detection_therapy (CDDRA300Q/T, CDHFA300B/D/Q/T): Entrant is not in Table 41 (AF Suppression); left blank.
## Counts
Queue 1,194 -> 1,181 (Abbott 536 -> 523; BSC 514; Medtronic 93; Biotronik 51). Fill rate overall 66.0% -> 66.3% (3,034 of 4,578); Abbott 55.6% -> 56.4% (832 of 1,474); BSC 57.0%; Medtronic 78.6%; Biotronik 87.6% (unchanged).
