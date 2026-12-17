# Review and reproduction evidence: Luther 95 Theses candidate

This directory holds the checks, challenge results, text-quality disposition,
and bounded visual review for the nonaccepted English 95 Theses candidate.
None of these files establish acceptance or publication.

## Files

- `build_manifest.py`: rewrites the hash-bound source manifest after any
  authority change. It does not create or accept a candidate.
- `verify_contribution.py`: runs the runner twice in fresh processes from
  different working directories, compares all output bytes, checks source-byte
  and package-integrity rejection, and runs 14 semantic candidate mutations.
  It writes `challenge-results.json`.
- `challenge-results.json`: recorded result of the above run (14 candidate
  mutations rejected, source byte flip rejected, unsealed package change
  rejected, fresh-process determinism identical).
- `tei-links-check.json`: output of
  `build.tools.check_tei_links` on the candidate TEI (status pass; one
  external URL token not fetched; no document-local links or duplicate
  `xml:id` findings).
- `text-quality-review.md`: input-by-input disposition of the runner's
  `candidate/text-quality.json`.
- `independence-and-method.md`: prior-exposure disclosure, code-level
  independence limits, and shared producer/checker assumptions with their
  corroboration.
- `visual-review.md`: caller-owned review of six CVW frames plus presentation
  warnings and coverage limits.
- `visual/`: verified CVW capture bundles (`capture.json`, `compare.json`,
  `frame.png`, `session.json`) and the copied launch receipt.

## Reproduction commands

Run from the repository root with a Python 3.12+ environment that has the
project kernel, `jsonschema`, `lxml`, `Pillow`, and Playwright available.

```bash
# Rewrite the source manifest bindings.
python sources/luther-95-theses/review/build_manifest.py

# Build the candidate in a fresh directory outside the repository.
python -m build.tools.reconstruct_candidate \
  --manifest sources/luther-95-theses/luther-95-theses.source-manifest.json \
  --destination <fresh-external-directory> \
  --repository-root .

# Determinism, source/package rejection, and 14 semantic mutations.
python sources/luther-95-theses/review/verify_contribution.py

# Local link closure check.
python -m build.tools.check_tei_links \
  sources/luther-95-theses/candidate/package/content.tei.xml

# Declared-library CVW review (Windows).
python cvw_app/launch_windows.py --declared-library --repository-root . \
  --candidate-dir <fresh-external-directory> --port 0 \
  --session-output <fresh-session-directory>

# Capture a ready Compare route into a fresh directory outside protected inputs.
python -m cvw_app.capture_review capture \
  --receipt <session-receipt.json> --url '<exact Compare URL>' \
  --output <fresh-evidence-directory>
```

The submitted candidate package is in
`sources/luther-95-theses/candidate/package/`; `candidate/validation.json`
has `status: pass` and no findings, and `candidate/text-quality.json` is
`completed` with `coverage: partial`, `review_status: required`, and zero
observations. Scope confirmation in issue #1, rights review, human acceptance,
and publication remain open.
