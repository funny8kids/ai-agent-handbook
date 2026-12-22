# -*- coding: utf-8 -*-
"""Table axis: does an authored table's ink ever get painted outside its own cell or column?

Why this file exists (round 63). The display-formula half of the round is in
`check_content_overflow.py`. Tables are the other content that has to live inside the reader's
column, and their failure mode is different in kind: GitBook does not render a `<table>` and gives
the page no horizontal scroller for one. Measured live this round, on the worst-candidate page:

    main = 768px, cell = 153px (a 5-column table, 768/5), cell style =
        width: min-width: clamp(100px, calc((100% - 0px) / 5), 100%)
    cell computed: overflow-wrap: anywhere, word-break: break-word, white-space: pre-wrap
    table container: `flex flex-col min-w-full w-fit`, overflow-x: visible  (NO scroller)

Two consequences, and the axis measures both instead of assuming them:
  * CONTENT SPILL: a cell can hold a run that has no break opportunity in it at all, and the ink
    then leaves the box and paints over the neighbouring column. Whether the platform allows that
    is a fact about one CSS rule, measured live: cells compute to `overflow-wrap: anywhere` +
    `word-break: break-word`, so even a run with nothing to break on stays inside its box. The
    reading across the 8 sampled pages (2131 cells, worst-candidate page a project index whose
    tables alone hold 1670 cells) is 0 spills. The rule is therefore asserted
    every run: if GitBook ever drops it, wide cells start painting over their neighbours and this
    axis goes red. The axis' own control is what pinned this wording: `agentbench-webarena-...md`
    looks like a 46-character unbreakable run but breaks at its hyphens, so `candidates()` is a
    ranking heuristic (longest-looking run), not a proof that a page can spill.
  * COLUMN BUST: each cell has `min-width: 100px`, so a table with N columns cannot be narrower
    than 100*N. At N=8 that is 800px > 768px, and with `overflow-x: visible` + `w-fit` the table
    grows past the reader's column with nothing to scroll it. The widest table this repo authors is
    6 columns (checked offline, `floor_check()`), so there is nothing to fix today — but the floor
    is a real cliff, so the check is part of the axis rather than a paragraph in a changelog.

Sampling rule, stated because it is not a random sample, and because since round 102 it has two
halves. Every page that authors an inline `$$` cell in a table is visited -- an unbreakable formula
ignores the platform's breaking rule, so `--pages` is not allowed to push one out of the sweep. The
budget then covers the other half: the N pages holding the longest unbreakable *text* runs. "The
worst cases measure clean" is the claim; "all 175 table pages measure clean" would need a run this
sandbox cannot fit in one session, and `--pages all` is there when it can.

Guards:
  * positive control, injected AFTER the real cells are read (so it cannot contaminate them): the
    page's own cell, its text replaced by a long run with no hyphen, slash or space in it, once
    with the platform's breaking left alone (must read 0 spill) and once with
    `overflow-wrap:normal` (must spill). Without the pair, "0 spills" would be indistinguishable
    from a ruler that reads nothing.
  * `<main>` must measure 768 on every page — reported as a problem when it does not, since a page
    that breaks the premise makes that page's widths mean something else. The copy is laid out at
    `COPY_VIEWPORT` (1440px) for that to mean anything: round 82 measured the same page at 593px in
    a 1280 window, because the article column is a max-width sitting beside two navigation panels
    and the panels mount on a copy too.
  * the served markup must still carry `role=cell` + the clamp() min-width; otherwise the axis is
    measuring something other than what this file documents.
  * "not measured" and "measured bad" never share a counter (round 95). Run concurrently with
    another browser leg, this axis once came back `problems=1` while 979 of the sweep's cells had
    never been read: the 1 was a page that never hydrated, and a single mixed counter made a
    coverage hole look like one content defect among a mostly-clean sweep. `account()` keeps them
    apart, the verdict line states `pages=answered/of-candidates`, and the served-vs-authored cell
    count is printed per page so a page that answers with half its tables cannot be green.

Usage:
    python tools/checks/check_table_overflow.py
    python tools/checks/check_table_overflow.py --pages 12
    python tools/checks/check_table_overflow.py --pages all
    python tools/checks/check_table_overflow.py --selftest   # offline: the bucket accounting
"""
import argparse
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
DOCS = os.path.join(REPO, "docs")
sys.path.insert(0, HERE)

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass

import check_widget_visibility_live as wl                      # noqa: E402
from check_live_column import (live_copy, COPY_VIEWPORT, COPY_CAP_BINDS_AT,        # noqa: E402
                               confirm_window, window_selftest)                    # <base>-rewritten page copy
from check_mermaid_geometry import Server                        # noqa: E402  localhost + browser runner

