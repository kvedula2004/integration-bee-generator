"""LaTeX -> sympy for single integrals, as people really typeset them.

sympy's own parser misreads or rejects many contest integrals (\\sin^2 x\\cos x, \\ln^3 x, \\lfloor 1/x \\rfloor, \\{x\\},
\\operatorname{sech}) and takes tens of milliseconds each; the known-problem bank holds tens of thousands. This one covers
the notation of integration problems and refuses anything it does not understand, so a refusal is visible as "not
parsed" and never becomes a wrong integrand.

  parse_integral(r"\\int_0^1 \\frac{\\ln^2 x}{1+x}\\,dx") -> Integral(f, var, lower, upper); bounds None when indefinite
"""
from __future__ import annotations

import re
from typing import NamedTuple

import sympy as sp


class TexError(ValueError):
    """The text uses notation this parser does not cover."""


class Integral(NamedTuple):
    f: sp.Expr
    var: sp.Symbol
    lower: sp.Expr | None
    upper: sp.Expr | None

    @property
    def params(self) -> set:
        free = set(self.f.free_symbols)
        for b in (self.lower, self.upper):
            if b is not None:
                free |= b.free_symbols
        return free - {self.var}


GREEK = ("alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi rho sigma tau upsilon "
         "phi varphi chi psi omega").split()
_SPAN = re.compile(r"\\[a-zA-Z]+|\\.|\S")
_THIN = {r"\,", r"\;", r"\:", r"\!", r"\ ", "~"}


def differentials(s: str) -> list[tuple[int, int, str]]:
    r"""(start, end, variable) of every differential: dx, d\theta, xdx, \mathrm{d}x, \mathrm dx, {\rm d}x, \mathrm{dx}."""
    tok = [(m.group(), m.start(), m.end()) for m in _SPAN.finditer(s)]
    word = lambda k: tok[k][0] if k < len(tok) else ""

    def variable(k: int) -> tuple[str, int] | None:
        while word(k) in _THIN:
            k += 1
        braced = word(k) == "{"
        k += braced
        t = word(k)
        if not (len(t) == 1 and t.isalpha() or t[1:] in GREEK and t[0] == "\\") or braced and word(k + 1) != "}":
            return None
        return t.lstrip("\\"), k + braced

    out, k = [], 0
    while k < len(tok):
        t, start, _ = tok[k]
        last = None                     # index of the token that is the upright or plain d
        if t in (r"\mathrm", r"\text", r"\operatorname", r"\mathit", r"\textrm", r"\mathbf", r"\mathop", r"\rm"):
            if word(k + 1) == "d":
                last = k + 1
            elif word(k + 1) == "{":
                j = k + 2
                while word(j) in _THIN:
                    j += 1
                if word(j) == "d":
                    if word(j + 1) == "}":
                        last = j + 1
                    else:                # \mathrm{dx}
                        v = variable(j + 1)
                        if v and word(v[1] + 1) == "}":
                            out.append((start, tok[v[1] + 1][2], v[0]))
                            k = v[1] + 2
                            continue
        elif t == "{" and word(k + 1) == r"\rm" and word(k + 2) == "d" and word(k + 3) == "}":
            last = k + 3
        elif t == "d":
            last = k
        v = variable(last + 1) if last is not None else None
        if v:
            end = tok[v[1]][2]
            after = s[end:end + 1]
            if not (after.isalpha() and after != "d" or after == "("):
                out.append((start, end, v[0]))
                k = v[1] + 1
                continue
        k += 1
    return out


