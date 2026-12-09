#!/usr/bin/env python3
"""CRM gap-fill extraction with a deterministic rules engine (Jeff 2026-12-07, branch ai/add-rules-engine).

Reads the verified CSVs in /workspace/crm-specs READ-ONLY. Never writes to /workspace/crm-specs, the live site data/
folder, or main. Outputs go to --data-dir (default: <repo>/pipeline/data).

Flow per gap (active model x feature column that is NULL):
  1. Python pre-filter: (device_type, attr) not in rules/crm.yaml applicable_matrix -> NA (0 LLM tokens).
  2. Remaining gaps are batched 25-30 per call as pipe lines  row_id|vendor|class|model|mkt|attr|hint
     and sent to an injectable backend that replies  row_id|status|value|doc_ref|quote|fp_from
     with status EX / FP / NA / RV.
  3. Deterministic post-check (postcheck()) before anything is written:
     never_propagate FP -> blocked; EX without the exact model in doc_ref/quote -> RV; vendor rules; OUS rule.
  4. Verified EX/NA -> data/accepted_fills.csv ; RV/FP -> data/review_queue.tsv ; blocked -> data/blocked.tsv ;
     matrix NA -> data/auto_na_rows.csv.  Nothing is applied to the guide's CSVs; that stays a separate,
     Jeff-approved step (standing deployment rule).

Flags:
  --export-manual            0 tokens: data/manual_work_queue.csv (NA rows removed) + data/auto_na_rows.csv
  --import-manual FILE       run a filled manual queue (.csv/.tsv) or the CRM_Gap_Research .xlsx through the post-check
  --dry-run                  print the diff + summary, write nothing (stub backend allowed only here)
  --sample N | --rows ID,..  limit the run (dry-run test: --dry-run --sample 10)
  --backend stub|cmd:<shell command>   injectable LLM layer (cmd gets the prompt on stdin, returns reply lines on stdout)
"""
import argparse, csv, json, os, re, subprocess, sys
from collections import Counter, OrderedDict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS = '/workspace/crm-specs/'
VCODE = {'Abbott': 'ABT', 'Biotronik': 'BIO', 'Boston Scientific': 'BSC', 'Medtronic': 'MDT'}
NULLS = ('', 'NULL', None)
STATUSES = ('EX', 'FP', 'NA', 'RV')


def load_rules(path=None):
    import yaml
    with open(path or os.path.join(REPO, 'rules', 'crm.yaml')) as fh:
        return yaml.safe_load(fh)


# ----------------------------------------------------------------------------- data
def load_data(specs=SPECS):
    F = OrderedDict((r['model_number'], r) for r in csv.DictReader(open(specs + 'crm-features-verified.csv')))
    A = {r['model_number']: r for r in csv.DictReader(open(specs + 'crm-all-verified.csv'))}
    DM = json.load(open(specs + 'sources/pass125/device_market.json'))
    hints = {}
    p = specs + 'reports/feature_gap_active_blanks.csv'
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            hints[(r['model_number'], r['feature_column'])] = (r['reason_code'], r['reason_note'])
    return F, A, DM, hints


def market(model, A, DM):
    st = A[model]['commercial_status']
    cls = (DM.get(model) or {}).get('class')
    if st in ('Active (OUS)', 'OUS') or cls == 'OUS':
        return 'OUS'
    return 'US (dual)' if cls == 'DUAL' else 'US'


def device_type(f, a):
    cat, ch = f['device_category'], (a.get('chamber_configuration') or '')
    if cat == 'Pacemaker':
        return 'PM-DR' if re.search(r'\b(Dual|DR)\b', ch) else 'PM-SR'
    if cat == 'ICD-VR' and 'DX' in ch:
        return 'ICD-VR-DX'
    return cat


def clean(s, n=120):
    s = re.sub(r'\s+', ' ', (s or '').replace('|', '/')).strip()
    return s[:n]