COLUMN_LIVE = 768           # round 62's measurement of <main>; re-asserted every run
CELL_FLOOR = 100            # px: the platform's clamp() floor, read from the served style
SPILL_TOL = 8               # px: one glyph at the cell's 14px text — below this, sub-pixel noise
FENCE = re.compile(r"^\s*(```|~~~)")
ROW = re.compile(r"^\|(.+)\|\s*$")
# A run a browser cannot break on: no space, no CJK (CJK breaks between any two glyphs), and no
# hyphen or slash — measured, those two DO end a line, so they are break opportunities here too.
TOKEN = re.compile(r"[A-Za-z0-9_.:%#&?=+@]{6,}")
BREAKS = re.compile(r"[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef\s,;)/-]+")
# A run with no break opportunity anywhere: underscores, dots and digits do not let a line break.
# (The first control tried was an authored hyphenated filename, and it measured 0 spill with
# `overflow-wrap:normal` — because a browser ends a line after a hyphen. A control that cannot fail
# is not a control.)
CONTROL_TOKEN = "agent_trajectory_finetuning_pipeline_overview_architecture_v2.png"

# Round 102 put inline `$$…$$` into 20 table cells across 10 pages, and this axis' ranking could not
# see a single one of them: `TOKEN` is a character class of letters, digits and dots, and a formula
# source is braces and backslashes. That is not a cosmetic blind spot — an inline formula is the one
# cell atom the platform's own protection cannot rescue. Measured with the pinned 0.18.7 build:
# `.katex` inherits the cell's `overflow-wrap:anywhere` and its own `white-space`, while
# `.katex-base` computes `white-space:nowrap`, so the glyphs lay out as one unbreakable run and the
# ink can leave the cell while all the surrounding Chinese text breaks happily. One such cell really
# did spill 6.13px, in a 152px column, which is why formula pages are visited first from now on.
MATH_CELL = re.compile(r"\$\$([^$]+)\$\$")


def cell_math(cell):
    """The longest inline `$$…$$` authored in one cell, or "" if the cell carries none.

    Quoted markup is not a formula: the changelog and the style guide write `$$…$$` inside backticks
    to describe this very defect, and the reader sees literal dollars there, so those pages are not
    candidates for ink leaving their box. Note the code span is *deleted*, not unwrapped the way
    `unbreakable()` unwraps it -- unwrapped, the quoted `$$x$$` still reads as a formula pair and the
    census says 11 pages where the reader's ink says 10.
    """
    stripped = re.sub(r"<[^>]+>", "", cell)
    stripped = re.sub(r"`[^`]*`", "", stripped)
    runs = MATH_CELL.findall(stripped)
    return max(runs, key=len) if runs else ""


def authored_tables():
    """{rel: [(row_no, ncols, [cells])]} for markdown tables outside code fences."""
    pages = {}
    for dirpath, _, filenames in os.walk(DOCS):
        rel_dir = os.path.relpath(dirpath, DOCS).replace("\\", "/")
        if rel_dir.startswith("14-templates") or "/." in "/" + rel_dir:
            continue                                  # template pages quote markup, per README;
        for fn in sorted(filenames):                  # .gitbook/ holds asset manifests, not pages
            if not fn.endswith(".md") or fn == "SUMMARY.md":
                continue
            path = os.path.join(dirpath, fn)
            rows, fence, n = [], False, 0
            for line in io.open(path, encoding="utf-8").read().splitlines():
                if FENCE.match(line):
                    fence = not fence
                    continue
                if fence:
                    continue
                m = ROW.match(line.strip())
                if not m:
                    continue
                # Unescaped pipes are cell boundaries. `\|` inside a cell is a literal character to
                # the renderer — this page quotes verdict lines that carry one — and splitting on it
                # made the parser author a cell the reader's table never had (round 95: 981 parsed
                # against 979 served on two rows, and only the served-vs-authored reconciliation
                # caught it).
                parts = [c.strip() for c in re.split(r"(?<!\\)\|", m.group(1))]
                if all(re.fullmatch(r":?-{2,}:?", p) for p in parts if p):
                    continue                          # the |---|---| separator row
                n += 1
                rows.append((n, len(parts), parts))
            if rows:
                pages[os.path.relpath(path, DOCS).replace("\\", "/")] = rows
    return pages


def unbreakable(cell):
    best = ""
    stripped = re.sub(r"<[^>]+>", "", cell)
    stripped = re.sub(r"`([^`]*)`", r"\1", stripped)
    stripped = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", stripped)
    for chunk in BREAKS.split(stripped):
        for t in TOKEN.findall(chunk):
            if len(t) > len(best):
                best = t
    return best


