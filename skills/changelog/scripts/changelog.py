#!/usr/bin/env python3
"""Check, version and release a CHANGELOG.md written to Keep a Changelog 1.0.0
and Semantic Versioning 2.0.0. Standard library only.

  changelog.py check   [CHANGELOG.md]                 # lint; exit 1 on any error
  changelog.py bump    [CHANGELOG.md] [--breaking] [--pre ID]
                                                     # next version from [Unreleased]
  changelog.py release [CHANGELOG.md] VERSION [--date YYYY-MM-DD] [--repo-url URL]
                       [--tag-prefix v] [--write]    # move [Unreleased] into VERSION

Rule references: KaC = keepachangelog.com/en/1.0.0, SemVer N = semver.org item N.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from dataclasses import dataclass, field

# SemVer 2.0.0, "Is there a suggested regular expression", named-groups version.
SEMVER_RE = re.compile(
    r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+(?P<buildmetadata>[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)
TYPES = ["Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"]

H1_RE = re.compile(r"^#\s+(.*\S)\s*$")
H2_RE = re.compile(r"^##\s+(.*\S)\s*$")
H3_RE = re.compile(r"^###\s+(.*\S)\s*$")
UNRELEASED_RE = re.compile(r"^\[Unreleased\]$")
VERSION_H2_RE = re.compile(
    r"^\[(?P<version>[^\]]+)\] - (?P<date>\S+)(?P<yanked> \[YANKED\])?$"
)
LINK_DEF_RE = re.compile(r"^\[(?P<label>[^\]]+)\]:\s*(?P<url>\S+)\s*$")
BULLET_RE = re.compile(r"^([-*+])\s+\S")
BREAKING_RE = re.compile(r"\bBREAKING\b")


# ----------------------------------------------------------------- SemVer
@dataclass(frozen=True)
class Version:
    major: int
    minor: int
    patch: int
    pre: tuple = ()
    build: str = ""

    @classmethod
    def parse(cls, text: str) -> "Version | None":
        m = SEMVER_RE.match(text)
        if not m:
            return None
        pre = tuple(m["prerelease"].split(".")) if m["prerelease"] else ()
        return cls(int(m["major"]), int(m["minor"]), int(m["patch"]), pre,
                   m["buildmetadata"] or "")

    @property
    def core(self) -> tuple:
        return (self.major, self.minor, self.patch)

    def __str__(self) -> str:
        s = "%d.%d.%d" % self.core
        if self.pre:
            s += "-" + ".".join(self.pre)
        if self.build:
            s += "+" + self.build
        return s

    # SemVer 11: precedence; build metadata ignored.
    def _key(self):
        def ident(i):
            return (0, int(i), "") if i.isdigit() else (1, 0, i)
        # A normal version ranks above every pre-release of the same core (11.3).
        pre = (1,) if not self.pre else (0, tuple(ident(i) for i in self.pre))
        return (self.core, pre)

    def __lt__(self, other):  # SemVer 11.4.4: longer pre-release set wins on ties
        return self._key() < other._key()

    def same_precedence(self, other) -> bool:
        return self._key() == other._key()


def bump_kind(prev: Version, new: Version) -> str:
    """Name the increment prev -> new on the version core."""
    if new.core == prev.core:
        return "prerelease"
    if new.major != prev.major:
        return "major"
    if new.minor != prev.minor:
        return "minor"
    return "patch"


def expected_core(prev: Version, kind: str) -> tuple:
    if kind == "major":
        return (prev.major + 1, 0, 0)
    if kind == "minor":
        return (prev.major, prev.minor + 1, 0)
    return (prev.major, prev.minor, prev.patch + 1)


# ----------------------------------------------------------------- parsing
@dataclass
class Section:
    name: str
    line: int
    entries: list = field(default_factory=list)  # (line, text)


@dataclass
class Release:
    label: str  # "Unreleased" or the version string as written
    line: int
    date: str = ""
    yanked: bool = False
    version: Version | None = None
    sections: list = field(default_factory=list)
    stray: list = field(default_factory=list)  # non-section content (line, text)

    def types(self) -> set:
        return {s.name for s in self.sections if s.entries}

    def text(self) -> str:
        return "\n".join(t for s in self.sections for _, t in s.entries)


@dataclass
class Changelog:
    lines: list
    title: str = ""
    preamble: str = ""
    releases: list = field(default_factory=list)
    links: dict = field(default_factory=dict)  # label(lower) -> (line, label, url)
    link_order: list = field(default_factory=list)
    problems: list = field(default_factory=list)  # (level, line, message)

    def err(self, line, msg):
        self.problems.append(("error", line, msg))

    def warn(self, line, msg):
        self.problems.append(("warning", line, msg))


def parse(text: str) -> Changelog:
    lines = text.splitlines()
    cl = Changelog(lines)
    cur_rel: Release | None = None
    cur_sec: Section | None = None
    pre_lines = []
    in_fence = False
    for n, raw in enumerate(lines, 1):
        line = raw.rstrip()
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if in_fence:
            continue
        m = LINK_DEF_RE.match(line)
        if m:
            key = m["label"].lower()
            if key in cl.links:
                cl.err(n, f"duplicate link definition [{m['label']}]")
            cl.links[key] = (n, m["label"], m["url"])
            cl.link_order.append(key)
            continue
        if (m := H1_RE.match(line)) and not line.startswith("##"):
            if cl.title:
                cl.err(n, "more than one top-level '# ' heading")
            cl.title = m[1]
            continue
        if (m := H2_RE.match(line)) and not line.startswith("###"):
            cur_rel, cur_sec = parse_h2(cl, n, m[1]), None
            cl.releases.append(cur_rel)
            continue
        if (m := H3_RE.match(line)) and not line.startswith("####"):
            if cur_rel is None:
                cl.err(n, f"'### {m[1]}' appears before any version heading")
                continue
            cur_sec = Section(m[1], n)
            cur_rel.sections.append(cur_sec)
            continue
        if not line.strip():
            continue
        if cur_rel is None:
            pre_lines.append(line)
        elif cur_sec is None:
            cur_rel.stray.append((n, line))
        elif BULLET_RE.match(line):
            cur_sec.entries.append((n, line))
        elif cur_sec.entries and (raw.startswith((" ", "\t")) or lines[n - 2].strip()):
            # indented or lazy (unindented, no blank line) continuation of the bullet
            ln, t = cur_sec.entries[-1]
            cur_sec.entries[-1] = (ln, t + " " + line.strip())
        else:
            cur_sec.entries.append((n, line))
            cl.err(n, f"entry under '### {cur_sec.name}' is not a list item ('- ...')")
    cl.preamble = "\n".join(pre_lines)
    return cl


def parse_h2(cl: Changelog, n: int, head: str) -> Release:
    if UNRELEASED_RE.match(head):
        return Release("Unreleased", n)
    if head.lower().strip("[]") == "unreleased":
        cl.err(n, f"write the heading exactly '## [Unreleased]' (found '## {head}')")
        return Release("Unreleased", n)
    m = VERSION_H2_RE.match(head)
    if not m:
        cl.err(n, f"version heading must be '## [X.Y.Z] - YYYY-MM-DD' "
                  f"(optionally ' [YANKED]'), found '## {head}'")
        bare = re.match(r"^\[?v?([^\]\s]+)", head)
        rel = Release(bare[1] if bare else head, n)
        rel.version = Version.parse(rel.label)
        return rel
    rel = Release(m["version"], n, m["date"], bool(m["yanked"]))
    label = m["version"]
    if label[:1] in "vV" and Version.parse(label[1:]):
        cl.err(n, f"'{label}' is a tag name, not a semantic version: write "
                  f"'{label[1:]}' (SemVer FAQ 'Is \"v1.2.3\" a semantic version?')")
        rel.version = Version.parse(label[1:])
    else:
        rel.version = Version.parse(label)
        if rel.version is None:
            cl.err(n, f"'{label}' is not a valid SemVer 2.0.0 version "
                      "(X.Y.Z, non-negative integers, no leading zeroes; SemVer 2, 9, 10)")
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", m["date"]):
            raise ValueError
        dt.date.fromisoformat(m["date"])
    except ValueError:
        cl.err(n, f"date '{m['date']}' must be an ISO 8601 date YYYY-MM-DD "
                  "(KaC 'Confusing Dates')")
    return rel


# ----------------------------------------------------------------- checks
def check(cl: Changelog) -> None:
    if not cl.title:
        cl.err(1, "missing '# Changelog' title")
    elif cl.title != "Changelog":
        cl.warn(1, f"title is '# {cl.title}'; the KaC example uses '# Changelog'")
    pre = cl.preamble
    if "notable changes" not in pre.lower():
        cl.warn(1, "preamble should say 'All notable changes to this project will "
                   "be documented in this file.'")
    if "keep a changelog" not in pre.lower():
        cl.warn(1, "preamble should say the format is based on [Keep a Changelog]")
    if "semantic versioning" not in pre.lower():
        cl.err(1, "preamble must mention whether the project follows Semantic "
                  "Versioning (KaC guiding principle)")

    rels = cl.releases
    unrel = [r for r in rels if r.label == "Unreleased"]
    if not unrel:
        cl.err(1, "missing '## [Unreleased]' section (KaC: keep it at the top)")
    elif rels[0].label != "Unreleased":
        cl.err(unrel[0].line, "'## [Unreleased]' must be the first section")
    if len(unrel) > 1:
        cl.err(unrel[1].line, "more than one [Unreleased] section")

    seen = {}
    for r in rels:
        check_sections(cl, r)
        if r.label == "Unreleased" or r.version is None:
            continue
        key = str(r.version)
        if key in seen:
            cl.err(r.line, f"version {key} appears twice (lines {seen[key]} and {r.line})")
        seen[key] = r.line
        if r.version.build:
            cl.warn(r.line, f"{key}: build metadata is ignored for precedence "
                            "(SemVer 10); avoid it in changelog headings")

    versioned = [r for r in rels if r.label != "Unreleased" and r.version]
    for newer, older in zip(versioned, versioned[1:]):
        if not older.version < newer.version:
            cl.err(newer.line, f"versions must be newest first (KaC): {newer.label} "
                               f"is listed above {older.label} but is not greater (SemVer 11)")
            continue
        iso = re.compile(r"\d{4}-\d{2}-\d{2}")
        if iso.fullmatch(newer.date) and iso.fullmatch(older.date) \
                and newer.date < older.date:
            cl.warn(newer.line, f"{newer.label} is dated {newer.date}, before "
                                f"{older.label} ({older.date})")
        check_increment(cl, older, newer)

    check_links(cl, rels)


def check_sections(cl: Changelog, r: Release) -> None:
    for n, t in r.stray:
        cl.warn(n, f"text under [{r.label}] outside a '### <type>' section: "
                   f"group every change under Added/Changed/Deprecated/Removed/Fixed/Security")
    names = []
    for s in r.sections:
        if s.name not in TYPES:
            fix = next((t for t in TYPES if t.lower() == s.name.lower().rstrip(":")), None)
            hint = f" (write '### {fix}')" if fix else ""
            cl.err(s.line, f"'### {s.name}' is not a Keep a Changelog type; use one of "
                           f"{', '.join(TYPES)}{hint}")
        elif s.name in names:
            cl.err(s.line, f"'### {s.name}' appears twice in [{r.label}]: the same "
                           "types of changes should be grouped (KaC)")
        names.append(s.name)
        if not s.entries:
            cl.err(s.line, f"empty '### {s.name}' section in [{r.label}]: remove it")
        for n, t in s.entries:
            if t.startswith(("* ", "+ ")):
                cl.warn(n, "use '- ' for list items, as in the KaC example")
    known = [x for x in names if x in TYPES]
    if known != sorted(known, key=TYPES.index):
        cl.warn(r.line, f"[{r.label}] sections are ordered {known}; use the KaC order "
                        f"{[t for t in TYPES if t in known]}")
    if r.label != "Unreleased" and not any(s.entries for s in r.sections):
        cl.err(r.line, f"[{r.label}] lists no changes (KaC: an entry for every version)")


def check_increment(cl: Changelog, older: Release, newer: Release) -> None:
    a, b = older.version, newer.version
    kind = bump_kind(a, b)
    types = newer.types()
    where, tag = newer.line, f"{a} -> {b}"
    if kind != "prerelease":
        exp = expected_core(a, kind)
        if (kind == "major" and b.core[1:] != (0, 0)) or \
                (kind == "minor" and b.patch != 0):
            cl.err(where, f"{tag}: lower components must be reset to 0 on a {kind} "
                          f"increment (SemVer 7, 8): expected {'%d.%d.%d' % exp}")
        elif b.core != exp:
            cl.warn(where, f"{tag}: skips versions; the next {kind} version is "
                           f"{'%d.%d.%d' % exp}")
    if b.major == 0:  # SemVer 4: anything may change in initial development
        return
    if older.yanked:
        return
    breaking = "Removed" in types or bool(BREAKING_RE.search(newer.text()))
    if kind == "patch":
        if "Added" in types:
            cl.err(where, f"{tag}: 'Added' (new functionality) needs at least a minor "
                          "increment (SemVer 7)")
        if "Deprecated" in types:
            cl.err(where, f"{tag}: a deprecation MUST increment the minor version (SemVer 7)")
        if breaking:
            cl.err(where, f"{tag}: removals/breaking changes need a major increment (SemVer 8)")
        if "Changed" in types and not breaking:
            cl.warn(where, f"{tag}: 'Changed' in a patch release must be a backward "
                           "compatible bug fix only (SemVer 6); otherwise bump minor/major")
    elif kind == "minor" and a.major > 0 and breaking:
        cl.err(where, f"{tag}: removals/breaking changes need a major increment (SemVer 8)")
    elif kind == "major" and not ({"Changed", "Removed"} & types or breaking):
        cl.warn(where, f"{tag}: major increment but no breaking change is listed; "
                       "list every breaking change (KaC 'Ignoring Deprecations')")


def check_links(cl: Changelog, rels: list) -> None:
    labels = [r.label for r in rels]
    oldest = labels[-1] if labels else None
    for r in rels:
        if r.label.lower() not in cl.links:
            msg = f"[{r.label}] has no link definition '[{r.label}]: <url>' at the " \
                  "bottom (KaC: versions should be linkable)"
            if r.label == oldest and r.label != "Unreleased":
                cl.warn(r.line, msg + "; for the first release link its tag, "
                                      "e.g. .../releases/tag/v" + r.label)
            else:
                cl.err(r.line, msg)
    for key in cl.links:
        if key not in {l.lower() for l in labels}:
            ln, label, _ = cl.links[key]
            cl.warn(ln, f"link definition [{label}] matches no heading")
    order = [k for k in cl.link_order if k in {l.lower() for l in labels}]
    if order != [l.lower() for l in labels if l.lower() in cl.links]:
        cl.warn(len(cl.lines), "link definitions should follow the order of the headings")
    u = cl.links.get("unreleased")
    if u and "compare" in u[2] and not u[2].endswith("...HEAD"):
        cl.warn(u[0], "[Unreleased] compare link should end with '...HEAD'")
    versioned = [r for r in rels if r.label != "Unreleased"]
    if u and versioned and "compare" in u[2]:
        latest = versioned[0].label
        if not re.search(r"/compare/v?" + re.escape(latest) + r"\.\.\.HEAD$", u[2]):
            cl.err(u[0], f"[Unreleased] link must compare the latest release "
                         f"({latest}) with HEAD")
    for newer, older in zip(versioned, versioned[1:]):
        link = cl.links.get(newer.label.lower())
        if link and "compare" in link[2] and not re.search(
                r"/compare/v?" + re.escape(older.label) + r"\.\.\.v?"
                + re.escape(newer.label) + r"$", link[2]):
            cl.err(link[0], f"[{newer.label}] link should compare {older.label}...{newer.label}")


def report(cl: Changelog, path: str) -> int:
    probs = sorted(cl.problems, key=lambda p: (p[1], p[0]))
    for level, line, msg in probs:
        print(f"{path}:{line}: {level}: {msg}")
    n_err = sum(p[0] == "error" for p in probs)
    n_warn = len(probs) - n_err
    print(f"{path}: {n_err} error(s), {n_warn} warning(s)"
          + ("" if probs else " - conforms to Keep a Changelog 1.0.0 / SemVer 2.0.0"))
    return 1 if n_err else 0


# ----------------------------------------------------------------- bump / release
def latest_release(cl: Changelog) -> Release | None:
    vs = [r for r in cl.releases if r.label != "Unreleased" and r.version]
    return max(vs, key=lambda r: r.version._key()) if vs else None


def next_version(cl: Changelog, breaking: bool, pre: str | None) -> tuple:
    unrel = next((r for r in cl.releases if r.label == "Unreleased"), None)
    if unrel is None or not unrel.types():
        raise SystemExit("error: [Unreleased] has no entries: nothing to release")
    types = unrel.types()
    breaking = breaking or "Removed" in types or bool(BREAKING_RE.search(unrel.text()))
    last = latest_release(cl)
    reasons = []
    if last is None:
        return Version(0, 1, 0), ["first release: SemVer FAQ suggests 0.1.0 for "
                                  "initial development, 1.0.0 once the public API is stable"]
    base = Version(*last.version.core)
    if last.version.pre:  # finishing a pre-release series: release its core
        kind = "release"
        nxt = base
        reasons.append(f"{last.version} is a pre-release; the normal version {base} "
                       "follows it (SemVer 9, 11.3)")
    elif base.major == 0:
        kind = "minor" if (breaking or types & {"Added", "Changed", "Deprecated"}) else "patch"
        reasons.append("major version zero: anything MAY change (SemVer 4); FAQ: "
                       "increment the minor version for each release, patch for fix-only")
    elif breaking:
        kind = "major"
        reasons.append("removal or BREAKING change of the public API (SemVer 8)")
    elif types & {"Added", "Deprecated"}:
        kind = "minor"
        reasons.append("new backward compatible functionality or deprecation (SemVer 7)")
    elif "Changed" in types:
        kind = "minor"
        reasons.append("'Changed' entries: minor if they change behaviour compatibly; "
                       "major if any is backward incompatible (re-run with --breaking); "
                       "patch only if every one is a bug fix (SemVer 6)")
    else:
        kind = "patch"
        reasons.append("only backward compatible bug fixes / security fixes (SemVer 6)")
    if kind != "release":
        nxt = Version(*expected_core(base, kind))
    if pre:
        if not re.fullmatch(r"[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*", pre):
            raise SystemExit(f"error: invalid pre-release identifier '{pre}' (SemVer 9)")
        n = 1
        lp = last.version
        if lp.pre and lp.core == nxt.core and lp.pre[:-1] == tuple(pre.split(".")) \
                and lp.pre[-1].isdigit():
            n = int(lp.pre[-1]) + 1
        elif lp.pre and kind == "release":
            nxt = Version(*lp.core)
        nxt = Version(*nxt.core, pre=tuple(pre.split(".")) + (str(n),))
        reasons.append("pre-release: lower precedence than the normal version (SemVer 9)")
    return nxt, reasons


def release(cl: Changelog, text: str, version: str, date: str, repo_url: str | None,
            prefix: str | None) -> str:
    v = Version.parse(version)
    if v is None:
        raise SystemExit(f"error: '{version}' is not a valid SemVer 2.0.0 version")
    unrel = next((r for r in cl.releases if r.label == "Unreleased"), None)
    if unrel is None:
        raise SystemExit("error: no '## [Unreleased]' section")
    if not unrel.types():
        raise SystemExit("error: [Unreleased] has no entries: nothing to release")
    if any(r.label == version for r in cl.releases):
        raise SystemExit(f"error: {version} is already in the changelog (SemVer 3)")
    last = latest_release(cl)
    if last and not last.version < v:
        raise SystemExit(f"error: {version} is not greater than the latest release {last.label}")
    dt.date.fromisoformat(date)

    lines = text.splitlines()
    i = unrel.line  # index just after the '## [Unreleased]' line
    lines[i:i] = ["", f"## [{version}] - {date}"]
    # drop the blank line that now separates the new heading from its first section,
    # matching the KaC example (no blank line after a version heading)
    j = i + 2
    while j < len(lines) and not lines[j].strip():
        del lines[j]

    # links
    u = cl.links.get("unreleased")
    m = re.match(r"^(?P<base>.+)/compare/(?P<from>\S+)\.\.\.HEAD$", u[2]) if u else None
    base = repo_url.rstrip("/") if repo_url else (m["base"] if m else None)
    if base is None:
        raise SystemExit("error: cannot read the repository URL from an "
                         "[Unreleased] compare link; pass --repo-url")
    if prefix is None:
        prefix = "v" if m is None or m["from"].startswith("v") else ""
    tag = prefix + version
    new_unrel = f"[Unreleased]: {base}/compare/{tag}...HEAD"
    new_link = (f"[{version}]: {base}/compare/{prefix}{last.label}...{tag}" if last
                else f"[{version}]: {base}/releases/tag/{tag}")
    if u:
        idx = next(k for k, l in enumerate(lines) if LINK_DEF_RE.match(l.rstrip())
                   and LINK_DEF_RE.match(l.rstrip())["label"].lower() == "unreleased")
        lines[idx:idx + 1] = [new_unrel, new_link]
    else:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ["", new_unrel, new_link]
    return "\n".join(lines) + "\n"


# ----------------------------------------------------------------- CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check", help="lint the changelog")
    p.add_argument("file", nargs="?", default="CHANGELOG.md")
    p = sub.add_parser("bump", help="propose the next version from [Unreleased]")
    p.add_argument("file", nargs="?", default="CHANGELOG.md")
    p.add_argument("--breaking", action="store_true",
                   help="[Unreleased] contains a backward incompatible change")
    p.add_argument("--pre", metavar="ID", help="make a pre-release, e.g. alpha, rc")
    p = sub.add_parser("release", help="turn [Unreleased] into a dated version")
    p.add_argument("file", nargs="?", default="CHANGELOG.md")
    p.add_argument("version")
    p.add_argument("--date", default=dt.date.today().isoformat())
    p.add_argument("--repo-url", help="e.g. https://github.com/owner/repo")
    p.add_argument("--tag-prefix", help="tag prefix used in links (default: as in "
                                        "the existing links, else 'v')")
    p.add_argument("--write", action="store_true", help="rewrite the file in place")
    a = ap.parse_args(argv)

    with open(a.file, encoding="utf-8") as f:
        text = f.read()
    cl = parse(text)
    if a.cmd == "check":
        check(cl)
        return report(cl, a.file)
    if a.cmd == "bump":
        v, reasons = next_version(cl, a.breaking, a.pre)
        print(v)
        for r in reasons:
            print("  - " + r, file=sys.stderr)
        return 0
    out = release(cl, text, a.version, a.date, a.repo_url, a.tag_prefix)
    after = parse(out)
    check(after)
    if a.write:
        with open(a.file, "w", encoding="utf-8") as f:
            f.write(out)
        return report(after, a.file)
    sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