def build_gaps(rules, specs=SPECS, scope='report'):
    """scope='report': the established active applicable blank list (reports/feature_gap_active_blanks.csv, 1,651 cells
    at Pass125), re-checked against the current CSVs. scope='raw': every NULL feature cell on an Active model."""
    F, A, DM, hints = load_data(specs)
    cols = [c for c in rules['feature_columns'] if c != 'lv_quadripolar']   # lv_quadripolar is hardware (connector), not a gap column
    gaps = []
    for m, f in F.items():
        a = A.get(m, {})
        if not (a.get('commercial_status') or '').startswith('Active'):
            continue
        for c in cols:
            if scope == 'report' and (m, c) not in hints:
                continue
            if f[c] in NULLS:
                rc, note = hints.get((m, c), ('', ''))
                gaps.append({
                    'row_id': f"{VCODE[f['manufacturer']]}-{m}-{c}", 'vendor': f['manufacturer'], 'model': m,
                    'brand': f['brand_name'], 'category': f['device_category'], 'class': device_type(f, a),
                    'mkt': market(m, A, DM), 'attr': c, 'lv_quad': f['lv_quadripolar'],
                    'connectors': a.get('connector_ports', ''), 'current': f[c],
                    'hint': clean((rc + ': ' if rc else '') + note), 'reason_code': rc})
    return gaps


# ----------------------------------------------------------------------------- 1. pre-filter (0 tokens)
def prefilter(gap, rules):
    """Return (is_na, reason, soft)."""
    m = rules['applicable_matrix'].get(gap['class'])
    if m is None:
        return False, '', False
    a = gap['attr']
    if a in m.get('excluded', []):
        soft = a in m.get('unless_documented', [])
        return True, f"matrix: {a} not applicable to {gap['class']}" + (' (unless the exact model documents it)' if soft else ''), soft
    if a in m.get('excluded_if_lv_bipolar', []) and gap.get('lv_quad') == 'No':
        return True, f"matrix: {a} not applicable to {gap['class']} with a bipolar (IS-1/LV-1) LV port", False
    return False, '', False


# ----------------------------------------------------------------------------- 2. batching + backend
PROMPT_HEAD = """You fill CRM device feature gaps. Use only official, exact-model sources (US sources for US/dual devices).
One reply line per input line, exactly: row_id|status|value|doc_ref|quote|fp_from
status: EX = exact-model source states it (doc_ref/quote must contain the model number); FP = copied from base model fp_from;
NA = not applicable to this device (quote required); RV = unsure / needs review. Leave value empty unless EX/FP. No other text.
Input lines: row_id|vendor|class|model|mkt|attr|hint
"""


def to_line(g):
    return '|'.join(str(g[k]).replace('|', '/') for k in ('row_id', 'vendor', 'class', 'model', 'mkt', 'attr', 'hint'))


def batches(items, size):
    size = max(25, min(30, size))
    return [items[i:i + size] for i in range(0, len(items), size)]


def make_prompt(batch):
    return PROMPT_HEAD + '\n'.join(to_line(g) for g in batch) + '\n'


def stub_backend(prompt, batch):
    """Dry-run only. Synthetic replies that exercise each post-check path; values are tagged [STUB] and are not real data."""
    out = []
    for i, g in enumerate(batch):
        k = i % 5
        if k == 0:
            out.append([g['row_id'], 'EX', '[STUB] value', f"STUB-DOC for {g['model']}", f"[STUB] model {g['model']} lists it", ''])
        elif k == 1:
            out.append([g['row_id'], 'EX', '[STUB] value', 'STUB family brochure', '[STUB] family-level text', ''])
        elif k == 2:
            out.append([g['row_id'], 'FP', '[STUB] base value', 'STUB base-model manual', '[STUB]', g['model'][:-1]])
        elif k == 3:
            out.append([g['row_id'], 'NA', '', f"STUB-DOC {g['model']}", f"[STUB] {g['model']} has no such feature", ''])
        else:
            out.append([g['row_id'], 'RV', '', '', '', ''])
    return '\n'.join('|'.join(x) for x in out)


def get_backend(spec, dry):
    if spec == 'stub':
        if not dry:
            sys.exit('stub backend is dry-run only')
        return stub_backend
    if spec and spec.startswith('cmd:'):
        cmd = spec[4:]
        return lambda prompt, batch: subprocess.run(cmd, shell=True, input=prompt, capture_output=True, text=True, check=True).stdout
    sys.exit('no backend: pass --backend cmd:<command> (real LLM) or use --dry-run (stub)')


def parse_reply(text):
    ans = {}
    for ln in (text or '').splitlines():
        p = ln.strip().split('|')
        if len(p) < 2 or not p[0]:
            continue
        p += [''] * (6 - len(p))
        ans[p[0]] = {'status': p[1].strip().upper(), 'value': p[2].strip(), 'doc_ref': p[3].strip(), 'quote': p[4].strip(), 'fp_from': p[5].strip()}
    return ans