def floor_check(pages):
    """The 100px x N floor against the reader's column: an offline reading with real teeth."""
    widest = max((ncols for rows in pages.values() for _, ncols, _ in rows), default=0)
    cells = sum(len(c) for rows in pages.values() for _, _, c in rows)
    over = sorted({ncols for rows in pages.values() for _, ncols, _ in rows if ncols * CELL_FLOOR > COLUMN_LIVE})
    print("authored tables: pages=%d rows=%d cells=%d widest=%d columns"
          % (len(pages), sum(len(r) for r in pages.values()), cells, widest))
    print("  min-width floor: %d x %dpx = %dpx vs a %dpx column -> %s"
          % (widest, CELL_FLOOR, widest * CELL_FLOOR, COLUMN_LIVE,
             "FITS" if widest * CELL_FLOOR <= COLUMN_LIVE else "BUSTS THE COLUMN"))
    assert not over, "authored tables with %s columns cannot fit the column (100px/cell floor, " \
                     "no scroller): %s" % (over, [p for p, rows in pages.items()
                                                  for _, nc, _ in rows if nc * CELL_FLOOR > COLUMN_LIVE])
    return widest, cells


def candidates(pages, count):
    """Pages to visit live: every cell that carries an inline formula, then the longest text runs.

    Two rankings because the two atoms fail for two different reasons, and `--pages` budgets only
    the text half. A text run spills only if the platform's `overflow-wrap` stops working, so the
    longest run is the right probe; an inline formula cannot be rescued by any breaking rule, so
    *any* page that authors one is a candidate and the count must not push it out of the sweep.
    """
    math_rows, text_rows = [], []
    for rel, rows in sorted(pages.items()):
        cells = [c for _, _, cs in rows for c in cs]
        tok = max((unbreakable(c) for c in cells), key=len, default="")
        wide_math = max((cell_math(c) for c in cells), key=len, default="")
        (math_rows if wide_math else text_rows).append(
            (len(wide_math), len(tok), rel, tok if not wide_math else "$$%s$$" % wide_math[:30]))
    math_rows.sort(reverse=True)
    text_rows.sort(key=lambda t: (t[1], t[2]), reverse=True)
    picked = math_rows + (text_rows if count == "all" else text_rows[:max(0, count)])
    return [(rel, ln, tok) for _m, ln, rel, tok in picked], len(math_rows)


def live_url(rel):
    """Local page -> reader's document through the site's own index (never guess a URL)."""
    # Chapter index pages are authored as `.../README.md`, so the suffix is not always missing.
    text = io.open(os.path.join(DOCS, rel.replace("/", os.sep)
                                if rel.endswith(".md") else rel + ".md"), encoding="utf-8").read()
    m = re.search(r"^# (.+)$", text, flags=re.M)
    if not m:
        return ""
    entries = wl.llms_entries()
    index, ambiguous = wl.page_index(entries)
    assert not ambiguous, "ambiguous published titles make the join unsafe: %s" % sorted(ambiguous)
    url = index.get(wl.norm(m.group(1).strip())) or ""
    return url[:-3] if url.endswith(".md") else url      # .md is markup, not the reader's page


