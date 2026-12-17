# Independence, prior exposure, and shared-assumption notes

- Work: `luther-95-theses`, English witness from Project Gutenberg #274.
- Author of converter and oracle: same agent session (Unit 7 Online, 2026-12-17).
- Candidate digest: `f354d130474125b129dd96d2909d5fafc07f6443460e32bbd06745e023160df0`.

## Prior exposure

The converter `build/tei/luther_95_theses_reconstruction.py` was written before
the oracle `build/tei/luther_95_theses_oracle.py` in the same session. The
oracle author had seen the converter, the profile, and the source during that
work. This is therefore **not** blind discovery and not an independent human
review. The independence claim is limited to code-path separation: the oracle
does not import or call the converter, re-reads the retained bytes, re-derives
the source region boundaries from marker lines, parses the 95-thesis inventory
itself, and compares its own expected values with the candidate TEI and the
other bound authorities.

## Shared assumptions and corroboration

1. **Same retained bytes and whitespace normalization.** Both readers verify
   the source byte count, SHA-256, CRLF census, and strict UTF-8, then normalize
   mapped prose with `" ".join(text.split())`. A defect in that normalization
   could affect both. Corroboration: the transformation policy is declared in
   `README.source.md` and the TEI `encodingDesc`; the exact retained bytes stay
   unchanged; the oracle checks that mapped wording and punctuation match its
   independent parse; and the CVW visual review compares rendered source and
   TEI wording at title page, opening, theses 8, 23, 81, and 95.
2. **Thesis-marker pattern.** Both readers locate theses inside the declared
   thesis region with the same pattern, `(?<!\d)(\d{1,2})\.\s+`, on normalized
   text. This is the main shared extraction assumption. Corroboration: the
   source region contains no other digit-period tokens (a scan yields only
   `1.` through `95.`); both readers require the marker sequence to be exactly
   1–95 with nonempty bodies and no text before marker 1; the oracle separately
   confirms the three mid-line markers (8, 23, 81) and the ending text of
   thesis 95; the CVW visual review inspects those mid-line markers and the
   final boundary; and the 14 challenge mutations confirm that omissions,
   swaps, renumbering, extra items, and altered wording are rejected.
3. **Parser and serializer stack.** The converter serializes candidate TEI with
   `lxml`; the oracle and XSD validator also parse with `lxml`. A shared parser
   or serializer quirk could hide a defect from both. Corroboration: XSD
   validation passes, the oracle checks exact element order, attributes, text,
   and tails, the TEI link check passes, and CVW (browser XML/JS rendering, a
   different stack) displays the expected title page, ordered numbers, and
   wording in the six captured frames.
4. **Structural constants repeated in both files.** Region ids, source digest,
   and unresolved-scope records are duplicated as constants rather than imported
   from one module. This avoids a shared runtime dependency, but both copies were
   written by the same author; the profile, source-accountability sidecar,
   schema, and oracle records are compared for consistency.

## What is not claimed

- Not blind discovery and not independent human review.
- No comparison with 1915 printed page images (none retained).
- No final rights assessment, scope confirmation, acceptance, or publication.
- The independent oracle is an additional check, not a substitute for the
  maintainer's review under the repository's review and acceptance procedure.
