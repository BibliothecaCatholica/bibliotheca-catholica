#!/usr/bin/env python3
"""Generate a deterministic, hash-chained provenance manifest for all live Bibliotheca Catholica editions.

Every live edition gets a canonical record:
  - work ID, edition ID, canonical URL, source URL / scan identifier
  - text SHA-256 & byte length
  - editionCredit & license/reuse kind
  - readRate, boardRepairs, readerPolish summary (when recorded)
Computes a deterministic SHA-256 Merkle-like root (`catalogDigest`) across all sorted records so
any edition's origin and timestamped publication integrity can be cryptographically verified.

Optional Ed25519 signing/verification (never stores private keys inside git!):
  python3 tools/build_provenance_manifest.py --out data/provenance-manifest.json
  python3 tools/build_provenance_manifest.py --out data/provenance-manifest.json --sign-key ~/keys/bc-ed25519.pem
  python3 tools/build_provenance_manifest.py --verify data/provenance-manifest.json --pub-key ~/keys/bc-ed25519.pub.pem
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import edition_credit as EC  # type: ignore  # noqa: E402


def build_manifest() -> dict:
    lib = json.loads((ROOT / "data/library.json").read_text(encoding="utf-8"))
    records = []
    for w in lib.get("works", []):
        wid = w["id"]
        for e in w.get("editions", []):
            if e.get("retired") or not e.get("text"):
                continue
            eid = e["id"]
            tp = ROOT / e["text"]
            sha = hashlib.sha256(tp.read_bytes()).hexdigest() if tp.exists() else e.get("sha256")
            sf = ROOT / "data/sources" / f"{eid}.json"
            sd = json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else {}
            cr = EC.credit(w, e)
            rec = {
                "work": wid,
                "edition": eid,
                "urn": f"urn:bibliotheca-catholica:{wid}:{eid}:{(sha or '')[:12]}",
                "url": EC.work_url(wid),
                "source": e.get("source") or "",
                "sha256": sha,
                "bytes": tp.stat().st_size if tp.exists() else e.get("bytes"),
                "creditKind": cr["kind"] if cr else None,
                "editionCredit": e.get("editionCredit") or None,
                "readRate": (sd.get("readGate") or {}).get("readRate") or sd.get("readRate"),
            }
            if sd.get("boardRepairs"):
                rec["boardRepairs"] = sd["boardRepairs"]
            if sd.get("readerPolish"):
                rec["readerPolish"] = sd["readerPolish"]
            records.append(rec)

    records.sort(key=lambda r: (r["work"], r["edition"]))
    # Deterministic SHA-256 digest over canonical JSON of all edition hashes
    leaves = [
        hashlib.sha256(json.dumps(r, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        for r in records
    ]
    catalog_digest = hashlib.sha256("\n".join(leaves).encode("utf-8")).hexdigest()
    return {
        "schema": "bibliotheca-catholica.provenance.v1",
        "publisher": "Bibliotheca Catholica",
        "site": EC.SITE,
        "totalEditions": len(records),
        "catalogDigest": catalog_digest,
        "editions": records,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "data/provenance-manifest.json")
    ap.add_argument("--sign-key", type=Path, help="Optional Ed25519 private PEM (outside git) to sign manifest")
    ap.add_argument("--verify", type=Path, help="Verify signature on an existing manifest JSON")
    ap.add_argument("--pub-key", type=Path, help="Ed25519 public PEM for --verify")
    args = ap.parse_args(argv)

    if args.verify:
        sig = args.verify.with_suffix(args.verify.suffix + ".sig")
        if not (args.pub_key and args.pub_key.exists() and sig.exists()):
            raise SystemExit("Need --pub-key and matching .sig file for --verify")
        subprocess.run(
            ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(args.pub_key), "-rawin", "-in", str(args.verify), "-sigfile", str(sig)],
            check=True,
        )
        print(f"VERIFIED OK: {args.verify}")
        return 0

    man = build_manifest()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.out} ({man['totalEditions']} editions, catalogDigest={man['catalogDigest'][:16]}...)")

    if args.sign_key:
        sig = args.out.with_suffix(args.out.suffix + ".sig")
        subprocess.run(
            ["openssl", "pkeyutl", "-sign", "-inkey", str(args.sign_key), "-rawin", "-in", str(args.out), "-out", str(sig)],
            check=True,
        )
        print(f"Signed Ed25519 manifest -> {sig}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
