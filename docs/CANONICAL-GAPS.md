# Canonical Gaps Checklist

This file tracks high-value Catholic genres that models rarely suggest unprompted (silence-shaped omissions), alongside the command for computing live Doctor of the Church coverage.

## Live Doctor of the Church Coverage

Do not ask a model which Doctors are missing. Compute the current table from `data/library.json` and `data/doctors.js`:

```bash
python3 tools/doctor_coverage.py --markdown
```

Add `--queue-dir <path>` to cross-check against a Paladin queue directory of `*.json` files and avoid duplicating already-queued scans.

## Canonical Reference Genres to Track

Each entry below needs an edition-specific rights intake record (`tools/rights_rule.py` `evaluate_intake()`) before hosting. Do not assume any edition is public domain without checking its printing, translation, and editorial layers separately.

- [ ] **1917 Codex Iuris Canonici (Latin original)**
  - Why it matters: Essential primary source for historical Catholic discipline (1918 to 1983) without anachronistic reconciliation to the 1983 Code.
  - Note: Check imprint year and any later commentary or index layer separately.
- [ ] **Clementine Vulgate (Latin Scripture)**
  - Why it matters: Standard historical Latin text cited across Catholic theology, councils, and liturgical books.
  - Note: Verify the specific printing and ensure no modern critical apparatus is included.
- [ ] **Pre-revision Roman Ritual (Rituale Romanum)**
  - Why it matters: Primary source for historical sacramental rites, blessings, and prayers.
  - Note: Confirm printing date and check Latin original vs. any English translation separately.
- [ ] **Roman Martyrology (Martyrologium Romanum)**
  - Why it matters: Historical liturgical witness complementing the saints calendar.
  - Note: Check both Latin printing and any English translation layer separately.
- [ ] **Roman Missal (Missale Romanum, historical editio typica)**
  - Why it matters: Reference witness for historical Roman liturgy.
  - Note: Check printing year and any modern rubrical or editorial additions.
- [ ] **Denzinger-Bannwart Enchiridion Symbolorum (early editions)**
  - Why it matters: Classic numbered reference for doctrinal definitions.
  - Note: Verify exact edition year; later revisions carry separate copyright layers.
- [ ] **Eastern Catholic liturgical and canonical witnesses (CCEO context)**
  - Why it matters: Supports Rites pages without importing Latin-Church assumptions into Churches sui generis.
  - Note: Pair public-domain originals with our `-ne` / `-ne-en` translation workflow only after per-script read-gate verification.

## Hosting Order Principle

1. **Track A (PD English scans):** Queue named public-domain Internet Archive scans for zero-hosted Doctors with existing PD English editions (prioritizing the Eastern Doctors and major works for peripheral-only Doctors).
2. **Track B (PD originals plus own translation):** Start with Latin originals (for example, Lawrence of Brindisi and Hildegard of Bingen) where Tesseract and the read gate are already proven, before testing Classical Armenian or Syriac OCR pipelines.
