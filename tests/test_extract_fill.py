"""Unit checks for the CRM rules engine (no network, no LLM). Run: python3 -m unittest discover -s tests"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts'))
import yaml
import extract_fill as x

R = x.load_rules()


def gap(**k):
    g = dict(row_id='T', vendor='Medtronic', model='DTPA2D1', brand='Visia AF', category='ICD-VR', **{'class': 'ICD-VR'},
             mkt='US', attr='af_detection_therapy', lv_quad='', current='NULL', hint='')
    g.update(k); return g


def ans(st, val='v', doc='', quote='', fp=''):
    return dict(status=st, value=val, doc_ref=doc, quote=quote, fp_from=fp)


class T(unittest.TestCase):
    def test_yaml_safe_load(self):
        d = yaml.safe_load(open(os.path.join(x.REPO, 'rules', 'crm.yaml')))
        for k in ('applicable_matrix', 'never_propagate', 'vendor_rules'):
            self.assertIn(k, d)

    def test_fp_weight_blocked(self):
        g = gap(vendor='Abbott', model='CDDRA300Q', brand='Gallant', attr='weight_g')
        self.assertEqual(x.postcheck(g, ans('FP', '70', 'base manual', 'q', 'CDDRA300'), R)['dest'], 'blocked')
        g2 = gap(attr='connector_ports')
        self.assertEqual(x.postcheck(g2, ans('FP', 'IS-1', 'x', 'q', 'DTPA2D'), R)['dest'], 'blocked')

    def test_ex_without_model_to_rv(self):
        r = x.postcheck(gap(), ans('EX', 'OptiVol', 'Visia family brochure', 'OptiVol 2.0 fluid status'), R)
        self.assertEqual(r['status'], 'RV')
        r = x.postcheck(gap(), ans('EX', 'OptiVol', 'DTPA2D1 manual p.12', 'OptiVol 2.0'), R)
        self.assertEqual((r['status'], r['dest']), ('EX', 'accepted'))

    def test_abbott_follows_standard_rules(self):
        # Jeff 2026-12-08 (pt229u): no blanket Abbott->RV; exact-model EX/NA accepted, everything else as for other vendors
        self.assertFalse(R['vendor_rules']['Abbott'].get('route_all_fills_to_review'))
        g = gap(vendor='Abbott', model='CDDRA500Q', brand='Gallant DR ICD', attr='hf_diagnostics', **{'class': 'ICD-DR'})
        r = x.postcheck(g, ans('EX', 'CorVue', 'Abbott US Merlin help 60064014 Table 79', 'Gallant DR CDDRA500Q CorVue'), R)
        self.assertEqual((r['status'], r['dest']), ('EX', 'accepted'))
        r = x.postcheck(g, ans('NA', '', 'CDDRA500Q US manual', 'CDDRA500Q has none'), R)
        self.assertEqual((r['status'], r['dest']), ('NA', 'accepted'))
        r = x.postcheck(g, ans('EX', 'CorVue', 'Gallant family brochure', 'Gallant CorVue'), R)   # no exact model -> RV
        self.assertEqual(r['status'], 'RV')
        r = x.postcheck(g, ans('EX', 'CorVue', 'CDDRA500 US manual', 'CDDRA500 CorVue'), R)       # base model only does not name CDDRA500Q
        self.assertEqual(r['status'], 'RV')
        r = x.postcheck(g, ans('EX', 'CorVue', 'abbott.com/en-gb CDDRA500Q', 'CDDRA500Q CorVue'), R)  # OUS source on a US device
        self.assertEqual(r['status'], 'RV')

    def test_slash_cover_names_each_model(self):
        # Jeff 2026-12-08 (pt229u): a cover listing 'ADDR01/03/06' names ADDR01, ADDR03 and ADDR06
        for m in ('ADDR01', 'ADDR03', 'ADDR06'):
            self.assertTrue(x.model_named(m, 'CONTRIB_244799 cover: ADAPTA ADDR01/03/06, ADDRS1/L1'), m)
        self.assertFalse(x.model_named('ADDR05', 'ADAPTA ADDR01/03/06'))
        self.assertFalse(x.model_named('ADSR03', 'ADAPTA ADDR01/03/06'))
        g = gap(vendor='Medtronic', model='ADDR03', brand='Adapta', attr='other_notable', **{'class': 'PM-DR'})
        r = x.postcheck(g, ans('EX', 'Rate Profile Optimization; Lead Monitor', 'CONTRIB_244799 cover ADDR01/03/06 sec 11.5', 'Rate Profile Optimization; Lead Monitor'), R)
        self.assertEqual((r['status'], r['dest']), ('EX', 'accepted'))

    def test_abbott_q_equivalence_narrow(self):
        # Jeff 2026-12-08 (pt230u): Merlin help manual NOTE -> a plain Q model may take its exact base's FEATURE values; nothing else
        ph = 'Models with the "Q" suffix are functionally equivalent in all respects to the same model without the "Q" suffix, except for the header.'
        doc = 'Merlin PCS Help Manual ARTEN600380541 Quadra Assura MP Technical Data NOTE: Quadra Assura MP CD3269-40, CD3269-40Q'
        g = gap(vendor='Abbott', model='CD3269-40Q', brand='Quadra Assura MP', attr='hf_diagnostics', **{'class': 'CRT-D'})
        r = x.postcheck(g, ans('FP', 'CorVue', doc, ph, 'CD3269-40'), R)
        self.assertEqual((r['status'], r['dest']), ('EX', 'accepted'))
        # physical / connector fields never copy
        for attr in ('dimensions_mm', 'volume_cc', 'weight_g', 'connector_ports'):
            g2 = gap(vendor='Abbott', model='CD3269-40Q', brand='Quadra Assura MP', attr=attr, **{'class': 'CRT-D'})
            self.assertEqual(x.postcheck(g2, ans('FP', 'v', doc, ph, 'CD3269-40'), R)['dest'], 'blocked', attr)
        # C / QC / T / D / B and non-exact-base sources stay blocked
        for m, base in (('CD3369-40C', 'CD3369-40'), ('CD3369-40QC', 'CD3369-40'), ('CD3369-40QC', 'CD3369-40C'), ('CDHFA300T', 'CDHFA300Q')):
            g3 = gap(vendor='Abbott', model=m, brand='Quadra Assura MP', attr='hf_diagnostics', **{'class': 'CRT-D'})
            self.assertEqual(x.postcheck(g3, ans('FP', 'CorVue', doc + ', ' + m + ', ' + base, ph, base), R)['dest'], 'blocked', m + base)
        self.assertEqual(x.postcheck(g, ans('FP', 'CorVue', doc, ph, 'CD3265-40'), R)['dest'], 'blocked')     # wrong sibling
        self.assertEqual(x.postcheck(g, ans('FP', 'CorVue', doc, 'same family', 'CD3269-40'), R)['dest'], 'blocked')  # statement not quoted
        # other vendors unaffected
        g4 = gap(vendor='Medtronic', model='DTPA2D1', brand='x', attr='hf_diagnostics')
        self.assertNotEqual(x.postcheck(g4, ans('FP', 'v', 'DTPA2D1', ph, 'DTPA2D'), R)['dest'], 'accepted')
        # OUS source on a US Q model still goes to review
        r = x.postcheck(g, ans('FP', 'CorVue', 'abbott.com/en-gb ' + doc, ph, 'CD3269-40'), R)
        self.assertEqual(r['status'], 'RV')

    def test_abbott_fp_limits(self):
        g = gap(vendor='Abbott', model='CDHFA300Q', brand='Gallant HF', category='CRT-D', attr='multipoint_lv_pacing', lv_quad='No', **{'class': 'CRT-D'})
        self.assertEqual(x.postcheck(g, ans('FP', 'MultiPoint', 'm', 'q', 'CDHFA300'), R)['dest'], 'blocked')  # quad feature onto IS-1
        g = gap(vendor='Abbott', model='CDHFA300Q', brand='Gallant HF', attr='rate_response_sensor')
        self.assertEqual(x.postcheck(g, ans('FP', 'Accelerometer', 'm', 'q', 'CDHFA300'), R)['dest'], 'blocked')  # hardware sensor
        g = gap(vendor='Abbott', model='CDHFA300Q', brand='Gallant HF', attr='hf_diagnostics')
        self.assertEqual(x.postcheck(g, ans('FP', 'CorVue', 'm', 'q', 'CDHFA500'), R)['dest'], 'blocked')  # not its base

    def test_biotronik_atp_hold(self):
        for b in ('Ilivia Neo 7 VR-T', 'Intica 7 HF-T QP'):
            g = gap(vendor='Biotronik', model='429525', brand=b, attr='atp_during_charging')
            r = x.postcheck(g, ans('EX', 'ATP One Shot', '429525 US manual', '429525 ATP One Shot'), R)
            self.assertEqual(r['status'], 'RV')

    def test_medtronic_quad_mpp_hold(self):
        for b in ('Claria MRI Quad CRT-D', 'Amplia MRI Quad', 'Compia MRI Quad', 'Cobalt XT HF Quad', 'Crome HF Quad', 'Percepta Quad', 'Serena Quad', 'Solara Quad'):
            g = gap(model='DTMA2QQ', brand=b, category='CRT-D', attr='multipoint_lv_pacing', lv_quad='Yes', **{'class': 'CRT-D'})
            r = x.postcheck(g, ans('EX', 'MultiPoint Pacing', 'DTMA2QQ manual', 'DTMA2QQ MultiPoint'), R)
            self.assertEqual(r['status'], 'RV', b)

    def test_medtronic_activity_map(self):
        g = gap(model='DVPA2D1', brand='Visia AF', attr='rate_response_sensor')
        r = x.postcheck(g, ans('EX', 'sensed patient activity', 'DVPA2D1 manual', 'DVPA2D1 rate response based on sensed patient activity'), R)
        self.assertEqual((r['status'], r['value']), ('RV', 'Activity sensor'))

    def test_bsc_family_rg_rejected(self):
        g = gap(vendor='Boston Scientific', model='D433', brand='Resonate EL ICD', attr='hf_diagnostics')
        r = x.postcheck(g, ans('EX', 'HeartLogic', 'RG 360197-004 for D433', 'D433 HeartLogic'), R)
        self.assertEqual(r['dest'], 'blocked')

    def test_ous_source_on_us_device(self):
        r = x.postcheck(gap(), ans('EX', 'OptiVol', 'medtronic.com/en-GB DTPA2D1 manual', 'DTPA2D1 OptiVol'), R)
        self.assertEqual(r['status'], 'RV')
        r = x.postcheck(gap(mkt='OUS'), ans('EX', 'OptiVol', 'medtronic.com/en-GB DTPA2D1 manual', 'DTPA2D1 OptiVol'), R)
        self.assertEqual(r['status'], 'EX')

    def test_llm_na_needs_model_quote(self):
        self.assertEqual(x.postcheck(gap(), ans('NA', '', 'brochure', ''), R)['status'], 'RV')

    def test_never_overwrite(self):
        self.assertEqual(x.postcheck(gap(current='CorVue'), ans('EX', 'x', 'DTPA2D1', 'DTPA2D1'), R)['dest'], 'blocked')

    def test_matrix_prefilter(self):
        self.assertTrue(x.prefilter(gap(**{'class': 'ICM'}, attr='capture_management'), R)[0])
        self.assertTrue(x.prefilter(gap(**{'class': 'CRT-P'}, attr='multipoint_lv_pacing', lv_quad='No'), R)[0])
        self.assertFalse(x.prefilter(gap(**{'class': 'CRT-P'}, attr='multipoint_lv_pacing', lv_quad='Yes'), R)[0])
        self.assertFalse(x.prefilter(gap(**{'class': 'PM-DR'}, attr='af_detection_therapy'), R)[0])
        self.assertFalse(x.prefilter(gap(**{'class': 'CRT-P'}, attr='hf_diagnostics'), R)[0])
        na, why, soft = x.prefilter(gap(**{'class': 'PM-SR'}, attr='hf_diagnostics'), R)
        self.assertTrue(na and soft)

    def test_batching_25_30(self):
        b = x.batches(list(range(100)), 28)
        self.assertEqual([len(i) for i in b], [28, 28, 28, 16])
        self.assertEqual(len(x.batches(list(range(60)), 10)[0]), 25)
        self.assertEqual(x.to_line(gap(hint='a|b')).count('|'), 6)

    # ---------------- Jeff 2026-12-08 decisions ----------------
    def test_d1_biotronik_cites_pass105(self):
        g = gap(vendor='Biotronik', model='429525', brand='Ilivia Neo 7 VR-T', attr='atp_during_charging')
        r = x.postcheck(g, ans('EX', 'ATP One Shot', '429525 US manual', '429525 ATP One Shot'), R)
        self.assertEqual(r['status'], 'RV'); self.assertIn('Pass 105', '; '.join(r['reasons'])); self.assertNotIn('122', '; '.join(r['reasons']))
        self.assertNotIn('Pass122', R['vendor_rules']['Biotronik']['ref'])

    def test_d2_activity_sensor_mapping_rv(self):
        g = gap(model='DDPA2D1', brand='Cobalt XT DR MRI SureScan', category='ICD-DR', attr='rate_response_sensor', **{'class': 'ICD-DR'})
        r = x.postcheck(g, ans('EX', 'sensed patient activity', 'DDPA2D1 US manual', 'DDPA2D1 adjusts in response to changes in sensed patient activity'), R)
        self.assertEqual((r['status'], r['value'], r['dest']), ('RV', 'Activity sensor', 'review'))

    def test_d3_sd5_exact_scope(self):
        for m in ('DTMA2D1', 'DTMA2QQ'):
            g = gap(model=m, brand='Claria MRI CRT-D SureScan', category='CRT-D', attr='multipoint_lv_pacing', lv_quad='Yes', **{'class': 'CRT-D'})
            r = x.postcheck(g, ans('EX', 'MultiPoint Pacing', f'{m} US manual', f'{m} MultiPoint Pacing'), R)
            self.assertEqual(r['status'], 'RV', m); self.assertIn('SD5', '; '.join(r['reasons']))

    def test_d3_quad_mpp_hold_always_rv(self):
        brands = [('DTMA1QQ', 'Claria MRI Quad CRT-D'), ('DTMB1QQ', 'Amplia MRI Quad'), ('DTMC1QQ', 'Compia MRI Quad'), ('DTPA2QQ', 'Cobalt XT HF Quad'),
                  ('DTPC2QQ', 'Crome HF Quad'), ('W4TR01', 'Percepta Quad'), ('W4TR02', 'Serena Quad'), ('W4TR03', 'Solara Quad')]
        for m, b in brands:
            g = gap(model=m, brand=b, category='CRT-D', attr='multipoint_lv_pacing', lv_quad='Yes', **{'class': 'CRT-D'})
            r = x.postcheck(g, ans('EX', 'MultiPoint Pacing', f'{m} US manual', f'{m} MultiPoint Pacing'), R)   # exact-model US source: still RV (Jeff pt224u)
            self.assertEqual((r['status'], r['dest']), ('RV', 'review'), m)
            r = x.postcheck(g, ans('EX', 'MultiPoint Pacing', 'family brochure', 'MultiPoint Pacing available'), R)   # model not named
            self.assertEqual(r['status'], 'RV', m)
            r = x.postcheck(g, ans('EX', 'MultiPoint Pacing', f'medtronic.com/en-GB {m} manual', f'{m} MultiPoint Pacing'), R)   # OUS source
            self.assertEqual(r['status'], 'RV', m)
            r = x.postcheck(g, ans('RV', '', '', ''), R)
            self.assertEqual(r['status'], 'RV', m)

    def test_d4_abbott_fp_blocked_sd1(self):
        for attr in ('hf_diagnostics', 'pacing_algorithms', 'weight_g', 'dimensions_mm', 'volume_cc', 'connector_ports'):
            g = gap(vendor='Abbott', model='CDDRA300Q', brand='Entrant DR ICD', attr=attr, **{'class': 'ICD-DR'})
            self.assertEqual(x.postcheck(g, ans('FP', 'v', 'CDDRA300 manual', 'q', 'CDDRA300'), R)['dest'], 'blocked', attr)
        g = gap(vendor='Abbott', model='CDDRA300Q', brand='Entrant DR ICD', attr='hf_diagnostics', **{'class': 'ICD-DR'})
        r = x.postcheck(g, ans('EX', 'CorVue', 'CDDRA300Q US manual', 'CDDRA300Q CorVue'), R)   # exact-variant source -> EX (blanket Abbott review retired pt229u)
        self.assertEqual((r['status'], r['dest']), ('EX', 'accepted'))
        for c in ('dimensions_mm', 'volume_cc', 'weight_g', 'header_connectors'):
            self.assertIn(c, R['never_propagate'])

    def test_d5_abbott_matrix_na_stays_auto_na(self):
        g = gap(vendor='Abbott', model='CDVRA500Q', brand='Gallant VR ICD', attr='af_detection_therapy')
        self.assertTrue(x.prefilter(g, R)[0])

    def test_d6_pm_sr_svt_excluded(self):
        self.assertTrue(x.prefilter(gap(**{'class': 'PM-SR'}, attr='svt_discrimination'), R)[0])

    def test_d6_icd_vr_hf_soft(self):
        g = gap(vendor='Boston Scientific', model='D433', brand='Resonate EL ICD', attr='hf_diagnostics')
        na, why, soft = x.prefilter(g, R)
        self.assertTrue(na and soft)
        r = x.postcheck(g, ans('EX', 'HeartLogic', 'D433 US spec sheet', 'D433 HeartLogic'), R)
        self.assertEqual((r['status'], r['dest']), ('RV', 'review'))
        r = x.postcheck(g, ans('NA', '', 'D433 US spec sheet', 'D433 has no HF diagnostics'), R)   # answer agrees with the matrix N/A
        self.assertEqual(r['status'], 'NA')
        for cls in ('PM-DR', 'CRT-P', 'CRT-D', 'ICD-DR', 'ICM'):
            self.assertFalse(x.prefilter(gap(**{'class': cls}, attr='hf_diagnostics'), R)[0], cls)

    def test_parse_reply(self):
        a = x.parse_reply('MDT-X-hf|ex|OptiVol|doc|q|\njunk')
        self.assertEqual(a['MDT-X-hf']['status'], 'EX')


    def test_hf_open_on_unaddressed_classes(self):
        for cls in ('PM-VDDR', 'Leadless-PM', 'S-ICD', 'EV-ICD', 'ICD-VR-DX', 'PM-DR', 'CRT-P', 'CRT-D', 'ICD-DR', 'ICM'):
            m = R['applicable_matrix'][cls]
            self.assertIn('hf_diagnostics', m['applicable'], cls)
            self.assertNotIn('hf_diagnostics', m['excluded'], cls)
            self.assertNotIn('hf_diagnostics', m.get('unless_documented', []), cls)
            self.assertFalse(x.prefilter(gap(**{'class': cls}, attr='hf_diagnostics'), R)[0], cls)
        self.assertIn('Jeff 2026-12-08 (pt224u): left open for research on PM-VDDR, Leadless-PM, S-ICD, EV-ICD and ICD-VR-DX',
                      open(os.path.join(x.REPO, 'rules', 'crm.yaml')).read())


if __name__ == '__main__':
    unittest.main()
