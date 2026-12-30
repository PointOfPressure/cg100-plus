#!/usr/bin/env python3
"""Static integration checks for Pearson BTEC Applied Science AAQ notes."""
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
check("saved subject and board IDs remain stable", "SJ_APPSCI" in subject_h and "BD_OCRCT_RESERVED, BD_BTEC" in subject_h)
check("Applied Science offers only Pearson BTEC", 'B(BTEC)' in subject_c and 'B(OCRCT) | B(BTEC)' not in subject_c and '"Pearson BTEC"' in subject_c)
check("notes compiler maps Applied Science only to BTEC", "'appliedscience': ['btec']" in notes_py)
part = info.get("in_place", {}).get("CGNAPP.CGP", {})
check("notes part metadata identifies BTEC AAQ", part.get("subject") == "appliedscience" and part.get("level") == "Level 3" and part.get("boards") == ["btec"] and part.get("needs") == ["CGNOTES.CGP"] and "610/3965/2" in part.get("about", ""))
notes = sorted((root / "notes/appliedscience").glob("*.md"))
check("BTEC-only note set exists", len(notes) >= 12 and all("boards: btec" in p.read_text(encoding="utf-8") for p in notes))
check("no legacy OCR Cambridge Technicals notes remain", not list((root / "notes/appliedscience").glob("ocrct-*.md")))
for p in notes:
    text = p.read_text(encoding="utf-8")
    check(f"{p.name}: has a title, reference and searchable terms", bool(re.search(r"^# .+", text, re.M)) and bool(re.search(r"^ref:", text, re.M)) and "find:" in text)
doc = (root.parent / "docs/exam-boards/APPLIED-SCIENCE.md").read_text(encoding="utf-8")
check("documentation identifies exact BTEC AAQ", "610/3965/2" in doc and "Issue 7" in doc and doc.startswith("# Applied Science: Pearson BTEC"))

bad = [x for x in checks if not x[1]]
for label, ok, detail in checks:
    print(("PASS" if ok else "FAIL") + " " + label + (" — " + detail if detail else ""))
print(f"applied_science_test: passed {len(checks)-len(bad)} of {len(checks)}")
sys.exit(bool(bad))
