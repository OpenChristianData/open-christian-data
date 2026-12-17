# Text-quality review: Luther 95 Theses candidate

- Review date: 2026-12-17
- Reviewer: Unit 7 Online (agent review, not human acceptance)
- Candidate digest: `f354d130474125b129dd96d2909d5fafc07f6443460e32bbd06745e023160df0`
- Retained source: `sources/luther-95-theses/pg274.txt`, 50,091 bytes,
  SHA-256 `edb5dbcb5363073aa8392f40ebc9696ed566dc7e4143bce23440cff1f411b1c2`
- Candidate TEI SHA-256: `e49b13db97bdfb2d2b2271e6a62ed0bacf44312f05af063183fd7fd1ed1c5ba0`
- Screen report: `candidate/text-quality.json` (sha256
  `61ce1045a3da42dfd8c4cf32ef7d9e3e3cdfe7f777dfc4fd93a64d766cc8700b`)
- Validation report: `candidate/validation.json` (sha256
  `5e6fcd82d8c7d4405859f3f65d19cf13d1c2d537d417f6d35bcd6dba5f841f40`)

The runner reports `status: completed`, `coverage: partial`,
`review_status: required`, `text_correctness: not_assessed`, and no character
observations (`observation_counts: {}`).

## Input dispositions

| Input | Role | Screen disposition |
| --- | --- | --- |
| `sources/luther-95-theses/pg274.txt` | primary-source | screened (plain text; 49,987 characters, 1 unit); zero observations. |
| `sources/luther-95-theses/luther-95-theses.reconstruction-profile.json` | complete-source-feature-profile | screened (JSON string values, 96 units, 3,370 characters); zero observations. |
| `sources/luther-95-theses/luther-95-theses.validation-policy.json` | independent-validation-policy | screened (JSON string values, 27 units); zero observations. |
| `sources/luther-95-theses/luther-95-theses.source-accountability.schema.json` | complete-source-accountability-schema | screened (JSON string values, 70 units); zero observations. |
| `ocd_kernel/reconstruction/schemas/candidate-package-v1.schema.json` | candidate-package-schema | screened (JSON string values, 46 units, 621 characters); zero observations. |
| `library/works/luther-95-theses/work.json` | work-identity-config | screened (JSON string values, 22 units, 631 characters); zero observations. |
| `library/works/luther-95-theses/forms/luther-95-theses-english/editions/luther-95-theses-pg274-english/acquisitions/luther-95-theses-pg274-acquired.json` | acquisition-selection-authority | screened (JSON string values, 15 units, 939 characters); zero observations. |
| `package/content.tei.xml` | candidate-tei | screened (XML element text and child tails, 293 units, 18,188 characters); zero observations. |
| `sources/luther-95-theses/README.source.md` | source-attribution-readme | `not_screened`: Markdown has no generic reader. Manually reviewed: it contains support headings, source/rights statements and credits, not literary text from the work. Its exact bytes are bound by the oracle to the authority copy. |
| `ocd_kernel/tei/vendor/xsd/tei_all.xsd` | tei-validation-schema | `not_screened`: schema file, not prose. Its bytes are hash-bound and it is used for TEI P5 validation. |

## Findings and inherited readings

- No character observations were reported in the screened inputs or candidate
  TEI. No corrections, spelling normalization, or dehyphenation were applied.
- Inherited source readings visible on inspection include `In the Name our Lord
  Jesus Christ. Amen.` (the digital witness omits "of"), `highsounding`, and the
  Latin phrase `Poenitentiam agite` embedded in English thesis 1. They remain
  unchanged and are recorded in `unresolved.jsonl` under
  `luther-95-theses-source-quality-review`.
- The digital witness uses hard wraps and occasional repeated spaces. Mapped
  prose collapses whitespace to single spaces; wording, spelling, punctuation,
  and order are unchanged. The exact retained bytes remain authoritative.
- XML attributes, JSON keys, and Markdown/XSD files are outside the generic
  character screen. Oracle checks compare TEI structure, header fields, credit
  text, and bound bytes directly.

## Limits

This review accounts for all screen inputs and records the two unsupported
formats. It does not establish edition quality, compare the transcription with
printed page images, resolve rights, or grant human acceptance.
