from core import *

S1 = "Linear equations in one variable"
S2 = "Linear functions"
S3 = "Linear equations in two variables"
S4 = "Systems of two linear equations in two variables"
S5 = "Linear inequalities in one or two variables"

# ---------- linear equations in one variable ----------
def le_no_solution(r):
    a, b, c = r.randint(2, 7), r.randint(2, 9), r.randint(2, 6)
    d = r.randint(1, 15)
    # a(x + b) + c x = k x + d  -> no solution when k = a + c and a*b != d
    if a * b == d: raise Retry()
    k = a + c
    stem = f"In the equation ${a}(x + {b}) + {c}x = kx + {d}$, $k$ is a constant. If the equation has no solution, what is the value of $k$?"
    ex = f"Distribute: ${a}x + {a*b} + {c}x = kx + {d}$, so ${a+c}x + {a*b} = kx + {d}$. A linear equation has no solution when the $x$-terms match but the constants don't. That happens when $k = {k}$, because ${a*b} \\ne {d}$."
    return item(S1, "No solution: match the slopes, not the constants", 3, ["partial"], stem, ex, grid=k)

def le_infinite_two(r):
    a, b, c = r.randint(2, 6), r.randint(2, 8), r.randint(2, 5)
    # a(bx - c) = p x + q has infinitely many solutions -> p = ab, q = -ac ; ask p + q
    p, q = a * b, -a * c
    stem = f"In the equation ${a}({b}x - {c}) = px + q$, $p$ and $q$ are constants. If the equation has infinitely many solutions, what is the value of $p + q$?"
    ex = f"Infinitely many solutions means both sides are the same expression. ${a}({b}x - {c}) = {p}x - {a*c}$, so $p = {p}$ and $q = {q}$, and $p + q = {p+q}$."
    return item(S1, "Infinitely many solutions with two constants", 3, ["sign"], stem, ex, grid=p + q)

def le_fraction(r):
    q, s = r.choice([(2, 3), (3, 4), (2, 5), (4, 3), (3, 5), (5, 2)])
    x = r.randint(-6, 14)
    pp, rr = r.randint(1, 9), r.randint(1, 9)
    t = F(x + pp, q) - F(x - rr, s)
    if t.denominator != 1: raise Retry()
    t = int(t)
    stem = f"$\\dfrac{{x + {pp}}}{{{q}}} - \\dfrac{{x - {rr}}}{{{s}}} = {t}$<br><br>What value of $x$ is the solution to the equation above?"
    L = q * s
    ex = f"Multiply both sides by ${L}$: ${s}(x + {pp}) - {q}(x - {rr}) = {L*t}$. That gives ${s-q}x + {s*pp + q*rr} = {L*t}$" + (f", so $x = {x}$." if s != q else ".")
    if s == q: raise Retry()
    return item(S1, "Clearing two fractions (watch the subtracted numerator)", 3, ["sign"], stem, ex, grid=x)

def le_expression_value(r):
    a, b = r.randint(2, 9), r.randint(1, 12)
    k = r.randint(2, 4)
    x = F(r.randint(-5, 12), r.choice([1, 1, 2, 3]))
    c = a * x + b
    if c.denominator != 1: raise Retry()
    c = int(c)
    m = r.randint(1, 15)
    val = k * c - m  # k(ax+b) - m
    stem = f"If ${a}x + {b} = {c}$, what is the value of ${k*a}x + {k*b - m}$?"
    if k * b - m <= 0: raise Retry()
    ex = f"Notice that ${k*a}x + {k*b - m} = {k}({a}x + {b}) - {m}$. Since ${a}x + {b} = {c}$, the value is ${k}({c}) - {m} = {val}$. There is no need to solve for $x$."
    wr = [num(x), k * c, val + 2 * m]
    return item(S1, "Value of a related expression without solving", 2, ["wrong-goal"], stem, ex, correct=val, wrongs=[x, k * c, k * c + m] if x != val else [k * c, k * c + m, val + 1])

