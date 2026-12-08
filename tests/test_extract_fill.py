"""Unit checks for the CRM rules engine (no network, no LLM). Run: python3 -m unittest discover -s tests"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts'))
import yaml
import extract_fill as x

R = x.load_rules()


def gap(**k):
    g = dict(row_id='T', vendor='Medtronic', model='DTPA2D1', brand='Visia AF', category='ICD-VR', **{'class': 'ICD-VR'},
             mkt='US', attr='hf_diagnostics', lv_quad='', current='NULL', hint='')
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

    def test_abbott_always_rv(self):
        g = gap(vendor='Abbott', model='CDVRA500Q', brand='Gallant', attr='hf_diagnostics')
        for a in (ans('EX', 'CorVue', 'CDVRA500Q US manual', 'CDVRA500Q CorVue'), ans('NA', '', 'CDVRA500Q', 'CDVRA500Q has none'),
                  ans('FP', 'CorVue', 'CDVRA500 manual', 'q', 'CDVRA500')):
            r = x.postcheck(g, a, R)
            self.assertEqual((r['status'], r['dest']), ('RV', 'review'), a)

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

    def test_parse_reply(self):
        a = x.parse_reply('MDT-X-hf|ex|OptiVol|doc|q|\njunk')
        self.assertEqual(a['MDT-X-hf']['status'], 'EX')


if __name__ == '__main__':
    unittest.main()
