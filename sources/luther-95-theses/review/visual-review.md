# Caller-owned visual review: Luther 95 Theses candidate

- Reviewer and role (agent/human), UTC observation time: Unit 7 Online agent
  reviewer, not human acceptance; frames captured 2026-12-17 between 20:30:56
  and 20:33 UTC and inspected immediately after capture.
- Declared work/member scope and selected feature: `luther-95-theses` /
  English 95 Theses; opening wrapper boundary, title page, body heading/date,
  opening paragraphs, mid-line theses 8, 23, and 81, final thesis 95, and the
  boundary before the excluded conversion notice.
- Exact source manifest/member path and SHA-256: source manifest
  `sources/luther-95-theses/luther-95-theses.source-manifest.json`, SHA-256
  `15a0dff44298e982468c818db9d2ebc284edf28f556f7574ca83d52058b64d27`;
  retained member `sources/luther-95-theses/pg274.txt`, SHA-256
  `edb5dbcb5363073aa8392f40ebc9696ed566dc7e4143bce23440cff1f411b1c2`.
- Exact candidate manifest/TEI and validation path and SHA-256: candidate
  package manifest `sources/luther-95-theses/candidate/package/manifest.json`,
  SHA-256 `f354d130474125b129dd96d2909d5fafc07f6443460e32bbd06745e023160df0`;
  TEI `candidate/package/content.tei.xml`, SHA-256
  `e49b13db97bdfb2d2b2271e6a62ed0bacf44312f05af063183fd7fd1ed1c5ba0`;
  validation `candidate/validation.json`, SHA-256
  `ad98733feda58f347e6f67f95e01abfbdf62e576f60f59c83b06a89aac72062b`,
  status `pass`, findings `[]`.
- Capture receipt path/hash and serving runtime identity/limitation: launch
  receipt copy `sources/luther-95-theses/review/visual/cvw-launch-receipt.json`,
  SHA-256 `eace25b6cc358ebff0b63297dcb9bae8f429858e5c653c6eb2d994c4026f14e1`;
  session `2079546c931443aa96667023f7401376`, origin
  `http://127.0.0.1:54383`, CVW implementation SHA-256
  `c861c5af5abaf47be07e890d80744b3eee8469dac78055169d860658718e71d8`,
  startup snapshot SHA-256
  `678b6af8b249d28e15392ab21a5c5557ceeaab53bf5f4104eb4a33c2ef788e53`,
  Python 3.13.15, `catalog_sha256: null` (declared-library route). Browser
  dispatch was intentionally disabled (`browser_dispatch: returned_false`) so
  no external Chrome window was touched. The newly downloaded Playwright
  Chromium 1259 was blocked by the machine Application Control policy
  (`chrome.dll`, 0x11C7); the maintained `cvw_app.capture_review` entry point
  was run through a local wrapper outside the submitted tree that selects the
  already installed Playwright Chromium headless shell build 1187 without
  changing receipt, route, identity, bundle, or digest checks.
- Frame path, SHA-256, actual media type/dimensions: every frame is a
  `1440x1000` `image/png` at `device_scale_factor=1`:
  - `01-start/frame.png`: SHA-256 `55dfbaa87cf94254e50a4980c76232196612555901105d01fb1896d9feaf0b46`
    (`capture.json` SHA-256 `edc3af07d83fb3fa48a0cbedf0b99eceace13d37eb6198f65f639695cfa76653`).
  - `01b-heading-intro/frame.png`: SHA-256 `110e859a88c9604bed9c06f148df82541e14500f4e492f4fc519a59a9baeeae8`
    (`capture.json` SHA-256 `c258b7c69177e3babb43d6613d7401e85d65cd547bc04aef17709484c21038e2`).
  - `02-thesis-8/frame.png`: SHA-256 `af3543b724f4d8c9a4672c192f799a9801dd0c8ea425ed741a162c71a37f7576`
    (`capture.json` SHA-256 `18902e9b39ca19ec84a8f23bcb94a1157a75de5cdfa63b645069c20ad5a51457`).
  - `03-thesis-23/frame.png`: SHA-256 `5e0187e030076b90eea2c99a83138fef523877c32daaf81ea17d3e5880fa0950`
    (`capture.json` SHA-256 `f863834b9b065c82ed139e5dbf85ed16681a33c0d174cba1a9fdda47b4fb359e`).
  - `04-thesis-81/frame.png`: SHA-256 `eadcc855e5813431ea7e74bf262ec0ade2f873bb3f2982a06265a1986b53bdb0`
    (`capture.json` SHA-256 `e438e057c9c9f9d6df61da78afd957c31d5d0e1d75798b7bdd61cd09be8a234c`).
  - `05-thesis-95/frame.png`: SHA-256 `b070f7900e9561e5012f0f49bf9ad77e02b792fbda3cce84e0458addb2a90bdc`
    (`capture.json` SHA-256 `ab004096f6e938e5f8cce55546c5e88db1beb08a0b045ddce3903049641bfc33`).
  Each bundle also has `compare.json` and `session.json`; all six bundles pass
  `capture_review.verify_bundle`. The bundles were captured outside the
  protected repository root and copied into this review directory with member
  hashes verified, because CVW refuses evidence output inside protected inputs.
