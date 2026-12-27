#!/usr/bin/env python3
# dag_lint.py — advisory (read-only) DAG/parallel-safety lint for bmad-loop ticket trees.
# ROLLBACK: delete this file. It does not modify tickets, tickets.py, or bmad-loop engine.
# Usage: uv run _bmad/method/scripts/dag_lint.py -- <tickets-dir-or-epic-dir>
#        python _bmad/method/scripts/dag_lint.py -- <tickets-dir>
# Output: JSON to stdout (issues + computed parallel groups). Exit 0 = no blocking issues, 1 = issues found.
import json, os, re, sys, subprocess
from pathlib import Path

def load_status(target):
    # Reuse the project's installed tickets.py (authoritative reader). Never reimplement parsing.
    script = Path(__file__).with_name("tickets.py")
    cmd = [sys.executable, "-I", "-B", "-X", "utf8", str(script), "status", str(target)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        # try uv-less fallback already done; return error
        return None, (p.stdout + p.stderr).strip()
    try:
        return json.loads(p.stdout), None
    except Exception as e:
        return None, f"status-json-parse: {e} :: {p.stdout[:400]}"

def collect_entries(target):
    """Best-effort: read write_scope/after/unknown from markdown/toml texts for advisory hints."""
    root = Path(target)
    entries = {}
    # scan ticket md files
    for p in root.rglob("story-*.md"):
        txt = p.read_text(encoding="utf-8", errors="ignore")
        # very small heuristic: look for write_scope: [..] or write_scope: line
        ws = re.findall(r"write_scope\s*:\s*\[([^\]]*)\]", txt)
        scopes = []
        for m in ws:
            scopes += [s.strip().strip('"\'') for s in m.split(',') if s.strip()]
        # also 'write_scope:' lines
        for m in re.findall(r"write_scope\s*:\s*(.+)", txt):
            if '[' not in m:
                scopes += [s.strip().strip('"\'') for s in m.split(',') if s.strip() and not s.strip().startswith('[')]
        # after refs
        after = re.findall(r"(?m)^after\s*:\s*\[([^\]]*)\]", txt)
        afters = []
        for m in after:
            afters += [s.strip().strip('"\'') for s in m.split(',') if s.strip()]
        unknown = bool(re.search(r"(?m)^unknown\s*:\s*\S+", txt))
        barrier = bool(re.search(r"(?m)^barrier\s*:\s*true", txt, re.I))
        entries[p.name] = {"file": str(p), "write_scope": list(dict.fromkeys(scopes)), "after": afters, "unknown": unknown, "barrier": barrier}
    return entries

def main():
    if len(sys.argv) < 2:
        print("usage: dag_lint.py <tickets-dir-or-epic-dir>", file=sys.stderr); sys.exit(2)
    target = sys.argv[-1]
    status, err = load_status(target)
    entries = collect_entries(target)
    issues = []
    groups = []
    if err:
        issues.append({"kind":"status-error","detail":err})
    # compute naive parallel groups from status view: ready items with no after overlap
    ready = []
    if status:
        # support both shapes
        items = status.get("ready") or status.get("tickets") or []
        # also look into groups
        for k in ("ready_to_start","ready_to_refine"):
            for it in (status.get(k) or []):
                ready.append(it)
        if not ready and isinstance(items, list):
            for it in items:
                st = (it.get("status") or it.get("state") or "").lower()
                if st in ("ready","ready_to_start","ready_to_refine","todo","open"):
                    ready.append(it)
    # write_scope collision among ready (heuristic by filename match)
    seen = {}
    for name,e in entries.items():
        for ws in e["write_scope"]:
            seen.setdefault(ws, []).append(name)
    for ws, owners in seen.items():
        if len(owners) > 1:
            issues.append({"kind":"write_scope-collision","write_scope":ws,"owners":owners,"hint":"add after or split write_scope"})
    # unknown but has dependents (advisory)
    for name,e in entries.items():
        if e["unknown"]:
            issues.append({"kind":"unknown-blocker","entry":name,"hint":"resolve unknown or isolate; do not make unrelated modules depend on it"})
    # missing verify heuristic: story files without 'verify' or DoD marker
    for p in Path(target).rglob("story-*.md"):
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if not re.search(r"(?mi)^verify\s*:|^##\s*DoD|Definition of Done|acceptance", txt):
            issues.append({"kind":"missing-verify-hint","entry":p.name,"hint":"add explicit verify/DoD command"})
    # parallel groups (advisory): entries with no after and disjoint write_scope
    no_after = [n for n,e in entries.items() if not e["after"] and not e["unknown"]]
    # greedy disjoint grouping
    remaining = no_after[:]
    while remaining:
        g = []
        used = set()
        for n in remaining:
            ws = set(entries[n]["write_scope"])
            if ws and ws & used: continue
            g.append(n); used |= ws
        if not g: break
        groups.append(g)
        remaining = [n for n in remaining if n not in g]
    out = {"target": str(target), "issues": issues, "parallel_groups_advisory": groups, "ready_seen": len(ready), "entries_scanned": len(entries)}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    sys.exit(1 if any(i["kind"] in ("write_scope-collision","status-error") for i in issues) else 0)

if __name__ == "__main__":
    main()
