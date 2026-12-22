# Provenance

## The document

| | |
|---|---|
| **Title** | Tennessee Social Studies Standards, Effective 2027-2028 through 2035-2036 School Years (Last Revised: 11/20/2026) |
| **File** | `source/TN-Social-Studies-Standards-2027-28.pdf` |
| **Pages** | 292 |
| **Supplied by** | Sean Reynolds, 2026-12-14, as *"11-20-26-VI-Q-TN-Academic-Standards-for-Social-Studies-Clean.pdf"* (the State Board of Education's November 20, 2026 meeting packet, item VI.Q, clean copy) |
| **Official URL** | https://www.tn.gov/content/dam/tn/stateboardofeducation/documents/2026-sbe-meetings/november-20,-2026-sbe-meeting/11-20-26%20VI%20Q%20TN%20Academic%20Standards%20for%20Social%20Studies%20Clean.pdf |
| **Scope** | K–12, 20 courses, 1,012 standards, SSP.01–SSP.06 per course |
| **Status** | **Source of truth for all 2027-28 building and all new content** (Sean, 2026-12-14: "any new content being created must come from this") |
| **Bytes** | 1,732,573 |
| **SHA-256** | `644f61ec07c4cff48707ec0cf5dc446948f78a11d754dd8b5e45f29e1397089e` |

The SHA-256 above is the fingerprint of the exact file Sean supplied. Everything in this repository
is derived from it, so the chain is only checkable if the document itself can be identified — and
until 2026-08-30 nothing recorded it. `tools/check_provenance.py` recomputes the hash and fails if
the PDF in `source/` is not byte-for-byte that file, which is what makes every claim below testable
rather than asserted.

Every standard in `standards/` is parsed verbatim from this file. Nothing is summarised, reworded,
reordered, or invented. `tools/validate_standards.py --verbatim` re-opens the PDF and requires every
standard's text to still appear in it character for character; it exits non-zero if any does not.

## What the document says about itself

The Introduction (page 2) gives its own review and adoption timeline. Quoted verbatim:

> The Tennessee State Social Studies Standards were reviewed and developed by Tennessee educators,
> historians, and advocates for social studies education for Tennessee students. […] The SRC
> finished all of their work on September 28, 2023.
>
> The Tennessee State Board of Education approved the standards on final reading during their
> quarterly meeting in February 2024, and implementation of standards will begin in the 2027-28
> school year. Technical, non-substantive revisions were made during the November 2026 quarterly
> meeting.

So this is the **Board-approved** text, with the November 2026 technical revisions applied. The
2027-28 implementation date is the document's own, and the cover gives the full window: effective
2027-28 through 2035-36.

## Document history

| Date | Document | Pages | SHA-256 | Note |
|---|---|---|---|---|
| 2026-08-28 | *2027-28 NEW Adoption TN Academic Social Studies Standards.pdf* (pre-adoption draft; its introduction still described the February 2024 vote in the future tense) | 269 | `f62fd21f6a1854e48d9dc3b07c90b4607a95a23efeaa7edfb53595c19e297100` | Superseded 2026-12-14 |
| 2026-12-14 | SBE November 20, 2026 revision, *Last Revised: 11/20/2026* | 292 | `644f61ec07c4cff48707ec0cf5dc446948f78a11d754dd8b5e45f29e1397089e` | **Current** |

### What changed between the two (measured by the re-parse, not by eye)

- **Same 20 courses, same 1,012 standards, same codes.** No standard was added, dropped or
  renumbered, and every course's count, geography count and TCA count is unchanged.
- **167 field changes across the standards** (text, strand, TCA or geography flag): **91 are
  punctuation, spacing or capitalization only** (e.g., *14th amendment* → *14th Amendment*), and
  **76 change wording** — almost all copy edits: *Emmitt* → *Emmett* Till (US.75), *President*
  added before a name (US.17, US.62), acronyms spelled out (US.89 NAFTA and FMLA, US.91 NCLB).
  `git diff standards/` at the commit that swapped the file is the exact list.
- **Page numbers moved for every standard** (`sourcePage`); the U.S. History course now runs
  pp. 236–262.
- **One anomaly resolved:** AAH.13 now prints its Content Strand (C, E, G, H, P), so the
  `documentAnomalies` entry for it is gone. The two strand punctuation typos (5.18, TN.03) remain
  in the source and remain recorded.
- **Crosswalk:** still 413 colliding codes and 82 of 94 in U.S. History. One standard whose wording
  grew now falls below the match threshold and reads as retired + new rather than revised:
  2027-28 **US.89** (Clinton administration; 2026-27 US.91). Treat it as a revision of its
  predecessor when carrying an asset; the threshold was not tuned to hide this. (**7.57** was listed
  here too until 2026-12-22. Its "growth" was the leaked footnote below, not a wording change: with the
  footnote removed it matches 2026-27 7.56 exactly.)
- **Parser and validator changes this revision needed** (each found by a failing gate, not
  anticipated): a strand cell set flush against the prose (AAH.13, 3 pt gap); two-column bullet
  lists that cross a page break (US.27, W.52), regrouped column by column; and the printed page
  number, which the verbatim window now drops. A planted wording error in AAH.13, US.06 and W.52
  was still caught after the change.

### Footnote fix (2026-12-22, same document, no text change by the State Board)

The PDF prints one footnote on three pages (pp. 43, 80, 115): the Gulf of Mexico / Gulf of America
note. The parser read it as standard text. Two defects, six standards:

- **The reference mark fused onto the word.** 2.15, 5.39 and 7.54 read "Gulf of Mexico1/2/3". The
  mark is a superscript span; it is now dropped from the text.
- **The note was appended to the next standard on the page.** 2.17, 5.42 and 7.57 ended with
  "1/2/3 On February 9, 2025, following Executive Order 14172, ...". The note sits at the foot of
  the page under a small plain numeral; lines from there down are now kept out of the prose.

Nothing is lost: the note is kept verbatim in the marked standard's new `footnotes` list
(`{marker, text, sourcePage}`), on 2.15, 5.39 and 7.54. The fix changes exactly those six `text`
fields plus three `footnotes` entries; every other standard is byte-identical. Two gates now hold it:
`parse_standards.py` fails a parse that leaves a fused mark or note text in a standard, and
`validate_standards.py` blocks the same pattern independently (it caught all six in the pre-fix
files) and reads the PDF without superscript numerals for the `--verbatim` check. The crosswalk was
rebuilt: 7.56 → 7.57 is now **unchanged** (it had read as one retired standard plus one new one).

Downstream: every pin of this repo taken before this fix carries the six bad texts. Re-pin per the
rule below.

### If the State Board revises the document again

Do not hand-patch individual standards, and do not diff by eye. Re-run the pipeline:

```bash
# replace the file in place, keeping the same name
python3 tools/parse_standards.py source/TN-Social-Studies-Standards-2027-28.pdf standards/
python3 tools/validate_standards.py --verbatim
python3 tools/build_crosswalk.py ../2026-27-Tn.-Social-Studies-Standards
git diff --stat standards/ crosswalk/
```

The parse is deterministic and idempotent, so `git diff` is the difference between the two documents —
exact, per standard, with nothing missed. Anything the diff touches must then be re-checked
downstream through the crosswalk, because a re-coded standard invalidates every asset pointing at
the old code. `2026-27-Tn.-Social-Studies-Standards` is untouched by any of this.

## Parse method

`tools/parse_standards.py`. The PDF has a real text layer (it is not a vector export), and it styles
every element distinctly, so the parser classifies by font metadata rather than by guessing at line
order:

| Style | Element |
|---|---|
| bold, matches a header token | table header cell (`Standard`, `Number`, `Content Standard`, `Content`, `Strand`) |
| bold ≥ 14pt | era or topic heading above a standards table |
| bold, starts `Overview:` | the era's overview paragraph |
| plain 14pt | a standard code (`US.01`) or a practice code (`SSP.01`) |
| plain 12pt | standard text, or a course-description / overview continuation |
| plain 11–12pt, strand letters only | the Content Strand cell |

Four details are load-bearing, each one a bug that was found and fixed rather than a precaution:

- **Lines are read in the PDF's own order and are never re-sorted by y-coordinate.** A code cell is
  vertically centred against a wrapped text cell, so a y-sort detaches the first line of every
  two-line standard and silently hands it to the previous standard.
- **Header cells are matched before headings.** Most headings are 18pt, but Grade 7 sets its three
  Renaissance/Reformation topic headings at 14pt — the same size the header cells use.
- **A strand cell frequently shares a line with the prose**, sometimes even a single text span. It is
  split off at the column gap, found adaptively: a fixed x-threshold cuts mid-sentence, because the
  strand column's left edge moves with the cell's width.
- **A strand cell can wrap** (`C, G, H, P, T,` / `TCA`). Consuming only the first line drops the TCA
  flag from the standard and leaves `TCA` sitting at the end of the standard's text.

Two independent checks run on every course, and the parser exits non-zero on either:

- an independent **table-geometry parse** must not find a standard code the line parse missed
- codes must be **gapless** from `.01` to the course maximum, with no duplicates

The parser also detects and records source-document defects rather than silently normalising them —
see `documentAnomalies` in `index.json`.

## Related repositories

| Repository | Role |
|---|---|
| `Trooptoteacher/2026-27-Tn.-Social-Studies-Standards` | Standards in force **through 2026-27**. Still current for this year's teaching. Not superseded, not edited. |
| `Trooptoteacher/-2026-27-Social-Studies-Primary-Sources` | Primary-source library keyed to **2026-27** codes. Re-point through the crosswalk before any 2027-28 use. |
| `Trooptoteacher/history-hack-web-app` | Where 2027-28 courses are **built and delivered**, under a separate `2027-28` namespace. See `GOVERNANCE.md`. |
