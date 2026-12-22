# Pass 129 — new Jeff Drive sources (2026-12-20) — STAGED on ai/fill-pass-129 (off main 5200475), NOT live (proposed v1.8.40)

6 cells filled, all Abbott OUS (CDHFA600Q); 0 already-filled cells changed. Rules engine post-check (rules/crm.yaml via scripts/extract_fill.py --import-manual against pre-Pass-129 data): 6/6 EX accepted, 0 review, 0 blocked.

## Source
- Abbott Neutrino NxT Cardiac Resynchronization Therapy Defibrillator (CRT-D) Model CDHFA600Q Product Specification Sheet, MAT-2204444 v1.0, 2022 (abbott_neutrino-nxt-cdhfa600q_spec-sheet_MAT-2204444-v1.0_OUS.pdf; OUS / "Item approved for India use only"). Permitted solely because CDHFA600Q is an OUS device (Active (OUS)).

## Cells (model | market | field | value)
- CDHFA600Q | OUS | svt_discrimination | AV Rate Branch; Chamber Onset; Sudden Onset; Interval Stability; AV Association; Morphology Discrimination (Far Field MD or Original MD)
- CDHFA600Q | OUS | atp_during_charging | ATP While Charging; ATP Prior to Charging
- CDHFA600Q | OUS | noise_oversensing_algorithms | SecureSense RV Lead Noise Discrimination; Low Frequency Attenuation
- CDHFA600Q | OUS | pacing_algorithms | Rest Rate; Rate Hysteresis with Search; Rate Responsive AV Delay; Rate Responsive PVARP; PAC Response; Auto Mode Switch (AMS); PMT Detection/Termination
- CDHFA600Q | OUS | rate_response_sensor | Activity sensor
- CDHFA600Q | OUS | capture_management | ACap Confirm; RVCap Confirm; LVCap 1 Confirm; LVCap 2 Confirm

## Other 13 new CRM Drive documents checked — 0 new fills
- BSC 360199-003 (US ICD PTM) & 52295940-001 (US ICD RG) & 359406-001 (OUS CRT-D RG): all carry "Some model numbers may contain fewer features; for those devices, disregard..." and have no feature-by-model table (Pass 101/103 PTM/RG rule); physical fields already filled.
- BSC 51114093-002 (US HeartLogic PTG): lists exact models D500-D533 and G524-G548, all of which already have hf_diagnostics filled.
- BSC 51630681-001 (US HeartLogic Clinical Summary): clinical post-approval study summary, no per-model open gap statements.
- BSC 52030547-001 (US ImageReady Tachy MRI TG): all MRI-conditional models covered already have MRI fields filled; remaining BSC field_strength_tesla blanks are non-MRI models.
- BSC 92059496-020 (US LATITUDE 3300 Supplement) & 92418465-001 (US ImageReady Pacing Patient Guide): programmer supplement / patient guide; 0 open gap models named.
- Abbott ARTEN600166736_A (Merlin PSA EX3100), ARTEN600284318_C (Aveir DR i2i US PMA Clinical Summary), ARTEN600393325_A (Aveir Introducer), ARTEN600403270_A (Aveir Link Module LSL02), ARTMT600174816_A (Aveir Retrieval Catheter LSCR111): accessories/clinical summary/PSA; no per-model feature statements for open Aveir cells (af_detection_therapy, pacing_algorithms, capture_management).
- 9 non-CRM PDFs uploaded into Drive CRM/ were identified by text inspection and NOT indexed into crm/: 5 Abbott EP docs (TactiCath, Inquiry, Fast-Cath x3), 3 Abbott Structural Heart docs (Trifecta GT, Trifecta Sizer Set, Amplatzer Septal Occluder), and 1 HeartMate II LVAS IFU (out of scope).

## Counts
Queue 1,181 -> 1,175 (Abbott 523 -> 517; BSC 514; Medtronic 93; Biotronik 51). Fill rate overall 66.3% -> 66.4% (3,040 of 4,578); Abbott 56.4% -> 56.9% (838 of 1,474).
