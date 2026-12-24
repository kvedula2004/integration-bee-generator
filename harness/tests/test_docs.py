"""The documentation must match the code: every command, option, file and link it names exists, and nothing is left out."""
import argparse
import os
import re
import sys
import tempfile
import unittest
from functools import lru_cache
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))

GUIDES = [ROOT / "README.md", ROOT / "harness" / "README.md", ROOT / "research" / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
RULES = [ROOT / "CLAUDE.md", *sorted((ROOT / ".claude").glob("skills/**/*.md")), *sorted((ROOT / ".claude").glob("agents/*.md")),
         *sorted((ROOT / "harness" / "briefs").glob("*.md"))]
PRIVATE = ("problems", "problems_archive", "tests_out", "bank", "calibration", "submission")   # not in git, so not checked
PLACES = ("harness", "research", "docs", ".claude", "references")


class _Parsed(Exception):
    pass


@lru_cache(None)
def commands() -> dict[str, dict[str, set[str]]]:
    """{program: {command: its options}}, read from the real argument parsers."""
    import bank
    import calib
    import ibee
    out = {}
    for name, main, argv in (("ibee", ibee.main, ["stats"]), ("bank", bank.main, ["status"]), ("calib", calib.main, ["status"])):
        seen = []

        def stop(self, *a, **k):
            seen.append(self)
            raise _Parsed
        with mock.patch.object(argparse.ArgumentParser, "parse_args", stop):
            try:
                main(argv)
            except _Parsed:
                pass
        subs = next(a for a in seen[0]._actions if isinstance(a, argparse._SubParsersAction))
        out[name] = {c: {o for a in p._actions for o in a.option_strings} for c, p in subs.choices.items()}
    return out


def code(text: str) -> list[str]:
    """Commands as written: inline code, and the lines of shell blocks without their comments."""
    out = []
    for lang, body in re.findall(r"^```(\w*)\n(.*?)^```", text, re.S | re.M):
        if lang in ("bash", "sh", ""):
            out += [re.sub(r"\s#.*", "", x) for x in body.replace("\\\n", " ").splitlines()]
    text = re.sub(r"^```.*?^```", "", text, flags=re.S | re.M)
    return out + [" ".join(x.split()) for x in re.findall(r"`([^`]+)`", text)]


CALL = re.compile(r"(?:^|[\s(/])(ibee(?:\.py)?|calib(?:\.py)?|bank(?=\s+[a-z]))\s+(?!X\b)([a-z][a-z-]*)(.*)")


def calls(text: str):
    """(program, command, options) for every call the text shows."""
    for snippet in code(text):
        for part in re.split(r"&&|;|\|", snippet):
            if not (m := CALL.search(part)):
                continue
            prog, cmd, rest = m.group(1).removesuffix(".py"), m.group(2), m.group(3)
            if (prog, cmd) == ("ibee", "bank"):
                prog, (cmd, _, rest) = "bank", rest.strip().partition(" ")
                if not re.fullmatch(r"[a-z][a-z-]*", cmd):   # `ibee.py bank CMD`
                    continue
            yield prog, cmd, re.findall(r"(?<!\S)--[a-z][a-z-]*", re.sub(r"\"[^\"]*\"|'[^']*'", "", rest)), part.strip()


def anchors(path: Path) -> set[str]:
    return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-")
            for h in re.findall(r"^#+ (.+)$", re.sub(r"^```.*?^```", "", path.read_text(), flags=re.S | re.M), re.M)}


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