def le_plans(r):
    f1, f2 = sorted(r.sample(range(20, 90, 5), 2))
    c1 = r.choice([1.5, 2, 2.5, 3, 4, 6])
    # plan A: f1 + c1*h ; plan B: f2 + c2*h, c2 < c1 so they cross
    c2 = r.choice([x for x in (0.5, 1, 1.25, 1.5, 2) if x < c1])
    h = F(f2 - f1) / F(c1 - c2).limit_denominator()
    if h.denominator != 1 or not 2 <= h <= 80: raise Retry()
    h = int(h)
    n = pick(r, NAMES)
    stem = f"A climbing gym offers two plans. Plan A costs ${num(f1)}$ dollars per month plus ${num(c1)}$ dollars per visit. Plan B costs ${num(f2)}$ dollars per month plus ${num(c2)}$ dollars per visit. For how many visits in a month do the two plans cost the same amount?"
    ex = f"Set the costs equal: ${f1} + {num(c1)}v = {f2} + {num(c2)}v$. Then ${num(c1 - c2)}v = {f2 - f1}$, so $v = {h}$."
    return item(S1, "When two pricing plans cost the same", 2, ["setup"], stem, ex, grid=h)

def le_param_solution(r):
    a, b, c = r.randint(2, 8), r.randint(-9, 9), r.randint(-9, 9)
    x0 = r.choice([2, 3, 4, 5, -2, -3])
    # k x + b = c x + d with solution x0 ; given b, c, d find k
    d = r.randint(-12, 12)
    k = F(c * x0 + d - b, x0)
    if k.denominator != 1 or k == c: raise Retry()
    stem = f"In the equation $kx {('+ ' + str(b)) if b >= 0 else ('- ' + str(-b))} = {lin(c, d)}$, $k$ is a constant. If the solution to the equation is $x = {x0}$, what is the value of $k$?"
    ex = f"Substitute $x = {x0}$: ${x0}k {('+ ' + str(b)) if b >= 0 else ('- ' + str(-b))} = {c*x0 + d}$, so ${x0}k = {c*x0 + d - b}$ and $k = {num(k)}$."
    return item(S1, "Finding a constant from a known solution", 2, ["setup"], stem, ex, grid=k)

# ---------- linear functions ----------
def lf_two_values(r):
    m = F(r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6]), r.choice([1, 1, 2, 3]))
    b = r.randint(-12, 15)
    a1, a2 = r.sample(range(-4, 9), 2)
    c = r.randint(9, 20)
    f = lambda x: m * x + b
    if any(v.denominator != 1 for v in (f(a1), f(a2), f(c))): raise Retry()
    stem = f"For the linear function $f$, $f({a1}) = {num(f(a1))}$ and $f({a2}) = {num(f(a2))}$. What is the value of $f({c})$?"
    ex = f"Slope: $\\dfrac{{{num(f(a2))} - {pn(f(a1))}}}{{{a2} - {pn(a1)}}} = {num(m)}$. Then $f({c}) = f({a1}) + {pn(m)}({c} - {pn(a1)}) = {num(f(c))}$."
    return item(S2, "Extend a line from two values", 2, ["setup"], stem, ex, grid=f(c))

def lf_perp_intercept(r):
    p, q = r.randint(1, 6), r.choice([-5, -4, -3, -2, 2, 3, 4, 5])
    m = F(q, p)
    x1, y1 = r.randint(-6, 8), r.randint(-6, 10)
    mp = -1 / m
    b = y1 - mp * x1
    stem = f"Line $\\ell$ is defined by $y = {num(m)}x + {r.randint(-9, 9)}$. Line $k$ is perpendicular to line $\\ell$ and passes through the point $({x1}, {y1})$. What is the $y$-coordinate of the $y$-intercept of line $k$?"
    ex = f"Perpendicular slopes are negative reciprocals, so line $k$ has slope ${num(mp)}$. Then $y = {num(mp)}x + b$ with ${y1} = {num(mp)}{pn(x1) if x1<0 else '('+num(x1)+')'} + b$, so $b = {num(b)}$."
    return item(S2, "Perpendicular line through a point", 3, ["sign"], stem, ex, grid=b)

