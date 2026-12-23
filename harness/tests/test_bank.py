"""The known-problem bank: cutting integrals out of text, reading papers twice, and safe re-runs."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HARNESS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HARNESS))
import bank  # noqa: E402


class Extraction(unittest.TestCase):
    CASES = [
        (r"$\int_0^1 x^2 dx = \frac13$", [r"\int_0^1 x^2 dx"]),
        (r"$$I=\int_0^\infty \frac{dx}{1+x^2}=\frac\pi2$$", [r"\int_0^\infty \frac{dx}{1+x^2}"]),
        (r"$\int \frac{\mathrm dt}{t\sqrt{t^2-1}}$", [r"\int \frac{\mathrm dt}{t\sqrt{t^2-1}}"]),
        (r"$\lim_{n\to\infty} n\int_0^1 x^n e^x\,dx$", [r"\int_0^1 x^n e^x\,dx"]),
        (r"$2\int_0^1 x\,dx+3\int_1^2 y\,dy$", [r"\int_0^1 x\,dx", r"\int_1^2 y\,dy"]),
        (r"$\int_0^1 \frac{\ln(1+x)}{x} \mathrm{dx}$", [r"\int_0^1 \frac{\ln(1+x)}{x} \mathrm{dx}"]),
        (r"$\int_0^{\infty} e^{-x} {\rm d}x$", [r"\int_0^{\infty} e^{-x} {\rm d}x"]),
        (r"\begin{align}I&=\int_0^1 x^a dx\\&=\int_0^1 (1-x)^a \, dx\end{align}",
         [r"\int_0^1 x^a dx", r"\int_0^1 (1-x)^a \, dx"]),
        (r"$\frac{\int_0^1 x\,dx}{2}$", [r"\int_0^1 x\,dx"]),
        (r"$\int \sin xdx$ and $\int_0^1 u\mathrm du$", [r"\int \sin xdx", r"\int_0^1 u\mathrm du"]),
        # not problems: double, nested, an unnamed function, no differential
        (r"$\int_0^1\int_0^1 xy\,dx\,dy$", []),
        (r"$\int_0^1 \frac{\int_0^x e^t dt}{x}dx$", []),
        (r"$\iint xy\,dx\,dy$", []),
        (r"$\int f(x)dx$", []),
        (r"$\int 1$", []),
    ]

    def test_cases(self):
        for text, want in self.CASES:
            with self.subTest(text=text):
                self.assertEqual(bank.integrals_in(text), want)

    def test_word_starting_with_d_is_not_a_differential(self):
        self.assertEqual(bank.integrals_in(r"$\int \delta(x) x\,dx$"), [r"\int \delta(x) x\,dx"])


class Comparison(unittest.TestCase):
    def test_squash_ignores_typesetting_only(self):
        a = r"\int_1^2 \frac1x\cdot\frac{2}{x}\cdots\,\mathrm{d}x,\quad \text{where } n\ge 1"
        b = r"\int_{1}^{2}\frac{1}{x}\cdot\frac{2}{x}\cdot\ldots\,dx, \qquad \text{where } n \geq 1"
        self.assertEqual(bank.squash(a), bank.squash(b))
        self.assertNotEqual(bank.squash(r"\int_0^3 x\lfloor x\rfloor dx"), bank.squash(r"\int_0^3 x|x| dx"))

    def test_readings_are_compared_by_meaning(self):
        same = [(r"\lim_{n\to\infty} n\int_0^{\pi/4}\tan^n(x)\,dx", r"\lim_{n\to\infty} n\int_0^{\frac{\pi}{4}} \tan^n(x)\,dx"),
                (r"\int_0^c x\ln(\sin x)\,dx", r"c \text{ is the number you receive. Evaluate } \int_0^c x\ln(\sin x)\mathrm{d}x.")]
        for a, b in same:
            self.assertTrue(bank.readings_agree({"statement": a, "answer": "1"}, b, "1")[0], b)
        for a, b in [(r"\int_0^1 x\,dx", r"\int_0^2 x\,dx"), (r"\int_0^1 |x|\,dx", r"\int_0^1 \lfloor x\rfloor\,dx"),
                     (r"\int_{1_Q(a)}^{1_Q(b)} x\,dx", r"\int_{1_Q(b)}^{1_Q(a)} x\,dx")]:
            self.assertFalse(bank.readings_agree({"statement": a, "answer": "1"}, b, "1")[0], b)
        self.assertTrue(bank.readings_agree({"statement": a, "answer": r"\frac{1}{6}\arctan(2x/3)"}, a, r"1/6 \arctan(2x/3)")[1])

    @staticmethod
    def reading(integrand, answer, statement, label="6"):
        return {"file": "p.pdf", "page": 1, "label": label, "statement_latex": statement, "answer_latex": answer,
                "kind": "definite", "var": "x", "integrand_sympy": integrand, "lower_sympy": "0", "upper_sympy": "1",
                "answer_sympy": answer, "breakpoints_sympy": "", "domain_sympy": "", "mechanism": "u-sub",
                "setting": "rational", "notes": ""}

    def test_second_reading_that_reproduces_the_answer_replaces_a_misreading(self):
        first = bank.to_entry("t", 1, self.reading("x", "1/3", r"\int_0^1 x\,dx"))
        self.assertEqual(first["check"]["status"], "fail")
        self.assertFalse(bank.usable(first))
        self.assertEqual(bank.cross_check([first], [self.reading("x**2", "1/3", r"\int_0^1 x^2\,dx")], "s2"), [first])
        self.assertTrue(bank.usable(first))
        self.assertIn("x^2", first["statement"])
        self.assertEqual(first["second"]["first"]["statement"], r"\int_0^1 x\,dx")
        self.assertEqual((first["id"], first["label"]), ("t-01", "6"))

    def test_disagreement_stays_unresolved_and_is_kept(self):
        first = bank.to_entry("t", 1, self.reading("x", "5", r"\int_0^1 x\,dx"))
        bank.cross_check([first], [self.reading("x**2", "5", r"\int_0^1 x^2\,dx")], "s2")
        self.assertFalse(bank.usable(first))
        missing = bank.to_entry("t", 2, self.reading("x", "5", r"\int_0^1 x\,dx", label="7"))
        bank.cross_check([missing], [], "s2")
        self.assertFalse(bank.usable(missing))

    def test_two_readings_that_agree_settle_an_answer_the_check_cannot_confirm(self):
        first = bank.to_entry("t", 1, self.reading("x", "5", r"\int_0^1 x\,dx"))
        self.assertEqual(bank.cross_check([first], [self.reading("x", "5", r"\int_{0}^{1}x\,\mathrm{d}x")], "s2"), [first])
        self.assertTrue(bank.usable(first))


class Files(unittest.TestCase):
    def test_sources_are_well_formed(self):
        src = bank.sources()
        ids = [p["id"] for p in src["papers"]]
        self.assertEqual(len(ids), len(set(ids)))
        for p in src["papers"]:
            self.assertIn(p["tier"], ("bee", "guide", "contest"))
            names = [f["as"] for f in p["files"]]
            self.assertEqual(len(names), len(set(names)), p["id"])
            self.assertTrue(all(f["url"].startswith("https://") and f["as"].endswith(".pdf") for f in p["files"]), p["id"])

    def test_sites_that_exclude_automated_access_are_never_requested(self):
        for p in bank.papers():
            if any(h in f["url"] for f in p["files"] for h in ("famatdelegates.org", "artofproblemsolving.com")):
                self.assertTrue(p.get("manual"), p["id"])
        with tempfile.TemporaryDirectory() as d, mock.patch.object(bank, "PAPERS", Path(d)), \
                mock.patch.object(bank, "BANK", Path(d)), mock.patch.object(bank, "LOCK", Path(d) / "lock.yaml"), \
                mock.patch.object(bank, "_get", side_effect=AssertionError("requested a manual file")):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                bank.cmd_fetch(mock.Mock(only="kaizo-*,famat-*"))
            self.assertEqual(out.getvalue().count("BY HAND"), 11)

    def test_the_bank_is_private(self):
        r = subprocess.run(["git", "check-ignore", "bank/", "bank/papers/x.pdf", "bank/read/x.yaml", "bank/imports/x.jsonl"],
                           cwd=bank.ROOT, capture_output=True, text=True)
        self.assertEqual(len(r.stdout.split()), 4, r.stdout)

    def test_two_writers_do_not_lose_lock_entries(self):
        with tempfile.TemporaryDirectory() as d:
            env = {**os.environ, "IBEE_BANK": d, "IBEE_BANK_LOCK": str(Path(d) / "lock.yaml")}
            code = ("import sys; sys.path.insert(0, sys.argv[1]); import bank\n"
                    "for i in range(15): bank.record(sys.argv[2], f'{i:02d}', {'n': i})")
            procs = [subprocess.Popen([sys.executable, "-c", code, str(HARNESS), s], env=env) for s in ("files", "problems")]
            self.assertEqual([p.wait() for p in procs], [0, 0])
            data = bank.yaml.safe_load((Path(d) / "lock.yaml").read_text())
            self.assertEqual((len(data["files"]), len(data["problems"])), (15, 15))

    def test_import_keeps_one_row_per_integral(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(bank, "IMPORTS", Path(d)):
            rows = [{"src": "a", "statement": r"\int_0^1 x\,dx"}, {"src": "b", "statement": r"\int_{0}^{1}x\,\mathrm{d}x"},
                    {"src": "c", "statement": r"\int_0^2 x\,dx"}]
            self.assertEqual(bank.write_import("t", rows), 2)
            self.assertEqual([json.loads(x)["src"] for x in (Path(d) / "t.jsonl").read_text().splitlines()], ["a", "c"])


class StackExchange(unittest.TestCase):
    def test_pages_until_a_short_page_and_resumes(self):
        """has_more is not trusted, the quota stops the run, and a later run picks up from the oldest question seen."""
        questions = [{"question_id": i, "link": f"https://x/{i}", "title": "t", "score": 0, "creation_date": 1000 + i,
                      "body": f"<p>$\\int_0^{{{i}}} x\\,dx$ &amp; $a&lt;b$</p>"} for i in range(250)]
        quota = [3]

        def api(cmd, **_):
            url = cmd[-1]
            until = int(url.split("todate=")[1]) if "todate=" in url else 10**9
            page = sorted((q for q in questions if q["creation_date"] <= until), key=lambda q: -q["creation_date"])[:100]
            quota[0] -= 1
            return mock.Mock(stdout=json.dumps({"items": page, "has_more": False, "quota_remaining": 5 if quota[0] == 1 else 99}))

        cfg = {"site": "math", "tags": ["a", "b"]}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(bank, "BANK", Path(d)), \
                mock.patch.object(bank.subprocess, "run", side_effect=api), mock.patch.object(bank.time, "sleep"), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(len(bank.mse_api_pages(cfg)), 2)
            self.assertIn("quota", out.getvalue())
            quota[0] = 99
            rows = list(bank.mse_api_rows("mse-api", cfg))
            self.assertIn("complete", out.getvalue())
        self.assertEqual({r["src"] for r in rows}, {q["link"] for q in questions})


if __name__ == "__main__":
    unittest.main()