# ----------------------------------------------------------------------------- 3. deterministic post-check
def norm(s):
    return re.sub(r'[\s\-_/]', '', (s or '').upper())


SLASH_RE = re.compile(r'\b([A-Z]{2,}[A-Z0-9-]*?)(\d{2})((?:/\d{2})+)\b')


def expand_slash(text):
    """Cover shorthand like 'ADDR01/03/06' names each model: ADDR01, ADDR03, ADDR06 (Jeff 2026-12-08, pt229u)."""
    def rep(m):
        stem, first, rest = m.group(1), m.group(2), m.group(3)
        return ' '.join(stem + x for x in [first] + rest.strip('/').split('/'))
    return SLASH_RE.sub(rep, (text or '').upper())


def model_named(model, *texts):
    nm = norm(model)
    return any(nm and (nm in norm(t) or nm in norm(expand_slash(t))) for t in texts)


def q_equivalent_ok(qe, gap, ans, rules):
    """Narrow Abbott Q-suffix equivalence (Jeff 2026-12-08, pt230u). True only when ALL hold: model is a plain '...Q' model (regex; never C / QC / other
    suffixes), the copy source is exactly the same model number without the trailing Q, the field is a feature field (never_propagate fields are
    blocked before this is called), and the doc/quote carries the manual's own statement and names both the Q model and its base model."""
    model, attr = gap['model'], gap['attr']
    doc, quote, fpf = ans.get('doc_ref', ''), ans.get('quote', ''), ans.get('fp_from', '')
    if attr not in qe.get('fields', []) or attr in rules['never_propagate_columns']:
        return False
    if not re.match(qe['model_regex'], model) or norm(fpf) != norm(model[:-1]):
        return False
    if norm(qe['source_phrase']) not in norm(doc + ' ' + quote):
        return False
    return model_named(model, doc, quote) and model_named(model[:-1], doc, quote)