PROBE = """
<script>
(function () {
  var RID = @@RID@@, API = 'http://127.0.0.1:@@PORT@@', TOK = @@TOK@@;
  // The absolute API URL is not decoration: the page copy carries <base href="site/">, so a
  // relative '/report' would be posted to the live site and this axis would report nothing.
  function ink(el) {
    var w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null), r, out = null;
    while ((r = w.nextNode())) {
      if (!r.nodeValue || !r.nodeValue.trim()) continue;
      // The platform hides an "ask AI" button at `right: full` outside the cell; its text would
      // read as ink far to the left and invent a spill on every cell that has one.
      if (r.parentElement && r.parentElement.checkVisibility &&
          !r.parentElement.checkVisibility({visibilityProperty: true, opacityProperty: true})) continue;
      var rg = document.createRange(); rg.selectNodeContents(r);
      var b = rg.getBoundingClientRect();
      if (!b.width) continue;
      if (!out) out = {l: b.left, rt: b.right};
      else { out.l = Math.min(out.l, b.left); out.rt = Math.max(out.rt, b.right); }
    }
    return out;
  }
  function read(c) {
    var cr = c.getBoundingClientRect(), ik = ink(c), cs = getComputedStyle(c);
    return {cw: Math.round(cr.width), clw: c.clientWidth, sw: c.scrollWidth,
            inkW: ik ? Math.round(ik.rt - ik.l) : 0,
            spillR: ik ? Math.max(0, Math.round(ik.rt - cr.right)) : 0,
            spillL: ik ? Math.max(0, Math.round(cr.left - ik.l)) : 0,
            ow: cs.overflowWrap, wb: cs.wordBreak, ws: cs.whiteSpace,
            txt: (c.textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 44)};
  }
  function measure() {
    var sel = '[role=cell],[role=gridcell],[role=columnheader]';
    var cells = [].slice.call(document.querySelectorAll(sel));
    if (cells.length < 4) return null;
    var tables = [].slice.call(document.querySelectorAll('[role=table],[role=grid],[role=treegrid]'));
    var rows = cells.map(function (c) {
      var r = read(c);
      r.t = tables.indexOf(c.closest('[role=table],[role=grid],[role=treegrid]'));
      return r;
    });
    var tin = tables.map(function (t, i) {
      var gr = t.getBoundingClientRect(), cs = getComputedStyle(t);
      var inkR = 0;
      [].forEach.call(t.querySelectorAll(sel), function (c) {
        var k = ink(c); if (k) inkR = Math.max(inkR, k.rt);
      });
      return {i: i, w: Math.round(gr.width), clw: t.clientWidth, sw: t.scrollWidth,
              ox: cs.overflowX, over: inkR ? Math.max(0, Math.round(inkR - gr.right)) : 0,
              cls: String(t.className).slice(0, 90)};
    });
    var m = document.querySelector('main');
    // Whether the platform's rules actually arrived. A <link> that the CDN refused still sits in
    // the DOM, but its `.sheet` is null — and then every cell computes to overflow-wrap:normal
    // while the table markup is intact. That is a copy this run could not judge, not a book whose
    // long tokens now paint over their neighbours, so the reading has to be taken here.
    var ls = [].slice.call(document.querySelectorAll('link[rel=stylesheet]'));
    var dead = ls.filter(function (l) { return !l.sheet; })
                 .map(function (l) { return String(l.href).slice(0, 56); });
    return {main: m ? Math.round(m.getBoundingClientRect().width) : null,
            vw: innerWidth, cells: rows.length, rows: rows, tables: tin,
            css: {links: ls.length, dead: dead.slice(0, 3)},
            style: (cells[0] ? cells[0].getAttribute('style') || '' : '').slice(0, 120),
            minW: (cells[0] ? getComputedStyle(cells[0]).minWidth || '' : '').slice(0, 160)};
  }
  function control(tables) {
    // Injected only AFTER the real reading, because adding a cell re-lays out its whole row. It
    // goes into the cell's own row, not into the table container: the container is flex-COLUMN, so
    // a bare child there would stretch to 768px and the control would "pass" without measuring.
    var t = tables[0];
    if (!t) return {skip: 'no table container to clone into'};
    var src = t.querySelector('[role=cell],[role=columnheader]');
    if (!src || !src.parentElement) return {skip: 'no cell to clone'};
    var out = {};
    ['platform', 'normal'].forEach(function (mode) {
      var c = src.cloneNode(true);
      var host = c.querySelector('p') || c;
      host.textContent = TOK;
      if (mode === 'normal') { c.style.overflowWrap = 'normal'; c.style.wordBreak = 'normal'; }
      src.parentElement.insertBefore(c, src);
      out[mode] = read(c);
      c.parentElement.removeChild(c);
    });
    return out;
  }
  function send(o) {
    o.id = RID; o.done = true;
    var x = new XMLHttpRequest(); x.open('POST', API + '/report', false); x.send(JSON.stringify(o));
    var h = new XMLHttpRequest(); h.open('GET', API + '/hold?rid=' + RID, false);
    try { h.send(); } catch (e) {}
  }
  var tries = 0;
  function poll() {
    var m = null;
    try { m = measure(); } catch (e) { send({fatal: String(e.message).slice(0, 160)}); return; }
    if (m) {
      var tables = [].slice.call(document.querySelectorAll('[role=table],[role=grid],[role=treegrid]'));
      try { m.ctl = control(tables); } catch (e) { m.ctl = {fatal: String(e.message).slice(0, 160)}; }
      send(m);
      return;
    }
    if (tries++ > 20) { send({cells: 0, rows: [], tables: []}); return; }
    setTimeout(poll, 500);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', poll);
  else poll();
})();
</script>
"""


def check_control(rep, rel):
    """The ruler must be able to see a spill: the same cell, breaking on and breaking off."""
    ctl = (rep or {}).get("ctl") or {}
    assert not ctl.get("skip") and not ctl.get("fatal"), "control did not run on %s: %s" % (rel, ctl)
    plat, norm = ctl["platform"], ctl["normal"]
    assert plat["spillR"] == 0 and plat["spillL"] == 0, \
        "a %d-char token spills %spx in %s even with the platform's breaking — the CSS rule this " \
        "axis documents is no longer holding: %s" % (len(CONTROL_TOKEN), plat["spillR"], rel, plat)
    # 2px per character is a deliberately weak bar for 14px Latin text (~7px/glyph): the point is
    # that the ruler sees ink leave the box, not that it estimates a font metric.
    assert norm["spillR"] >= 2 * len(CONTROL_TOKEN), \
        "toothless ruler: with overflow-wrap:normal a %d-char unbreakable run spilled only %s px (%s)" \
        % (len(CONTROL_TOKEN), norm["spillR"], norm)
    assert norm["spillR"] > plat["spillR"], \
        "breaking off did not change the reading (%s vs %s) — the ink is not the cell's content" \
        % (norm["spillR"], plat["spillR"])
    return norm["spillR"]