FUNCS = {n: getattr(sp, n) for n in ("sin cos tan sec csc cot sinh cosh tanh coth sech csch exp erf erfc".split())}
FUNCS.update({"arcsin": sp.asin, "arccos": sp.acos, "arctan": sp.atan, "arccot": sp.acot, "arcsec": sp.asec, "arccsc": sp.acsc,
              "arcsinh": sp.asinh, "arccosh": sp.acosh, "arctanh": sp.atanh, "arcoth": sp.acoth, "arccoth": sp.acoth,
              "arsinh": sp.asinh, "arcosh": sp.acosh, "artanh": sp.atanh, "asinh": sp.asinh, "acosh": sp.acosh,
              "acot": sp.acot, "asec": sp.asec, "acsc": sp.acsc, "acoth": sp.acoth, "arcsech": sp.asech, "arccsch": sp.acsch,
              "asech": sp.asech, "acsch": sp.acsch, "atanh": sp.atanh, "asin": sp.asin, "acos": sp.acos, "atan": sp.atan, "sgn": sp.sign, "sign": sp.sign,
              "tg": sp.tan, "ctg": sp.cot, "arctg": sp.atan, "sh": sp.sinh, "ch": sp.cosh, "th": sp.tanh, "cosec": sp.csc,
              "Gamma": sp.gamma, "ln": sp.log, "log": sp.log, "lg": sp.log})
INVERSE = {"sin": sp.asin, "cos": sp.acos, "tan": sp.atan, "cot": sp.acot, "sec": sp.asec, "csc": sp.acsc, "sinh": sp.asinh,
           "cosh": sp.acosh, "tanh": sp.atanh, "coth": sp.acoth, "sech": sp.asech, "csch": sp.acsch}
DROP = {"displaystyle", "textstyle", "limits", "nolimits", "left", "right", "big", "Big", "bigg", "Bigg", "bigl", "bigr", "Bigl",
        "Bigr", "biggl", "biggr", "Biggl", "Biggr", "quad", "qquad", "mathstrut", "strut", "scriptstyle", "middle", "rm", "bf", "it"}
UNICODE = {"∫": r"\int ", "√": r"\sqrt ", "π": r"\pi ", "²": "^2", "³": "^3", "⁴": "^4", "−": "-", "·": r"\cdot ", "∞": r"\infty ",
           "₀": "_0", "₁": "_1", "θ": r"\theta ", "φ": r"\varphi ", "⌊": r"\lfloor ", "⌋": r"\rfloor ", "⌈": r"\lceil ",
           "⌉": r"\rceil ", "ᵏ": "^k", "ⁿ": "^n", "ˣ": "^x", "×": r"\times ", "–": "-"}
TOKEN = re.compile(r"\\[a-zA-Z]+|\\.|[0-9]|\.[0-9]|[a-zA-Z]|\S")
OPEN_FOR = {"(": ")", "[": "]", "{": "}", r"\{": r"\}", r"\lfloor": r"\rfloor", r"\lceil": r"\rceil", "|": "|", r"\lvert": r"\rvert",
            r"\vert": r"\vert", r"\langle": r"\rangle"}
CLOSERS = set(OPEN_FOR.values()) - {"|", r"\vert"} | {","}


def clean(s: str) -> str:
    for a, b in UNICODE.items():
        s = s.replace(a, b)
    s = re.sub(r"\\(?:hspace|vspace|label|tag|phantom|hphantom|vphantom)\s*\*?\{[^{}]*\}", " ", s)
    s = re.sub(r"\\(plus|minus|equal)\s*(?:\{\s*\})?", lambda m: {"plus": "+", "minus": "-", "equal": "="}[m.group(1)], s)
    s = re.sub(r"\\[,;:!> ]|\\space(?![a-z])|~|\\\\|&", " ", s).replace(r"\_", "_")
    s = re.sub(r"\\(?:mathrm|operatorname\*?|mathop|mathbf|text|textrm|mathit|mathsf|rm)\s*\{\s*([A-Za-z]+)\s*\}",
               lambda m: ("\\" + m.group(1) + " ") if m.group(1) in FUNCS else m.group(1) if len(m.group(1)) == 1 or
               m.group(1)[0] == "d" and len(m.group(1)) == 2 else m.group(0), s)
    s = re.sub(r"\{\s*\\rm\s+([A-Za-z])\s*\}|\\mathrm\s+([A-Za-z])(?![A-Za-z])", lambda m: m.group(1) or m.group(2), s)
    s = re.sub(r"\\[dtc]frac(?![A-Za-z])", r"\\frac", s)
    return re.sub(r"\\over(?![a-z])", r" \\over ", s)


