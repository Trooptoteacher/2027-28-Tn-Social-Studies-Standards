#!/usr/bin/env python3
"""Gate for the 2027-28 TN Social Studies standards set.

    python3 tools/validate_standards.py                      # schema + integrity
    python3 tools/validate_standards.py --verbatim           # also re-read the PDF

Exit 0 only when there are zero BLOCKERs. Warnings print but do not fail.

Checks
------
 1  every course file parses and carries the required fields
 2  codes are correctly prefixed, zero-padded, unique and gapless from .01
 3  strand letters come only from the published set (C/E/G/H/P/T/TCA)
 4  the geo/tca/standardCount flags agree with the standards themselves
 5  index.json agrees with the files on disk -- no course listed twice, none missing
 6  --verbatim: every standard's text still appears, character for character, in
    the source PDF. This is the anti-fabrication gate. A standard that has been
    reworded, truncated, or invented cannot pass it.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STANDARDS_DIR = ROOT / "standards"
INDEX = ROOT / "index.json"

LEGAL_STRANDS = {"C", "E", "G", "H", "P", "T", "TCA"}
REQUIRED_COURSE_FIELDS = ["course", "title", "level", "standardsPrefix", "standardsYear",
                          "description", "source", "provenance", "practices",
                          "standardCount", "hasContentStrand", "standards"]
REQUIRED_STANDARD_FIELDS = ["code", "text", "strand", "strandRaw", "geo", "tca",
                            "era", "eraOverview", "cluster", "sourcePage"]

# A letter with a digit fused on ("Mexico2"), a numeral opening a dated note, or the note's own words.
FOOTNOTE_LEAK = re.compile(r"[A-Za-z]\d{1,2}\b|(^|[.)\s])\d{1,2} On [A-Z][a-z]+ \d|Board on Geographic Names")

blockers, warnings = [], []


def block(msg):
    blockers.append(msg)


def warn(msg):
    warnings.append(msg)


def squash(s):
    """Compare on letters and digits only: PDF extraction varies in whitespace,
    hyphenation and quote glyphs, and none of that is a content difference."""
    return re.sub(r"[^a-z0-9]", "", s.lower())


def load_courses():
    out = []
    for path in sorted(STANDARDS_DIR.glob("*.json")):
        try:
            out.append((path, json.loads(path.read_text())))
        except json.JSONDecodeError as e:
            block(f"{path.name}: not valid JSON ({e})")
    return out


def check_course(path, c):
    name = path.name
    for f in REQUIRED_COURSE_FIELDS:
        if f not in c:
            block(f"{name}: missing required field {f!r}")
    if c.get("standardsYear") != "2027-28":
        block(f"{name}: standardsYear is {c.get('standardsYear')!r}, expected '2027-28'")

    pfx = c.get("standardsPrefix", "")
    stds = c.get("standards", [])
    if not stds:
        block(f"{name}: no standards")
        return

    seen, nums = set(), []
    for s in stds:
        for f in REQUIRED_STANDARD_FIELDS:
            if f not in s:
                block(f"{name} {s.get('code','?')}: missing field {f!r}")
        code = s.get("code", "")
        if not re.fullmatch(re.escape(pfx) + r"\.\d{2,3}", code):
            block(f"{name}: malformed code {code!r} for prefix {pfx!r}")
            continue
        if code in seen:
            block(f"{name}: duplicate code {code}")
        seen.add(code)
        nums.append(int(code.split(".")[1]))

        if not s.get("text", "").strip():
            block(f"{name} {code}: empty standard text")
        # A page footnote must never become part of a standard. The 2026-11-20 PDF
        # prints the Gulf of America note at the foot of three pages; read as prose,
        # its mark fused onto a word ("Gulf of Mexico2") and its text was appended to
        # 2.17, 5.42 and 7.57. Notes live in the standard's "footnotes" list instead.
        leak = FOOTNOTE_LEAK.search(s.get("text", ""))
        if leak:
            block(f"{name} {code}: footnote mark or text in the standard: {leak.group(0)!r}")
        for fn in s.get("footnotes", []):
            if not (re.fullmatch(r"\d{1,2}", str(fn.get("marker", ""))) and fn.get("text", "").strip()):
                block(f"{name} {code}: malformed footnote {fn!r}")
        bad = set(s.get("strand", [])) - LEGAL_STRANDS
        if bad:
            block(f"{name} {code}: illegal strand letters {sorted(bad)}")
        if s.get("geo") != ("G" in s.get("strand", [])):
            block(f"{name} {code}: geo flag disagrees with strand")
        if s.get("tca") != ("TCA" in s.get("strand", [])):
            block(f"{name} {code}: tca flag disagrees with strand")
        if c.get("hasContentStrand") and not s.get("strand"):
            warn(f"{name} {code}: no Content Strand printed in the source document")

    nums.sort()
    gaps = [n for n in range(1, nums[-1] + 1) if n not in nums]
    if gaps:
        block(f"{name}: code gaps {[f'{pfx}.{n:02d}' for n in gaps]}")
    if c.get("standardCount") != len(stds):
        block(f"{name}: standardCount {c.get('standardCount')} != {len(stds)} standards")
    if c.get("geoCount") != sum(1 for s in stds if s.get("geo")):
        block(f"{name}: geoCount disagrees with the standards")
    if c.get("tcaCount") != sum(1 for s in stds if s.get("tca")):
        block(f"{name}: tcaCount disagrees with the standards")

    practices = c.get("practices", [])
    codes = [p["code"] for p in practices]
    if codes and codes != sorted(set(codes), key=lambda x: int(x.split(".")[1])):
        block(f"{name}: practices are not a unique ascending SSP list")
    for p in practices:
        if not p.get("text", "").strip():
            block(f"{name} {p['code']}: empty practice text")


def check_index(courses):
    if not INDEX.exists():
        block("index.json missing")
        return
    idx = json.loads(INDEX.read_text())
    listed = {c["course"]: c for c in idx.get("courses", [])}
    on_disk = {c["course"]: c for _, c in courses}

    for slug in sorted(set(listed) | set(on_disk)):
        if slug not in listed:
            block(f"index.json does not list course {slug!r}")
        elif slug not in on_disk:
            block(f"index.json lists {slug!r} but standards/{slug}.json is missing")
        elif listed[slug]["standardCount"] != on_disk[slug]["standardCount"]:
            block(f"index.json standardCount for {slug!r} disagrees with the file")

    prefixes = [c["standardsPrefix"] for c in idx.get("courses", [])]
    dupes = {p for p in prefixes if prefixes.count(p) > 1}
    if dupes:
        block(f"index.json: prefix used by more than one course: {sorted(dupes)}")
    total = sum(c["standardCount"] for c in idx.get("courses", []))
    if idx.get("standardCount") != total:
        block(f"index.json standardCount {idx.get('standardCount')} != {total}")


def check_verbatim(courses):
    try:
        import pymupdf
    except ImportError:
        warn("--verbatim skipped: pymupdf is not installed (pip install pymupdf)")
        return
    idx = json.loads(INDEX.read_text())
    pdf = ROOT / idx["sourceFile"]
    if not pdf.exists():
        block(f"--verbatim: source PDF not found at {pdf}")
        return
    doc = pymupdf.open(pdf)
    # The Content Strand cell is laid out BETWEEN a standard's stem and its
    # bullet list, so raw page text interleaves strand letters into the middle
    # of the standard. Drop strand-only lines before comparing; they are the one
    # thing the parse deliberately lifts out of the prose.
    strand_line = re.compile(r"^(?:C|E|G|H|P|T|TCA)(?:\s*[.,]\s*(?:C|E|G|H|P|T|TCA))*\s*[.,]?$")
    # Each page's text opens with its own printed page number. A standard that
    # crosses a page break reads "...decision and its 142 impact..." in the
    # joined window unless that number is dropped too.
    # A strand cell can also sit flush on the end of a prose line (AAH.13 in the
    # 2026-11-20 revision); strip a trailing run of 3+ strand tokens too.
    trailing = re.compile(r"\s(?:C|E|G|H|P|T|TCA)(?:\s*,\s*(?:C|E|G|H|P|T|TCA)){2,}\s*,?\s*$")
    # A footnote reference mark is a superscript numeral ("Gulf of Mexico" + "2"). The
    # parser keeps the mark out of the standard and records the note in "footnotes",
    # so the page is read here without superscript numerals as well.
    def page_lines(p):
        for blk in p.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                yield "".join(sp["text"] for sp in ln["spans"]
                              if not (sp["flags"] & 1 and re.fullmatch(r"\d{1,2}", sp["text"].strip())))

    page_text = ["".join(squash(trailing.sub("", l)) for l in page_lines(p)
                         if not strand_line.match(l.strip())
                         and l.strip() != str(n + 1)) for n, p in enumerate(doc)]
    segmented = []

    for _, c in courses:
        for s in c["standards"]:
            # bullets are the document's own glyphs; squash() drops them anyway
            needle = squash(s["text"])
            p = s["sourcePage"] - 1
            window = "".join(page_text[max(0, p - 1):min(len(page_text), p + 2)])
            if needle not in window and "•" in s["text"]:
                # A two-column bullet list that crosses a page break has no
                # single contiguous run in the PDF text stream (US.27, W.52 in
                # the 2026-11-20 revision); the parser regroups it by column.
                # Then the stem and EVERY bullet must each appear verbatim in
                # the window. Reported below, so it is never silent.
                # A bullet that itself wraps across the break is split by the
                # other column's bullets; cut each found bullet out of the window
                # and look again, so only the document's own text can close it.
                parts = [squash(x) for x in s["text"].split("•") if squash(x)]
                w, left = window, list(parts)
                for _ in range(len(parts)):
                    found = [p_ for p_ in left if p_ in w]
                    if not found:
                        break
                    for p_ in found:
                        w = w.replace(p_, "", 1)
                    left = [p_ for p_ in left if p_ not in found]
                if not left:
                    segmented.append(f"{c['course']} {s['code']}")
                    continue
            if needle not in window:
                block(f"{c['course']} {s['code']}: text does not appear verbatim "
                      f"in the source PDF near page {s['sourcePage']}")
        for pr in c["practices"]:
            if not any(squash(pr["text"]) in t for t in page_text):
                block(f"{c['course']} {pr['code']}: practice text not found in the source PDF")
    if segmented:
        print(f"  NOTE  verified bullet by bullet (two-column list across a page break): "
              f"{', '.join(segmented)}")


def main():
    courses = load_courses()
    if not courses:
        block("no course files found in standards/")
    for path, c in courses:
        check_course(path, c)
    check_index(courses)
    if "--verbatim" in sys.argv:
        check_verbatim(courses)

    total = sum(len(c.get("standards", [])) for _, c in courses)
    print(f"{len(courses)} courses, {total} standards")
    for w in warnings:
        print(f"  WARN    {w}")
    for b in blockers:
        print(f"  BLOCKER {b}")
    print(f"\n{len(blockers)} blockers, {len(warnings)} warnings")
    return 1 if blockers else 0


if __name__ == "__main__":
    sys.exit(main())