def lf_slope_meaning(r):
    rate = r.choice([12, 15, 18, 22, 25, 35, 40]); base = r.choice([150, 200, 240, 300, 450, 500])
    ctx = r.choice([
        ("the amount of water, in liters, left in a tank", "minutes after it starts draining", -1, "liters", "minute"),
        ("the total cost, in dollars, of a bike rental", "hours", 1, "dollars", "hour"),
        ("the height, in centimeters, of a stack of crates", "crates in the stack", 1, "centimeters", "crate"),
        ("the remaining balance, in dollars, on a gift card", "coffees bought", -1, "dollars", "coffee"),
    ])
    what, var, sg, unit, per = ctx
    m = sg * (rate if unit != "dollars" or per != "coffee" else r.choice([4, 5, 6]))
    if unit == "dollars" and per == "coffee": base = r.choice([50, 75, 100])
    eq = f"y = {base} {'+' if m > 0 else '-'} {abs(m)}x"
    stem = f"The equation ${eq}$ models {what}, where $x$ is the number of {var}. What is the best interpretation of ${abs(m)}$ in this context?"
    right = f"The {unit} {'added' if m > 0 else 'lost'} for each additional {per}"
    wr = [f"The number of {unit} at the start, before any {per}s", f"The total number of {unit} after {abs(m)} {per}s", f"The number of {per}s needed to reach {base} {unit}"]
    ex = f"In $y = b + mx$, the coefficient of $x$ is the change in $y$ for each one-unit increase in $x$. Here $y$ changes by ${abs(m)}$ {unit} per {per}, so ${abs(m)}$ is the {unit} {'added' if m > 0 else 'lost'} per {per}. ${base}$ is the starting amount."
    return item(S2, "What the slope means in context", 2, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def lf_table_k(r):
    m, b = r.choice([-4, -3, -2, 2, 3, 5, 7]), r.randint(-10, 12)
    xs = sorted(r.sample(range(-3, 8), 3))
    target = r.randint(-30, 60)
    k = F(target - b, m)
    if k.denominator != 1: raise Retry()
    rows = [[str(x), str(m * x + b)] for x in xs]
    stem = f"The table shows three values of $x$ and their corresponding values of $f(x)$ for the linear function $f$. If $f(k) = {target}$, what is the value of $k$?"
    ex = f"Slope from the table: $\\dfrac{{{m*xs[1]+b} - {pn(m*xs[0]+b)}}}{{{xs[1]} - {pn(xs[0])}}} = {m}$, and $f({xs[0]}) = {m*xs[0]+b}$ gives $f(x) = {lin(m, b)}$. Solve ${lin(m, b, 'k')} = {target}$: $k = {num(k)}$."
    it = item(S2, "Build the function from a table, then work backward", 3, ["setup"], stem, ex, grid=k)
    it["figure"] = table("", ["$x$", "$f(x)$"], rows)
    return it

def lf_x_intercept(r):
    x1, x2 = r.sample(range(-6, 10), 2)
    m = F(r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([1, 2, 3]))
    b = F(r.randint(-12, 12), r.choice([1, 2]))
    y1, y2 = m * x1 + b, m * x2 + b
    xi = -b / m
    if xi.denominator > 4 or y1.denominator != 1 or y2.denominator != 1: raise Retry()
    stem = f"A line in the $xy$-plane passes through the points $({x1}, {num(y1)})$ and $({x2}, {num(y2)})$. What is the $x$-coordinate of the point where the line crosses the $x$-axis?"
    ex = f"Slope $= \\dfrac{{{num(y2)} - {pn(y1)}}}{{{x2} - {pn(x1)}}} = {num(m)}$, so $y = {num(m)}x{plus(b)}$. Set $y = 0$: $x = {num(xi)}$."
    return item(S2, "x-intercept from two points", 3, ["setup"], stem, ex, grid=xi)

# ---------- linear equations in two variables ----------
def l2_combo(r):
    a, b = r.choice([(4, 7), (5, 8), (3, 7), (6, 11), (4, 9), (5, 12)])
    budget = r.randint(60, 140)
    # max number of item b (pricier) bought if at least n of item a
    n = r.randint(2, 6)
    rest = budget - a * n
    if rest <= b: raise Retry()
    mx = rest // b
    stem = f"A school club can spend at most ${budget}$ dollars on snacks. Granola bars cost ${a}$ dollars per box and juice costs ${b}$ dollars per case. If the club buys at least ${n}$ boxes of granola bars, what is the greatest number of cases of juice it can buy?"
    ex = f"Let $g$ be boxes and $j$ be cases: ${a}g + {b}j \\le {budget}$. To maximize $j$, use the fewest boxes, $g = {n}$: ${b}j \\le {rest}$, so $j \\le {num(F(rest, b))}$. The greatest whole number is ${mx}$."
    it = item(S3, "Greatest whole-number amount under a budget", 3, ["setup"], stem, ex, grid=mx)
    it["skill"] = S5
    return it

def l2_point_on_line(r):
    a, b = r.choice([2, 3, 4, 5, 6, -2, -3]), r.choice([3, 4, 5, 7, -4, -5])
    x = r.randint(-8, 10); y = r.randint(-8, 10)
    c = a * x + b * y
    stem = f"The point $({x}, k)$ lies on the line with equation ${lin(a, 0)} {'+' if b > 0 else '-'} {abs(b)}y = {c}$. What is the value of $k$?"
    ex = f"Substitute $x = {x}$: ${a*x} {'+' if b > 0 else '-'} {abs(b)}k = {c}$, so ${b}k = {c - a*x}$ and $k = {y}$."
    return item(S3, "A point on a line in standard form", 2, ["sign"], stem, ex, grid=y)

def l2_intercepts_area(r):
    a, b = r.choice([(2, 3), (3, 4), (4, 5), (2, 5), (3, 5), (5, 6)])
    c = a * b * r.randint(1, 4)
    xi, yi = F(c, a), F(c, b)
    area = xi * yi / 2
    stem = f"The graph of ${a}x + {b}y = {c}$ in the $xy$-plane forms a triangle with the $x$-axis and the $y$-axis. What is the area of this triangle?"
    ex = f"The $x$-intercept is ${num(xi)}$ (set $y = 0$) and the $y$-intercept is ${num(yi)}$ (set $x = 0$). The triangle's legs have those lengths, so the area is $\\tfrac12({num(xi)})({num(yi)}) = {num(area)}$."
    return item(S3, "Triangle formed by a line and the axes", 3, ["setup"], stem, ex, grid=area)

# ---------- systems ----------
def sy_sum(r):
    x, y = r.randint(-6, 9), r.randint(-6, 9)
    a, b, c, d = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3, -2]), r.choice([1, 2, 3, -1]), r.choice([-3, -2, 2, 4, 5])
    if a * d - b * c == 0: raise Retry()
    e1, e2 = a * x + b * y, c * x + d * y
    stem = f"$${lin(a,0)} {'+' if b>0 else '-'} {abs(b) if abs(b)!=1 else ''}y = {e1}$$$${lin(c,0)} {'+' if d>0 else '-'} {abs(d) if abs(d)!=1 else ''}y = {e2}$$If $(x, y)$ is the solution to the system of equations above, what is the value of $x + y$?"
    stem = stem.replace("$$", "$").replace("$$", "$")
    stem = f"${lin(a,0)} {'+' if b>0 else '-'} {abs(b) if abs(b)!=1 else ''}y = {e1}$<br>${lin(c,0)} {'+' if d>0 else '-'} {abs(d) if abs(d)!=1 else ''}y = {e2}$<br><br>If $(x, y)$ is the solution to the system of equations above, what is the value of $x + y$?"
    ex = f"Solving the system (by elimination or substitution) gives $x = {x}$ and $y = {y}$, so $x + y = {x+y}$."
    return item(S4, "Solve the system, then answer the question asked", 2, ["wrong-goal"], stem, ex, grid=x + y)