class Parser:
    def __init__(self, text: str, var: str | None):
        self.t = [t for t in TOKEN.findall(clean(text)) if t[1:] not in DROP or t[0] != "\\"]
        self.i, self.var = 0, var
        self.depth = 0

    # -- token helpers
    def peek(self, k: int = 0) -> str:
        return self.t[self.i + k] if self.i + k < len(self.t) else ""

    def take(self, want: str | None = None) -> str:
        tok = self.peek()
        if want is not None and tok != want or not tok:
            raise TexError(f"expected {want!r}, found {tok!r}")
        self.i += 1
        return tok

    def symbol(self, name: str):
        name = name.lstrip("\\")
        if self.peek() == "_" and name != self.var:
            self.take()
            sub = self.raw_group()
            name += "_" + re.sub(r"\W", "", sub)
        if name == self.var:
            return sp.Symbol("x", real=True)
        if name == "e":
            return sp.E
        if name == "i":
            return sp.I
        if self.peek() == "(" and (name in ("f", "g", "h", "F", "G", "H") or self.peek(1).lstrip("\\") == self.var and self.peek(2) == ")"):
            raise TexError(f"{name}(...) is a named function, not a product")
        return sp.Symbol(name, positive=True)

    def raw_group(self) -> str:
        if self.peek() != "{":
            return self.take()
        self.take()
        out, depth = [], 1
        while depth:
            t = self.take()
            depth += (t == "{") - (t == "}")
            out.append(t)
        return "".join(out[:-1])

    # -- grammar
    def expr(self, stop: set[str]):
        """A sum, up to (not including) a stop token."""
        self.depth += 1
        if self.depth > 60:
            raise TexError("too deeply nested")
        total, sign, first = sp.Integer(0), 1, True
        while True:
            t = self.peek()
            if t in ("+", "-", r"\pm"):
                if t == r"\pm":
                    raise TexError("ambiguous sign")
                self.take()
                sign = -sign if t == "-" else sign
                if self.peek() in ("+", "-"):
                    continue
            elif not first:
                break
            total += sign * self.term(stop)
            sign, first = 1, False
            if not self.peek() or self.peek() in stop:
                break
        self.depth -= 1
        return total

    def ends(self, stop: set[str]) -> bool:
        t = self.peek()
        return not t or t in stop or t in "+-" or t in CLOSERS or t == r"\over"

    def term(self, stop: set[str]):
        if self.ends(stop):
            raise TexError(f"nothing before {self.peek()!r}")
        value = None
        while not self.ends(stop):
            t = self.peek()
            if t in ("*", r"\cdot", r"\times", r"\ast"):
                self.take()
                continue
            if t in ("/", r"\div"):
                self.take()
                value = (sp.Integer(1) if value is None else value) / self.factor(stop)
                continue
            f = self.factor(stop)
            value = f if value is None else value * f
        if value is None:
            raise TexError("empty product")
        return value

    def script(self):
        """The argument of ^ or _: a braced group or one token."""
        if self.peek() == "{":
            return self.group("{")
        t = self.peek()
        if t in "+-" and t:
            self.take()
            v = self.script()
            return -v if t == "-" else v
        if len(t) == 1 and t.isdigit():
            return sp.Integer(self.take())
        return self.atom(set())

    def group(self, opener: str):
        self.take(opener)
        close = OPEN_FOR[opener]
        v = self.expr({close, r"\over"})
        if self.peek() == r"\over":
            self.take()
            v = v / self.expr({close})
        self.take(close)
        return v

    def factor(self, stop: set[str]):
        base = self.atom(stop)
        return self.powers(base)

    def powers(self, base):
        while self.peek() in ("^", "!", "'"):
            t = self.take()
            if t == "'":
                raise TexError("a derivative")
            base = sp.factorial(base) if t == "!" else power(base, self.script())
        return base

    def atom(self, stop: set[str]):
        t = self.peek()
        if t in ("{", "(", "["):
            if t == "[" and self.peek(1) in (r"\lfloor",):
                raise TexError("unclear bracket")
            return self.group(t)
        if t in ("|", r"\lvert", r"\vert"):
            return sp.Abs(self.group(t))
        if t == r"\lfloor":
            return sp.floor(self.group(t))
        if t == r"\lceil":
            return sp.ceiling(self.group(t))
        if t == r"\{":
            v = self.group(t)
            return v - sp.floor(v)
        if t[:1].isdigit() or (t[:1] == "." and len(t) == 2):
            return self.number()
        if len(t) == 1 and t.isalpha():
            self.take()
            return self.symbol(t)
        if t.startswith("\\"):
            return self.command(stop)
        raise TexError(f"unexpected {t!r}")

    def number(self):
        s = ""
        while self.peek()[:1].isdigit() or (self.peek()[:1] == "." and len(self.peek()) == 2 and "." not in s):
            s += self.take()
        return sp.Rational(s) if "." in s else sp.Integer(s)

    def command(self, stop: set[str]):
        t = self.take()
        name = t[1:]
        if name == "frac":
            ahead = [self.peek(k) for k in range(8)]
            if ahead[:5] == ["{", "d", "}", "{", "d"] and ahead[6] == "}":      # \frac{d}{dx}[...]
                if ahead[5].lstrip("\\") != self.var or ahead[7] not in ("(", "[", "{"):
                    raise TexError("a derivative")
                for _ in range(7):
                    self.take()
                return sp.diff(self.factor(stop), sp.Symbol("x", real=True))
            n = self.script_or_group()
            return n / self.script_or_group()
        if name in ("binom", "dbinom", "tbinom"):
            n = self.script_or_group()
            return sp.binomial(n, self.script_or_group())
        if name == "sqrt":
            root = sp.Integer(2)
            if self.peek() == "[":
                root = self.group("[")
            return power(self.script_or_group(), 1 / root)
        if name == "pi":
            return sp.pi
        if name == "infty":
            return sp.oo
        if name in ("max", "min"):
            args = self.arguments()
            return (sp.Max if name == "max" else sp.Min)(*args)
        if name in FUNCS:
            return self.function(name, stop)
        if name in GREEK:
            return self.symbol(name)
        raise TexError(f"unknown command {t}")

    def script_or_group(self):
        return self.group("{") if self.peek() == "{" else self.script()

    def arguments(self) -> list:
        opener = self.peek()
        if opener not in ("(", "{", r"\{", "["):
            raise TexError("arguments expected")
        self.take()
        if opener == "{" and self.peek() in ("(", r"\{"):
            args = self.arguments()
            self.take("}")
            return args
        close, out = OPEN_FOR[opener], []
        while True:
            out.append(self.expr({close, ","}))
            if self.take() == close:
                return out

    def function(self, name: str, stop: set[str]):
        fn, expo, base = FUNCS[name], None, None
        for _ in range(2):
            if self.peek() == "^":
                self.take()
                expo = self.script()
            elif self.peek() == "_" and name in ("log", "lg", "ln"):
                self.take()
                base = self.script()
        if expo == -1 and name in INVERSE:
            fn, expo = INVERSE[name], None
        t = self.peek()
        if t in ("(", "[", "{", "|", r"\lvert", r"\lfloor", r"\lceil"):
            wrapped = t == "{" and self.peek(1) in ("(", "[")   # \\log{(x)}^2 is (log x)^2, \\log{x}^2 is log(x^2)
            if t == "{":
                arg = self.group(t)
            else:
                arg = self.atom(stop)
            if self.peek() == "^" and t == "{" and not wrapped:
                self.take()
                arg = power(arg, self.script())
        else:
            arg = self.bare_argument(stop)
        v = fn(arg) if base is None else sp.log(arg, base)
        return v if expo is None else power(v, expo)

    def bare_argument(self, stop: set[str]):
        """`\\sin 2x`, `\\ln x`, `\\cos\\frac{x}{2}`: the letters, numbers and fractions right after the name.

        It ends at the next function, sign, bracket or `e^`, so \\sin x e^{-x} and \\ln x (1+x) are products.
        """
        if self.peek() in ("+", "-"):
            sign = self.take()
            v = self.bare_argument(stop)
            return -v if sign == "-" else v
        value = None
        while not self.ends(stop):
            t = self.peek()
            fn = t[1:] in FUNCS if t.startswith("\\") else False
            if value is not None and (fn or t in ("(", "[", "|", "/", "*", r"\{", r"\cdot", r"\times", r"\lvert", r"\lfloor",
                                                  r"\frac", r"\sqrt", "{") or t == "e" and self.var != "e"):
                break
            f = self.factor(stop)
            value = f if value is None else value * f
        if value is None:
            raise TexError("function without an argument")
        return value