def postcheck(gap, ans, rules):
    """Return dict(status, value, dest, reasons). dest: accepted | review | blocked."""
    VR = rules['vendor_rules']
    st, val = (ans.get('status') or '').upper(), ans.get('value', '')
    doc, quote, fpf = ans.get('doc_ref', ''), ans.get('quote', ''), ans.get('fp_from', '')
    attr, model, vendor = gap['attr'], gap['model'], gap['vendor']
    why = []
    blk = lambda r: {'status': 'BLOCKED', 'value': val, 'dest': 'blocked', 'reasons': why + [r]}
    if st not in STATUSES:
        why.append(f'unknown status {st!r} -> RV'); st = 'RV'
    if gap.get('current') not in NULLS:
        return blk('cell is not blank (never overwrite; log conflict instead)')
    # never_propagate: hard block on any FP copy
    if st == 'FP':
        if attr in rules['never_propagate_columns']:
            return blk(f'FP blocked: {attr} is never_propagate (physical footprint / connector / MRI)')
        qe = VR['Abbott'].get('q_equivalence') if vendor == 'Abbott' else None
        if qe and qe.get('enabled') and q_equivalent_ok(qe, gap, ans, rules):
            why.append(f"Abbott Q-equivalence (Jeff 2026-12-08 pt230u): manual states Q models are functionally equivalent in all respects to the model without Q except the header; value copied from {fpf}")
            st = 'EX'
        elif vendor == 'Abbott' and VR['Abbott'].get('block_all_fp'):
            return blk(f'FP blocked: Abbott - Standing Decision 1, no base-to-suffix copying (from {fpf or "?"}); the variant needs a source naming that exact variant')
        else:
            why.append('FP for a non-Abbott vendor: review only (Pass91/Pass102: no sibling copying)')
    if st == 'EX' and not model_named(model, doc, quote):
        why.append('EX -> RV: exact model number not in doc_ref or quote'); st = 'RV'
    if st == 'NA' and not (quote and model_named(model, doc, quote)):
        why.append('NA -> RV: NA from extraction needs a quote naming the exact model'); st = 'RV'
    # Boston Scientific: family RGs never count for tier-dependent features
    if vendor == 'Boston Scientific' and st in ('EX', 'FP', 'NA', 'RV') and val:
        b = VR['Boston Scientific']
        rg = [r for r in b['reject_family_rgs'] if r in doc or r in quote]
        if rg and attr in b['tier_dependent_fields']:
            return blk(f'BSC family RG {rg[0]} rejected for tier-dependent {attr} (Pass101/Pass103); needs an exact-model US spec sheet')
    # Biotronik Ilivia/Intica ATP hold
    if vendor == 'Biotronik':
        for h in VR['Biotronik']['hold_review']:
            if attr == h['field'] and any(x.lower() in gap['brand'].lower() for x in h['brands']) and st != 'RV':
                why.append('Biotronik Ilivia/Intica atp_during_charging hold -> RV (Pass 105)'); st = 'RV'
    if vendor == 'Medtronic':
        for vm in VR['Medtronic']['value_map']:
            if attr == vm['field'] and (vm['match'] in val.lower() or vm['match'] in quote.lower()):
                val = vm['value']; st = vm['status']; why.append(f"Medtronic '{vm['match']}' -> '{vm['value']}' (RV for Jeff's sign-off; approved mapping 2026-12-08)")
        for h in VR['Medtronic'].get('holds', []):
            if attr != h['field']:
                continue
            if h.get('model_regex') and re.search(h['model_regex'], model) and st != 'RV':
                why.append(f"{h['id']}: Claria MRI DTMA2* multipoint_lv_pacing -> RV (Standing Decision 5, exact scope)"); st = 'RV'
            if h.get('brands') and any(x.lower() in gap['brand'].lower() for x in h['brands']) and (not h.get('quad_only') or gap.get('lv_quad') == 'Yes') and st != 'RV':
                why.append(f"{h['id']}: Medtronic Quad CRT multipoint_lv_pacing hold -> RV (always, incl. exact-model US sources; Jeff 2026-12-08)"); st = 'RV'
    # all-supplier OUS rule: US / dual devices need US sources
    if gap['mkt'] in rules['ous_rule']['us_markets'] and st in ('EX', 'FP', 'NA'):
        hit = [p for p in rules['ous_rule']['ous_source_patterns'] if re.search(p, doc + ' ' + quote, re.I)]
        if hit:
            why.append(f'OUS-looking source on a US/dual device -> RV ({hit[0]})'); st = 'RV'
    # soft matrix N/A (unless_documented): a documented exact-model value goes to review instead of N/A
    is_na, na_why, soft = prefilter(gap, rules)
    snd = rules.get('soft_na_documented', {})
    if is_na and soft and val and st in snd.get('statuses', []) and (not snd.get('require_model_named') or model_named(model, doc, quote)):
        why.append(f"matrix N/A ({gap['class']} {attr}, unless documented) but an exact-model source documents it -> {snd.get('result', 'RV')}"); st = snd.get('result', 'RV')
    # Abbott blanket review: retired Jeff 2026-12-08 (pt229u) - flag optional, default off; Abbott follows the standard rules
    if vendor == 'Abbott' and VR['Abbott'].get('route_all_fills_to_review') and st in ('EX', 'NA', 'FP'):
        why.append(f'Abbott: all fills to review ({st} -> RV)'); st = 'RV'
    dest = 'accepted' if st in ('EX', 'NA') else 'review'
    return {'status': st, 'value': val, 'dest': dest, 'reasons': why}


# ----------------------------------------------------------------------------- outputs
def write_csv(path, rows, fields, delim=','):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fields, delimiter=delim, extrasaction='ignore')
        w.writeheader(); w.writerows(rows)


OUT_FIELDS = ['row_id', 'vendor', 'class', 'model', 'brand', 'mkt', 'attr', 'status', 'value', 'doc_ref', 'quote', 'fp_from', 'reasons']
NA_FIELDS = ['row_id', 'vendor', 'class', 'category', 'model', 'brand', 'mkt', 'attr', 'status', 'reason', 'soft']
MANUAL_FIELDS = ['row_id', 'vendor', 'class', 'model', 'brand', 'mkt', 'attr', 'hint', 'status', 'value', 'doc_ref', 'quote', 'fp_from']


def split_na(gaps, rules):
    na, keep = [], []
    for g in gaps:
        is_na, why, soft = prefilter(g, rules)
        if is_na:
            na.append(dict(g, status='NA', reason=why, soft='yes' if soft else ''))
        else:
            keep.append(g)
    return na, keep


