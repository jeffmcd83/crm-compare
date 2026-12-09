# Pass 127 — Abbott Q-suffix equivalence (Jeff 2026-12-08 9:56 PM ET, pt230u) — STAGED on ai/fill-pass-127, NOT live (proposed v1.8.38)
Jeff approved: (1) the 2015 US Merlin Help Manual 60064014/A is a valid source (used in Pass 126 phase 2, already live in v1.8.37); (2) the manual's statement that Q-suffix models are "functionally equivalent" to the base model may fill Abbott Q-variant FEATURE rows.
18 cells filled; 0 already-filled cells changed. Engine postcheck: 18/18 accepted (Abbott q_equivalence rule). Rule: rules/crm.yaml vendor_rules.Abbott.q_equivalence (plain ^CD####-##Q$ models only; source = exact model minus trailing Q; feature fields only - dimensions/volume/weight/connectors/MRI stay never_propagate; statement quote + both models must appear in the citation; OUS rule, naming check and SD1 for C/QC/T/D/B unchanged). Test: test_abbott_q_equivalence_narrow.
Source: Abbott Merlin/Merlin 2 PCS Help Manual, Bradycardia and Tachycardia Devices, ARTEN600380541 Rev A (US, "CAUTION: Federal (USA) law", (c) 2025/2026 Abbott) — https://manuals.eifu.abbott/content/dam/av/manuals-eifu/global/US/en/ARTEN600380541_A.PDF — section: Quadra Assura and Quadra Assura MP Devices Technical Data, NOTE (PDF p.236). Quoted: "NOTE: Models with the "Q" suffix are functionally equivalent in all respects to the same model without the "Q" suffix, except for the header." and the applicability list "The tables below are applicable to the following Quadra Assura device models: ... Quadra Assura MP CD3269-40, Quadra Assura MP CD3269-40Q, Quadra Assura MP CD3369-40 ... Quadra Assura MP CD3369-40Q".
Corroboration (not used as the source): the same NOTE appears in the 2015 manual 60064014/A technical-data sections for Current Accel, Ellipse, Fortify, Fortify Assura.
## Counts by family / field
- Abbott | QUADRA ASSURA MP CRT-D | af_detection_therapy: 1
- Abbott | QUADRA ASSURA MP CRT-D | atp_during_charging: 1
- Abbott | QUADRA ASSURA MP CRT-D | capture_management: 1
- Abbott | QUADRA ASSURA MP CRT-D | crt_optimization: 1
- Abbott | QUADRA ASSURA MP CRT-D | hf_diagnostics: 1
- Abbott | QUADRA ASSURA MP CRT-D | multipoint_lv_pacing: 1
- Abbott | QUADRA ASSURA MP CRT-D | noise_oversensing_algorithms: 1
- Abbott | QUADRA ASSURA MP CRT-D | other_notable: 1
- Abbott | QUADRA ASSURA MP CRT-D | remote_monitoring: 1
- Abbott | Quadra Assura MP CRT-D | af_detection_therapy: 1
- Abbott | Quadra Assura MP CRT-D | atp_during_charging: 1
- Abbott | Quadra Assura MP CRT-D | capture_management: 1
- Abbott | Quadra Assura MP CRT-D | crt_optimization: 1
- Abbott | Quadra Assura MP CRT-D | hf_diagnostics: 1
- Abbott | Quadra Assura MP CRT-D | multipoint_lv_pacing: 1
- Abbott | Quadra Assura MP CRT-D | noise_oversensing_algorithms: 1
- Abbott | Quadra Assura MP CRT-D | other_notable: 1
- Abbott | Quadra Assura MP CRT-D | remote_monitoring: 1
## Cells (model | field | value | copied from)
- CD3369-40Q | hf_diagnostics | CorVue Thoracic Impedance Monitoring | CD3369-40 (exact base, same value)
- CD3369-40Q | crt_optimization | Auto VectSelect Quartet Test; QuickOpt; SyncAV CRT | CD3369-40 (exact base, same value)
- CD3369-40Q | multipoint_lv_pacing | MultiPoint Pacing | CD3369-40 (exact base, same value)
- CD3369-40Q | af_detection_therapy | AT/AF Alert Triggers; Enhanced AT/AF Diagnostics | CD3369-40 (exact base, same value)
- CD3369-40Q | atp_during_charging | ATP Prior to and While Charging | CD3369-40 (exact base, same value)
- CD3369-40Q | noise_oversensing_algorithms | Low Frequency Attenuation; SecureSense RV Lead Noise Discrimination | CD3369-40 (exact base, same value)
- CD3369-40Q | capture_management | ACap Confirm; BiVCap Confirm | CD3369-40 (exact base, same value)
- CD3369-40Q | remote_monitoring | RF Telemetry | CD3369-40 (exact base, same value)
- CD3369-40Q | other_notable | DecisionTx Programming; DynamicTx Over-Current Detection; Patient Notifier | CD3369-40 (exact base, same value)
- CD3269-40Q | hf_diagnostics | CorVue Thoracic Impedance Monitoring | CD3269-40 (exact base, same value)
- CD3269-40Q | crt_optimization | QuickOpt; SyncAV CRT | CD3269-40 (exact base, same value)
- CD3269-40Q | multipoint_lv_pacing | MultiPoint Pacing | CD3269-40 (exact base, same value)
- CD3269-40Q | af_detection_therapy | AT/AF Alert Triggers; Enhanced AT/AF Diagnostics | CD3269-40 (exact base, same value)
- CD3269-40Q | atp_during_charging | ATP Prior to and While Charging | CD3269-40 (exact base, same value)
- CD3269-40Q | noise_oversensing_algorithms | Low Frequency Attenuation; SecureSense RV Lead Noise Discrimination | CD3269-40 (exact base, same value)
- CD3269-40Q | capture_management | ACap Confirm; BiVCap Confirm | CD3269-40 (exact base, same value)
- CD3269-40Q | remote_monitoring | RF Telemetry | CD3269-40 (exact base, same value)
- CD3269-40Q | other_notable | DecisionTx Programming; Patient Notifier | CD3269-40 (exact base, same value)
## Not filled (SD1 stays): CD3369-40C ×9 and CD3369-40QC ×9 (C / QC not covered by the Q statement), CD1411-36C noise_oversensing_algorithms ×1 (held; manual typo CD1377-36C). Other Q models (e.g. CD3211-36Q, CD3265-40Q, CD3365-40Q, Gallant/Entrant/Neutrino Q) have a blank base cell or no base model, so nothing to copy.
