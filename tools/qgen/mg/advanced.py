from core import *

EE = "Equivalent expressions"
NE = "Nonlinear equations in one variable and systems of equations in two variables"
NF = "Nonlinear functions"

def sq(c):  # coefficient display for quadratic pieces
    return poly(c)

# ---------- equivalent expressions ----------
def ee_expand_coef(r):
    a, b, c, d = r.choice([2, 3, 4, 5, -2, -3]), r.randint(-9, 9), r.choice([2, 3, 4, -1, -2, 5]), r.randint(-9, 9)
    if b == 0 or d == 0: raise Retry()
    A, B, C = a * c, a * d + b * c, b * d
    ask = r.choice(["x", "const"])
    stem = f"The expression $({lin(a, b)})({lin(c, d)})$ is equivalent to $ax^2 + bx + c$, where $a$, $b$, and $c$ are constants. What is the value of $b$?"
    ex = f"Expand: ${a*c}x^2 + {a*d}x + {b*c}x + {b*d}$. Combine the $x$-terms: $b = {a*d} + {pn(b*c)} = {B}$."
    if B == 0: raise Retry()
    return item(EE, "Middle coefficient of a product", 2, ["sign"], stem, ex, grid=B)

def ee_diff_squares(r):
    a, b = r.randint(2, 7), r.randint(1, 9)
    # (ax+b)^2 - (ax-b)^2 = 4ab x
    stem = f"Which expression is equivalent to $({lin(a, b)})^2 - ({lin(a, -b)})^2$?"
    right = 4 * a * b
    ex = f"Use $p^2 - q^2 = (p - q)(p + q)$ with $p = {lin(a,b)}$ and $q = {lin(a,-b)}$: $(p - q) = {2*b}$ and $(p + q) = {2*a}x$, so the result is ${right}x$. The squared terms cancel."
    return item(EE, "Difference of two squared binomials", 3, ["concept"], stem, ex, correct=right,
                wrongs=[2 * a * b, F(2 * b * b), 2 * a * a], fmt=lambda v: f"${num(v)}x$" if isinstance(v, int) else f"${2*a*a}x^2 + {num(v)}$")

def ee_exponent(r):
    p, q, k = r.randint(2, 7), r.randint(2, 6), r.choice([2, 3, F(1, 2), F(1, 3), F(3, 2)])
    n = (p + q) * k  # (x^p * x^q)^k = x^n
    if F(n).denominator > 3: raise Retry()
    root = r.choice([None, 2, 3])
    if root:
        n2 = F(p * (k if isinstance(k, int) else 1), root)
        stem = f"For $x > 0$, the expression $\\sqrt[{root}]{{x^{{{p}}}}} \\cdot x^{{{q}}}$ is equivalent to $x^n$. What is the value of $n$?" if root == 3 else f"For $x > 0$, the expression $\\sqrt{{x^{{{p}}}}} \\cdot x^{{{q}}}$ is equivalent to $x^n$. What is the value of $n$?"
        val = F(p, root) + q
        ex = f"$\\sqrt[{root}]{{x^{{{p}}}}} = x^{{{num(F(p, root))}}}$. Multiplying powers adds exponents: $n = {num(F(p, root))} + {q} = {num(val)}$." if root == 3 else f"$\\sqrt{{x^{{{p}}}}} = x^{{{num(F(p, 2))}}}$. Multiplying powers adds exponents: $n = {num(F(p, 2))} + {q} = {num(val)}$."
        return item(EE, "Radical to rational exponent", 3, ["concept"], stem, ex, grid=val)
    stem = f"For $x > 0$, $(x^{{{p}}} \\cdot x^{{{q}}})^{{{num(k)}}} = x^n$. What is the value of $n$?"
    ex = f"Inside: $x^{{{p}}} \\cdot x^{{{q}}} = x^{{{p+q}}}$. A power of a power multiplies: $n = {p+q} \\cdot {num(k)} = {num(n)}$."
    return item(EE, "Power of a product of powers", 2, ["concept"], stem, ex, grid=n)