def css_verdict(rep):
    """(kind, line, breaking) for one answered copy, kind in {'gap', 'problem', None}.

    Proven by .tmp-projects/r122_css_dead_control.py on 2026-09-30, which renders the same copy of
    04-prompt-reasoning/self-refine.md twice: with its stylesheets intact it lays out at <main>=768
    and every cell computes overflow-wrap:anywhere + word-break:break-word; with one stylesheet
    href pointed at a dead port it lays out at <main>=1439 and every cell computes normal/normal —
    while the page still reports links=4, dead=[]. So a stylesheet that never arrives is visible
    here as the column it took with it, and the <link> detector is blind: evidence in the print,
    never a branch. That also explains the two aborts this round, which named two different pages.

      gap      not the reader's column and nothing breaks: never measured the way a reader sees it,
               so it cannot convict the book — and must not abort the pages under it
      problem  the reader's column and nothing breaks: a real finding, reported for the whole sweep
      None     the book's own reading
    """
    wrap = sorted({(r["ow"], r["wb"]) for r in rep["rows"]})
    css = rep.get("css") or {}
    main = rep.get("main")
    breaking = any(ow in ("anywhere", "break-word") or wb == "break-word" for ow, wb in wrap)
    if main != COLUMN_LIVE and not breaking:
        return "gap", ("cells compute %s at <main>=%s rather than the %dpx reader column "
                       "(%s stylesheet(s) reported, %s unread) — never measured the way a reader "
                       "sees it, so no statement about its cells"
                       % (wrap, main, COLUMN_LIVE, css.get("links"), len(css.get("dead") or []))), breaking
    if not breaking:
        return "problem", "every cell computes %s at the %dpx column with %s stylesheet(s) reported" % (
            wrap, main, css.get("links")), breaking
    return None, "", breaking



def account(cand_n, answered, measured, served_short, spills, floors, problems, gaps, quiet=False):
    """Content findings and coverage gaps in separate buckets — either fails the run, but only
    one of them is a statement about the book."""
    lines = ["", "-- verdict (%dpx column, %d cells read on %d of %d candidate pages) --"
             % (COLUMN_LIVE, measured, answered, cand_n)]
    lines.append("  spilling cells=%d   tables wider than the column=%d" % (len(spills), len(floors)))
    lines += ["  PROBLEM %s" % p for p in problems]
    lines += ["  COVERAGE-GAP %s" % g for g in gaps]
    lines += ["  CELL-DROP %s" % s for s in served_short]
    if gaps or served_short:
        lines.append("  %d page(s) of this sweep were never measured, in full or in part: that is a "
                     "coverage gap, not a content finding." % (len(gaps) + len(served_short)))
        lines.append("  Re-run serially (browser legs share a CDN budget) — do not read the "
                     "content-problems=0 below as green.")
    lines.append("table verdict: pages=%d/%d cells=%d content-problems=%d coverage-gaps=%d"
                 % (answered, cand_n, measured,
                    len(problems) + len(spills) + len(floors), len(gaps) + len(served_short)))
    if not quiet:
        for line in lines:
            print(line)
    assert answered > 0 or cand_n == 0, \
        "vacuity: %d candidate page(s) were visited and %d answered, so nothing was measured" \
        % (cand_n, answered)
    return 1 if (problems or spills or floors or gaps or served_short) else 0


