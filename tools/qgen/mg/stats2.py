"""Extra templates for the thinnest Problem-Solving and Data Analysis skills."""
from fractions import Fraction as F
from core import item, table, num, Retry
IN = "Inference from sample statistics and margin of error"
CL = "Evaluating statistical claims: observational studies and experiments"
D2 = "Two-variable data: models and scatterplots"
LE2 = "Linear equations in two variables"
def C(n): return f"{n:,}".replace(",", "{,}")

POPS = [("residents of a county", "support building a new library", "the county"),
        ("students at a large university", "use the campus gym at least once a week", "the university"),
        ("registered voters in a state", "favor a proposed transit tax", "the state"),
        ("employees of a large company", "would choose a four-day workweek", "the company"),
        ("households in a city", "own at least one bicycle", "the city"),
        ("customers of an online store", "are satisfied with delivery times", "the store's customer base"),
        ("farmers in a region", "plan to plant more soybeans next year", "the region"),
        ("high school seniors in a district", "plan to attend a four-year college", "the district")]

def ALL(who): return who.replace(' a ', ' the ').replace(' an ', ' the ')

def in_interval(r):
    who, what, where = r.choice(POPS)
    est = r.randint(18, 82); moe = r.choice([1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5])
    n = r.choice([400, 500, 600, 800, 1000, 1200, 1500])
    stem = (f"A random sample of ${C(n)}$ {who} was surveyed, and ${est}\\%$ of those surveyed said they {what}. "
            f"The margin of error for this estimate is ${moe:g}$ percentage points. Which conclusion is best supported?")
    right = f"It is plausible that between ${est - moe:g}\\%$ and ${est + moe:g}\\%$ of all {ALL(who)} {what}."
    wr = [f"Exactly ${est}\\%$ of all {ALL(who)} {what}.",
          f"Between ${est - moe:g}\\%$ and ${est + moe:g}\\%$ of the ${C(n)}$ people surveyed {what}.",
          f"It is plausible that between ${est - 2*moe:g}\\%$ and ${est + 2*moe:g}\\%$ of all {ALL(who)} {what}."]
    ex = (f"The interval is the estimate plus or minus the margin of error: ${est} \\pm {moe:g}$, or ${est - moe:g}\\%$ to ${est + moe:g}\\%$. "
          f"It describes the whole population the sample came from. The percent in the sample itself is known exactly (${est}\\%$), and doubling the margin of error is not the interval.")
    return item(IN, "Interval from an estimate and a margin of error", 3, ["scope"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def in_compare(r):
    who, what, where = r.choice(POPS)
    a = r.randint(30, 70); moe = r.choice([2, 3, 4, 5])
    gap = r.choice([moe - 1, moe, moe + 1, 2 * moe + r.randint(1, 3)])
    b = a + gap
    overlap = (a + moe) >= (b - moe)
    stem = (f"Two independent random samples of {who} were taken, one in January and one in June. In January, ${a}\\%$ said they {what}; in June, ${b}\\%$ did. "
            f"Each estimate has a margin of error of ${moe}$ percentage points. Based on these results, which statement is most appropriate?")
    if overlap:
        right = "The results do not provide convincing evidence that the true percent changed between January and June."
        wr = [f"The true percent definitely increased by exactly ${gap}$ percentage points.",
              "The results prove that the true percent stayed the same.",
              f"The true percent in June was at least ${b - moe}\\%$, so it must have increased."]
        ex = (f"The plausible ranges are ${a - moe}\\%$ to ${a + moe}\\%$ and ${b - moe}\\%$ to ${b + moe}\\%$. They overlap, so a real change isn't clearly shown. "
              "That doesn't prove the percent stayed the same; the data just can't rule out either possibility.")
    else:
        right = "The results provide evidence that the true percent was higher in June than in January."
        wr = ["The results do not suggest any change, because each estimate has a margin of error.",
              f"The true percent increased by exactly ${gap}$ percentage points.",
              "The results show that the percent will keep increasing after June."]
        ex = (f"The plausible ranges are ${a - moe}\\%$ to ${a + moe}\\%$ and ${b - moe}\\%$ to ${b + moe}\\%$. They don't overlap, which is evidence of a real increase. "
              "The exact size of the change is still uncertain, and nothing supports predicting future months.")
    return item(IN, "Do two intervals overlap?", 4, ["scope"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def in_total(r):
    who, what, where = r.choice(POPS)
    N = r.choice([12000, 15000, 18000, 24000, 30000, 36000, 45000, 60000])
    n = r.choice([200, 250, 300, 400, 500, 600])
    k = r.randint(n // 10, n * 9 // 10)
    tot = F(k, n) * N
    if tot.denominator != 1: raise Retry()
    stem = (f"There are ${C(N)}$ {who}. In a random sample of ${n}$ of them, ${k}$ said they {what}. "
            f"Based on the sample, what is the best estimate of the number of {ALL(who)} who {what}?")
    ex = f"The sample proportion is $\\frac{{{k}}}{{{n}}}$. Applying it to the population: $\\frac{{{k}}}{{{n}}} \\times {C(N)} = {num(tot)}$."
    return item(IN, "Scaling a sample proportion to a population", 2, ["concept"], stem, ex, grid=tot)

SAMPLES = [
  ("the average number of hours students at a high school sleep on school nights",
   "a random sample of $120$ students from the school's full enrollment list",
   ["the $120$ students who arrived earliest one morning", "$120$ students from the school's varsity sports teams", "the first $120$ students to answer an optional online poll"]),
  ("the percent of a town's residents who favor a new dog park",
   "$300$ residents chosen at random from the town's list of addresses",
   ["$300$ people visiting the town's existing dog park", "$300$ members of the town's pet owners' club", "$300$ residents who responded to a mailing about the park"]),
  ("the average commute time of workers in a city",
   "$500$ workers selected at random from a list of all workers in the city",
   ["$500$ people waiting at the city's busiest train station", "$500$ employees of the city's largest company", "$500$ workers who replied to a radio station's call-in request"]),
  ("the percent of a library's members who read e-books",
   "$250$ members chosen at random from the library's membership list",
   ["$250$ members who borrowed e-books in the past month", "$250$ people visiting the library on a Saturday", "the first $250$ members to answer an email survey"]),
]
def in_bias(r):
    goal, good, bad = r.choice(SAMPLES)
    stem = f"A researcher wants to estimate {goal}. Which sampling method is most likely to produce an unbiased estimate?"
    ex = ("A random sample from the whole population gives every member an equal chance of selection. The other methods select groups that may differ systematically "
          "from the population, such as volunteers or people chosen because of a related behavior.")
    return item(IN, "Choosing a representative sample", 3, ["concept"], stem, ex, correct=good, wrongs=list(bad), fmt=lambda s: s)

def in_moe_n(r):
    small, big = r.choice([(100, 400), (200, 800), (150, 600), (250, 1000), (300, 1200)])
    m = r.choice([4, 5, 6, 8, 10])
    stem = (f"A random sample of ${small}$ people produced an estimate with a margin of error of about ${m}$ percentage points. "
            f"If the researchers instead used a random sample of ${big}$ people from the same population, which is the most likely margin of error?")
    right = f"About ${m/2:g}$ percentage points"
    wr = [f"About ${m/4:g}$ percentage points", f"About ${m}$ percentage points", f"About ${2*m}$ percentage points"]
    ex = (f"Margin of error shrinks roughly with the square root of the sample size. Multiplying the sample size by ${big // small}$ divides the margin of error by "
          f"$\\sqrt{{{big // small}}} = 2$, giving about ${m/2:g}$. Dividing by ${big // small}$ overstates the effect.")
    return item(IN, "How margin of error changes with sample size", 4, ["formula"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

STUDIES = [
  ("a new reading program", "reading scores", "students"), ("a sleep-tracking app", "sleep quality ratings", "adults"),
  ("a new fertilizer", "tomato yields", "gardeners"), ("a daily stretching routine", "flexibility scores", "athletes"),
  ("reminder text messages", "rates of on-time bill payment", "customers"), ("a standing desk", "afternoon alertness ratings", "office workers"),
  ("a vitamin D supplement", "scores on a fatigue questionnaire", "adults"), ("background music while typing", "typing speeds", "students"),
]
DESIGNS = {
  (True, True): ("The researchers selected the {u} at random from a large population and then randomly assigned half of them to use {t}.",
                 "The result supports the conclusion that {t} causes improved {o} in the population the {u} were selected from."),
  (False, True): ("The researchers used {u} who volunteered and randomly assigned half of them to use {t}.",
                  "The result supports the conclusion that {t} causes improved {o} for {u} like those in the study, but it may not generalize to a larger population."),
  (True, False): ("The researchers selected the {u} at random from a large population and asked whether they already used {t}.",
                  "The result shows an association between using {t} and improved {o} in the population, but not that {t} causes it."),
  (False, False): ("The researchers used {u} who volunteered and asked whether they already used {t}.",
                   "The result shows an association between using {t} and improved {o} for these {u}, but not cause and effect, and it may not generalize."),
}
def cl_design(r):
    t, o, u = r.choice(STUDIES)
    key = (r.random() < 0.5, r.random() < 0.5)
    setup, right = DESIGNS[key]
    setup, right = setup.format(t=t, o=o, u=u), right.format(t=t, o=o, u=u)
    wr = [v[1].format(t=t, o=o, u=u) for k, v in DESIGNS.items() if k != key]
    stem = f"{setup} Those who used {t} showed noticeably better {o} on average. Which conclusion is most appropriate?"
    ex = ("Random assignment to a treatment is what supports a cause-and-effect conclusion; random selection from a population is what allows "
          "generalizing to that population. Here the study " + ("used" if key[1] else "did not use") + " random assignment and "
          + ("used" if key[0] else "did not use") + " random selection.")
    return item(CL, "Random selection, random assignment, or both", 4, ["scope"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def cl_confound(r):
    ctx = r.choice([
      ("cities with more ice cream sales", "more swimming accidents", "hot weather increases both"),
      ("students who own more books", "higher reading scores", "family resources or interest in reading could affect both"),
      ("towns with more firefighters", "more fire damage", "larger towns tend to have both more firefighters and more fires"),
      ("people who carry a lighter", "higher rates of lung disease", "smoking is linked to both"),
      ("neighborhoods with more coffee shops", "higher home prices", "neighborhood wealth may drive both"),
      ("hospitals with more doctors per patient", "higher death rates", "hospitals that treat the sickest patients tend to have more doctors"),
    ])
    stem = (f"An observational study found that {ctx[0]} tend to have {ctx[1]}. Which statement best explains why the study cannot show that one causes the other?")
    right = f"Another factor may explain the association; for example, {ctx[2]}."
    wr = ["The study found no association between the two variables.", "Observational studies can never find associations.",
          f"The association shows that {ctx[1]} cause{'s' if not ctx[1].endswith('s') else ''} the first variable instead."]
    ex = "An association in observational data can come from a third variable that affects both. Without random assignment, causation can't be established in either direction."
    return item(CL, "A third variable behind an association", 3, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def d2_residual(r):
    a = r.choice([4, 6, 10, 15, 22, 30]); b = r.choice([F(1, 2), F(3, 2), 2, F(5, 2), 3, F(-3, 2), -2])
    x = r.choice([4, 6, 8, 10, 12]); pred = a + b * x
    d = r.choice([-5, -4, -3, -2, 2, 3, 4, 5]); actual = pred + d
    stem = (f"The line of best fit for a data set is $y = {a} {'+' if b > 0 else '-'} {num(abs(b))}x$. The data set includes the point $({x}, {num(actual)})$. "
            f"What is the residual for this point (actual $y$-value minus predicted $y$-value)?")
    ex = f"Predicted: $y = {a} {'+' if b > 0 else '-'} {num(abs(b))}({x}) = {num(pred)}$. Residual $= {num(actual)} - {('(' + num(pred) + ')') if pred < 0 else num(pred)} = {num(d)}$."
    return item(D2, "Computing a residual", 3, ["sign"], stem, ex, grid=F(d))

def d2_intercept(r):
    a = r.choice([3.5, 12, 18, 25, 40, 150]); b = r.choice([0.8, 1.5, 2.2, 4, 6.5])
    ctx = r.choice([("the predicted weight, in grams, of a puppy", "days since birth", "grams"),
                    ("the predicted value, in dollars, of a savings account", "months since it was opened", "dollars"),
                    ("the predicted height, in centimeters, of a sunflower", "weeks since it sprouted", "centimeters"),
                    ("the predicted water level, in centimeters, of a tank", "minutes since filling began", "centimeters")])
    stem = f"A line of best fit for a data set is $y = {a:g} + {b:g}x$, where $y$ is {ctx[0]} and $x$ is the number of {ctx[1]}. Which is the best interpretation of ${a:g}$?"
    right = f"The model predicts {ctx[0].split(',')[0].replace('the predicted ', 'a ')} of ${a:g}$ {ctx[2]} when $x = 0$."
    wr = [f"The model predicts an increase of ${a:g}$ {ctx[2]} for each additional unit of $x$.",
          f"Every data point in the set has a $y$-value of at least ${a:g}$.",
          f"The model predicts an increase of ${b:g}$ {ctx[2]} when $x = {a:g}$."]
    ex = f"In $y = a + bx$, the constant ${a:g}$ is the predicted $y$-value at $x = 0$. The slope ${b:g}$ is the predicted change per unit of $x$."
    return item(D2, "Intercept of a line of best fit", 3, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def d2_best_model(r):
    kind = r.choice(["lin", "exp"])
    x = [0, 1, 2, 3, 4]
    if kind == "lin":
        a = r.choice([10, 20, 35]); b = r.choice([4, 6, 9]); y = [a + b * i for i in x]
        right = f"$y = {a} + {b}x$"; wr = [f"$y = {a}({num(F(a + b, a))})^x$", f"$y = {b} + {a}x$", f"$y = {a} - {b}x$"]
        ex = f"Each time $x$ increases by $1$, $y$ increases by the same amount, ${b}$, so the relationship is linear with slope ${b}$ and starting value ${a}$."
    else:
        a = r.choice([2, 3, 5]); b = r.choice([2, 3]); y = [a * b ** i for i in x]
        right = f"$y = {a}({b})^x$"; wr = [f"$y = {a} + {b}x$", f"$y = {b}({a})^x$", f"$y = {a} + {a*(b-1)}x$"]
        ex = f"Each time $x$ increases by $1$, $y$ is multiplied by ${b}$, so the relationship is exponential: $y = {a}({b})^x$."
    fig = table("Data", ["$x$"] + [f"${v}$" for v in x], [["$y$"] + [f"${v}$" for v in y]])
    stem = "Which equation best models the data in the table?"
    it = item(D2, "Linear or exponential from a table", 3, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)
    it["figure"] = fig; return it

def le2_context(r):
    a, b = r.choice([(4, 7), (5, 8), (6, 9), (3, 11), (12, 15), (8, 14)])
    ctx = r.choice([("adult tickets", "student tickets", "dollars in ticket sales"),
                    ("large boxes", "small boxes", "pounds of shipped goods"),
                    ("hours tutoring", "hours babysitting", "dollars earned")])
    xa = r.randint(3, 15); yb = r.randint(3, 15); T = a * xa + b * yb
    stem = (f"The equation ${a}x + {b}y = {T}$ represents the {ctx[2]}, where $x$ is the number of {ctx[0]} and $y$ is the number of {ctx[1]}. "
            f"If $y = {yb}$, what is the value of $x$?")
    ex = f"Substitute $y = {yb}$: ${a}x + {b * yb} = {T}$, so ${a}x = {T - b * yb}$ and $x = {xa}$."
    return item(LE2, "Solving a two-variable equation in context", 2, ["arith"], stem, ex, grid=F(xa))

def le2_intercepts(r):
    a, b = r.choice([(2, 3), (3, 4), (4, 5), (2, 5), (3, 5), (5, 6), (4, 3), (6, 5)])
    k = r.choice([1, 2, 3, 4, 5]); c = a * b * k
    ask = r.choice(["x", "y", "sum"])
    xi, yi = F(c, a), F(c, b)
    stem = f"The graph of ${a}x + {b}y = {c}$ in the $xy$-plane has an $x$-intercept at $(p, 0)$ and a $y$-intercept at $(0, q)$. What is the value of " + {"x": "$p$?", "y": "$q$?", "sum": "$p + q$?"}[ask]
    val = {"x": xi, "y": yi, "sum": xi + yi}[ask]
    ex = f"Set $y = 0$: $x = \\frac{{{c}}}{{{a}}} = {num(xi)}$. Set $x = 0$: $y = \\frac{{{c}}}{{{b}}} = {num(yi)}$." + (f" So $p + q = {num(val)}$." if ask == "sum" else "")
    return item(LE2, "Intercepts of a line in standard form", 3, ["swap"], stem, ex, grid=val)

def le2_slope_std(r):
    a = r.choice([2, 3, 4, 5, 6, -2, -3]); b = r.choice([3, 4, 5, 7, 8]); c = r.choice([9, 12, 20, 24, 30])
    m = F(-a, b)
    stem = f"What is the slope of the graph of ${a}x + {b}y = {c}$ in the $xy$-plane?".replace("+ -", "- ")
    wr = [F(a, b), F(-b, a), F(c, b)]
    if len({m, *wr}) < 4: raise Retry()
    yi = F(c, b)
    ex = f"Solve for $y$: ${b}y = {num(-a)}x + {c}$, so $y = {num(m)}x + {num(yi)}$. The slope is ${num(m)}$.".replace("+ -", "- ")
    return item(LE2, "Slope from standard form", 3, ["sign"], stem, ex, correct=m, wrongs=wr)

TEMPLATES = [
    (in_interval, 24), (in_compare, 20), (in_total, 22), (in_bias, 12), (in_moe_n, 10),
    (cl_design, 30), (cl_confound, 6),
    (d2_residual, 20), (d2_intercept, 16), (d2_best_model, 12),
    (le2_context, 20), (le2_intercepts, 20), (le2_slope_std, 16),
]