def sy_add_trick(r):
    a, b, c, d = r.randint(1, 6), r.randint(1, 6), r.randint(1, 6), r.randint(1, 6)
    if a + c == b + d or (a * d - b * c) == 0: raise Retry()
    x, y = r.randint(-4, 9), r.randint(-4, 9)
    e1, e2 = a * x + b * y, c * x + d * y
    k = r.choice([2, 3])
    goal_a, goal_b = k * (a + c), k * (b + d)
    stem = f"${lin(a,0)} + {b if b!=1 else ''}y = {e1}$<br>${lin(c,0)} + {d if d!=1 else ''}y = {e2}$<br><br>Based on the system of equations above, what is the value of ${goal_a}x + {goal_b}y$?"
    ex = f"Add the equations: ${a+c}x + {b+d}y = {e1+e2}$. Multiply by ${k}$: ${goal_a}x + {goal_b}y = {k*(e1+e2)}$."
    return item(S4, "Combine the equations instead of solving", 3, ["wrong-goal"], stem, ex, grid=k * (e1 + e2))

def sy_no_solution(r):
    a, b = r.choice([2, 3, 4, 5, 6]), r.choice([3, 4, 5, 7, -3, -5])
    m = r.choice([2, 3, F(1, 2), F(3, 2)])
    c1 = r.randint(1, 20)
    # second line: k x + (m*b) y = c2 with k = m*a, c2 != m*c1
    k = m * a; bb = m * b
    if bb.denominator != 1 or k.denominator != 1: raise Retry()
    c2 = r.randint(1, 30)
    if c2 == m * c1: raise Retry()
    stem = f"${lin(a,0)} {'+' if b>0 else '-'} {abs(b)}y = {c1}$<br>$kx {'+' if bb>0 else '-'} {abs(int(bb))}y = {c2}$<br><br>In the system of equations above, $k$ is a constant. If the system has no solution, what is the value of $k$?"
    ex = f"No solution means parallel lines: the coefficients of $x$ and $y$ are proportional but the constants are not. The $y$-coefficient was multiplied by ${num(m)}$, so $k = {num(m)}({a}) = {num(k)}$. (Check: ${num(m)}({c1}) \\ne {c2}$, so the lines are distinct.)"
    return item(S4, "Parallel lines: find the missing coefficient", 3, ["partial"], stem, ex, grid=k)

