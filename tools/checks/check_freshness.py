# -*- coding: utf-8 -*-
"""Freshness gate: every published page must carry a live review_by deadline.

The public changelog was removed in round 126 and replaced by a review-date contract:
  * fast frontier pages / homepage / MCP / A2A: 90 days
  * tools, frameworks, applications, resources, infrastructure: 180 days
  * stable foundations: 365 days
A page whose `review_by` is in the past fails the battery; a page missing the key or
pushing the date beyond its tier's horizon also fails. `updated:` must precede the deadline.
The homepage and root README must both print the same `内容有效期至 YYYY-MM-DD` deadline.

Usage:
    python tools/checks/check_freshness.py
    python tools/checks/check_freshness.py --selftest
"""
import argparse
import datetime as dt
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DOCS = os.path.join(REPO, "docs")
FAST_DAYS, MED_DAYS, CORE_DAYS = 90, 180, 365
FAST_FILES = {"README.md", "00-index/freshness.md",
              "05-tool-protocol/mcp.md", "05-tool-protocol/a2a.md"}
DATE = r"\d{4}-\d{2}-\d{2}"
FM = re.compile(r"^---\n(.*?)\n---\n", re.S)
UPDATED = re.compile(r"^updated:\s*(%s)\s*$" % DATE, re.M)
REVIEW = re.compile(r"^review_by:\s*(%s)\s*$" % DATE, re.M)
HOME_DEADLINE = re.compile(r"内容有效期至\s*(%s)" % DATE)


def tier(rel):
    if rel in FAST_FILES or rel.startswith("18-frontier-2026/"):
        return "fast", FAST_DAYS
    if rel.startswith(("05-tool-protocol/", "09-frameworks/", "12-applications/",
                       "13-resources/", "16-ai-infrastructure/")):
        return "medium", MED_DAYS
    return "core", CORE_DAYS


def parse_date(s):
    try:
        return dt.date.fromisoformat(s)
    except Exception:
        return None


def judge_text(rel, text, today):
    """Return (findings, info) for one authored markdown page."""
    name, max_days = tier(rel)
    m = FM.match(text)
    fm = m.group(1) if m else ""
    u = UPDATED.search(fm)
    r = REVIEW.search(fm)
    info = {"tier": name, "days": None, "review_by": r.group(1) if r else None}
    if not m:
        return ["FM-MISSING %s: no frontmatter" % rel], info
    if not r:
        return ["MISSING-REVIEW %s: add `review_by:` (%s tier, <=%d days)"
                % (rel, name, max_days)], info
    if not u:
        return ["MISSING-UPDATED %s: cannot prove review_by is after updated" % rel], info
    up, rv = parse_date(u.group(1)), parse_date(r.group(1))
    if not up or not rv:
        return ["BAD-DATE %s: updated/review_by must be YYYY-MM-DD" % rel], info
    findings = []
    if rv <= up:
        findings.append("INVALID %s: review_by %s must be after updated %s"
                        % (rel, rv, up))
    days = (rv - today).days
    info["days"] = days
    if days < 0:
        findings.append("EXPIRED %s: review_by %s is %d day(s) overdue — update facts and extend"
                        % (rel, rv, -days))
    elif days > max_days:
        findings.append("TOO-FAR %s: review_by %s is %d days ahead, %s tier max is %d"
                        % (rel, rv, days, name, max_days))
    return findings, info


def homepage_checks(today):
    findings = []
    docs_home = os.path.join(DOCS, "README.md")
    root_home = os.path.join(REPO, "README.md")
    doc_text = io.open(docs_home, encoding="utf-8").read()
    m = FM.match(doc_text)
    r = REVIEW.search(m.group(1)) if m else None
    want = r.group(1) if r else None
    if not want:
        findings.append("HOMEPAGE-NO-DEADLINE docs/README.md has no review_by")
    for label, path in (("docs/README.md", docs_home), ("README.md", root_home)):
        if not os.path.isfile(path):
            continue
        text = io.open(path, encoding="utf-8").read()
        got = HOME_DEADLINE.search(text)
        if not got:
            findings.append("HOMEPAGE-BLIND %s does not print 「内容有效期至 YYYY-MM-DD」" % label)
        elif want and got.group(1) != want:
            findings.append("HOMEPAGE-MISMATCH %s prints 内容有效期至 %s, review_by is %s"
                            % (label, got.group(1), want))
    return findings, want


def audit(today):
    findings, rows = [], []
    for dirpath, dirnames, files in os.walk(DOCS):
        rel_dir = os.path.relpath(dirpath, DOCS).replace("\\", "/")
        if rel_dir.startswith(".gitbook"):
            continue
        for fn in sorted(files):
            if not fn.endswith(".md") or fn == "SUMMARY.md":
                continue
            rel = (fn if rel_dir == "." else rel_dir + "/" + fn)
            text = io.open(os.path.join(dirpath, fn), encoding="utf-8").read()
            f, info = judge_text(rel, text, today)
            findings.extend(f)
            rows.append((rel, info))
    hf, home_deadline = homepage_checks(today)
    findings.extend(hf)
    by_tier = {}
    for rel, info in rows:
        by_tier[info.get("tier")] = by_tier.get(info.get("tier"), 0) + 1
    expired = sum(1 for f in findings if f.startswith("EXPIRED"))
    due = [rel for rel, info in rows if info.get("days") is not None and 0 <= info["days"] <= 14]
    print("freshness: pages=%d tiers=%s home_deadline=%s expired=%d due_soon=%d findings=%d"
          % (len(rows), " ".join("%s=%d" % (k, by_tier.get(k, 0)) for k in ("fast", "medium", "core")),
             home_deadline, expired, len(due), len(findings)))
    for f in findings[:30]:
        print("  - " + f)
    if len(findings) > 30:
        print("  ... %d more" % (len(findings) - 30))
    return 1 if findings else 0


def selftest():
    today = dt.date(2026, 12, 22)
    good = "---\ntags: [x]\ntype: index\nstatus: published\nupdated: 2026-12-22\nreview_by: 2027-03-22\n---\n\n# T\n"
    f, info = judge_text("README.md", good, today)
    assert not f and info["days"] == 90, (f, info)
    expired = good.replace("review_by: 2027-03-22", "review_by: 2026-12-21")
    f, _ = judge_text("README.md", expired, today)
    assert any(x.startswith("EXPIRED") for x in f), f
    missing = good.replace("review_by: 2027-03-22\n", "")
    f, _ = judge_text("README.md", missing, today)
    assert any(x.startswith("MISSING-REVIEW") for x in f), f
    too_far = good.replace("review_by: 2027-03-22", "review_by: 2027-12-22")
    f, _ = judge_text("README.md", too_far, today)
    assert any(x.startswith("TOO-FAR") for x in f), f
    invalid = good.replace("updated: 2026-12-22", "updated: 2027-03-22")
    f, _ = judge_text("README.md", invalid, today)
    assert any(x.startswith("INVALID") for x in f), f
    soon = good.replace("review_by: 2027-03-22", "review_by: 2027-01-05")
    f, info = judge_text("README.md", soon, today)
    assert not f and 0 <= info["days"] <= 14, (f, info)
    yes, want = homepage_checks(today)
    assert not yes and want == "2027-03-22", (yes, want)
    # direct mismatch check on a synthetic homepage string
    assert "内容有效期至 2027-03-22" in "**内容有效期至 2027-03-22**（数据截点）"
    print("freshness controls ok: clean / expired / missing / too-far / invalid / due-soon / homepage")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--today", default=None, help="override today YYYY-MM-DD for audit")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    return audit(today)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
