#!/usr/bin/env python3
"""Static integration checks for the Applied Science notes subject."""
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]
checks = []
def check(label, ok, detail=""):
    checks.append((label, bool(ok), detail))

subject_h = (root / "src/subject.h").read_text(encoding="utf-8")
subject_c = (root / "src/subject.c").read_text(encoding="utf-8")
notes_py = (root / "tools/notes.py").read_text(encoding="utf-8")
info = json.loads((root / "parts-info.json").read_text(encoding="utf-8"))
check("saved subject and board IDs appended", "SJ_APPSCI" in subject_h and "BD_OCRCT, BD_BTEC" in subject_h)
check("subject table offers both boards", 'B(OCRCT) | B(BTEC)' in subject_c and '"OCR Cambridge"' in subject_c and '"Pearson BTEC"' in subject_c)
check("notes compiler recognises the board keys", "'ocrct', 'btec'" in notes_py and "'appliedscience': ['ocrct', 'btec']" in notes_py)
part = info.get("in_place", {}).get("CGNAPP.CGP", {})
check("notes part metadata", part.get("subject") == "appliedscience" and part.get("level") == "Level 3" and part.get("boards") == ["ocrct", "btec"] and part.get("needs") == ["CGNOTES.CGP"])
notes = sorted((root / "notes/appliedscience").glob("*.md"))
check("both awarding bodies have notes", any("boards: ocrct" in p.read_text() for p in notes) and any("boards: btec" in p.read_text() for p in notes))
for p in notes:
    text = p.read_text(encoding="utf-8")
    check(f"{p.name}: has a title and searchable terms", bool(re.search(r"^# .+", text, re.M)) and "find:" in text)

bad = [x for x in checks if not x[1]]
for label, ok, detail in checks:
    print(("PASS" if ok else "FAIL") + " " + label + (" — " + detail if detail else ""))
print(f"applied_science_test: passed {len(checks)-len(bad)} of {len(checks)}")
sys.exit(bool(bad))
