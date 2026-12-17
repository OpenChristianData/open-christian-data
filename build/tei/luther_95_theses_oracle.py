"""Independent source reader and validator for the Luther 95 Theses candidate."""

from __future__ import annotations

import hashlib
from importlib.metadata import version as distribution_version
import json
from pathlib import Path
import platform
import re
import sys
from typing import Mapping

from jsonschema import Draft202012Validator
from lxml import etree


ORACLE_ID = "ocd-luther-95-theses-independent-source-oracle"
ORACLE_VERSION = "1"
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
CONVERTER_ID = "ocd-luther-95-theses-pg274-english-to-tei"
CONVERTER_VERSION = "1"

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

_EXPECTED_UNRESOLVED = (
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


def _sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _canonical(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        + "\n"
    ).encode("utf-8")


def _strict(content: bytes, label: str) -> dict[str, object]:
    def reject(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{label} has duplicate key {key!r}")
            result[key] = value
        return result

    try:
        value = json.loads(content.decode("utf-8"), object_pairs_hook=reject)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label} is not strict UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value


def _closure_digest() -> str:
    return _sha(
        _canonical(
            {
                "oracle_sha256": _sha(Path(__file__).resolve(strict=True).read_bytes()),
                "distributions": {
                    name: distribution_version(name)
                    for name in ("jsonschema", "lxml")
                },
            }
        )
    )


def _norm(value: str) -> str:
    return " ".join(value.split())


def _tag(name: str) -> str:
    return f"{{{TEI}}}{name}"


def _children(node: etree._Element, names: list[str], label: str) -> None:
    if [child.tag for child in node] != [_tag(name) for name in names]:
        raise ValueError(f"Luther {label} child order drifted")


def _leaf(
    node: etree._Element,
    name: str,
    text: str,
    attributes: Mapping[str, str] | None = None,
) -> None:
    if (
        node.tag != _tag(name)
        or dict(node.attrib) != dict(attributes or {})
        or (node.text or "") != text
        or len(node) != 0
        or (node.tail or "").strip() != ""
    ):
        raise ValueError(f"Luther {name} element drifted")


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


def _find_line(lines: list[str], predicate: object, label: str, start: int = 1) -> int:
    for number in range(start, len(lines) + 1):
        if predicate(lines[number - 1]):
            return number
    raise ValueError(f"Luther source marker not found: {label}")


def _derive_regions(lines: list[str], profile: Mapping[str, object]) -> list[dict[str, object]]:
    start_marker = _find_line(lines, lambda line: line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK "), "PG start marker")
    title_line = _find_line(lines, lambda line: line == "Disputation of Doctor Martin Luther", "English title line")
    heading_line = _find_line(lines, lambda line: line.strip() == "DISPUTATION OF DOCTOR MARTIN LUTHER", "English heading")
    date_line = _find_line(lines, lambda line: line == "OCTOBER 31, 1517", "English date")
    intro_line = _find_line(lines, lambda line: line.startswith("Out of love for the truth and the desire to bring it to light"), "English introduction")
    invocation_line = _find_line(lines, lambda line: line == "In the Name our Lord Jesus Christ. Amen.", "English invocation")
    first_thesis_line = _find_line(lines, lambda line: line.startswith("1. Our Lord and Master Jesus Christ"), "first thesis")
    thesis_95_line = _find_line(lines, lambda line: line.startswith("95. And thus be confident"), "thesis 95")
    last_thesis_line = _find_line(lines, lambda line: line.endswith("than through the assurance of peace."), "last thesis line", thesis_95_line)
    conversion_notice_line = _find_line(lines, lambda line: line.strip().startswith("This text was converted to ASCII format for Project Wittenberg by"), "conversion notice")
    notice_start = _find_line(lines, lambda line: line.startswith("======"), "conversion notice opening separator", last_thesis_line + 1)
    notice_end = _find_line(lines, lambda line: line.startswith("======"), "conversion notice closing separator", conversion_notice_line + 1)
    latin_heading_line = _find_line(lines, lambda line: line.strip() == '"Disputatio pro Declaratione Virtutis Indulgentiarum."', "Latin heading")
    pg_end_line = _find_line(lines, lambda line: line.startswith("End of Project Gutenberg's Martin Luther's 95 Theses"), "PG end line")
    end_marker = _find_line(lines, lambda line: line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK "), "PG end marker")
    license_start = _find_line(lines, lambda line: line.startswith("Updated editions will replace the previous one"), "PG license start")
    title_end = _find_line(
        lines,
        lambda line: line.strip().startswith("(Philadelphia: A. J. Holman Company, 1915), Vol. 1, pp. 29-38."),
        "English publication statement",
        title_line,
    )
    latin_end = pg_end_line - 1
    while latin_end > latin_heading_line and not lines[latin_end - 1].strip():
        latin_end -= 1
    if lines[latin_end - 1].strip() != "M.D.Xvii.":
        raise ValueError("Luther Latin witness end marker drifted")
    derived = [
        ("pg-header", 1, start_marker - 1, "excluded", None),
        ("pg-start-marker", start_marker, start_marker, "excluded", None),
        ("blank-before-english", start_marker + 1, title_line - 1, "excluded", None),
        ("english-title-page", title_line, title_end, "mapped", "front/div[@type='title-page']"),
        ("blank-after-title-page", title_end + 1, heading_line - 1, "excluded", None),
        ("english-heading-and-date", heading_line, date_line, "mapped", "body/div[@type='work']/head and p[@n='date']"),
        ("blank-before-introduction", date_line + 1, intro_line - 1, "excluded", None),
        ("english-introduction", intro_line, invocation_line, "mapped", "body/div[@type='work']/p[@n='introduction'] and p[@n='invocation']"),
        ("blank-before-theses", invocation_line + 1, first_thesis_line - 1, "excluded", None),
        ("english-theses", first_thesis_line, last_thesis_line, "mapped", "body/div[@type='work']/list[@type='ordered'][@subtype='theses']"),
        ("blank-after-english", last_thesis_line + 1, notice_start - 1, "excluded", None),
        ("english-conversion-notice", notice_start, notice_end, "excluded", None),
        ("blank-before-latin", notice_end + 1, latin_heading_line - 1, "excluded", None),
        ("latin-witness", latin_heading_line, latin_end, "excluded", None),
        ("blank-before-end-line", latin_end + 1, pg_end_line - 1, "excluded", None),
        ("pg-end-line", pg_end_line, pg_end_line, "excluded", None),
        ("blank-before-end-marker", pg_end_line + 1, end_marker - 1, "excluded", None),
        ("pg-end-marker", end_marker, end_marker, "excluded", None),
        ("blank-after-end-marker", end_marker + 1, license_start - 1, "excluded", None),
        ("pg-license", license_start, SOURCE_LINE_COUNT, "excluded", None),
    ]
    raw_regions = profile.get("regions")
    if not isinstance(raw_regions, list) or len(raw_regions) != len(derived):
        raise ValueError("Luther profile region count drifted")
    regions: list[dict[str, object]] = []
    expected_start = 1
    for expected_id, raw, (region_id, start, end, disposition, target) in zip(
        _EXPECTED_REGION_IDS, raw_regions, derived, strict=True
    ):
        if not isinstance(raw, dict):
            raise ValueError("Luther profile region is invalid")
        if (
            raw.get("id") != expected_id
            or raw.get("id") != region_id
            or raw.get("start_line") != start
            or raw.get("end_line") != end
            or raw.get("disposition") != disposition
            or raw.get("tei_target") != target
            or start != expected_start
            or end < start
        ):
            raise ValueError(f"Luther profile region differs from source-derived boundary: {expected_id}")
        reason = raw.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Luther profile region lacks a reason")
        if expected_id.startswith("blank-") and any(line.strip() for line in lines[start - 1 : end]):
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
        raise ValueError("Luther source-derived regions do not cover the complete retained file")
    return regions


def _derive_content(lines: list[str], regions: list[dict[str, object]]) -> dict[str, object]:
    by_id = {str(region["id"]): region for region in regions}
    title = by_id["english-title-page"]
    title_page = [
        lines[number - 1].strip()
        for number in range(int(title["start_line"]), int(title["end_line"]) + 1)
        if lines[number - 1].strip()
    ]
    if len(title_page) != 7:
        raise ValueError("Luther source title-page text line count drifted")
    heading_region = by_id["english-heading-and-date"]
    heading_lines = [
        lines[number - 1].strip()
        for number in range(int(heading_region["start_line"]), int(heading_region["end_line"]))
        if lines[number - 1].strip()
    ]
    if len(heading_lines) != 3:
        raise ValueError("Luther source heading line count drifted")
    date_line = lines[int(heading_region["end_line"]) - 1].strip()
    intro_region = by_id["english-introduction"]
    intro_start = int(intro_region["start_line"])
    intro_end = int(intro_region["end_line"])
    invocation_line = lines[intro_end - 1].strip()
    intro_1 = _norm(" ".join(lines[intro_start - 1 : intro_end - 2]))
    intro_2 = invocation_line
    thesis_region = by_id["english-theses"]
    thesis_start = int(thesis_region["start_line"])
    thesis_end = int(thesis_region["end_line"])
    if "  8. " not in lines[92] or "  23. " not in lines[140] or "  81. " not in lines[347]:
        raise ValueError("Luther source mid-line thesis markers 8, 23, and 81 drifted")
    flat = _norm(" ".join(lines[thesis_start - 1 : thesis_end]))
    markers = list(re.finditer(r"(?<!\d)(\d{1,2})\.\s+", flat))
    if [int(match.group(1)) for match in markers] != list(range(1, 96)):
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
    return {
        "title_page": title_page,
        "heading_lines": heading_lines,
        "date": date_line,
        "intro_1": intro_1,
        "intro_2": intro_2,
        "theses": theses,
    }


def _verify_tei(
    candidate: object,
    manifest: object,
    profile: Mapping[str, object],
    content: Mapping[str, object],
) -> None:
    tei_bytes = candidate.member_bytes("content.tei.xml")
    try:
        root = etree.fromstring(tei_bytes)
    except etree.XMLSyntaxError as exc:
        raise ValueError("Luther TEI is not well-formed") from exc
    xsd = etree.XMLSchema(etree.parse(str(manifest.authority_path("tei-p5-xsd"))))
    if not xsd.validate(root):
        raise ValueError(f"Luther TEI P5 schema failure: {xsd.error_log}")
    if (
        root.tag != _tag("TEI")
        or dict(root.attrib) != {XML_ID: "luther-95-theses-pg274-english-candidate", XML_LANG: "en"}
    ):
        raise ValueError("Luther TEI root drifted")
    _children(root, ["teiHeader", "text"], "TEI")
    header, text = root
    identity = profile["identity"]
    rights = profile["rights"]
    assert isinstance(identity, dict) and isinstance(rights, dict)
    _children(header, ["fileDesc", "encodingDesc", "revisionDesc"], "header")
    file_desc, encoding, revision = header
    _children(file_desc, ["titleStmt", "publicationStmt", "sourceDesc"], "fileDesc")
    title_stmt, publication, source_desc = file_desc
    _children(title_stmt, ["title", "author", "respStmt", "respStmt", "respStmt"], "titleStmt")
    _leaf(title_stmt[0], "title", str(identity["work_title"]))
    _leaf(title_stmt[1], "author", str(identity["creator_statement"]))
    _children(title_stmt[2], ["resp", "name"], "translation respStmt")
    _leaf(title_stmt[2][0], "resp", "English translation and edition")
    _leaf(title_stmt[2][1], "name", str(identity["translator_editor_statement"]))
    _children(title_stmt[3], ["resp", "name"], "ASCII respStmt")
    _leaf(title_stmt[3][0], "resp", "ASCII conversion for Project Wittenberg")
    _leaf(title_stmt[3][1], "name", "Allen Mulvey")
    _children(title_stmt[4], ["resp", "name"], "credit respStmt")
    _leaf(title_stmt[4][0], "resp", "candidate reconstruction, checks, and visual review")
    _leaf(title_stmt[4][1], "name", CREDIT)
    _children(publication, ["publisher", "availability"], "publicationStmt")
    _leaf(publication[0], "publisher", "Open Christian Data")
    availability = publication[1]
    if dict(availability.attrib) != {"status": "restricted"}:
        raise ValueError("Luther availability status drifted")
    _children(availability, ["p"], "availability")
    _leaf(
        availability[0],
        "p",
        "Nonaccepted candidate; publication is not authorized. Historical English text is public domain in the United States; Project Gutenberg terms apply to the retained digital file and its identifiers. See README.source.md.",
    )
    _children(source_desc, ["bibl"], "sourceDesc")
    bibl = source_desc[0]
    _children(
        bibl,
        ["title", "author", "date", "date", "publisher", "pubPlace", "ptr", "idno", "note", "note", "note"],
        "source bibliography",
    )
    _leaf(bibl[0], "title", str(identity["work_title"]))
    _leaf(bibl[1], "author", str(identity["creator_statement"]))
    _leaf(bibl[2], "date", str(identity["work_date"]), {"type": "original-work"})
    _leaf(bibl[3], "date", str(identity["historical_publication_year"]), {"type": "historical-publication"})
    _leaf(bibl[4], "publisher", str(identity["historical_publisher"]))
    _leaf(bibl[5], "pubPlace", str(identity["historical_pub_place"]))
    _leaf(bibl[6], "ptr", "", {"target": str(rights["provider_url"])})
    _leaf(bibl[7], "idno", SOURCE_SHA256, {"type": "sha256"})
    _leaf(
        bibl[8],
        "note",
        "Works of Martin Luther, Vol. 1, pp. 29-38 (Philadelphia: A. J. Holman Company, 1915). English translation by Adolph Spaeth, L. D. Reed, Henry Eyster Jacobs, et al.",
        {"type": "print-source"},
    )
    _leaf(
        bibl[9],
        "note",
        "Project Gutenberg eBook #274, https://www.gutenberg.org/ebooks/274 (retrieved 2026-12-17). Retained notice: converted to ASCII format for Project Wittenberg by Allen Mulvey and in the public domain.",
        {"type": "digital-source"},
    )
    _leaf(
        bibl[10],
        "note",
        "English work only. The retained file also contains the Project Gutenberg wrapper and license, the Project Wittenberg conversion notice, and a separate Latin Disputatio; those are excluded from this TEI.",
        {"type": "source-scope"},
    )
    _children(encoding, ["p"], "encodingDesc")
    _leaf(
        encoding[0],
        "p",
        "The English work is mapped from Project Gutenberg eBook #274. Hard line wraps and repeated intra-line spaces in prose are normalized to single spaces; paragraph and thesis boundaries are explicit and thesis numbers are stored in list item @n. Wording and punctuation are unchanged.",
    )
    if dict(revision.attrib) != {"status": "candidate"}:
        raise ValueError("Luther revision status drifted")
    _children(revision, ["change"], "revisionDesc")
    _leaf(
        revision[0],
        "change",
        "Generated as a nonaccepted source-bound candidate by Unit 7 Online (https://unit7.online).",
        {"when": "2026-12-17", "who": "https://unit7.online"},
    )
    _children(text, ["front", "body"], "text")
    front, body = text
    _children(front, ["div"], "front")
    title_div = front[0]
    if dict(title_div.attrib) != {"type": "title-page", XML_ID: "title-page"}:
        raise ValueError("Luther title-page wrapper drifted")
    _children(title_div, ["p", "p", "p", "p"], "title-page")
    title_page = content["title_page"]
    assert isinstance(title_page, list)
    for index in range(3):
        _leaf(title_div[index], "p", title_page[index], {"n": str(index + 1)})
    imprint = title_div[3]
    if (
        dict(imprint.attrib) != {"n": "4"}
        or (imprint.text or "") != title_page[3]
        or [child.tag for child in imprint] != [_tag("lb")] * 3
        or [child.text or "" for child in imprint] != ["", "", ""]
        or [child.tail or "" for child in imprint] != title_page[4:]
        or (imprint.tail or "").strip() != ""
    ):
        raise ValueError("Luther title-page imprint drifted")
    _children(body, ["div"], "body")
    work_div = body[0]
    if dict(work_div.attrib) != {"type": "work", XML_ID: "disputation"}:
        raise ValueError("Luther work wrapper drifted")
    _children(work_div, ["head", "p", "p", "p", "list"], "work")
    head = work_div[0]
    heading_lines = content["heading_lines"]
    assert isinstance(heading_lines, list)
    if (
        (head.text or "") != heading_lines[0]
        or [child.tag for child in head] != [_tag("lb")] * 2
        or [child.tail or "" for child in head] != heading_lines[1:]
        or (head.tail or "").strip() != ""
    ):
        raise ValueError("Luther body heading drifted")
    _leaf(work_div[1], "p", str(content["date"]), {"n": "date"})
    _leaf(work_div[2], "p", str(content["intro_1"]), {"n": "introduction"})
    _leaf(work_div[3], "p", str(content["intro_2"]), {"n": "invocation"})
    thesis_list = work_div[4]
    if dict(thesis_list.attrib) != {"type": "ordered", "subtype": "theses", XML_ID: "theses", "rend": "theses"}:
        raise ValueError("Luther thesis list wrapper drifted")
    theses = content["theses"]
    assert isinstance(theses, list)
    if len(thesis_list) != 95:
        raise ValueError("Luther TEI thesis count drifted")
    for index, (node, (number, expected)) in enumerate(zip(thesis_list, theses, strict=True), 1):
        if (
            node.tag != _tag("item")
            or dict(node.attrib) != {"n": str(number)}
            or (node.text or "") != expected
            or len(node) != 0
            or (node.tail or "").strip() != ""
        ):
            raise ValueError(f"Luther TEI thesis {index} order, identity, or text drifted")


def _expected_accountability(
    manifest: object,
    profile: Mapping[str, object],
    regions: list[dict[str, object]],
    content: Mapping[str, object],
    tei_sha256: str,
) -> dict[str, object]:
    excluded_by_id = {str(region["id"]): int(region["line_count"]) for region in regions if region["disposition"] == "excluded"}
    theses = content["theses"]
    assert isinstance(theses, list)
    return {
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
            "title_page_text_lines": len(content["title_page"]),
            "heading_lines": len(content["heading_lines"]),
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
                int(region["line_count"]) for region in regions if str(region["id"]).startswith("blank-")
            ),
            "english_conversion_notice_lines": excluded_by_id["english-conversion-notice"],
            "latin_witness_lines": excluded_by_id["latin-witness"],
            "pg_license_lines": excluded_by_id["pg-license"],
        },
        "transformation_policy": profile["transformation_policy"],
        "contributor_credit": CREDIT,
        "candidate_tei_sha256": tei_sha256,
    }


def _expected_provenance(
    manifest: object,
    profile: Mapping[str, object],
    regions: list[dict[str, object]],
) -> dict[str, object]:
    return {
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
        "authorities": {
            str(item["name"]): {
                "path": item["path"],
                "bytes": item["bytes"],
                "sha256": item["sha256"],
                "role": item["role"],
            }
            for item in manifest.record["authorities"]
        },
    }


def _oracle(manifest: object, candidate: object) -> dict[str, object]:
    manifest.verify()
    candidate.verify_integrity()
    profile_bytes = manifest.authority_path("reconstruction-profile").read_bytes()
    policy_bytes = manifest.authority_path("validation-policy").read_bytes()
    profile = _strict(profile_bytes, "Luther profile")
    policy = _strict(policy_bytes, "Luther policy")
    if profile.get("contract") != PROFILE_CONTRACT:
        raise ValueError("Luther profile contract drifted")
    if (
        policy.get("contract") != POLICY_CONTRACT
        or policy.get("policy_id") != POLICY_ID
        or policy.get("oracle_id") != ORACLE_ID
        or policy.get("candidate_status") != "nonaccepted"
    ):
        raise ValueError("Luther validation policy identity drifted")
    if policy.get("required_unresolved_ids") != [item["id"] for item in _EXPECTED_UNRESOLVED]:
        raise ValueError("Luther validation policy unresolved scope drifted")
    forbidden = policy.get("forbidden_oracle_imports")
    if not isinstance(forbidden, list) or "build.tei.luther_95_theses_reconstruction" not in forbidden:
        raise ValueError("Luther validation policy does not forbid converter import")
    for key in ("work_id", "edition_id", "acquisition_id", "source_id"):
        if manifest.record.get(key) != profile.get(key):
            raise ValueError(f"Luther source manifest {key} differs from profile")
    if manifest.record.get("source_id") != "luther-95-theses-pg274-english-retained":
        raise ValueError("Luther source manifest source_id drifted")
    converter = manifest.record.get("converter")
    validator = manifest.record.get("validator")
    if (
        not isinstance(converter, Mapping)
        or converter.get("id") != CONVERTER_ID
        or converter.get("version") != CONVERTER_VERSION
    ):
        raise ValueError("Luther converter binding drifted")
    if (
        not isinstance(validator, Mapping)
        or validator.get("id") != ORACLE_ID
        or validator.get("version") != ORACLE_VERSION
        or validator.get("implementation_sha256") != _sha(Path(__file__).resolve(strict=True).read_bytes())
        or validator.get("import_closure_sha256") != _closure_digest()
    ):
        raise ValueError("Luther validator binding drifted")
    manifest_path = manifest.path.relative_to(manifest.repository_root).as_posix()
    if (
        candidate.manifest.get("status") != "nonaccepted"
        or candidate.manifest.get("source_id") != manifest.record["source_id"]
        or candidate.manifest.get("source_manifest")
        != {"path": manifest_path, "sha256": manifest.sha256}
        or candidate.manifest.get("converter") != dict(converter)
        or candidate.manifest.get("package_schema") != dict(manifest.record["package_schema"])
    ):
        raise ValueError("Luther candidate manifest binding drifted")
    source = manifest.authority_path("retained-pg274-text").read_bytes()
    lines = _source_lines(source)
    regions = _derive_regions(lines, profile)
    content = _derive_content(lines, regions)
    _verify_tei(candidate, manifest, profile, content)
    tei_bytes = candidate.member_bytes("content.tei.xml")
    expected_accountability = _expected_accountability(manifest, profile, regions, content, _sha(tei_bytes))
    accountability_bytes = candidate.member_bytes("source-accountability.json")
    if _strict(accountability_bytes, "Luther accountability") != expected_accountability or accountability_bytes != _canonical(expected_accountability):
        raise ValueError("Luther source accountability drifted")
    schema = _strict(manifest.authority_path("source-accountability-schema").read_bytes(), "Luther accountability schema")
    errors = sorted(Draft202012Validator(schema).iter_errors(expected_accountability), key=str)
    if errors:
        raise ValueError(f"Luther source accountability schema failure: {errors[0].message}")
    expected_provenance = _expected_provenance(manifest, profile, regions)
    provenance_bytes = candidate.member_bytes("provenance.json")
    if _strict(provenance_bytes, "Luther provenance") != expected_provenance or provenance_bytes != _canonical(expected_provenance):
        raise ValueError("Luther provenance or metadata drifted")
    unresolved_bytes = candidate.member_bytes("unresolved.jsonl")
    expected_unresolved_bytes = b"".join(_canonical(item) for item in _EXPECTED_UNRESOLVED)
    if unresolved_bytes != expected_unresolved_bytes:
        raise ValueError("Luther unresolved scope drifted")
    if candidate.member_bytes("README.source.md") != manifest.authority_path("source-attribution-readme").read_bytes():
        raise ValueError("Luther source attribution README drifted")
    result: dict[str, object] = {
        "status": "pass",
        "oracle_id": ORACLE_ID,
        "oracle_version": ORACLE_VERSION,
        "implementation_sha256": _sha(Path(__file__).resolve(strict=True).read_bytes()),
        "import_closure_sha256": _closure_digest(),
        "runtime": f"{platform.python_implementation()} {platform.python_version()} ({Path(sys.executable).resolve(strict=True)})",
        "source_manifest_sha256": manifest.sha256,
        "candidate_sha256": candidate.sha256,
        "profile_sha256": _sha(profile_bytes),
        "package_schema_sha256": _sha(manifest.authority_path("candidate-package-schema").read_bytes()),
        "source_sha256": _sha(source),
        "xsd_sha256": _sha(manifest.authority_path("tei-p5-xsd").read_bytes()),
        "policy_sha256": _sha(policy_bytes),
        "findings": [],
    }
    result["result_sha256"] = _sha(_canonical(result))
    return result


_oracle.oracle_id = ORACLE_ID
_oracle.oracle_version = ORACLE_VERSION
_oracle.implementation_path = Path(__file__).resolve()
