"""Shared helpers for Margin's math generators. Every answer is computed, never typed."""
import random, math
from fractions import Fraction as F

class Retry(Exception):
    pass

_slot = [0]
def next_slot():
    s = _slot[0] % 4; _slot[0] += 1; return s

def num(x):
    """LaTeX for an int, Fraction or float."""
    if isinstance(x, F):
        if x.denominator == 1: x = x.numerator
        else:
            s = "-" if x < 0 else ""
            return f"{s}\\frac{{{abs(x.numerator)}}}{{{x.denominator}}}"
    if isinstance(x, float):
        if abs(x - round(x)) < 1e-9: x = int(round(x))
        else: return f"{x:g}"
    return f"{x:,}".replace(",", "{,}") if abs(x) >= 10000 else str(x)

def plain(x):
    """Plain text number (for choices that are not math-mode)."""
    if isinstance(x, F):
        if x.denominator == 1: return str(x.numerator)
        return f"{x.numerator}/{x.denominator}"
    if isinstance(x, float):
        if abs(x - round(x)) < 1e-9: return str(int(round(x)))
        return f"{x:g}"
    return f"{x:,}"

def term(c, v, first=False):
    """One term of a polynomial: coefficient c on variable string v ('' for constant)."""
    if c == 0: return ""
    neg = c < 0; a = abs(c)
    if v and a == 1: body = v
    else: body = (num(a) if not isinstance(a, F) or a.denominator == 1 else num(a)) + v
    if first: return ("-" if neg else "") + body
    return (" - " if neg else " + ") + body

def poly(coefs, var="x"):
    """coefs from highest degree down, e.g. [2,-3,5] -> 2x^2 - 3x + 5."""
    n = len(coefs) - 1; out = ""
    for i, c in enumerate(coefs):
        d = n - i
        v = "" if d == 0 else (var if d == 1 else f"{var}^{{{d}}}")
        t = term(c, v, first=(out == ""))
        out += t
    return out or "0"

def lin(a, b, var="x"): return poly([a, b], var)

def accept(val):
    """SAT grid-in accepted strings for a numeric answer."""
    v = F(val).limit_denominator(10000) if not isinstance(val, F) else val
    out = []
    if v.denominator == 1:
        return [str(v.numerator)]
    out.append(f"{v.numerator}/{v.denominator}")
    d = v.denominator
    while d % 2 == 0: d //= 2
    while d % 5 == 0: d //= 5
    fl = v.numerator / v.denominator
    if d == 1:  # terminating
        s = f"{fl:.6f}".rstrip("0").rstrip(".")
        out.append(s)
    else:
        room = 5 if fl >= 0 else 6
        for nd in range(1, 5):
            for fn in (lambda x, k: math.floor(x * 10**k) / 10**k if x >= 0 else math.ceil(x * 10**k) / 10**k,
                       lambda x, k: round(x, k)):
                s = f"{fn(fl, nd):.{nd}f}"
                s2 = s.replace("0.", ".", 1) if s.startswith(("0.", "-0.")) else s
                if len(s2) <= room and s not in out: out.append(s)
        # keep only the longest (most precise) truncation/rounding forms that fit
        dec = [s for s in out[1:]]
        best = max(len(s.replace("0.", ".", 1)) for s in dec)
        out = out[:1] + [s for s in dec if len(s.replace("0.", ".", 1)) == best]
    return out

def mc(correct, wrongs, fmt=lambda x: f"${num(x)}$"):
    """Place the correct choice in the next balanced slot. Returns (choices, letter)."""
    cs = [fmt(correct)] + [fmt(w) for w in wrongs[:3]]
    if len(set(cs)) != 4 or len(wrongs) < 3: raise Retry()
    wrong = cs[1:]
    slot = next_slot()
    choices = wrong[:slot] + [cs[0]] + wrong[slot:]
    return choices, "ABCD"[slot]

def item(skill, sub, tier, traps, stem, explain, correct=None, wrongs=None, fmt=None, grid=None):
    it = {"skill": skill, "sub": sub, "tier": tier, "traps": traps, "stem": stem, "explain": explain}
    if grid is not None:
        it["answer"] = accept(grid)[0]; it["accept"] = accept(grid)
    else:
        ch, ans = mc(correct, wrongs, fmt) if fmt else mc(correct, wrongs)
        it["choices"] = ch; it["answer"] = ans
    return it

def table(caption, head, rows):
    h = "".join(f'<th scope="col">{x}</th>' for x in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tablewrap"><table class="data"><caption>{caption}</caption><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

NAMES = ["Ava", "Mateo", "Priya", "Jonah", "Leila", "Kenji", "Sofia", "Omar", "Grace", "Diego", "Nia", "Tomas", "Hana", "Malik", "Elena", "Ravi", "Zoe", "Andre", "Mei", "Luca"]

def pick(rng, xs): return xs[rng.randrange(len(xs))]

def pn(x):
    """Number in parentheses only if negative (for substitutions)."""
    return f"({num(x)})" if x < 0 else num(x)

def plus(x):
    """' + 3' or ' - 3' for appending a signed constant."""
    return f" + {num(x)}" if x >= 0 else f" - {num(-x)}"