def summarize(results, na_rows, n_in, calls, prompt_chars):
    c = Counter(r['final'] for r in results)
    print(f"\nSUMMARY  rows in: {n_in} | matrix NA (0 tokens): {len(na_rows)} | sent to backend: {len(results)} in {calls} call(s), "
          f"~{prompt_chars // 4} prompt tokens")
    print('  final status: ' + ', '.join(f'{k}={v}' for k, v in sorted(c.items())))
    d = Counter(r['dest'] for r in results)
    print('  destination:  ' + ', '.join(f'{k}={v}' for k, v in sorted(d.items())) + f", auto_na={len(na_rows)}")


def run_post(gaps_with_ans, rules):
    out = []
    for g, a in gaps_with_ans:
        pc = postcheck(g, a, rules)
        out.append(dict(g, status_in=a.get('status', ''), final=pc['status'], value=pc['value'], dest=pc['dest'],
                        doc_ref=a.get('doc_ref', ''), quote=a.get('quote', ''), fp_from=a.get('fp_from', ''),
                        reasons='; '.join(pc['reasons'])))
    return out


def print_diff(results, na_rows):
    print('DIFF (nothing written in --dry-run):')
    for r in na_rows:
        print(f"  {r['model']:<12} {r['attr']:<28} NULL -> N/A            [NA matrix -> auto_na_rows.csv] {r['reason']}")
    for r in results:
        tgt = {'accepted': 'accepted_fills.csv', 'review': 'review_queue.tsv', 'blocked': 'blocked.tsv'}[r['dest']]
        v = r['value'] or ('N/A' if r['final'] == 'NA' else '(no value)')
        print(f"  {r['model']:<12} {r['attr']:<28} NULL -> {v[:22]:<22} [{r['status_in']}->{r['final']} -> {tgt}] {r['reasons']}")


def write_outputs(ddir, results, na_rows):
    acc = [dict(r, status=r['final']) for r in results if r['dest'] == 'accepted']
    rev = [dict(r, status=r['final']) for r in results if r['dest'] == 'review']
    blk = [dict(r, status=r['final']) for r in results if r['dest'] == 'blocked']
    write_csv(os.path.join(ddir, 'accepted_fills.csv'), acc, OUT_FIELDS)
    write_csv(os.path.join(ddir, 'review_queue.tsv'), rev, OUT_FIELDS, '\t')
    write_csv(os.path.join(ddir, 'blocked.tsv'), blk, OUT_FIELDS, '\t')
    write_csv(os.path.join(ddir, 'auto_na_rows.csv'), na_rows, NA_FIELDS)
    print(f'wrote {ddir}: accepted_fills.csv={len(acc)} review_queue.tsv={len(rev)} blocked.tsv={len(blk)} auto_na_rows.csv={len(na_rows)}')