def sy_infinite_ab(r):
    a, b, c = r.choice([2, 3, 4]), r.choice([-5, -3, 3, 5, 7]), r.randint(2, 15)
    m = r.choice([2, 3, 4, F(1, 2)])
    A, B = m * a, m * c
    if A.denominator != 1 or B.denominator != 1: raise Retry()
    stem = f"${lin(a,0)} {'+' if b>0 else '-'} {abs(b)}y = {c}$<br>$px + {num(m*b) if m*b>0 else '(' + num(m*b) + ')'}y = q$<br><br>In the system above, $p$ and $q$ are constants. If the system has infinitely many solutions, what is the value of $p + q$?"
    ex = f"Infinitely many solutions means the second equation is a multiple of the first. Its $y$-coefficient is ${num(m)}$ times ${b}$, so every term is multiplied by ${num(m)}$: $p = {num(A)}$ and $q = {num(B)}$, so $p + q = {num(A + B)}$."
    return item(S4, "Same line twice: two constants at once", 4, ["partial"], stem, ex, grid=A + B)

def sy_tickets(r):
    pa, pc = r.choice([(12, 7), (15, 9), (18, 10), (14, 8), (20, 11), (9, 5)])
    na, nc = r.randint(40, 160), r.randint(40, 200)
    tot = na + nc; money = pa * na + pc * nc
    stem = f"A theater sold ${tot}$ tickets for one show. Adult tickets cost ${pa}$ dollars and student tickets cost ${pc}$ dollars, and ticket sales totaled ${money:,}$ dollars. How many adult tickets were sold?".replace(",", "{,}") if money >= 10000 else f"A theater sold ${tot}$ tickets for one show. Adult tickets cost ${pa}$ dollars and student tickets cost ${pc}$ dollars, and ticket sales totaled ${money}$ dollars. How many adult tickets were sold?"
    ex = f"Let $a$ and $s$ be adult and student tickets: $a + s = {tot}$ and ${pa}a + {pc}s = {money}$. Substitute $s = {tot} - a$: ${pa}a + {pc}({tot} - a) = {money}$, so ${pa - pc}a = {money - pc*tot}$ and $a = {na}$."
    return item(S4, "Two-quantity word problem", 2, ["setup"], stem, ex, correct=na, wrongs=[nc, na + 10, abs(na - nc) if abs(na - nc) not in (na, nc, na + 10) else na - 7])

# ---------- inequalities ----------
def in_budget(r):
    fee, per = r.choice([(35, 8), (50, 12), (25, 6), (40, 9), (60, 14), (18, 4)])
    cap = r.randint(120, 400)
    n = (cap - fee) // per
    if n < 5: raise Retry()
    stem = f"A delivery service charges a ${fee}$-dollar booking fee plus ${per}$ dollars per box. If a customer can spend at most ${cap}$ dollars, what is the greatest number of boxes the customer can send?"
    ex = f"${fee} + {per}b \\le {cap}$, so $b \\le {num(F(cap - fee, per))}$. The greatest whole number of boxes is ${n}$."
    return item(S5, "Greatest whole number that satisfies a budget", 2, ["setup"], stem, ex, grid=n)