def power(base, expo):
    """base**expo without expanding numbers like 2**(10**9)."""
    if base.is_number and expo.is_number and (abs(sp.N(expo, 5)) > 400 if expo.is_real else True):
        return sp.Pow(base, expo, evaluate=False)
    return sp.Pow(base, expo)


def parse_expr(text: str, var: str | None = None):
    p = Parser(text, var)
    if not p.t:
        raise TexError("empty")
    v = p.expr(set())
    if p.peek():
        raise TexError(f"left over: {' '.join(p.t[p.i:][:6])}")
    return v


def split_bounds(s: str) -> tuple[str | None, str | None, str]:
    """After \\int: the raw lower and upper bounds, and the rest."""
    lo = hi = None
    s = re.sub(r"^\s*\\(?:limits|nolimits)(?![a-z])", "", s)
    for _ in range(2):
        m = re.match(r"\s*([_^])\s*", s)
        if not m:
            break
        rest = s[m.end():]
        if rest.startswith("{"):
            depth = 0
            for k, c in enumerate(rest):
                depth += (c == "{") - (c == "}")
                if depth == 0:
                    break
            body, s = rest[1:k], rest[k + 1:]
        else:
            t = re.match(r"-?\s*(?:\\[a-zA-Z]+(?:\{[^{}]*\}){0,2}|\S)", rest)
            if not t:
                raise TexError("bound expected")
            tok = t.group(0)
            if re.match(r"\\[dt]?frac\s*\d", rest):
                t = re.match(r"\\[dt]?frac\s*\d\s*\d", rest) or t
                tok = t.group(0)
            elif tok.startswith("-") and len(tok.replace(" ", "")) == 2 and not tok.endswith("\\"):
                tok, t = "-", re.match(r"-", rest)   # x_-1 is not a bound; refuse below
            body, s = tok, rest[t.end():]
        if m.group(1) == "_":
            lo = body
        else:
            hi = body
    return lo, hi, s


