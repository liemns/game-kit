"""Select UI reading material. Never changes task locks, approval, QA or renderer inputs."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from common import ROOT, contained, load

UI = ROOT / "skills/ui-reskin"
PHASES = ("start", "design", "assets", "layout", "buttons", "tabs", "feedback", "qa", "delivery", "full")
# Source headings, not copies of the rules. Multiple phases form a single union.
ALL = set(PHASES) - {"full"}
EDIT = {"layout", "buttons", "tabs", "feedback"}
POST = EDIT | {"qa", "delivery", "assets"}
DOCS = {
    "reference-assets": {"start", "assets"},
    "design-system": {"design", "feedback"},
    "layout": {"design", "layout", "qa"},
    "gallery-approval": EDIT | {"delivery"},
    "technical-qa": {"qa"},
    "delivery": {"delivery"},
    "lean-ui": POST,
    "deep-qa": POST,
}
LEAN = [
    ("## 5.", {"assets"}), ("## 6.", EDIT),
    ("## 7.", {"qa","feedback"}), ("## 8.", {"delivery"}),
]
DEEP = [
    ("## Bước 5", {"assets"}), ("## Bước 6", EDIT),
    ("## Bước 7", {"qa"}), ("## Bước 8", {"qa","delivery"}),
    ("## V3", EDIT | {"qa"}), ("### 5.", {"layout"}),
    ("### 6.", {"layout","buttons","tabs"}),
    ("### Button", {"layout","buttons","assets","feedback"}),
    ("### 7–8.", {"qa","delivery"}),
    ("## V4", EDIT | {"qa"}), ("### Tích hợp", {"buttons","tabs"}),
    ("### V4.1", EDIT | {"qa","delivery"}),
]
RUN = {
    "assets/layout.js": EDIT | {"qa"},
    "assets/sprite9/runtime.js": {"assets","layout","buttons"},
    "scripts/sprite9.py": {"assets"},
    "scripts/bind_ui.py": EDIT | {"assets","qa"},
    "scripts/ui_review.py": {"feedback","qa","delivery"},
    "scripts/capture-plan.cjs": {"qa"},
    "scripts/check_layout.py": {"qa"},
    "scripts/quality_gate.py": {"qa","delivery"},
    "scripts/layout_guard.py": {"qa"},
    "scripts/component_guard.py": {"qa"},
    "scripts/snapshot_inputs.py": {"assets","qa","feedback"},
    "scripts/review_sheet.py": {"qa"},
    "assets/templates/UI_DESIGN_SYSTEM.md": {"design"},
    "assets/templates/UI_APPROVALS.json": {"feedback","delivery"},
    "assets/templates/UI_LESSONS_LEARNED.md": {"delivery"},
    "assets/templates/UI_COMPONENT_MASTER.example.json": {"design","assets"},
    "assets/templates/UI_LAYOUT_CONTRACT.example.json": {"design","assets","layout"},
    "assets/templates/component-master.schema.json": {"design","assets","qa"},
    "assets/templates/review.example.json": {"qa"},
}

def excerpt(text, markers, phases):
    if not markers:
        return text
    lines = text.splitlines(keepends=True)
    cuts = []
    for heading, allowed in markers:
        at = [i for i, line in enumerate(lines) if line.startswith(heading)]
        if len(at) != 1 or (cuts and at[0] <= cuts[-1][0]):
            return text
        cuts.append((at[0], allowed))
    result = lines[:cuts[0][0]]
    for idx, (start, allowed) in enumerate(cuts):
        end = cuts[idx + 1][0] if idx+1 < len(cuts) else len(lines)
        if phases & allowed:
            result.extend(lines[start:end])
    return "".join(result)

def scoped_master(path, ids):
    """Read-only projection of a resolved snapshot. Preserve globals and complete families."""
    doc = load(path)
    if not isinstance(doc,dict) or not isinstance(doc.get("components"),dict):
        raise ValueError("invalid resolved master")
    items = doc["components"]
    if not ids or not set(ids) <= set(items):
        raise ValueError("unknown or missing component")
    if not all(isinstance(v,dict) and isinstance(v.get("family"),str) and v["family"] for v in items.values()):
        raise ValueError("unresolved family, inspect full master")
    families = {items[k]["family"] for k in ids}
    return {**doc, "components": {k:v for k,v in items.items() if v["family"] in families}}

def focus(args, result, project):
    phases = set(getattr(args, "phase", None) or [])
    guide = getattr(args, "guide", False)
    seen = getattr(args, "seen", None)
    master = getattr(args, "master", None)
    ids = getattr(args, "component", None)
    if not phases:
        if guide or seen or master or ids:
            raise ValueError("supply --phase for UI context")
        return result
    if args.skill != "ui-reskin" or not phases <= set(PHASES):
        raise ValueError("UI phase only")
    if result["status"] != "READY":
        return result
    if bool(master) != bool(ids) or (seen and not guide):
        raise ValueError("pair --master with --component and --seen with --guide")
    full = "full" in phases
    paths = result["skill_resources"]
    prefix = "skills/ui-reskin/"
    docs = {}
    selected = []
    for path in paths:
        rel = path.removeprefix(prefix)
        key = Path(rel).stem
        if rel.startswith("references/") and rel.endswith(".md"):
            if not full and not phases & DOCS.get(key, ALL):
                continue
            if guide:
                source = (ROOT / path).read_text(encoding="utf-8")
                markers = {"lean-ui":LEAN, "deep-qa":DEEP}.get(key)
                docs[key] = source if full else excerpt(source, markers, phases)
        elif not full and not phases & RUN.get(rel, ALL):
            continue
        selected.append(path)
    required = {prefix+"workflow.md"} | {prefix+"references/"+k+".md" for k,v in DOCS.items() if full or phases & v}
    required.update(prefix+k for k,v in RUN.items() if full or phases & v)
    if required - set(selected):
        raise ValueError("missing UI resources: "+str(sorted(required-set(selected))))
    result["skill_resources"] = selected
    if guide:
        # This key covers guidance only. No persisted cache and no previous PASS is accepted.
        h = hashlib.sha256()
        h.update(json.dumps([sorted(phases), result["version"], docs], sort_keys=True).encode())
        for p in (UI/"workflow.md", UI/"SKILL.md", ROOT/"core/contract.md"):
            h.update(p.read_bytes())
        key = h.hexdigest()[:24]
        result["guideKey"] = key
        if seen == key:
            result["guideUnchanged"] = True
        else:
            result["guide"] = docs
    if master:
        result["readOnlyFamilies"] = scoped_master(contained(project, master), ids)
    return result

def brief(result):
    """Human-readable preflight. Keep the machine JSON mode and failure output unchanged."""
    data = dict(result)
    docs = data.pop("guide", {})
    refs = []
    prefix = "skills/" + data["skill"] + "/"
    for name in data.pop("skill_resources", []):
        local = name.removeprefix(prefix)
        if local.startswith("references/") and local[11:-3] in docs and local.endswith(".md"):
            continue
        refs.append(local if name.startswith(prefix) else "root/"+name)
    if refs:
        data["relativeToSkill"] = refs
    lines = [json.dumps(data, ensure_ascii=False, separators=(",",":"), allow_nan=False)]
    for name, text in docs.items():
        lines.append("references/"+name+".md\n"+text.rstrip())
    return "\n".join(lines)

def layout_summary(payload):
    """Execute the unmodified CLI with complete recorded metrics. Do not create a QA receipt."""
    proc = subprocess.run(["node", str(UI/"assets/layout.js")], input=payload,
                          capture_output=True, timeout=12)
    if proc.returncode:
        lines = proc.stderr.decode("utf-8", errors="replace").splitlines()
        raise ValueError(next((s for s in lines if s.startswith(("Error:", "SyntaxError:"))), "layout failed"))
    plan = json.loads(proc.stdout)
    return dict(status="BLOCKED" if plan["errors"] else "MEASURED", errors=plan["errors"],
                nodes=len(plan["rects"]), controls={k:{f:v[f] for f in ("rect","labelSize","lines","selected","interactive") if f in v}
                for k,v in plan["rects"].items() if v.get("role")})

if __name__ == "__main__":
    # Guidance is Vietnamese; the default Windows code page cannot encode it.
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        out = layout_summary(sys.stdin.buffer.read())
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        out = dict(status="BLOCKED", error=str(exc))
    print(json.dumps(out,ensure_ascii=False,separators=(",",":")))
    sys.exit(int(out["status"] == "BLOCKED"))