def in_not_solution(r):
    a, b = r.choice([-2, -3, -4, -5]), r.randint(-10, 12)
    c = r.randint(-20, 20)
    # a x + b >= c  ->  x <= (c-b)/a  (flip)
    bound = F(c - b, a)
    if bound.denominator != 1: raise Retry()
    bound = int(bound)
    good = [bound, bound - 1, bound - 4]
    bad = bound + r.choice([1, 2, 3])
    stem = f"Which of the following values of $x$ is NOT a solution to the inequality ${lin(a, b)} \\ge {c}$?"
    ex = f"Subtract ${b}$ and divide by ${a}$, flipping the inequality because ${a}$ is negative: $x \\le {bound}$. So ${bad}$ is not a solution."
    return item(S5, "Dividing by a negative flips the sign", 3, ["sign"], stem, ex, correct=bad, wrongs=good)

def in_abs_count(r):
    a = r.randint(-5, 9); b = r.randint(3, 9)
    strict = r.random() < .5
    n = 2 * b - 1 if strict else 2 * b + 1
    sym = "<" if strict else "\\le"
    stem = f"How many integers $x$ satisfy $|x {'-' if a>=0 else '+'} {abs(a)}| {sym} {b}$?"
    lo, hi = (a - b + 1, a + b - 1) if strict else (a - b, a + b)
    ex = f"$|x - {pn(a)}| {sym} {b}$ means $x$ is within ${b}$ of ${a}$: ${a-b} {'<' if strict else '\\le'} x {'<' if strict else '\\le'} {a+b}$. The integers run from ${lo}$ to ${hi}$, which is ${n}$ integers."
    return item(S5, "Counting integers in an absolute value interval", 3, ["partial"], stem, ex, grid=n)

def in_system_point(r):
    m1, b1 = r.choice([1, 2, 3, -1]), r.randint(-4, 4)
    m2, b2 = r.choice([-2, -1, F(1, 2), -3]), r.randint(5, 12)
    # region: y > m1 x + b1 and y < m2 x + b2
    cands = []
    for _ in range(200):
        x, y = r.randint(-5, 5), r.randint(-6, 12)
        cands.append((x, y))
    ok = [(x, y) for x, y in cands if y > m1 * x + b1 and y < m2 * x + b2]
    bad = [(x, y) for x, y in cands if not (y > m1 * x + b1 and y < m2 * x + b2) and (y > m1 * x + b1 or y < m2 * x + b2)]
    if not ok or len(set(bad)) < 3: raise Retry()
    good = r.choice(ok); bads = r.sample(sorted(set(bad)), 3)
    stem = f"$y > {lin(m1, b1)}$<br>$y < {lin(m2, b2)}$<br><br>Which point $(x, y)$ is a solution to the system of inequalities above?"
    ex = f"Check both inequalities. For $({good[0]}, {good[1]})$: ${good[1]} > {num(m1*good[0]+b1)}$ and ${good[1]} < {num(m2*good[0]+b2)}$, so it works. Each other point fails at least one inequality."
    return item(S5, "A point that satisfies both inequalities", 3, ["half"], stem, ex, correct=good, wrongs=bads, fmt=lambda p: f"$({p[0]}, {p[1]})$")

TEMPLATES = [
    (le_no_solution, 12), (le_infinite_two, 10), (le_fraction, 12), (le_expression_value, 10), (le_plans, 10), (le_param_solution, 10),
    (lf_two_values, 12), (lf_perp_intercept, 12), (lf_slope_meaning, 10), (lf_table_k, 12), (lf_x_intercept, 12),
    (l2_point_on_line, 10), (l2_intercepts_area, 14),
    (sy_sum, 16), (sy_add_trick, 16), (sy_no_solution, 16), (sy_infinite_ab, 14), (sy_tickets, 16),
    (in_budget, 12), (in_not_solution, 12), (in_abs_count, 12), (in_system_point, 12), (l2_combo, 8),
]