def pick_sample(gaps, n, rules):
    """Deterministic spread for a small test: rotate vendors, prefer device classes not used yet, and include
    about a third matrix-NA rows so the pre-filter path is exercised."""
    vendors = sorted({g['vendor'] for g in gaps})
    out, used_cls, used_ids = [], set(), set()
    want_na = max(1, n // 3)
    i = 0
    while len(out) < n and i < n * 20:
        v = vendors[i % len(vendors)]; i += 1
        need_na = sum(1 for g in out if prefilter(g, rules)[0]) < want_na and len(out) % 3 == 2
        pool = [g for g in gaps if g['vendor'] == v and g['row_id'] not in used_ids and prefilter(g, rules)[0] == need_na]
        if not pool:
            pool = [g for g in gaps if g['vendor'] == v and g['row_id'] not in used_ids]
        if not pool:
            continue
        fresh = [g for g in pool if g['class'] not in used_cls] or pool
        g = fresh[len(fresh) // 2]
        out.append(g); used_ids.add(g['row_id']); used_cls.add(g['class'])
    return out


def read_manual(path, gaps_by_id):
    rows = []
    if path.endswith('.xlsx'):
        import openpyxl
        ws = openpyxl.load_workbook(path, read_only=True)['Gaps']
        it = ws.iter_rows(values_only=True); hdr = [str(h or '') for h in next(it)]
        for v in it:
            d = dict(zip(hdr, v))
            if not d.get('Row ID') or not d.get('Value'):
                continue
            ven, mod, key = str(d['Row ID']).split('|')
            rid = f'{VCODE.get(ven, ven)}-{mod}-{key}'
            rows.append((rid, {'status': 'EX', 'value': str(d['Value']), 'doc_ref': f"{d.get('Source URL') or ''} {d.get('Source doc / section') or ''}".strip(),
                               'quote': str(d.get('Exact quote') or ''), 'fp_from': ''}))
    else:
        delim = '\t' if path.endswith('.tsv') else ','
        for d in csv.DictReader(open(path), delimiter=delim):
            if not (d.get('status') or d.get('value')):
                continue
            rows.append((d['row_id'], {'status': (d.get('status') or 'EX').upper(), 'value': d.get('value', ''), 'doc_ref': d.get('doc_ref', ''),
                                       'quote': d.get('quote', ''), 'fp_from': d.get('fp_from', '')}))
    out, unknown = [], []
    for rid, a in rows:
        (out.append((gaps_by_id[rid], a)) if rid in gaps_by_id else unknown.append(rid))
    return out, unknown


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--rules', default=os.path.join(REPO, 'rules', 'crm.yaml'))
    ap.add_argument('--specs-dir', default=SPECS)
    ap.add_argument('--data-dir', default=os.path.join(REPO, 'pipeline', 'data'))
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--export-manual', action='store_true')
    ap.add_argument('--import-manual')
    ap.add_argument('--sample', type=int)
    ap.add_argument('--rows')
    ap.add_argument('--batch-size', type=int, default=28)
    ap.add_argument('--backend', default=None)
    ap.add_argument('--scope', choices=['report', 'raw'], default='report', help='report = the 1,651 active applicable blanks list (default); raw = every NULL cell on an Active model')
    a = ap.parse_args(argv)
    rules = load_rules(a.rules)
    gaps = build_gaps(rules, a.specs_dir, a.scope)
    by_id = {g['row_id']: g for g in gaps}
    if a.rows:
        gaps = [by_id[r] for r in a.rows.split(',') if r in by_id]
    elif a.sample:
        gaps = pick_sample(gaps, a.sample, rules)
    na_rows, keep = split_na(gaps, rules)

    if a.export_manual:
        man = [dict(g, status='', value='', doc_ref='', quote='', fp_from='') for g in keep]
        print(f'export-manual (0 LLM tokens): gaps {len(gaps)} -> auto NA {len(na_rows)} + manual work queue {len(man)}')
        for k, v in sorted(Counter(r['class'] for r in na_rows).items()):
            print(f'  NA {k:<12} {v}')
        if a.dry_run:
            print('dry-run: nothing written'); return 0
        write_csv(os.path.join(a.data_dir, 'manual_work_queue.csv'), man, MANUAL_FIELDS)
        write_csv(os.path.join(a.data_dir, 'auto_na_rows.csv'), na_rows, NA_FIELDS)
        print(f'wrote {a.data_dir}/manual_work_queue.csv ({len(man)}) and auto_na_rows.csv ({len(na_rows)})'); return 0

    if a.import_manual:
        pairs, unknown = read_manual(a.import_manual, by_id)
        if unknown:
            print(f'{len(unknown)} row ids not current blank gaps (skipped): {unknown[:5]}')
        res = run_post(pairs, rules)
        print_diff(res, []) if a.dry_run else None
        summarize(res, [], len(pairs), 0, 0)
        if not a.dry_run:
            write_outputs(a.data_dir, res, [])
        return 0

    backend = get_backend(a.backend or ('stub' if a.dry_run else None), a.dry_run)
    pairs, calls, chars = [], 0, 0
    for b in batches(keep, a.batch_size):
        prompt = make_prompt(b); chars += len(prompt); calls += 1
        if a.dry_run:
            print(f'--- batch {calls}: {len(b)} line(s) sent to {"STUB (no network, 0 tokens)" if (a.backend or "stub") == "stub" else a.backend}')
            for g in b: print('    ' + to_line(g))
        ans = parse_reply(backend(prompt, b))
        for g in b:
            pairs.append((g, ans.get(g['row_id'], {'status': 'RV', 'value': '', 'doc_ref': '', 'quote': '', 'fp_from': ''})))
    res = run_post(pairs, rules)
    if a.dry_run:
        print_diff(res, na_rows)
    summarize(res, na_rows, len(gaps), calls, 0 if (a.dry_run and (a.backend or 'stub') == 'stub') else chars)
    if not a.dry_run:
        write_outputs(a.data_dir, res, na_rows)
    return 0


if __name__ == '__main__':
    sys.exit(main())