- Source pane: actual visible locus, segment/page/member and presentation kind:
  left pane is the retained plain-text member
  `sources/luther-95-theses/pg274.txt` at `text-0` / `start`, source segment
  1 of 2, exact-text `<pre>` presentation. `01-start` shows retained lines 1–24
  (Project Gutenberg header/terms) plus the English title-page block;
  `01b-heading-intro` shows title/imprint, heading, date, introduction, and
  invocation; `02-thesis-8` shows source theses 6–11 around the mid-line
  thesis 8; `03-thesis-23` shows theses 20–25 around the mid-line thesis 23;
  `04-thesis-81` shows theses 78–83 around the mid-line thesis 81;
  `05-thesis-95` shows theses 92–95 followed by the separator and start of the
  Project Wittenberg conversion notice.
- Candidate pane: actual visible locus and segment/page: right pane is
  `content.tei.xml` at `start` / `disputation`, TEI semantic reader.
  `01-start` shows title-page paragraphs and imprint from segment 1 of 2;
  `01b-heading-intro` shows title page, heading, date, introduction, and
  invocation from segment 1 of 2; frames 02–05 display TEI segment 2 of 2
  (theses 1–95) scrolled to the target literals, which are visibly numbered
  6–11, 20–25, 78–83, and 92–95 respectively.
- Visible source content (including whether actual page/image pixels appeared):
  rendered text only; no page or image pixels exist for this plain-text source.
  The source pane visibly shows the Project Gutenberg wrapper/terms on the left;
  the candidate pane begins with the English title page, not the wrapper.
- Comparison observed: wording, order, role/attachment, or bounded discrepancy:
  - Opening boundary: the PG header/terms are visible only on the source side;
    the candidate starts at "Disputation of Doctor Martin Luther" / "on the
    Power and Efficacy of Indulgences" / "by Dr. Martin Luther, 1517" and the
    1915 imprint. Heading, date (`OCTOBER 31, 1517`), introduction, and
    `In the Name our Lord Jesus Christ. Amen.` match in wording and order.
  - Theses 8, 23, and 81 visibly begin mid-line in the source (`priest.  8.`,
    `life.  23.`, `render.  81.`) and appear as separate numbered items 8, 23,
    and 81 in the candidate with the same wording and neighboring order.
  - Thesis 95 ends `...than through the assurance of peace.` on both sides;
    the source continues with the excluded conversion-notice separator below
    it, while the candidate ends at item 95 without that notice.
  - No wording, order, omission, duplication, or attachment discrepancy was
    observed in the inspected loci.
- Warnings, clipping, unsupported features, browser errors and uncovered
  scope: page errors were `[]` in all captures; every target had one visible
  match and was fully inside its pane. Captures 01/01b show the expected
  "No passage matches recorded" notice because no upstream correspondence is
  declared and panes navigate independently. Captures 02–05 show CVW's
  "This passage is outside the sections currently loaded" warning because the
  recorded location `disputation` starts in TEI segment 1 while segment 2 of 2
  was requested; the requested theses section was displayed and no substitute
  content was inferred. Presentation limitations reported by CVW: the three
  sourceDesc notes are shown separately, so inline note continuity/backlinks
  require exact-TEI inspection. `<lb/>` line breaks in the title-page imprint
  and heading are rendered as spaces by CVW rather than visual line breaks;
  exact TEI keeps the `<lb/>` elements and wording/order is unchanged. The
  source pane splits plain text into narrow `<pre>` slots and wraps visually
  within them; content is intact. Not visually inspected: the full middle span
  of theses 2–7, 9–22, 24–80, and 82–94; the excluded Latin witness and PG
  license; and the remainder of the conversion notice. Those are covered by
  source accounting, oracle text comparison, and exclusion metadata.
- Finding layer and supporting TEI/source inspection, or unresolved attribution:
  all observed CVW warnings and line-break/notes presentation differences are
  viewer/presentation-layer limitations, not reconstruction defects. Source
  wording and numbering are checked in the TEI at
  `tei:list[@type='ordered'][@subtype='theses']` items with `@n="1"` through
  `@n="95"`; the oracle independently derives all 95 items and rejects
  omissions, swaps, renumbering, invention, and header/credit changes.
- Next evidence/repair needed, if any: maintainer scope confirmation, rights
  review, an independent human review, and any requested changes. No candidate
  repair is indicated by this bounded visual review.
