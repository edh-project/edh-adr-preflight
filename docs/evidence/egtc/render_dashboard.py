#!/usr/bin/env python3
"""Public presentation only: validate an allowlisted historical disclosure manifest."""
import argparse
import hashlib
import json
import pathlib
import re
from xml.sax.saxutils import escape

FIELDS = {'schema_version','report_id','origin','reference_commit','reference_tree',
          'historical_reproduction','acceptance_gate','regression_controls','counts',
          'contradiction_types','unverified_types','absolute_group_delta_bytes',
          'signed_group_delta_bytes'}
KINDS = {'group_byte_count','extension_count','internal_consistency','quotation'}
STATES = ('MATCH','CONTRADICTED','UNVERIFIED')

def nat(v):
    return type(v) is int and 0 <= v <= 10**9

def exact_counts(obj, keys):
    if not isinstance(obj, dict) or set(obj) != set(keys) or not all(nat(v) for v in obj.values()):
        raise ValueError('Invalid count fields')
    return obj

def validate(m):
    if not isinstance(m, dict) or set(m) != FIELDS or type(m['schema_version']) is not int or m['schema_version'] != 1:
        raise ValueError('Unexpected manifest fields or version')
    if not isinstance(m['report_id'],str) or not re.fullmatch(r'EGTC-01-[0-9]{8}T[0-9]{12}Z',m['report_id']):
        raise ValueError('Invalid report ID')
    if m['origin'] not in ('operator-transcript-preview','owner-approved-file-export'):
        raise ValueError('Unknown origin')
    for k in ('reference_commit','reference_tree'):
        if not isinstance(m[k],str) or not re.fullmatch(r'[0-9a-f]{40}',m[k]):
            raise ValueError('Invalid public reference')
    c=exact_counts(m['counts'],STATES)
    t=exact_counts(m['contradiction_types'],KINDS)
    u=exact_counts(m['unverified_types'],{'execution_claim'})
    r=exact_counts(m['regression_controls'],{'passed','total'})
    if not sum(c.values()) or r['total']==0 or r['passed']>r['total'] or sum(t.values())!=c['CONTRADICTED'] or sum(u.values())!=c['UNVERIFIED']:
        raise ValueError('Inconsistent counts')
    d=m['absolute_group_delta_bytes']; s=m['signed_group_delta_bytes']
    if not nat(d) or type(s) is not int or abs(s)>d or (d-s)%2:
        raise ValueError('Invalid group deltas')
    if m['acceptance_gate']!=('BLOCKED' if c['CONTRADICTED'] or c['UNVERIFIED'] else 'PASS_LIMITED_CHECKS'):
        raise ValueError('Inconsistent acceptance gate')
    if m['historical_reproduction'] not in ('PASS','NOT_MATCHED'):
        raise ValueError('Unknown reproduction state')
    return m

def render(m):
    validate(m)
    c=m['counts']; r=m['regression_controls']; d=m['absolute_group_delta_bytes']
    labels=[('Historical reproduction',m['historical_reproduction'],'#16803c' if m['historical_reproduction']=='PASS' else '#b45309'),
            ('ERR acceptance gate',m['acceptance_gate'],'#b45309' if m['acceptance_gate']=='BLOCKED' else '#334155'),
            ('Regression controls',str(r['passed'])+'/'+str(r['total']),'#334155'),
            ('Absolute group discrepancy',f'{d:,} B','#334155')]
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="490" viewBox="0 0 840 490"><rect width="840" height="490" rx="18" fill="#f8fafc"/><g font-family="sans-serif" fill="#0f172a">','<text x="30" y="42" font-size="23" font-weight="bold">EGTC-01 / ERR — Historical Reproduction</text>']
    for i,(label,value,color) in enumerate(labels):
        x=30+i%2*400; y=64+i//2*100
        svg.append(f'<rect x="{x}" y="{y}" width="380" height="88" rx="10" fill="white" stroke="#cbd5e1"/><text x="{x+16}" y="{y+25}" font-size="14">{escape(label)}</text><text x="{x+16}" y="{y+61}" font-size="27" font-weight="bold" fill="{color}">{escape(value)}</text>')
    colors=['#16803c','#b45309','#64748b']
    x=30; total=sum(c.values())
    for k,col in zip(STATES,colors):
        w=780*c[k]/total
        svg.append(f'<rect x="{x:.3f}" y="278" width="{w:.3f}" height="15" fill="{col}"/>')
        x+=w
    for i,(k,col) in enumerate(zip(STATES,colors)):
        x=30+i*260
        svg.append(f'<text x="{x}" y="318" font-size="13" fill="{col}">{k}</text><text x="{x}" y="350" font-size="26" font-weight="bold" fill="{col}">{c[k]}</text>')
    svg.append('<text x="30" y="390" font-size="14">Historical reproduction PASS does not imply acceptance PASS.</text>')
    svg.append('<text x="30" y="414" font-size="13">Group-count discrepancies are not measured damaged source bytes.</text>')
    svg.append(f'<text x="30" y="439" font-size="12">Origin: {escape(m["origin"])} — public presentation only</text>')
    svg.append(f'<text x="30" y="462" font-size="12">{escape(m["report_id"])} | {m["reference_commit"][:12]}</text></g></svg>')
    return ''.join(svg)+'\n'

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--manifest',type=pathlib.Path,required=True)
    p.add_argument('--svg',type=pathlib.Path,required=True)
    p.add_argument('--summary',type=pathlib.Path,required=True)
    a=p.parse_args()
    data=a.manifest.read_bytes()
    if len(data)>8192: raise ValueError('Oversized manifest')
    def reject_duplicates(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError('Duplicate JSON key')
            d[k]=v
        return d
    m=validate(json.loads(data,object_pairs_hook=reject_duplicates))
    a.svg.write_text(render(m),encoding='utf-8')
    c=m['counts']
    lines=['# EGTC-01 / ERR — Historical Reproduction','',
           '| Metric | Result |','| --- | ---: |',
           f'| Historical reproduction | {m["historical_reproduction"]} |',
           f'| ERR acceptance gate | {m["acceptance_gate"]} |',
           f'| Regression controls (reported) | {m["regression_controls"]["passed"]}/{m["regression_controls"]["total"]} |',
           *[f'| {k} | {c[k]} |' for k in STATES],
           f'| Absolute group discrepancy | {m["absolute_group_delta_bytes"]:,} B |','',
           '### Contradiction classification','',
           *[f'- {k}: {v}' for k,v in sorted(m['contradiction_types'].items())],
           '',f'Origin: {m["origin"]}',f'Manifest SHA-256: {hashlib.sha256(data).hexdigest()}',
           '', 'Public consistency check only. No access to private evidence, no authentication of provider execution, and no independent task acceptance.']
    with a.summary.open('a',encoding='utf-8') as f: f.write('\n'.join(lines)+'\n')
if __name__=='__main__':
    main()
