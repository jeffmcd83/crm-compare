# Pass 133 (v1.8.43): 7 Biotronik fills. Staged on branch pass-133-biotronik-fills (off main 09d2b8b = v1.8.42); Jeff approved push live 2026-12-25 (t285u) with Amvia wording change.

Jeff 2026-12-25 (pt284u): "Yea double check their findings. But I agree with them" — verify Gemini's 7 Biotronik findings against the official US manuals, stage only.

## Cells (all were NULL)
| model | brand | column | new value | source | page | quote |
|---|---|---|---|---|---|---|
| 436066 | BIOMONITOR III | hf_diagnostics | HRV | ImplCardMon_BioMonitor3_BioMonitor3_US_C.pdf, M4220-C 12/20 | §6.3.1 printed p.32 (PDF p.38) | "Heart rate variability is calculated using SDANN." |
| 450218 | BIOMONITOR IIIm | hf_diagnostics | HRV | ImplCardMon_BioMonitor3m_BioMonitor3m_US_B.pdf, M4224-B 12/20 | §6.3.1 printed p.36 (PDF p.44) | "Heart rate variability is calculated using SDANN." |
| 471155 | BIOMONITOR IV | hf_diagnostics | HRV | ImplCardMon_BioMonitor4_BioMonitor4_US_C.pdf, M4235-C 03/26 | §6.3.1 printed p.36 (PDF p.42) | "Heart rate variability is calculated using SDANN." |
| 436066 | BIOMONITOR III | other_notable | Asystole detection | M4220-C | Ch.2 Indications printed p.3 (PDF p.9); §5.1.6 p.22 | "The BIOMONITOR III is indicated to detect the following cardiac arrhythmias: ... asystole" |
| 450218 | BIOMONITOR IIIm | other_notable | Asystole detection | M4224-B | Ch.2 Indications printed p.3 (PDF p.11); §5.1.6 p.24 | "The BIOMONITOR IIIm is indicated to detect the following cardiac arrhythmias: ... Asystole" |
| 460158 | Amvia Sky HF-T QP | multipoint_lv_pacing | Single-pole LV pacing only | Pacemaker_iPace_Amvia-Sky-HF-T_US_A.pdf, M4245-A 02/26 | Ch.14 Table 40 p.133; §5.8 Table 14 p.45; §5.4.1 Table 5 p.25 | 20 LV pacing vectors listed, one polarity programmed; single "Right/Left Ventricle" amplitude/pulse width; no MultiPole/MPP text anywhere |
| 460162 | Amvia Edge HF-T QP | multipoint_lv_pacing | Single-pole LV pacing only | same | same | same |

## Notes
- HRV: each BIOMONITOR manual is model-specific and lists its order number. HRV is listed under "6.3 Activity" diagnostics and in the Home Monitoring "Physiologic data" list; none of the three manuals calls it a heart-failure diagnostic. Value `HRV` follows the ICM convention (LINQ II `HRV; Cardiac Compass`, Reveal LINQ `Cardiac Compass; HRV`). Patient activity is not added (activity already in icm_sensors / icm_diagnostics).
- other_notable: BIOMONITOR IV 471155 = `Pause detection`; its manual says "Pause". III and IIIm manuals say "Asystole", so the value uses the manual's own term, `Asystole detection`. Bigeminy rejection, ectopy rejection, SensingConsult, ProgramConsult are already represented in ICM columns (icm_fp_reduction, icm_rfm_presets) and were not duplicated.
- Amvia wording (Jeff t285u, 2026-12-25): "If it only has single pole- then you can say that instead of n/a...push live." 460158 and 460162 multipoint_lv_pacing changed from the staged N/A to `Single-pole LV pacing only`. Fill counts unchanged.
- Amvia MPP caveat (staging note): M4245-A covers 460158, 460162 and 460159 (order table p.133). It describes single-site LV pacing only, but unlike the Rivacor manual (Pass 132) it never explicitly says MultiPole Pacing is not applicable. N/A is staged on the single-site evidence plus Jeff's agreement (pt284u); Jeff should confirm this reading before "push live".

## Counts
- 7 cells changed; 0 other data cells changed.
- Queue 1,171 -> 1,164 (Biotronik 50 -> 43).
- Fill rate overall 66.5% -> 66.6% (3,044 -> 3,051 of 4,578); Biotronik 87.7% -> 88.5% (772 -> 779 of 880); Abbott 57.1%; BSC 57.0%; Medtronic 78.6%.
- Current US blanks (Current-tier families, non-OUS rows): 462 -> 455; Biotronik 18 -> 11; excluding Abbott pre-Bluetooth RF families 359 -> 352.
- Header "Data pass 133 · updated 2026-12-25"; footer v1.8.43.
- 26 unit tests OK; app/gate.sh GATE PASSED.