def ee_identity(r):
    p, q, s = r.choice([2, 3, 4, 5]), r.randint(-8, 8), r.randint(-8, 8)
    rr = r.choice([1, 2, 3])
    if q == 0 or s == 0: raise Retry()
    a, b, c = p * rr, p * s + q * rr, q * s
    if b == 0: raise Retry()
    stem = f"The equation $({lin(p, q)})(" + (f"{rr if rr!=1 else ''}x + k" ) + f") = {poly([a, b, c])}$ is true for all values of $x$, where $k$ is a constant. What is the value of $k$?"
    ex = f"The constant terms must match: ${q}k = {c}$, so $k = {s}$. Check the $x$-term: ${p}k + {q*rr} = {p*s} + {pn(q*rr)} = {b}$. ✓"
    return item(EE, "Matching coefficients in an identity", 3, ["setup"], stem, ex, grid=s)

def ee_remainder(r):
    c = [r.choice([1, 2, 3, -1, -2]), r.randint(-6, 6), r.randint(-9, 9), r.randint(-12, 12)]
    a = r.choice([-3, -2, -1, 1, 2, 3])
    P = lambda x: c[0] * x**3 + c[1] * x**2 + c[2] * x + c[3]
    rem = P(a)
    stem = f"What is the remainder when $p(x) = {poly(c)}$ is divided by $x {'-' if a>0 else '+'} {abs(a)}$?"
    ex = f"By the remainder theorem, the remainder is $p({a}) = {c[0]}{pn(a)}^3 + {pn(c[1])}{pn(a)}^2 + {pn(c[2])}{pn(a)} + {pn(c[3])} = {rem}$. No long division needed."
    return item(EE, "Remainder theorem", 3, ["sign"], stem, ex, grid=rem)

def ee_rational_sum(r):
    a, b = r.sample([1, 2, 3, 4, 5, -1, -2, -3], 2)
    stem = f"Which expression is equivalent to $\\dfrac{{1}}{{x {'+' if a>0 else '-'} {abs(a)}}} + \\dfrac{{1}}{{x {'+' if b>0 else '-'} {abs(b)}}}$ for $x > 5$?"
    num_ = poly([2, a + b]); den = poly([1, a + b, a * b])
    right = f"$\\dfrac{{{num_}}}{{{den}}}$"
    w1 = f"$\\dfrac{{2}}{{{poly([2, a + b])}}}$"
    w2 = f"$\\dfrac{{2}}{{{den}}}$"
    w3 = f"$\\dfrac{{{poly([2, a + b])}}}{{{poly([1, 0, a * b])}}}$"
    ex = f"Use the common denominator $(x{plus(a)})(x{plus(b)}) = {den}$. The numerators become $(x{plus(b)}) + (x{plus(a)}) = {num_}$."
    return item(EE, "Adding rational expressions", 3, ["partial"], stem, ex, correct=right, wrongs=[w1, w2, w3], fmt=lambda s: s)

