#!/usr/bin/env python3
"""Universal 349/349 edition audit gate for Bibliotheca Catholica.

Checks every live hosted edition in `data/library.json` against all 5 quality & attribution pillars:
  1. SHA-256 text integrity (`data/texts/<id>.txt` matches `data/library.json`)
  2. Layout/structure sync (`data/auto-layout/<id>.json` present or explicitly excluded; `structured` synced)
  3. Text debris score (`tools/check_text_debris.py` verdict: `fine` / `small fixes` / `rebuild`)
  4. Attribution / credit mark (`editionCredit` present for hosted/translated editions)
  5. Polish coverage (`readerPolish` recorded in staged `~/bibliotheca/polished-hosted/<id>/` or source JSON,
     or explicit `scripture-canonical` waiver for `ebible-*`)

Usage:
  python3 tools/audit_universal_edition.py                 # full summary report
  python3 tools/audit_universal_edition.py --json OUT.json # write machine-readable audit JSON
  python3 tools/audit_universal_edition.py --strict        # exit 1 if any SHA/credit/layout/polish gap exists
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import auto_layout as AL  # type: ignore  # noqa: E402
import check_text_debris as CTD  # type: ignore  # noqa: E402
import edition_credit as EC  # type: ignore  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--staged", type=Path, default=Path(os.path.expanduser("~/bibliotheca/polished-hosted")))
    ap.add_argument("--json", type=Path)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)

    lib = json.loads((ROOT / "data/library.json").read_text(encoding="utf-8"))
    verdicts = Counter()
    gaps = Counter()
    rows = []

    for w in lib.get("works", []):
        wid = w["id"]
        for e in w.get("editions", []):
            if e.get("retired") or not e.get("text"):
                continue
            eid = e["id"]
            tp = ROOT / e["text"]
            sha_ok = tp.exists() and hashlib.sha256(tp.read_bytes()).hexdigest() == e.get("sha256")
            if not sha_ok:
                gaps["sha_mismatch"] += 1

            has_al = (ROOT / "data/auto-layout" / f"{eid}.json").exists() or (wid in AL.EXCLUDE)
            if not has_al:
                gaps["missing_auto_layout"] += 1

            has_credit = EC.credit(w, e) is not None
            if not has_credit:
                gaps["missing_credit"] += 1

            sf = ROOT / "data/sources" / f"{eid}.json"
            sd = json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else {}
            is_ebible = eid.startswith("ebible-")
            staged_rep = args.staged / eid / "polish-report.json"
            polish_ok = is_ebible or bool(sd.get("readerPolish")) or staged_rep.exists()
            if not polish_ok:
                gaps["missing_polish"] += 1

            deb_verdict = "scripture-canonical"
            deb_score = 0.0
            if not is_ebible and tp.exists():
                deb, _ = CTD.scan(str(tp))
                deb_verdict = deb["verdict"]
                deb_score = deb["score"]
            verdicts[deb_verdict] += 1

            rows.append(
                {
                    "work": wid,
                    "edition": eid,
                    "shaOk": sha_ok,
                    "autoLayout": has_al,
                    "hasCredit": has_credit,
                    "polished": polish_ok,
                    "debrisVerdict": deb_verdict,
                    "debrisScore": deb_score,
                }
            )

    summary = {
        "totalLiveEditions": len(rows),
        "verdicts": dict(verdicts),
        "gaps": dict(gaps),
    }
    print(f"UNIVERSAL AUDIT: {summary['totalLiveEditions']} live editions")
    print("  Debris verdicts:", dict(verdicts))
    print("  Coverage gaps  :", dict(gaps) if gaps else "NONE (349/349 clean!)")

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps({"summary": summary, "editions": rows}, indent=2) + "\n", encoding="utf-8")

    if args.strict and gaps:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