# ---------------------------------------------------------------- finding integrals in running text
_MATH_SEG = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$|\\\[(.+?)\\\]|\\\((.+?)\\\)|"
                       r"\\begin\{(align\*?|equation\*?|gather\*?|eqnarray\*?|multline\*?)\}(.+?)\\end\{\5\}", re.S)
MAX_PIECE = 400  # longer "integrals" are derivations the extractor failed to cut


def _group_end(s: str, i: int) -> int:
    """Index just past the brace group that starts at s[i] == '{' (or len(s) if it never closes)."""
    depth = 0
    while i < len(s):
        if s[i] == "\\":
            i += 2
            continue
        depth += (s[i] == "{") - (s[i] == "}")
        i += 1
        if depth == 0:
            return i
    return len(s)


def one_integral(s: str, start: int) -> str | None:
    """The single integral whose \\int is at s[start], through its differential. "" when another integral sits inside it,
    None when it has no differential."""
    ends = {a + start + 4: b + start + 4 for a, b, _ in differentials(s[start + 4:])}
    i, depth = start + 4, 0
    while i < len(s):
        c = s[i]
        m = re.compile(r"\\[dtc]?frac\s*").match(s, i)
        if m and s[m.end():m.end() + 1] == "{":
            end = _group_end(s, m.end())
            if any(m.end() < d < end for d in ends):   # \\int \\frac{dx}{1+x^2}
                if "\\int" in s[m.end():end]:
                    return ""
                while end < len(s) and s[end].isspace():
                    end += 1
                return s[start:_group_end(s, end) if s[end:end + 1] == "{" else min(end + 1, len(s))]
        if re.compile(r"\\(?:i*int|oint)(?![a-z])").match(s, i):
            return ""   # an inner integral comes before this one's differential: nested or multiple
        if depth == 0 and i in ends:
            return s[start:ends[i]]
        if c == "\\":
            i += 2 if i + 1 < len(s) and not s[i + 1].isalpha() else 1
            continue
        depth += (c == "{") - (c == "}")
        if depth < 0:
            return None
        i += 1
    return None