def candidates_selftest():
    """The formula half of the sample must survive any --pages budget, and must not be invented."""
    pages = {
        "long-text.md": [(1, 2, ["col", "https://example.com/" + CONTROL_TOKEN])],
        "wide-formula.md": [(1, 4, ["拓扑", "$$\\binom{n}{2}=O(n^2)$$", "优点", "缺点"])],
        "tiny-formula.md": [(1, 2, ["词表大小", "$$V$$"])],
        "plain.md": [(1, 3, ["a", "b", "c"])],
    }
    picked, n_math = candidates(pages, 1)
    rels = [rel for rel, _ln, _tok in picked]
    assert n_math == 2, "the census missed a formula page: %d" % n_math
    assert {"wide-formula.md", "tiny-formula.md"} <= set(rels), \
        "a --pages 1 budget pushed an inline-formula page out of the sweep: %s" % rels
    assert sum(1 for r in rels if r.endswith("text.md")) == 1, \
        "the text budget is not one page: %s" % rels
    assert "plain.md" not in rels, "a page with neither formula nor a long run was sampled: %s" % rels
    # the cell-level reader: a display formula on its own line is not an inline cell atom
    assert cell_math("$$x$$") == "x" and cell_math("正文，无公式") == ""
    assert cell_math("$V$ 的单美元写法") == "", "single-$ was read as a formula cell"
    all_picked, _ = candidates(pages, "all")
    assert len(all_picked) == len(pages), "--pages all must still visit every table page"
    print("  candidates: %d arms ok (formula pages survive a --pages 1 budget, plain pages do not "
          "join, $-pairs are the only cell math)" % 6)
    return 0


def wrap_selftest():
    """The word-breaking sentinel's three arms, offline. Before 2026-09-30 all three paths raised
    one AssertionError that named the whole book from a single page and aborted the sweep, so the
    pages under it went unjudged — that is the shape these arms have to tell apart."""
    def row(ow, wb="normal"):
        return {"ow": ow, "wb": wb}
    clean = {"main": 768, "rows": [row("anywhere", "break-word")], "css": {"links": 4, "dead": []}}
    unjudged = {"main": 1439, "rows": [row("normal")], "css": {"links": 4, "dead": []}}
    gone = {"main": 768, "rows": [row("normal"), row("normal", "normal")],
            "css": {"links": 4, "dead": []}}
    assert css_verdict(clean) == (None, "", True), (
        "the book's own reading must not be reported: %r" % (css_verdict(clean), ))
    kind, detail, breaking = css_verdict(unjudged)
    assert (kind, breaking) == ("gap", False), (
        "a copy that never reached the reader's column must be a gap, not a book verdict: %r"
        % ((kind, breaking), ))
    assert "1439" in detail and "never measured" in detail, (
        "the gap must name the column it missed: %r" % detail)
    kind2, detail2, _ = css_verdict(gone)
    assert kind2 == "problem", (
        "the reader's column, rules reported, nothing breaking must stay a content finding: %r" % kind2)
    assert "at the 768px column with 4 stylesheet(s) reported" in detail2, (
        "the finding must say the column was the reader's own: %r" % detail2)
    # ...and each arm must land in the bucket whose counter the reader sees
    gap_line = "COPY-COLUMN x.md: %s" % detail
    off_line = "WRAP-OFF x.md: %s" % detail2
    assert account(8, 7, 1893, [], [], [], [], [gap_line], quiet=True) == 1, (
        "a copy judged outside the reader's column must not exit 0")
    assert account(8, 8, 2872, [], [], [], [off_line], [], quiet=True) == 1, (
        "a real wrap-off must not exit 0")
    print("  word-breaking sentinel: 3 arms ok (the book's own reading silent, a copy outside the "
          "reader's column is a gap that the sweep survives, that column with nothing breaking is "
          "a finding)")

    return 0