def ee_factor_match(r):
    a, b = r.choice([2, 3, 4, 5]), r.randint(1, 9)
    k = r.choice([2, 3, 4, 5, 6])
    # k a^2 x^2 - k b^2 = k(ax-b)(ax+b)
    expr = poly([k * a * a, 0, -k * b * b])
    right = f"${k}({lin(a, -b)})({lin(a, b)})$"
    wr = [f"${k}({lin(a, -b)})^2$", f"$({lin(k*a, -b)})({lin(a, b)})$", f"${k}({lin(a, -k*b)})({lin(a, k*b)})$"]
    stem = f"Which expression is equivalent to ${expr}$?"
    ex = f"Factor out ${k}$: ${k}({poly([a*a, 0, -b*b])})$. The quantity in parentheses is a difference of squares, $({a if a!=1 else ''}x)^2 - {b}^2 = ({lin(a,-b)})({lin(a,b)})$."
    return item(EE, "Factor out a constant, then a difference of squares", 2, ["partial"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def ee_exp_equiv(r):
    base = r.choice([F(11, 10), F(6, 5), F(5, 4), F(13, 10), F(21, 20)])
    k = r.choice([2, 4, 12])
    unit = {2: "half-year", 4: "quarter", 12: "month"}[k]
    stem = f"The expression $P({float(base):g})^{{t}}$ gives the value of an investment after $t$ years. Which expression gives the value of the investment after $t$ years if the growth is written as a rate per {unit}?"
    right = f"$P\\left(({float(base):g})^{{\\frac{{1}}{{{k}}}}}\\right)^{{{k}t}}$"
    wr = [f"$P\\left({float(1 + (base - 1) / k):g}\\right)^{{{k}t}}$", f"$P({float(base):g})^{{\\frac{{t}}{{{k}}}}}$", f"$P\\left(({float(base):g})^{{{k}}}\\right)^{{t}}$"]
    ex = f"The new expression must equal $P({float(base):g})^t$ for every $t$. $\\left(({float(base):g})^{{1/{k}}}\\right)^{{{k}t}} = ({float(base):g})^{{t}}$ ✓. Dividing the yearly rate by ${k}$ (the tempting choice) gives the wrong value, because growth compounds."
    return item(EE, "Rewriting an exponential for a different period", 4, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

# ---------- nonlinear equations ----------
def ne_sum_solutions(r):
    a = r.choice([1, 2, 3, -1, 2])
    r1, r2 = r.sample(range(-9, 10), 2)
    b, c = -a * (r1 + r2), a * r1 * r2
    ask = r.choice(["sum", "product", "diff"])
    eq = f"{poly([a, b, c])} = 0"
    if ask == "sum":
        val = r1 + r2; stem = f"What is the sum of the solutions to ${eq}$?"
        ex = f"For $ax^2 + bx + c = 0$ the solutions add to $-\\dfrac{{b}}{{a}} = -\\dfrac{{{b}}}{{{a}}} = {val}$. (They are ${r1}$ and ${r2}$.)"
    elif ask == "product":
        val = r1 * r2; stem = f"What is the product of the solutions to ${eq}$?"
        ex = f"The product of the solutions is $\\dfrac{{c}}{{a}} = \\dfrac{{{c}}}{{{a}}} = {val}$. (They are ${r1}$ and ${r2}$.)"
    else:
        val = abs(r1 - r2); stem = f"The solutions to ${eq}$ are $p$ and $q$. What is the value of $|p - q|$?"
        ex = f"Factor: ${a if a!=1 else ''}(x - {pn(r1)})(x - {pn(r2)}) = 0$, so the solutions are ${r1}$ and ${r2}$, and $|p - q| = {val}$."
    return item(NE, "Sum, product, or gap between the solutions", 2 if ask != "diff" else 3, ["sign"], stem, ex, grid=val)

def ne_one_solution(r):
    a = r.choice([1, 2, 3, 4, 9])
    b = r.choice([4, 6, 8, 10, 12, 16, 20, 24])
    # a x^2 + b x + k = 0 has exactly one solution -> k = b^2/(4a)
    k = F(b * b, 4 * a)
    stem = f"In the equation ${poly([a, b, 0])} + k = 0$, $k$ is a constant. If the equation has exactly one real solution, what is the value of $k$?"
    ex = f"Exactly one solution means the discriminant is $0$: $b^2 - 4ac = {b}^2 - 4({a})k = 0$, so ${b*b} = {4*a}k$ and $k = {num(k)}$."
    return item(NE, "Discriminant equal to zero", 3, ["concept"], stem, ex, grid=k)

def ne_no_real(r):
    a, b = r.choice([1, 2, 3]), r.choice([2, 4, 6, 8, 10])
    lim = F(b * b, 4 * a)
    # values of c for no real solutions: c > lim
    cands = [int(lim) + d for d in (1, 2, 3)]
    good = r.choice(cands); bad = [int(lim) - 1 if lim.denominator == 1 else int(lim), int(lim) - 3, -int(lim)]
    if lim.denominator == 1: bad[0] = int(lim)
    stem = f"For which of the following values of $c$ does ${poly([a, b, 0])} + c = 0$ have no real solutions?"
    ex = f"No real solutions means $b^2 - 4ac < 0$: ${b*b} - {4*a}c < 0$, so $c > {num(lim)}$. Only ${good}$ is greater than ${num(lim)}$. At $c = {num(lim)}$ there is exactly one solution."
    return item(NE, "Discriminant less than zero", 3, ["sign"], stem, ex, correct=good, wrongs=bad)

def ne_radical(r):
    # sqrt(x + a) = x - b, pick solution s with s-b>=0 and extraneous other root
    s = r.randint(3, 12); b = r.randint(1, s - 1)
    a = (s - b) ** 2 - s
    # squared: x + a = x^2 - 2bx + b^2 -> x^2 - (2b+1)x + (b^2 - a) = 0 ; roots s and t
    t = (2 * b + 1) - s
    if t == s or t - b >= 0 or a == 0: raise Retry()  # t must be extraneous
    stem = f"What is the solution to the equation $\\sqrt{{x {'+' if a>0 else '-'} {abs(a)}}} = x - {b}$?"
    ex = f"Square both sides: $x{plus(a)} = x^2 - {2*b}x + {b*b}$, so $x^2 - {2*b+1}x + {b*b - a} = 0$, which factors as $(x - {s})(x - {pn(t)}) = 0$. Check each: $x = {t}$ makes the right side ${t - b}$, which is negative, so it is extraneous. The only solution is ${s}$."
    return item(NE, "Radical equation with an extraneous root", 4, ["extraneous"], stem, ex, grid=s)

def ne_rational(r):
    a, b = r.choice([2, 3, 4, 5]), r.choice([3, 4, 6, 7])
    p, q = r.randint(1, 8), r.randint(1, 8)
    # a/(x - p) = b/(x + q) -> a(x+q) = b(x-p) -> (a-b)x = -bp - aq
    if a == b: raise Retry()
    x = F(-b * p - a * q, a - b)
    if x.denominator != 1 or x in (p, -q): raise Retry()
    stem = f"What value of $x$ satisfies $\\dfrac{{{a}}}{{x - {p}}} = \\dfrac{{{b}}}{{x + {q}}}$?"
    ex = f"Cross-multiply: ${a}(x + {q}) = {b}(x - {p})$, so ${a}x + {a*q} = {b}x - {b*p}$ and ${a-b}x = {-b*p - a*q}$, giving $x = {num(x)}$. It doesn't make either denominator zero."
    return item(NE, "Rational equation by cross-multiplying", 3, ["sign"], stem, ex, grid=x)

def ne_abs_sum(r):
    a, b, c = r.choice([2, 3, 4, 5]), r.randint(-12, 12), r.randint(3, 20)
    s1, s2 = F(b + c, a), F(b - c, a)
    stem = f"What is the sum of the solutions to $|{lin(a, -b)}| = {c}$?"
    ex = f"Split into ${lin(a, -b)} = {c}$ and ${lin(a, -b)} = -{c}$, giving $x = {num(s1)}$ and $x = {num(s2)}$. Their sum is ${num(s1 + s2)}$."
    if b == 0: raise Retry()
    return item(NE, "Both branches of an absolute value equation", 3, ["half"], stem, ex, grid=s1 + s2)

def ne_line_parabola(r):
    r1, r2 = r.sample(range(-6, 8), 2)
    m, d = r.randint(-4, 5), r.randint(-8, 8)
    # y = x^2 + bx + c, y = mx + d intersect where x^2 + (b-m)x + (c-d) = 0 with roots r1, r2
    b = m - (r1 + r2); c = d + r1 * r2
    ask = r.choice(["ysum", "x"])
    if ask == "x":
        big = max(r1, r2)
        stem = f"$y = {poly([1, b, c])}$<br>$y = {lin(m, d)}$<br><br>The graphs of the equations above intersect at two points. What is the greatest $x$-coordinate of these points?"
        ex = f"Set them equal: ${poly([1, b, c])} = {lin(m, d)}$, so ${poly([1, b - m, c - d])} = 0$, which factors as $(x{plus(-r1)})(x{plus(-r2)}) = 0$. The greater solution is ${big}$."
        return item(NE, "Where a line meets a parabola", 3, ["setup"], stem, ex, grid=big)
    ys = m * r1 + d + m * r2 + d
    stem = f"$y = {poly([1, b, c])}$<br>$y = {lin(m, d)}$<br><br>The graphs intersect at $(x_1, y_1)$ and $(x_2, y_2)$. What is the value of $y_1 + y_2$?"
    ex = f"Setting them equal gives ${poly([1, b - m, c - d])} = 0$, with solutions $x = {r1}$ and $x = {r2}$. Use the line: $y_1 + y_2 = ({m*r1 + d}) + ({m*r2 + d}) = {ys}$."
    return item(NE, "Sum of y-coordinates where a line meets a parabola", 4, ["wrong-goal"], stem, ex, grid=ys)

def ne_xy_sum_sq(r):
    x, y = r.randint(-5, 9), r.randint(-5, 9)
    s, p = x + y, x * y
    stem = f"If $x + y = {s}$ and $xy = {p}$, what is the value of $x^2 + y^2$?"
    ex = f"$(x + y)^2 = x^2 + 2xy + y^2$, so $x^2 + y^2 = (x + y)^2 - 2xy = {s}^2 - 2({p}) = {s*s - 2*p}$."
    return item(NE, "x² + y² from a sum and a product", 4, ["concept"], stem, ex, grid=s * s - 2 * p)

def ne_system_count(r):
    k = r.randint(-6, 10); h = r.randint(-4, 4)
    # y = (x - h)^2 + k  vs  y = c : count intersections
    c = k + r.choice([-3, -1, 0, 2, 5])
    n = 2 if c > k else (1 if c == k else 0)
    stem = f"How many points of intersection do the graphs of $y = (x {'-' if h>=0 else '+'} {abs(h)})^2 {'+' if k>=0 else '-'} {abs(k)}$ and $y = {c}$ have in the $xy$-plane?"
    ex = f"The parabola opens up with vertex $({h}, {k})$, so its lowest $y$-value is ${k}$. The horizontal line $y = {c}$ is {'above' if c>k else ('at' if c==k else 'below')} the vertex, so there {'are 2 points' if n==2 else ('is exactly 1 point' if n==1 else 'are 0 points')}."
    return item(NE, "Counting intersections from the vertex", 3, ["concept"], stem, ex, correct=n, wrongs=[x for x in (0, 1, 2, 4) if x != n])

# ---------- nonlinear functions ----------
def nf_exp_growth(r):
    P = r.choice([200, 500, 800, 1200, 2500, 4000]); g = r.choice([3, 4, 5, 6, 8, 12, 15]); t = r.randint(2, 6)
    val = P * (1 + F(g, 100)) ** t
    stem = f"A town's population was ${num(P)}$ in 2020 and has grown by ${g}\\%$ each year since. Which expression gives the population $t$ years after 2020?"
    right = f"${num(P)}({float(1 + g / 100):g})^t$"
    wr = [f"${num(P)}({float(g / 100):g})^t$", f"${num(P)}(1 + {g}t)$", f"${num(P)}({float(1 + g / 100):g})t$"]
    ex = f"Growing by ${g}\\%$ multiplies the population by $1 + {float(g/100):g} = {float(1 + g/100):g}$ each year, so after $t$ years it is ${num(P)}({float(1 + g/100):g})^t$."
    return item(NF, "Writing an exponential growth model", 2, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def nf_exp_from_points(r):
    a = r.choice([2, 3, 4, 5, 6, 8, 10]); b = r.choice([2, 3, F(1, 2), F(3, 2), 4])
    x2 = r.choice([2, 3]); x3 = x2 + r.choice([1, 2])
    f = lambda x: a * F(b) ** x
    if f(x3).denominator != 1 or f(x2).denominator != 1: raise Retry()
    stem = f"For the function $f(x) = ab^x$, where $a$ and $b$ are positive constants, $f(0) = {a}$ and $f({x2}) = {num(f(x2))}$. What is the value of $f({x3})$?"
    ex = f"$f(0) = a = {a}$. Then ${a}b^{{{x2}}} = {num(f(x2))}$, so $b^{{{x2}}} = {num(F(b) ** x2)}$ and $b = {num(F(b))}$. So $f({x3}) = {a}({num(F(b))})^{{{x3}}} = {num(f(x3))}$."
    return item(NF, "Find the base, then evaluate", 3, ["setup"], stem, ex, grid=f(x3))

def nf_half_life(r):
    m0 = r.choice([80, 96, 120, 160, 200, 240, 320]); h = r.choice([3, 4, 5, 6, 8, 10, 12]); n = r.randint(2, 4)
    t = h * n; val = F(m0, 2 ** n)
    stem = f"A sample of a radioactive substance has a mass of ${m0}$ grams. The substance has a half-life of ${h}$ hours. What will the mass of the sample be, in grams, after ${t}$ hours?"
    ex = f"${t}$ hours is ${n}$ half-lives, so the mass is ${m0} \\cdot \\left(\\tfrac12\\right)^{{{n}}} = {num(val)}$ grams."
    return item(NF, "Counting half-lives", 2, ["concept"], stem, ex, correct=val, wrongs=[F(m0, 2 * n), m0 - val if m0 - val != val else val * 3, F(m0, 2 ** (n + 1))])

def nf_period_rate(r):
    mult, yrs = r.choice([(m_, y_) for m_ in (2, 3, 4) for y_ in (4, 5, 6, 7, 8, 9, 10, 12, 15)])
    rate = (mult ** (1 / yrs) - 1) * 100
    right = round(rate, 1)
    wr = [round(100 * (mult - 1) / yrs, 1), round(100 * mult / yrs, 1), round(100 / yrs, 1)]
    word = {2: "doubles", 3: "triples", 4: "quadruples"}[mult]
    stem = f"An investment {word} in value every ${yrs}$ years. Which of the following is closest to the percent increase in its value each year?"
    ex = f"If the yearly growth factor is $g$, then $g^{{{yrs}}} = {mult}$, so $g = {mult}^{{1/{yrs}}} \\approx {mult ** (1/yrs):.4f}$, an increase of about ${right}\\%$ per year. Dividing ${100*(mult-1)}\\%$ by ${yrs}$ ignores compounding."
    return item(NF, "Yearly rate from a doubling or tripling time", 4, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda v: f"${v:g}\\%$")

def nf_meaning_base(r):
    a = r.choice([1200, 3000, 450, 800, 25000]); b = r.choice([0.85, 0.9, 0.92, 0.75, 0.96, 1.04, 1.08, 1.15])
    thing = r.choice([("the value, in dollars, of a used car", "years after purchase"), ("the number of bacteria in a culture", "hours after observation began"), ("the number of subscribers to a newsletter", "months after launch")])
    pct = round(abs(b - 1) * 100)
    up = b > 1
    stem = f"The function $f(t) = {num(a)}({b:g})^t$ models {thing[0]} $t$ {thing[1]}. Which statement best describes the meaning of ${b:g}$ in this model?"
    right = f"Each one-unit increase in $t$ {'increases' if up else 'decreases'} $f(t)$ by ${pct}\\%$."
    wr = [f"Each one-unit increase in $t$ {'increases' if up else 'decreases'} $f(t)$ by ${round(b*100)}\\%$.", f"Each one-unit increase in $t$ {'increases' if up else 'decreases'} $f(t)$ by ${b:g}$.", f"The initial value of $f(t)$ is ${b:g}$."]
    ex = f"Multiplying by ${b:g}$ each period keeps ${round(b*100)}\\%$ of the previous value, which is a {'gain' if up else 'loss'} of ${pct}\\%$ per one-unit increase in $t$. The initial value is ${num(a)}$."
    return item(NF, "Meaning of the base in an exponential model", 3, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def nf_vertex_from_factored(r):
    a = r.choice([1, 2, 3, -1, -2]); p, q = r.sample(range(-8, 11), 2)
    if (p + q) % 2: raise Retry()
    h = F(p + q, 2); k = a * (h - p) * (h - q)
    ask = r.choice(["k", "h"])
    fx = f"f(x) = {'' if a == 1 else ('-' if a == -1 else a)}(x{plus(-p)})(x{plus(-q)})".replace("- (-", "+ (").replace("(x - (", "(x + (")
    fx = f"f(x) = {'' if a == 1 else ('-' if a == -1 else a)}(x{plus(-p)})(x{plus(-q)})"
    if ask == "h":
        stem = f"The function $f$ is defined by ${fx}$. For what value of $x$ does $f(x)$ reach its {'minimum' if a>0 else 'maximum'}?"
        ex = f"The zeros are ${p}$ and ${q}$, and a parabola's vertex is halfway between its zeros: $x = \\dfrac{{{p} + {pn(q)}}}{{2}} = {num(h)}$."
        return item(NF, "Vertex halfway between the zeros", 2, ["concept"], stem, ex, grid=h)
    stem = f"The function $f$ is defined by ${fx}$. What is the {'minimum' if a>0 else 'maximum'} value of $f(x)$?"
    ex = f"The vertex is halfway between the zeros ${p}$ and ${q}$, at $x = {num(h)}$. Then $f({num(h)}) = {a}({num(h - p)})({num(h - q)}) = {num(k)}$."
    return item(NF, "Extreme value from factored form", 3, ["wrong-goal"], stem, ex, grid=k)

def nf_min_k(r):
    b = r.choice([2, 4, 6, 8, 10, 12]); m = r.randint(-15, 20)
    # x^2 - b x + k has min value m -> k - b^2/4 = m
    k = m + b * b // 4
    stem = f"The function $f(x) = x^2 - {b}x + k$, where $k$ is a constant, has a minimum value of ${m}$. What is the value of $k$?"
    ex = f"Complete the square: $f(x) = (x - {b//2})^2 + k - {b*b//4}$. The minimum value is $k - {b*b//4} = {m}$, so $k = {k}$."
    return item(NF, "Constant from a minimum value", 3, ["setup"], stem, ex, grid=k)

def nf_composition(r):
    a, b = r.choice([2, 3, -2, 4]), r.randint(-6, 6)
    c, d = r.choice([1, 2, -1]), r.randint(-5, 5)
    x0 = r.randint(-3, 4)
    f = lambda x: a * x + b; g = lambda x: c * x * x + d
    order = r.choice(["fg", "gf"])
    if order == "fg":
        val = f(g(x0)); stem = f"If $f(x) = {lin(a, b)}$ and $g(x) = {poly([c, 0, d])}$, what is the value of $f(g({x0}))$?"
        ex = f"Work from the inside: $g({x0}) = {g(x0)}$, then $f({g(x0)}) = {a}{pn(g(x0))}{plus(b)} = {val}$."
    else:
        val = g(f(x0)); stem = f"If $f(x) = {lin(a, b)}$ and $g(x) = {poly([c, 0, d])}$, what is the value of $g(f({x0}))$?"
        ex = f"Work from the inside: $f({x0}) = {f(x0)}$, then $g({f(x0)}) = {'' if c==1 else ('-' if c==-1 else c)}{pn(f(x0))}^2{plus(d)} = {val}$."
    return item(NF, "Composition, inside first", 2, ["setup"], stem, ex, grid=val)

def nf_transform_zero(r):
    p, q = r.sample(range(-6, 8), 2); h = r.choice([-4, -3, -2, 2, 3, 5])
    # f has zeros p, q; g(x) = f(x - h) zeros p+h, q+h
    stem = f"The function $f$ has zeros at $x = {p}$ and $x = {q}$. The function $g$ is defined by $g(x) = f(x {'-' if h>0 else '+'} {abs(h)})$. What is the sum of the zeros of $g$?"
    s = p + q + 2 * h
    ex = f"$g(x) = f(x {'-' if h>0 else '+'} {abs(h)})$ shifts the graph {'right' if h>0 else 'left'} by ${abs(h)}$, so the zeros move to ${p+h}$ and ${q+h}$. Their sum is ${s}$."
    return item(NF, "Horizontal shift moves the zeros", 3, ["sign"], stem, ex, grid=s)

def nf_poly_zeros(r):
    a, b, c = r.sample(range(-6, 7), 3)
    mult = r.choice([2, 3])
    stem = f"How many distinct real zeros does $p(x) = (x{plus(-a)})^{{{mult}}}(x{plus(-b)})(x^2{plus(-c*c) if c!=0 else ''})$ have?" if c != 0 else None
    if stem is None or abs(c) in (abs(a), abs(b)) or a == b: raise Retry()
    n = len({a, b, c, -c})
    ex = f"The zeros are $x = {a}$ (repeated), $x = {b}$, and $x = \\pm {abs(c)}$ from $x^2 - {c*c} = 0$. Repeated zeros count once, so there are ${n}$ distinct zeros."
    return item(NF, "Distinct zeros of a factored polynomial", 3, ["partial"], stem, ex, grid=n)

def nf_quad_through_vertex(r):
    h, k = r.randint(-5, 5), r.randint(-9, 9)
    a = r.choice([F(1, 2), 2, 3, -1, -2, F(-1, 2), F(3, 2)])
    x1 = h + r.choice([-4, -2, 2, 3, 4])
    y1 = a * (x1 - h) ** 2 + k
    if y1.denominator != 1: raise Retry()
    stem = f"A parabola in the $xy$-plane has its vertex at $({h}, {k})$ and passes through the point $({x1}, {num(y1)})$. If the equation of the parabola is written as $y = a(x - h)^2 + k$, what is the value of $a$?"
    ex = f"Use the vertex: $y = a(x{plus(-h)})^2{plus(k)}$. Substitute the point: ${num(y1)} = a({x1 - h})^2{plus(k)}$, so ${num(y1 - k)} = {(x1-h)**2}a$ and $a = {num(a)}$."
    return item(NF, "Leading coefficient from vertex and one point", 3, ["setup"], stem, ex, grid=a)

def nf_table_exp(r):
    a = r.choice([3, 5, 6, 10, 12, 15]); b = r.choice([2, 3, 4])
    xs = [0, 1, 2, 3]
    rows = [[str(x), str(a * b ** x)] for x in xs]
    stem = f"The table shows values of the exponential function $f$. Which equation defines $f$?"
    right = f"$f(x) = {a}({b})^x$"
    wr = [f"$f(x) = {b}({a})^x$", f"$f(x) = {a*(b-1)}x + {a}$", f"$f(x) = {a}x^{{{b}}}$"]
    ex = f"$f(0) = {a}$ gives the starting value, and each step multiplies by $\\dfrac{{{a*b}}}{{{a}}} = {b}$. So $f(x) = {a}({b})^x$. A line can't fit because the differences grow."
    it = item(NF, "Exponential function from a table", 2, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)
    it["figure"] = table("", ["$x$", "$f(x)$"], rows)
    return it

def nf_compare_growth(r):
    a, m = r.choice([100, 50, 200, 80, 120, 60]), r.choice([40, 50, 60, 75, 90, 30])
    b = r.choice([1.5, 1.2, 1.25, 2, 1.1])
    # linear L(t) = a + m t ; exponential E(t)= a * b^t ; first integer t where E > L
    t = next(t for t in range(1, 40) if a * b ** t > a + m * t)
    if t < 3: raise Retry()
    stem = f"Account L starts with ${a}$ dollars and gains ${m}$ dollars each year. Account E starts with ${a}$ dollars and is multiplied by ${b:g}$ each year. After how many whole years does account E first hold more money than account L?"
    ex = f"Compare year by year: " + ", ".join(f"year {k}: L $= {a + m*k}$, E $= {a * b**k:g}$" for k in range(max(1, t - 1), t + 1)) + f". E first passes L after ${t}$ years."
    return item(NF, "When exponential overtakes linear", 3, ["concept"], stem, ex, grid=t)

TEMPLATES = [
    (ee_expand_coef, 14), (ee_diff_squares, 10), (ee_exponent, 14), (ee_identity, 12), (ee_remainder, 14), (ee_rational_sum, 10), (ee_factor_match, 10), (ee_exp_equiv, 8),
    (ne_sum_solutions, 18), (ne_one_solution, 12), (ne_no_real, 12), (ne_radical, 12), (ne_rational, 14), (ne_abs_sum, 14), (ne_line_parabola, 18), (ne_xy_sum_sq, 12), (ne_system_count, 8),
    (nf_exp_growth, 14), (nf_exp_from_points, 16), (nf_half_life, 14), (nf_period_rate, 12), (nf_meaning_base, 14), (nf_vertex_from_factored, 18),
    (nf_min_k, 16), (nf_composition, 18), (nf_transform_zero, 16), (nf_poly_zeros, 14), (nf_quad_through_vertex, 16), (nf_table_exp, 12), (nf_compare_growth, 12),
]
