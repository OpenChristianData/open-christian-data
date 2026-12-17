"""Deterministic source-bound TEI candidate for Luther's English 95 Theses (PG #274)."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Mapping

from jsonschema import Draft202012Validator
from lxml import etree


CONVERTER_ID = "ocd-luther-95-theses-pg274-english-to-tei"
CONVERTER_VERSION = "1"
TEI = "http://www.tei-c.org/ns/1.0"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
SOURCE_PATH = "sources/luther-95-theses/pg274.txt"
SOURCE_BYTES = 50_091
SOURCE_SHA256 = "edb5dbcb5363073aa8392f40ebc9696ed566dc7e4143bce23440cff1f411b1c2"
SOURCE_LINE_COUNT = 1_122
CREDIT = "Unit 7 Online (https://unit7.online)"
PROFILE_CONTRACT = "ocd-luther-95-theses-profile-v1"
POLICY_CONTRACT = "ocd-luther-95-theses-validation-policy-v1"
POLICY_ID = "luther-95-theses-pg274-english-policy-v1"
ACCOUNTABILITY_CONTRACT = "ocd-luther-95-theses-source-accountability-v1"
PROVENANCE_CONTRACT = "ocd-luther-95-theses-candidate-provenance-v1"

_EXPECTED_REGION_IDS = (
    "pg-header",
    "pg-start-marker",
    "blank-before-english",
    "english-title-page",
    "blank-after-title-page",
    "english-heading-and-date",
    "blank-before-introduction",
    "english-introduction",
    "blank-before-theses",
    "english-theses",
    "blank-after-english",
    "english-conversion-notice",
    "blank-before-latin",
    "latin-witness",
    "blank-before-end-line",
    "pg-end-line",
    "blank-before-end-marker",
    "pg-end-marker",
    "blank-after-end-marker",
    "pg-license",
)


def _sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _canonical(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        + "\n"
    ).encode("utf-8")


def _strict_json(path: Path, label: str) -> dict[str, object]:
    def reject(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{label} has duplicate key {key!r}")
            result[key] = value
        return result

    try:
        value = json.loads(path.read_bytes().decode("utf-8"), object_pairs_hook=reject)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label} is not strict UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value


def _norm(value: str) -> str:
    return " ".join(value.split())


def _source_lines(source: bytes) -> list[str]:
    if len(source) != SOURCE_BYTES or _sha(source) != SOURCE_SHA256:
        raise ValueError("Luther retained source bytes drifted")
    if source.count(b"\r\n") != SOURCE_LINE_COUNT or not source.endswith(b"\r\n"):
        raise ValueError("Luther retained source CRLF line contract drifted")
    if b"\n" in source.replace(b"\r\n", b"") or b"\r" in source.replace(b"\r\n", b""):
        raise ValueError("Luther retained source contains a non-CRLF newline")
    try:
        text = source.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError("Luther retained source is not strict UTF-8") from exc
    parts = text.split("\r\n")
    if len(parts) != SOURCE_LINE_COUNT + 1 or parts[-1] != "":
        raise ValueError("Luther retained source line census drifted")
    return parts[:-1]


def _verify_regions(profile: Mapping[str, object], lines: list[str]) -> list[dict[str, object]]:
    raw_regions = profile.get("regions")
    if not isinstance(raw_regions, list) or len(raw_regions) != len(_EXPECTED_REGION_IDS):
        raise ValueError("Luther profile region count drifted")
    regions: list[dict[str, object]] = []
    expected_start = 1
    for expected_id, raw in zip(_EXPECTED_REGION_IDS, raw_regions, strict=True):
        if not isinstance(raw, dict):
            raise ValueError("Luther profile region is invalid")
        if raw.get("id") != expected_id:
            raise ValueError("Luther profile region order drifted")
        start = raw.get("start_line")
        end = raw.get("end_line")
        disposition = raw.get("disposition")
        target = raw.get("tei_target")
        reason = raw.get("reason")
        if not isinstance(start, int) or not isinstance(end, int) or start != expected_start or end < start:
            raise ValueError("Luther profile region boundaries are not contiguous")
        if disposition not in {"mapped", "excluded"}:
            raise ValueError("Luther profile region disposition is invalid")
        if disposition == "mapped" and (not isinstance(target, str) or not target):
            raise ValueError("Luther mapped region lacks a TEI target")
        if disposition == "excluded" and target is not None:
            raise ValueError("Luther excluded region has a TEI target")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Luther profile region lacks a reason")
        if expected_id.startswith("blank-"):
            if any(line.strip() for line in lines[start - 1 : end]):
                raise ValueError(f"Luther blank region {expected_id} contains nonblank text")
        regions.append(
            {
                "id": expected_id,
                "start_line": start,
                "end_line": end,
                "line_count": end - start + 1,
                "disposition": disposition,
                "tei_target": target,
                "reason": reason,
            }
        )
        expected_start = end + 1
    if expected_start != SOURCE_LINE_COUNT + 1:
        raise ValueError("Luther profile regions do not cover the complete retained file")
    if lines[24] != "*** START OF THE PROJECT GUTENBERG EBOOK DISPUTATION OF DOCTOR MARTIN LUTHER ON THE POWER AND EFFICACY OF INDULGENCES ***":
        raise ValueError("Luther Project Gutenberg start marker drifted")
    if lines[37] != "Disputation of Doctor Martin Luther":
        raise ValueError("Luther English title line drifted")
    if not lines[46].strip().startswith("(Philadelphia: A. J. Holman Company, 1915), Vol. 1, pp. 29-38."):
        raise ValueError("Luther English publication statement drifted")
    if lines[51].strip() != "DISPUTATION OF DOCTOR MARTIN LUTHER" or lines[53].strip() != "INDULGENCES":
        raise ValueError("Luther English heading drifted")
    if lines[55] != "OCTOBER 31, 1517":
        raise ValueError("Luther English date line drifted")
    if not lines[57].startswith("Out of love for the truth and the desire to bring it to light"):
        raise ValueError("Luther English introduction drifted")
    if lines[64] != "In the Name our Lord Jesus Christ. Amen.":
        raise ValueError("Luther English invocation drifted")
    if not lines[66].startswith("1. Our Lord and Master Jesus Christ"):
        raise ValueError("Luther first thesis line drifted")
    if not lines[407].endswith("than through the assurance of peace."):
        raise ValueError("Luther last thesis line drifted")
    if not lines[411].startswith("======"):
        raise ValueError("Luther conversion notice opening separator drifted")
    if lines[428].strip() != '"Disputatio pro Declaratione Virtutis Indulgentiarum."':
        raise ValueError("Luther Latin witness heading drifted")
    if not lines[767].startswith("End of Project Gutenberg's Martin Luther's 95 Theses"):
        raise ValueError("Luther Project Gutenberg end line drifted")
    if not lines[771].startswith("*** END OF THE PROJECT GUTENBERG EBOOK "):
        raise ValueError("Luther Project Gutenberg end marker drifted")
    if not lines[776].startswith("Updated editions will replace the previous one"):
        raise ValueError("Luther Project Gutenberg license start drifted")
    return regions


def _parse_source(lines: list[str], profile: Mapping[str, object]) -> dict[str, object]:
    title_page = [lines[i - 1].strip() for i in range(38, 48) if lines[i - 1].strip()]
    if len(title_page) != 7:
        raise ValueError("Luther title-page text line count drifted")
    heading_lines = [lines[i - 1].strip() for i in range(52, 55)]
    date_line = lines[55].strip()
    intro_1 = _norm(" ".join(lines[57:63]))
    intro_2 = lines[64].strip()
    flat = _norm(" ".join(lines[66:408]))
    markers = list(re.finditer(r"(?<!\d)(\d{1,2})\.\s+", flat))
    numbers = [int(match.group(1)) for match in markers]
    if numbers != list(range(1, 96)):
        raise ValueError("Luther source does not contain the sequential 95-thesis inventory")
    if flat[: markers[0].start()].strip():
        raise ValueError("Luther source has unexpected text before thesis 1")
    theses: list[tuple[int, str]] = []
    for index, match in enumerate(markers):
        end = markers[index + 1].start() if index + 1 < len(markers) else len(flat)
        body = flat[match.end() : end].strip()
        if not body:
            raise ValueError(f"Luther thesis {match.group(1)} is empty")
        theses.append((int(match.group(1)), body))
    expected = profile.get("expected")
    if not isinstance(expected, dict) or expected.get("thesis_count") != 95:
        raise ValueError("Luther profile expected thesis count drifted")
    return {
        "title_page": title_page,
        "heading_lines": heading_lines,
        "date": date_line,
        "intro_1": intro_1,
        "intro_2": intro_2,
        "theses": theses,
    }


def _tei(tag: str, attrs: Mapping[str, str] | None = None, text: str | None = None) -> etree._Element:
    node = etree.Element(f"{{{TEI}}}{tag}", dict(attrs or {}))
    if text is not None:
        node.text = text
    return node


def _sub(parent: etree._Element, tag: str, attrs: Mapping[str, str] | None = None, text: str | None = None) -> etree._Element:
    node = etree.SubElement(parent, f"{{{TEI}}}{tag}", dict(attrs or {}))
    if text is not None:
        node.text = text
    return node


def _build_tei(profile: Mapping[str, object], parsed: Mapping[str, object]) -> bytes:
    identity = profile["identity"]
    rights = profile["rights"]
    assert isinstance(identity, dict) and isinstance(rights, dict)
    root = etree.Element(
        f"{{{TEI}}}TEI",
        {XML_ID: "luther-95-theses-pg274-english-candidate", XML_LANG: "en"},
        nsmap={None: TEI},
    )
    header = _sub(root, "teiHeader")
    file_desc = _sub(header, "fileDesc")
    title_stmt = _sub(file_desc, "titleStmt")
    _sub(title_stmt, "title", text=str(identity["work_title"]))
    _sub(title_stmt, "author", text=str(identity["creator_statement"]))
    resp = _sub(title_stmt, "respStmt")
    _sub(resp, "resp", text="English translation and edition")
    _sub(resp, "name", text=str(identity["translator_editor_statement"]))
    resp = _sub(title_stmt, "respStmt")
    _sub(resp, "resp", text="ASCII conversion for Project Wittenberg")
    _sub(resp, "name", text="Allen Mulvey")
    resp = _sub(title_stmt, "respStmt")
    _sub(resp, "resp", text="candidate reconstruction, checks, and visual review")
    _sub(resp, "name", text=CREDIT)
    publication = _sub(file_desc, "publicationStmt")
    _sub(publication, "publisher", text="Open Christian Data")
    availability = _sub(publication, "availability", {"status": "restricted"})
    _sub(
        availability,
        "p",
        text=(
            "Nonaccepted candidate; publication is not authorized. Historical English text is "
            "public domain in the United States; Project Gutenberg terms apply to the retained "
            "digital file and its identifiers. See README.source.md."
        ),
    )
    source_desc = _sub(file_desc, "sourceDesc")
    bibl = _sub(source_desc, "bibl")
    _sub(bibl, "title", text=str(identity["work_title"]))
    _sub(bibl, "author", text=str(identity["creator_statement"]))
    _sub(bibl, "date", {"type": "original-work"}, text=str(identity["work_date"]))
    _sub(bibl, "date", {"type": "historical-publication"}, text=str(identity["historical_publication_year"]))
    _sub(bibl, "publisher", text=str(identity["historical_publisher"]))
    _sub(bibl, "pubPlace", text=str(identity["historical_pub_place"]))
    _sub(bibl, "ptr", {"target": str(rights["provider_url"])})
    _sub(bibl, "idno", {"type": "sha256"}, text=SOURCE_SHA256)
    _sub(
        bibl,
        "note",
        {"type": "print-source"},
        text=(
            "Works of Martin Luther, Vol. 1, pp. 29-38 (Philadelphia: A. J. Holman Company, 1915). "
            "English translation by Adolph Spaeth, L. D. Reed, Henry Eyster Jacobs, et al."
        ),
    )
    _sub(
        bibl,
        "note",
        {"type": "digital-source"},
        text=(
            "Project Gutenberg eBook #274, https://www.gutenberg.org/ebooks/274 (retrieved 2026-12-17). "
            "Retained notice: converted to ASCII format for Project Wittenberg by Allen Mulvey and in the public domain."
        ),
    )
    _sub(
        bibl,
        "note",
        {"type": "source-scope"},
        text=(
            "English work only. The retained file also contains the Project Gutenberg wrapper and license, "
            "the Project Wittenberg conversion notice, and a separate Latin Disputatio; those are excluded from this TEI."
        ),
    )
    encoding = _sub(header, "encodingDesc")
    _sub(
        encoding,
        "p",
        text=(
            "The English work is mapped from Project Gutenberg eBook #274. Hard line wraps and repeated "
            "intra-line spaces in prose are normalized to single spaces; paragraph and thesis boundaries "
            "are explicit and thesis numbers are stored in list item @n. Wording and punctuation are unchanged."
        ),
    )
    revision = _sub(header, "revisionDesc", {"status": "candidate"})
    _sub(
        revision,
        "change",
        {"when": "2026-12-17", "who": "https://unit7.online"},
        text="Generated as a nonaccepted source-bound candidate by Unit 7 Online (https://unit7.online).",
    )
    text = _sub(root, "text")
    front = _sub(text, "front")
    title_div = _sub(front, "div", {"type": "title-page", XML_ID: "title-page"})
    title_page = parsed["title_page"]
    assert isinstance(title_page, list)
    for index, line in enumerate(title_page[:3], 1):
        _sub(title_div, "p", {"n": str(index)}, text=line)
    imprint = _sub(title_div, "p", {"n": "4"}, text=title_page[3])
    for line in title_page[4:]:
        lb = _sub(imprint, "lb")
        lb.tail = line
    body = _sub(text, "body")
    work_div = _sub(body, "div", {"type": "work", XML_ID: "disputation"})
    heading_lines = parsed["heading_lines"]
    assert isinstance(heading_lines, list)
    head = _sub(work_div, "head", text=heading_lines[0])
    for line in heading_lines[1:]:
        lb = _sub(head, "lb")
        lb.tail = line
    _sub(work_div, "p", {"n": "date"}, text=str(parsed["date"]))
    _sub(work_div, "p", {"n": "introduction"}, text=str(parsed["intro_1"]))
    _sub(work_div, "p", {"n": "invocation"}, text=str(parsed["intro_2"]))
    theses = parsed["theses"]
    assert isinstance(theses, list)
    thesis_list = _sub(work_div, "list", {"type": "ordered", "subtype": "theses", XML_ID: "theses", "rend": "theses"})
    for number, thesis_text in theses:
        _sub(thesis_list, "item", {"n": str(number)}, text=thesis_text)
    return etree.tostring(root, encoding="UTF-8", xml_declaration=True, pretty_print=True)


def _unresolved_records() -> tuple[dict[str, str], ...]:
    return (
        {
            "id": "luther-95-theses-scope-confirmation",
            "status": "open",
            "kind": "scope",
            "detail": "Maintainer confirmation of the English-only scope and assignment is pending in issue #1.",
        },
        {
            "id": "luther-95-theses-printed-witness-review",
            "status": "open",
            "kind": "edition-witness",
            "detail": "Only the Project Gutenberg plain-text transcription was retained; no page images of the 1915 printed pages were inspected, so printed typography and any transcription differences remain unverified.",
        },
        {
            "id": "luther-95-theses-latin-witness-exclusion",
            "status": "open",
            "kind": "scope",
            "detail": "The Latin Disputatio in the same retained file is excluded from this English candidate and is not assessed here.",
        },
        {
            "id": "luther-95-theses-source-quality-review",
            "status": "open",
            "kind": "editorial",
            "detail": "Source spellings and punctuation, including 'In the Name our Lord Jesus Christ' and 'highsounding', are preserved as in the digital witness; no corrections were made.",
        },
        {
            "id": "luther-95-theses-rights-review",
            "status": "open",
            "kind": "rights",
            "detail": "Public-domain status in the USA and Project Gutenberg terms are recorded; territorial rights and the release notice require review before publication.",
        },
        {
            "id": "luther-95-theses-textual-acceptance",
            "status": "open",
            "kind": "acceptance",
            "detail": "Technical validation and agent visual review do not establish human acceptance.",
        },
        {
            "id": "luther-95-theses-publication-review",
            "status": "open",
            "kind": "publication",
            "detail": "This candidate is nonaccepted and not publication-authorized.",
        },
    )


def _authority_bindings(manifest: object) -> dict[str, dict[str, object]]:
    return {
        str(item["name"]): {
            "path": item["path"],
            "bytes": item["bytes"],
            "sha256": item["sha256"],
            "role": item["role"],
        }
        for item in manifest.record["authorities"]
    }


def _convert(manifest: object) -> Mapping[str, bytes]:
    manifest.verify()
    profile = _strict_json(manifest.authority_path("reconstruction-profile"), "Luther profile")
    policy = _strict_json(manifest.authority_path("validation-policy"), "Luther policy")
    if profile.get("contract") != PROFILE_CONTRACT:
        raise ValueError("Luther profile contract drifted")
    if policy.get("contract") != POLICY_CONTRACT or policy.get("policy_id") != POLICY_ID:
        raise ValueError("Luther validation policy identity drifted")
    if policy.get("candidate_status") != "nonaccepted":
        raise ValueError("Luther validation policy status drifted")
    for key in ("work_id", "edition_id", "acquisition_id", "source_id"):
        if manifest.record.get(key) != profile.get(key):
            raise ValueError(f"Luther source manifest {key} differs from profile")
    if manifest.record.get("source_id") != "luther-95-theses-pg274-english-retained":
        raise ValueError("Luther source manifest source_id drifted")
    required_ids = [item["id"] for item in _unresolved_records()]
    if policy.get("required_unresolved_ids") != required_ids:
        raise ValueError("Luther validation policy unresolved scope drifted")
    source = manifest.authority_path("retained-pg274-text").read_bytes()
    lines = _source_lines(source)
    regions = _verify_regions(profile, lines)
    parsed = _parse_source(lines, profile)
    tei_bytes = _build_tei(profile, parsed)
    theses = parsed["theses"]
    assert isinstance(theses, list)
    excluded_by_id = {region["id"]: region["line_count"] for region in regions if region["disposition"] == "excluded"}
    accountability = {
        "contract": ACCOUNTABILITY_CONTRACT,
        "work_id": profile["work_id"],
        "edition_id": profile["edition_id"],
        "acquisition_id": profile["acquisition_id"],
        "source_id": manifest.record["source_id"],
        "source_path": SOURCE_PATH,
        "source_bytes": SOURCE_BYTES,
        "source_sha256": SOURCE_SHA256,
        "encoding": "UTF-8",
        "newline": "CRLF",
        "line_count": SOURCE_LINE_COUNT,
        "regions": regions,
        "mapped": {
            "title_page_text_lines": len(parsed["title_page"]),
            "heading_lines": len(parsed["heading_lines"]),
            "date_paragraphs": 1,
            "introduction_paragraphs": 2,
            "theses": len(theses),
        },
        "excluded": {
            "pg_wrapper_lines": sum(
                excluded_by_id[key]
                for key in ("pg-header", "pg-start-marker", "pg-end-line", "pg-end-marker")
            ),
            "blank_lines": sum(
                region["line_count"] for region in regions if region["id"].startswith("blank-")
            ),
            "english_conversion_notice_lines": excluded_by_id["english-conversion-notice"],
            "latin_witness_lines": excluded_by_id["latin-witness"],
            "pg_license_lines": excluded_by_id["pg-license"],
        },
        "transformation_policy": profile["transformation_policy"],
        "contributor_credit": CREDIT,
        "candidate_tei_sha256": _sha(tei_bytes),
    }
    schema = _strict_json(
        manifest.authority_path("source-accountability-schema"),
        "Luther source accountability schema",
    )
    errors = sorted(Draft202012Validator(schema).iter_errors(accountability), key=str)
    if errors:
        raise ValueError(f"Luther source accountability schema failure: {errors[0].message}")
    provenance = {
        "contract": PROVENANCE_CONTRACT,
        "status": "nonaccepted",
        "work_id": profile["work_id"],
        "edition_id": profile["edition_id"],
        "acquisition_id": profile["acquisition_id"],
        "textual_form_id": profile["textual_form_id"],
        "source_id": manifest.record["source_id"],
        "source_manifest_sha256": manifest.sha256,
        "source_path": SOURCE_PATH,
        "source_bytes": SOURCE_BYTES,
        "source_sha256": SOURCE_SHA256,
        "identity": profile["identity"],
        "rights": profile["rights"],
        "contributor_credit": CREDIT,
        "issue_url": profile["issue_url"],
        "source_region_census": regions,
        "candidate_boundary": {
            "technical_validation_status": "candidate-pending-validation",
            "human_acceptance_status": "unresolved",
            "publication_status": "not-authorized",
            "canonical_data_or_ir_written": False,
        },
        "authorities": _authority_bindings(manifest),
    }
    return {
        "README.source.md": manifest.authority_path("source-attribution-readme").read_bytes(),
        "content.tei.xml": tei_bytes,
        "source-accountability.json": _canonical(accountability),
        "provenance.json": _canonical(provenance),
        "unresolved.jsonl": b"".join(_canonical(item) for item in _unresolved_records()),
    }


_convert.converter_id = CONVERTER_ID
_convert.converter_version = CONVERTER_VERSION
_convert.implementation_path = Path(__file__).resolve()