def account_selftest():
    """The two buckets must stay apart, and a page that never answered must not be a 0."""
    def code(**kw):
        args = dict(cand_n=8, answered=8, measured=2872, served_short=[], spills=[], floors=[],
                    problems=[], gaps=[])
        args.update(kw)
        return account(quiet=True, **args)

    # The window guard this axis's copy leg now leans on (round 101): the same arms as the owner's
    # run, because a loosened equality check has to be shown still able to bite.
    window_selftest()
    assert code() == 0, "a clean sweep must pass"
    assert code(spills=[{"page": "x.md"}]) == 1, "a spilling cell must fail"
    assert code(problems=["COLUMN x.md main=593"]) == 1, "a broken premise must fail"
    # the round-94 case: one page of the sweep never hydrated, everything else clean. The old
    # single counter printed `problems=1` (read as one content defect among 2872 cells); the
    # bucket-split print says content-problems=0 AND coverage-gaps=1, and must not exit 0.
    assert code(answered=7, measured=1893, gaps=["NOHYDRATE x.md (no rows)"]) == 1, \
        "a coverage gap must not exit 0"
    lines = []
    import contextlib
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        account(cand_n=8, answered=7, measured=1893, served_short=[], spills=[], floors=[],
                problems=[], gaps=["NOHYDRATE x.md"], quiet=False)
        lines = buf.getvalue().splitlines()
    verdict = [l for l in lines if l.startswith("table verdict")]
    assert len(verdict) == 1, "the verdict line must be printed exactly once: %s" % lines
    assert "content-problems=0" in verdict[0] and "coverage-gaps=1" in verdict[0], \
        "a gap must not be counted as content: %r" % verdict
    assert any("pages=7/8" in l for l in lines), \
        "the verdict must say how many candidate pages actually answered: %s" % lines
    assert any("coverage gap, not a content finding" in l for l in lines), \
        "the gap must be named as one in prose, not only in a counter: %s" % lines
    # a page that answers with fewer cells than it authors is the silent half of the same bug
    assert code(answered=8, measured=2700, served_short=["x.md served=40 authored=120"]) == 1, \
        "a partial read must fail"
    # a deliberate --pages sample visits fewer pages by design; that is not a coverage gap
    assert code(cand_n=2, answered=2, measured=400) == 0, "a sample must not trip the gap bucket"
    for kw, why in [(dict(cand_n=8, answered=0, measured=0), "no page answered"),
                    (dict(cand_n=1, answered=0, measured=0), "one page, and it stayed silent")]:
        try:
            account(quiet=True, spills=[], floors=[], problems=[], gaps=[], served_short=[], **kw)
        except AssertionError:
            continue
        raise AssertionError("vacuity floor did not fire: %s" % why)
    print("accounting selftest ok: content findings and coverage gaps keep their own buckets, "
          "a page that never answered cannot be read as green, and neither can one that answered "
          "with part of its tables missing")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="8",
                    help="how many long-unbreakable-TEXT pages to load (inline-$$ pages are always "
                         "visited and are not part of this budget)")
    ap.add_argument("--no-control", action="store_true", help="skip the injected control (faster re-runs)")
    ap.add_argument("--selftest", action="store_true",
                    help="offline: exercise the coverage/content bucket accounting")
    args = ap.parse_args()

    if args.selftest:
        rc = candidates_selftest()
        if rc:
            return rc
        rc = wrap_selftest()
        return rc if rc else account_selftest()

    count = "all" if args.pages == "all" else int(args.pages)

    pages = authored_tables()
    widest, cells = floor_check(pages)
    cand, math_pages = candidates(pages, count)
    print("browser pass over %d page(s) (widest table = %d cols): every one of the %d pages that "
          "authors an inline $$ cell, plus the %d longest unbreakable text runs"
          % (len(cand), widest, math_pages, len(cand) - math_pages))
    assert math_pages == len([1 for rel, rows in pages.items()
                              if any(cell_math(c) for _, _, cs in rows for c in cs)]), \
        "the inline-formula census drifted: %d counted, different from the pages walk" % math_pages

    dummy = os.path.join(tempfile.gettempdir(), "tableaxis-none.js")
    io.open(dummy, "w", encoding="utf-8").write("// this axis loads no engine; it reads the platform's own page\n")
    srv = Server(js_path=dummy)
    rid, problems, gaps, measured, answered, spills, floors, cell_rows = \
        0, [], [], 0, 0, [], [], []
    try:
        for rel, toklen, tok in cand:
            try:
                url = live_url(rel)
            except Exception as exc:  # noqa: BLE001
                # Same rule as the page fetch below, and the same failure measured twice this round:
                # the site index is its own request, and one refused connection mid-sweep must cost
                # this page its reading, not every page after it.
                gaps.append("INDEX-FAILURE %s (%s: %s) — no live URL, so this page was never read"
                            % (rel, exc.__class__.__name__, str(exc)[:120]))
                continue
            if not url:
                gaps.append("NOURL %s (not reachable through llms.txt)" % rel)
                continue
            try:
                html = wl.fetch(url)
            except Exception as exc:  # noqa: BLE001
                # A page the CDN refused is a reading this run does not have, not a defect in the
                # book — and it must not abort the sweep either, or every page after it goes
                # unjudged and the run reports a traceback instead of a coverage count.
                gaps.append("FETCH-FAILURE %s (%s: %s) — never measured, no statement about its cells"
                            % (rel, exc.__class__.__name__, str(exc)[:120]))
                continue
            rid += 1
            name = "tbl-%d.html" % rid
            io.open(os.path.join(srv.root, name), "w", encoding="utf-8").write(
                live_copy(html, wl.SITE,
                          PROBE.replace("@@RID@@", str(rid)).replace("@@PORT@@", str(srv.port))
                             .replace("@@TOK@@", json.dumps(CONTROL_TOKEN))))
            srv.hold(rid, 120)
            proc = srv.render(name, [], height=2600, window=COPY_VIEWPORT)
            try:
                rep = srv.wait(rid, 90, proc)
            finally:
                Server.stop(proc)
            if not rep or rep.get("fatal") or rep.get("rows") is None:
                gaps.append("NOHYDRATE %s (%s) — never measured, so no statement about its cells"
                            % (rel, rep))
                continue
            assert rep.get("cells", 0) >= 4, "vacuity: %s reported %s cells" % (rel, rep.get("cells"))
            # The column this axis judges against is a max-width sitting beside two navigation
            # panels, so it only exists at a window wide enough for it: check_live_column measured
            # 593px for the same page at a 1280 window and 768px from 1440 up. Asking for the narrow
            # one and asserting the wide number is how this axis went red on an engine swap — and so
            # is asserting the flag value, because this machine's Edge lays out 1470px when asked for
            # 1500 (round 101). The guard therefore reads the page's own reported window.
            confirm_window(COPY_VIEWPORT, rep.get("vw"), "copy of %s" % rel,
                           need=COPY_CAP_BINDS_AT)
            kind, detail, breaking = css_verdict(rep)
            if kind == "gap":
                # Round 94's rule again: "never measured" and "measured clean" may not share a
                # verdict — and an assert inside the sweep is a silent ruler for every page under
                # it, which is how this guard cost 8 and 14 pages of readings today.
                gaps.append("COPY-COLUMN %s: %s" % (rel, detail))
                continue
            if rep.get("main") != COLUMN_LIVE:
                # The column moved while the platform's rules are intact: that IS a finding about
                # the page, reported rather than asserted so the rest of the sweep still answers.
                problems.append("COLUMN %s measured <main>=%s at vw=%d, not the %dpx under test"
                                % (rel, rep.get("main"), rep.get("vw"), COLUMN_LIVE))
            clamp_src = rep.get("minW", "") if "clamp(" in rep.get("minW", "") else rep.get("style", "")
            assert "clamp(" in clamp_src, \
                "%s: cells no longer carry the clamp() min-width the axis documents: minW=%r style=%r" % (
                    rel, rep.get("minW"), rep.get("style"))
            broken = [r for r in rep["rows"] if max(r["spillR"], r["spillL"]) > SPILL_TOL]
            bust = [t for t in rep["tables"] if t["w"] > COLUMN_LIVE + SPILL_TOL]
            if kind == "problem":
                problems.append("WRAP-OFF %s: %s — every long token here paints over its neighbour"
                                % (rel, detail))
            measured += rep["cells"]
            answered += 1
            # Served-vs-authored, printed before any bar is set on it: a page that answers with two
            # of its five tables is the silent half of the round-94 loss, and the reading is only
            # trustworthy once the two numbers are seen side by side across the sweep.
            authored = sum(len(cs) for _, _, cs in pages[rel])
            cell_rows.append((rel, rep["cells"], authored))
            spills += [dict(r, page=rel) for r in broken]
            floors += bust
            if args.no_control:
                ctl = ""
            elif not breaking:
                # Its platform arm asserts a 0 spill, which a page that stopped breaking cannot meet;
                # running it there would abort the sweep over a finding WRAP-OFF already printed.
                ctl = " | control skipped (nothing breaks on this page)"
            else:
                ctl = " | control spills %dpx with breaking off" % check_control(rep, rel)
            print("  %-52s vw=%-5s main=%-4s cells=%-4d/%-4d tok=%-3d tables=%-2s worst-ink=%-4d spill=%d bust=%d%s"
                  % (rel, rep.get("vw"), rep.get("main"), rep["cells"], authored, toklen,
                     len(rep["tables"]),
                     max(r["inkW"] for r in rep["rows"]), len(broken), len(bust), ctl))
            for r in sorted(broken, key=lambda x: -max(x["spillR"], x["spillL"]))[:5]:
                print("      SPILL t%s cw=%s ink=%s R=%s L=%s %r"
                      % (r.get("t"), r["cw"], r["inkW"], r["spillR"], r["spillL"], r["txt"]))
            for t in bust:
                print("      COLUMN-BUST table %s width=%s over=%s (%s)" % (t["i"], t["w"], t["over"], t["cls"]))
    finally:
        srv.close()

    # Equality, not a ratio: eight pages reconciled cell-for-cell before this bar was written
    # (2872 served / 2874 parsed, and the whole 2-cell difference was the escaped-pipe parser bug
    # fixed in `authored_tables`). A bar that binds on a satisfied reading is what makes a page
    # answering with half its tables impossible to read as green.
    short = ["%s served=%d authored=%d" % (rel, served, authored)
             for rel, served, authored in cell_rows if served != authored]
    for rel, served, authored in cell_rows:
        print("  cell reconciliation  %-52s served=%-5d authored=%-5d %s"
              % (rel, served, authored, "" if served == authored else "<- MISMATCH"))
    print("  served total=%d   authored total=%d   (a page that answers with fewer cells than it "
          "authors is a coverage hole, not a clean read)"
          % (measured, sum(a for _, _, a in cell_rows)))
    return account(len(cand), answered, measured, short, spills, floors, problems, gaps)


if __name__ == "__main__":
    sys.exit(main())