def pieces(seg: str) -> list[str]:
    """Every single integral in one formula, each cut at its own differential."""
    out, nested = [], False
    for k in re.finditer(r"\\int(?![a-z])", seg):
        piece = one_integral(seg, k.start())
        inner, nested = nested, piece == ""
        if inner:   # the inside of a double or nested integral is not a problem by itself
            continue
        if piece and len(piece) <= MAX_PIECE and re.search(r"[0-9a-zA-Z]", piece[4:]):
            piece = " ".join(piece.replace("&", " ").replace("\\\\", " ").split())
            # an integral of an unnamed function (∫ f(x) dx) is a theorem, not a problem
            if not re.search(r"(?<![a-zA-Z\\])[fghuvFGH]\s*(?:\\left)?\s*\(|f'", piece):
                out.append(piece)
    return list(dict.fromkeys(out))


def integrals_in(text: str) -> list[str]:
    """Every single integral typeset in a text."""
    out = []
    for m in _MATH_SEG.finditer(text):
        out += pieces(next(g for g in (m.group(1), m.group(2), m.group(3), m.group(4), m.group(6)) if g is not None))
    return list(dict.fromkeys(out))


# ---------------------------------------------------------------- one integral
def parse_integral(text: str) -> Integral:
    """The one integral that starts the text. Raises TexError on anything unclear."""
    text = re.sub(r"\\\\|&", " ", text).strip().rstrip(".,;")
    m = re.match(r"\\int(?![a-z])", text)
    if not m or len(re.findall(r"\\i*int(?![a-z])", text)) != 1:
        raise TexError("not a single integral")
    lo, hi, body = split_bounds(text[m.end():])
    found = differentials(body)
    if not found:
        raise TexError("no differential")
    start, end, name = found[-1]
    rest = body[end:]
    inside = body[:start].count("{") - body[:start].count("}")
    if inside == 0 and clean(rest).strip() and not clean(rest).strip().startswith(("\\frac", "{", "(", "\\")):
        raise TexError(f"text after the differential: {rest[:20]!r}")
    body = body[:start] + " " + rest
    body = re.sub(r"\{\s*\}", "{1}", body)      # \frac{dx}{...} -> \frac{1}{...}
    f = parse_expr(body, name) if body.strip() else sp.Integer(1)
    x = sp.Symbol("x", real=True)
    if (lo is None) != (hi is None):
        if lo and re.sub(r"\s", "", lo) in (r"\mathbb{R}", r"\mathbbR", r"\BbbR", r"\R"):
            return Integral(f, x, -sp.oo, sp.oo)
        raise TexError("one bound only")
    if lo is None:
        return Integral(f, x, None, None)
    a, b = (parse_expr(re.sub(rf"^\s*\\?{name}\s*=", "", z), None if name == "x" else "\0") for z in (lo, hi))
    if x in a.free_symbols | b.free_symbols or sp.Symbol(name, positive=True) in a.free_symbols | b.free_symbols:
        raise TexError("the variable appears in a bound")
    return Integral(f, x, a, b)
