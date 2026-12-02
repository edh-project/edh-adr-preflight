#!/usr/bin/env python3
"""EGTC v2: public disclosure consistency and pinned public reference checks only."""
import argparse
import hashlib
import json
import pathlib
import subprocess
from xml.sax.saxutils import escape
import render_dashboard as v1

GROUPS = ("01-implementation.txt","02-tests-and-schemas.txt","03-architecture.txt",
          "04-ci-workflows.txt","05-experiments.txt","06-documentation.txt")
NAMES = ("Implementation","Tests & Schemas","Architecture","CI Workflows","Experiments","Documentation")
OUTPUTS = ("err-dashboard.svg","corpus-discrepancy.svg","intermediate-results.svg","corpus-comparison.md")

def load(path):
    raw=path.read_bytes()
    if len(raw)>8192: raise ValueError("Oversized disclosure input")
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result: raise ValueError("Duplicate JSON key")
            result[k]=v
        return result
    return json.loads(raw,object_pairs_hook=unique)

def fields(obj, expected):
    if not isinstance(obj,dict) or set(obj)!=set(expected): raise ValueError("Unexpected fields")

def group(path):
    if path.startswith(("tests/","schemas/")): return GROUPS[1]
    if path.startswith("adr/") or path in ("docs/architecture.md","docs/asdlc-platform-overview.md") or path.startswith("docs/assets/"): return GROUPS[2]
    if path.startswith(".github/workflows/"): return GROUPS[3]
    if path.startswith(("experiments/","docs/research/","docs/evidence/")): return GROUPS[4]
    if "/" not in path and path.endswith(".py"): return GROUPS[0]
    return GROUPS[5]

def validate(m,c,s):
    v1.validate(m)
    fields(c,("schema_version","report_id","groups"))
    fields(s,("schema_version","report_id","contradiction_types","unverified_types"))
    for obj in (c,s):
        if type(obj["schema_version"]) is not int or obj["schema_version"]!=2 or obj["report_id"]!=m["report_id"]: raise ValueError("Disclosure identity mismatch")
    for k in ("contradiction_types","unverified_types"):
        v1.exact_counts(s[k],m[k])
        if s[k]!=m[k]: raise ValueError("Classification mismatch")
    rows=c["groups"]
    if not isinstance(rows,list) or len(rows)!=len(GROUPS): raise ValueError("Group coverage mismatch")
    for row,key in zip(rows,GROUPS):
        fields(row,("group","claimed_bytes","reference_bytes","claimed_files","reference_files"))
        if row["group"]!=key or not all(v1.nat(row[k]) for k in ("claimed_bytes","reference_bytes","claimed_files","reference_files")):
            raise ValueError("Invalid group record")
        if row["claimed_files"]!=row["reference_files"]: raise ValueError("v2 scope requires matching group file counts")
    a=[r["claimed_bytes"] for r in rows]
    b=[r["reference_bytes"] for r in rows]
    d=[x-y for x,y in zip(a,b)]
    absolute=sum(map(abs,d)); signed=sum(d); bad=sum(x!=0 for x in d)
    if not sum(b) or absolute!=m["absolute_group_delta_bytes"] or signed!=m["signed_group_delta_bytes"] or bad!=s["contradiction_types"]["group_byte_count"]:
        raise ValueError("Inconsistent group totals/classification")
    return a,b,d,absolute,signed,bad

def verify_reference(repo,m,c):
    def git(*args): return subprocess.check_output(["git","-C",str(repo),*args])
    commit=m["reference_commit"]; tree=m["reference_tree"]
    if git("rev-parse",commit+"^{commit}").decode().strip()!=commit or git("rev-parse",commit+"^{tree}").decode().strip()!=tree:
        raise ValueError("Pinned commit/tree mismatch")
    groups={k:[0,0] for k in GROUPS}; seen=set()
    for record in git("ls-tree","-r","-l","-z",tree).split(b"\0"):
        if not record: continue
        meta,p=record.split(b"\t",1); mode,kind,oid,size=meta.decode("ascii").split()
        path=p.decode("utf-8")
        if kind!="blob" or mode not in ("100644","100755") or path in seen: raise ValueError("Unsupported or duplicate Git entry")
        seen.add(path); g=groups[group(path)]; g[0]+=1; g[1]+=int(size)
    for row in c["groups"]:
        if groups[row["group"]]!=[row["reference_files"],row["reference_bytes"]]: raise ValueError("Public reference inventory mismatch: "+row["group"])