class DocsTest(unittest.TestCase):
    maxDiff = None

    def test_every_command_and_option_named_exists(self):
        known, wrong, seen = commands(), [], 0
        for path in GUIDES + RULES:
            for prog, cmd, options, shown in calls(path.read_text()):
                seen += 1
                if cmd not in known[prog]:
                    wrong.append(f"{rel(path)}: no command `{prog} {cmd}` ({shown[:70]})")
                else:
                    wrong += [f"{rel(path)}: `{prog} {cmd}` has no option {o}" for o in options if o not in known[prog][cmd]]
        self.assertEqual(wrong, [])
        self.assertGreater(seen, 100, "the search for commands no longer finds them")

    def test_every_command_is_documented(self):
        harness = {(p, c) for p, c, *_ in calls((ROOT / "harness" / "README.md").read_text())}
        calibration = {(p, c) for p, c, *_ in calls((ROOT / "docs" / "calibration.md").read_text())}
        missing = [f"{p} {c}" for p in ("ibee", "bank") for c in commands()[p] if (p, c) not in harness]
        missing += [f"calib {c}" for c in commands()["calib"] if ("calib", c) not in calibration]
        self.assertEqual(missing, [], "add them to harness/README.md, or to docs/calibration.md for calib")

    def test_the_help_text_names_every_command(self):
        import ibee
        self.assertEqual([c for c in commands()["ibee"] if not re.search(rf"^  {c}\b", ibee.__doc__, re.M)], [])

    def test_the_test_builder_is_told_only_real_commands(self):
        line = next(x for x in (ROOT / ".claude/agents/test-builder.md").read_text().splitlines() if x.startswith("- run `new`"))
        self.assertEqual([c for c in re.findall(r"`([a-z-]+)`", line) if c not in commands()["ibee"] and c != "bank"], [])

    def test_every_file_named_exists(self):
        wrong = []
        for path in GUIDES + RULES:
            for m in re.finditer(r"(?<![\w/.<>*-])((?:[\w.-]+/)+[\w.-]+\.(?:py|md|ya?ml|tex|json|txt))(?![\w*<])", path.read_text()):
                name = m.group(1)
                if name.split("/")[0] in PRIVATE or name.split("/")[0] not in PLACES and "/" in name and not (path.parent / name).exists():
                    continue
                if not any((base / name).exists() for base in (ROOT, path.parent, path.parent.parent, *ROOT.glob(".claude/skills/*"))):
                    wrong.append(f"{rel(path)}: {name}")
        self.assertEqual(wrong, [])

    def test_links_and_headings_resolve(self):
        wrong = []
        for path in GUIDES:
            for target in re.findall(r"\]\(([^)\s]+)\)", path.read_text()):
                if re.match(r"https?:", target):
                    continue
                file, _, anchor = target.partition("#")
                to = (path.parent / file).resolve() if file else path
                if not to.exists():
                    wrong.append(f"{rel(path)}: {target}")
                elif anchor and anchor not in anchors(to):
                    wrong.append(f"{rel(path)}: no heading #{anchor} in {rel(to)}")
        self.assertEqual(wrong, [])

    def test_the_readme_links_every_guide(self):
        text = (ROOT / "README.md").read_text()
        self.assertEqual([rel(p) for p in GUIDES[1:] if f"]({rel(p)})" not in text], [])

    def test_example_test_files_are_complete(self):
        import ibee
        found = 0
        for path in (ROOT / "docs" / "building-tests.md", ROOT / ".claude/skills/build-bee-test/SKILL.md"):
            for block in re.findall(r"^```yaml\n(.*?)^```", path.read_text(), re.S | re.M):
                t = yaml.safe_load(re.sub(r",\s*\.\.\.\]", "]", block))
                found += 1
                self.assertEqual([k for k in ("title", "style", "problems") if not t.get(k)], [], rel(path))
                self.assertIsNone(ibee.test_format_error(t), rel(path))
                self.assertIsNone(ibee.test_limit_error(t), rel(path))
        self.assertEqual(found, 2)

    def test_the_guides_state_the_bars_the_code_enforces(self):
        import ibee
        text = (ROOT / "docs" / "creating-problems.md").read_text()
        final, other = ibee.NOVELTY_BARS["live-final"], ibee.DEFAULT_BAR
        self.assertIn(f"| `live-final` | at least {final['each']} | at least {final['mean']} |", text)
        self.assertIn(f"| all others | at least {other['each']} | at least {other['mean']} | at most a third", text)
        self.assertAlmostEqual(other["at_floor"], 1 / 3)
        self.assertIn({3: "Each slot gets three attempts"}[ibee.DEFAULT_MAX_ATTEMPTS], text)
        for seconds in (300, 180):
            self.assertIn(f"{ibee.rater_raw_ceiling(seconds):.0f}", text, f"raw rater time for a limit of {seconds} s")

    def test_every_setting_is_documented(self):
        used = {v for f in (ROOT / "harness").glob("*.py") for v in re.findall(r"environ\.get\(\"(IBEE_[A-Z_]+)\"", f.read_text())}
        text = (ROOT / "harness" / "README.md").read_text()
        self.assertEqual(sorted(v for v in used if f"`{v}`" not in text), [])


if __name__ == "__main__":
    unittest.main()