def fmt(n): return f"{n:,}"
def delta(n): return "+"+fmt(n) if n>0 else "−"+fmt(-n) if n<0 else "0"
def txt(x,y,s,size=24,color="#0f172a",weight="normal",anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'
def rect(x,y,w,h,fill,stroke="none",rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'
def line(x1,y1,x2,y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#94a3b8" stroke-dasharray="6 6"/>'
def begin(h,title,sub):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}">'+rect(0,0,840,h,"#f8fafc","none",18)+rect(20,20,800,h-40,"#ffffff","#d8dee6",20)+'<g font-family="Arial, Helvetica, sans-serif">'+txt(46,64,title,30,"#0f172a","bold")+txt(46,96,sub,18,"#475569")
END="</g></svg>\n"
def tile(x,y,label,value,color="#0f172a"):
    return rect(x,y,356,116,"#ffffff","#d8dee6",12)+txt(x+20,y+35,label,21,"#475569")+txt(x+20,y+88,value,38,color,"bold")
def foot(y,m):
    origin="Operator-transcript preview" if m["origin"]=="operator-transcript-preview" else "Owner-approved file export (declared)"
    return txt(46,y,origin+" · public presentation only",16,"#475569")+txt(46,y+25,m["report_id"]+" · "+m["reference_commit"][:12],15,"#475569")
def overview(m,absolute):
    s=begin(800,"EGTC Public Disclosure Dashboard","EGTC-01 / ERR — Historical Reproduction")
    s+=tile(46,134,"Historical reproduction",m["historical_reproduction"],"#166534" if m["historical_reproduction"]=="PASS" else "#991b1b")+tile(438,134,"Acceptance gate",m["acceptance_gate"],"#991b1b" if m["acceptance_gate"]=="BLOCKED" else "#334155")+tile(46,266,"Regression controls",str(m["regression_controls"]["passed"])+"/"+str(m["regression_controls"]["total"]))+tile(438,266,"Absolute discrepancy",fmt(absolute)+" B")
    keys=v1.STATES; cols=("#16803c","#b45309","#64748b"); n=sum(m["counts"].values()); x=46; prev=acc=0
    for k,col in zip(keys,cols):
        acc+=m["counts"][k]; nxt=(748*acc+n//2)//n
        s+=rect(x,422,nxt-prev,25,col); x+=nxt-prev; prev=nxt
    for i,(k,col) in enumerate(zip(keys,cols)):
        x=46+i*255; s+=txt(x,482,k,19,"#475569")+txt(x,535,fmt(m["counts"][k]),42,col,"bold")
    return s+txt(46,590,"Historical reproduction ≠ engineering acceptance",23,"#0f172a","bold")+txt(46,625,"The discrepancy measures reported group totals,",20,"#475569")+txt(46,651,"not damaged source bytes.",20,"#475569")+foot(720,m)+END
def chart(y,d):
    s=line(493,y-25,493,y+5*55+22); mx=max(1,*map(abs,d))
    for i,n in enumerate(d):
        yy=y+i*55; w=(abs(n)*175+mx//2)//mx
        s+=txt(46,yy+7,NAMES[i],21)
        if n: s+=rect(493-w if n<0 else 493,yy-15,w,28,"#b45309","none",4)
        s+=txt(481-w if n<0 else 505+w,yy+7,delta(n),20,"#0f172a","normal","end" if n<0 else "start")
    return s+txt(493,y+5*55+49,"0 bytes",17,"#475569","normal","middle")
def details(m,b,d,absolute,signed,bad,ratio,intermediate=False):
    s=begin(690 if intermediate else 900,"Intermediate result discrepancies" if intermediate else "Corpus discrepancy analysis","Claimed vs pinned-reference group byte counts")
    if not intermediate:
        s+=tile(46,130,"Original corpus",fmt(sum(b))+" B")+tile(438,130,"Absolute discrepancy",fmt(absolute)+" B")+tile(46,262,"Relative discrepancy",ratio)+tile(438,262,"Signed total difference",delta(signed)+" B")+txt(46,414,"Discrepancy by group",25,"#0f172a","bold")+chart(456,d)+foot(822,m)
    else:
        s+=chart(160,d)+tile(46,490,"Signed total difference",delta(signed)+" B")+tile(438,490,"Nonzero group deltas",str(bad)+"/6","#991b1b")+txt(46,646,"Equal total does not establish equal intermediate results.",20,"#475569")
    return s+END

def render_all(m,c,s):
    a,b,d,absolute,signed,bad=validate(m,c,s)
    # Integer hundredths of a percent: deterministic, no platform float formatting.
    bp=(absolute*10000+sum(b)//2)//sum(b)
    ratio=f"{bp//100}.{bp%100:02d}%"
    table=["# Corpus comparison","",f"Report: {chr(96)}{m['report_id']}{chr(96)} · Origin: {chr(96)}{m['origin']}{chr(96)}","","| Group | NotebookLM bytes (reported) | Reference bytes | Delta (claimed − reference) |","| --- | ---: | ---: | ---: |"]
    table += [f"| {n} | {fmt(x)} | {fmt(y)} | {delta(z)} |" for n,x,y,z in zip(NAMES,a,b,d)]
    table += [f"| **Total** | **{fmt(sum(a))}** | **{fmt(sum(b))}** | **{delta(signed)}** |","",f"Absolute sum of group deltas: **{fmt(absolute)} B** ({ratio} of reference bytes). Nonzero group deltas: **{bad}/6**.","","These are discrepancies in reported group byte counts, not a measurement of damaged source bytes. Reference sizes are independently checked against the pinned public Git tree in CI. The claims are a historical operator-transcript preview, not an authenticated private export." if m["origin"]=="operator-transcript-preview" else "These are discrepancies in reported group byte counts, not a measurement of damaged source bytes. Reference sizes are independently checked against the pinned public Git tree in CI. Export origin is declared, not authenticated by this renderer.",""]
    return dict(zip(OUTPUTS,(overview(m,absolute),details(m,b,d,absolute,signed,bad,ratio),details(m,b,d,absolute,signed,bad,ratio,True),"\n".join(table))))

def main():
    p=argparse.ArgumentParser(); p.add_argument("--input",type=pathlib.Path,required=True);p.add_argument("--output",type=pathlib.Path,required=True);p.add_argument("--repo",type=pathlib.Path,required=True);p.add_argument("--summary",type=pathlib.Path,required=True);args=p.parse_args()
    paths=[args.input/x for x in ("manifest.json","corpus-comparison.json","claims-summary.json")]
    m,c,s=map(load,paths); files=render_all(m,c,s); verify_reference(args.repo,m,c)
    args.output.mkdir(parents=True,exist_ok=True)
    for name,body in files.items(): (args.output/name).write_bytes(body.encode("utf-8"))
    lines=["# EGTC Public Dashboard v2","",f"Historical reproduction (reported): **{m['historical_reproduction']}** · ERR acceptance (reported): **{m['acceptance_gate']}**","",f"Regression controls (reported): {m['regression_controls']['passed']}/{m['regression_controls']['total']}","",f"Checks (reported): MATCH {m['counts']['MATCH']} · CONTRADICTED {m['counts']['CONTRADICTED']} · UNVERIFIED {m['counts']['UNVERIFIED']}","","Public pinned Git reference inventory: PASS.","","## Claim classification","",*[f"- {k}: {v}" for k,v in sorted(s["contradiction_types"].items())],*[f"- {k} (unverified): {v}" for k,v in sorted(s["unverified_types"].items())],"",files["corpus-comparison.md"],"## Input digests","","These digests identify published bytes, not the private report or its authenticity.","",*[f"- {path.name}: {hashlib.sha256(path.read_bytes()).hexdigest()}" for path in paths],"","Public validation only; private evidence and provider execution are not independently verified. No acceptance authority.",""]
    with args.summary.open("a",encoding="utf-8") as f: f.write("\n".join(lines))
if __name__=="__main__": main()
