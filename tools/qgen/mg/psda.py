from core import *

RR = "Ratios, rates, proportional relationships, and units"
PC = "Percentages"
D1 = "One-variable data: distributions and measures of center and spread"
D2 = "Two-variable data: models and scatterplots"
PR = "Probability and conditional probability"
IN = "Inference from sample statistics and margin of error"
CL = "Evaluating statistical claims: observational studies and experiments"

# ---------- ratios, rates, units ----------
def rr_units(r):
    v = r.choice([36, 54, 72, 90, 108, 126, 144, 18])
    stem = f"A train travels at a constant speed of ${v}$ kilometers per hour. What is this speed in meters per second? (1 kilometer $= 1{{,}}000$ meters)"
    ans = F(v * 1000, 3600)
    ex = f"${v}\\ \\tfrac{{\\text{{km}}}}{{\\text{{h}}}} \\times \\dfrac{{1{{,}}000\\ \\text{{m}}}}{{1\\ \\text{{km}}}} \\times \\dfrac{{1\\ \\text{{h}}}}{{3{{,}}600\\ \\text{{s}}}} = {num(ans)}$ meters per second."
    return item(RR, "Converting two units at once", 2, ["units"], stem, ex, grid=ans)

def rr_area_units(r):
    a, b = r.choice([(3, 4), (2, 5), (4, 6), (3, 7), (5, 6), (2, 9)])
    stem = f"A rectangular rug measures ${a}$ feet by ${b}$ feet. What is the area of the rug in square inches? (1 foot $= 12$ inches)"
    ans = a * b * 144
    ex = f"Convert each side first: ${a*12}$ inches by ${b*12}$ inches, so the area is ${a*12} \\times {b*12} = {num(ans)}$ square inches. Multiplying ${a*b}$ square feet by $12$ instead of $144$ is the common slip."
    return item(RR, "Square units convert by the square of the factor", 3, ["units"], stem, ex, correct=ans, wrongs=[a * b * 12, a * b * 24, (a + b) * 24])

def rr_ratio_part(r):
    p, q = r.choice([(2, 3), (3, 5), (4, 7), (5, 3), (2, 7), (5, 8), (3, 4)])
    k = r.randint(4, 30); tot = (p + q) * k
    thing = r.choice([("red", "blue", "marbles in a jar"), ("fiction", "nonfiction", "books on a shelf"), ("sophomores", "juniors", "students in a club")])
    stem = f"The ratio of {thing[0]} to {thing[1]} {thing[2].split(' ', 1)[0]} among the {tot} {thing[2]} is ${p}:{q}$. If there are no other kinds, how many more {thing[1] if q > p else thing[0]} are there than {thing[0] if q > p else thing[1]}?"
    ans = abs(q - p) * k
    ex = f"The ratio has ${p} + {q} = {p+q}$ parts, so each part is ${tot} \\div {p+q} = {k}$. The difference is ${abs(q-p)}$ parts, or ${abs(q-p)} \\times {k} = {ans}$."
    return item(RR, "Difference from a part-to-part ratio", 2, ["setup"], stem, ex, grid=ans)

def rr_work(r):
    a, b = r.choice([(3, 6), (4, 12), (6, 12), (10, 15), (12, 24), (6, 3), (5, 20), (8, 24), (9, 18), (20, 30)])
    t = F(a * b, a + b)
    stem = f"One pump can fill a tank in ${a}$ hours, and a second pump can fill the same tank in ${b}$ hours. Working together at these rates, how many hours will it take the two pumps to fill the tank?"
    ex = f"Add rates, not times: $\\dfrac{{1}}{{{a}}} + \\dfrac{{1}}{{{b}}} = \\dfrac{{{a+b}}}{{{a*b}}}$ of a tank per hour, so the time is $\\dfrac{{{a*b}}}{{{a+b}}} = {num(t)}$ hours."
    return item(RR, "Combined work rate", 3, ["concept"], stem, ex, grid=t)

def rr_mix(r):
    v1, c1 = r.choice([(20, 10), (30, 20), (40, 15), (50, 30), (60, 25)])
    c2 = r.choice([40, 50, 60, 80])
    target = r.choice([x for x in (20, 25, 30, 35, 40, 45, 50) if c1 < x < c2])
    v2 = F(v1 * (target - c1), c2 - target)
    if v2.denominator != 1: raise Retry()
    stem = f"A chemist has ${v1}$ liters of a ${c1}\\%$ salt solution. How many liters of a ${c2}\\%$ salt solution must be added to make a ${target}\\%$ salt solution?"
    ex = f"Track the salt: ${float(c1/100):g}({v1}) + {float(c2/100):g}x = {float(target/100):g}({v1} + x)$. Then ${float((c2-target)/100):g}x = {float((target-c1)*v1/100):g}$, so $x = {num(v2)}$ liters."
    return item(RR, "Mixing two concentrations", 4, ["setup"], stem, ex, grid=v2)

def rr_scale_area(r):
    s = r.choice([2, 3, 4, 5, 10]); area = r.choice([6, 8, 12, 15, 18, 20, 24])
    real = r.choice([50, 100, 200, 250])
    stem = f"On a blueprint, $1$ centimeter represents ${real}$ centimeters. A room has an area of ${area}$ square centimeters on the blueprint. What is the actual area of the room in square meters? (1 meter $= 100$ centimeters)"
    actual = F(area * real * real, 10000)
    ex = f"Areas scale by the square of the length scale: ${area} \\times {real}^2 = {area*real*real:,}$ square centimeters. One square meter is $100^2 = 10{{,}}000$ square centimeters, so the area is ${num(actual)}$ square meters.".replace(",", "{,}") if area*real*real >= 1000 else ""
    ex = f"Areas scale by the square of the length scale: ${area} \\times {real}^2 = {num(area*real*real)}$ square centimeters. One square meter is $100^2 = 10{{,}}000$ square centimeters, so the area is ${num(actual)}$ square meters."
    return item(RR, "Scale drawings: area scales by the square", 4, ["units"], stem, ex, grid=actual)

def rr_density(r):
    d = r.choice([F(27, 10), F(79, 10), F(19, 2), F(5, 2), F(3, 2), F(9, 10)])
    side = r.choice([2, 3, 4, 5, 10])
    mass = d * side ** 3
    stem = f"A solid cube of a material with density ${num(d)}$ grams per cubic centimeter has edges of length ${side}$ centimeters. What is the mass of the cube, in grams?"
    ex = f"Volume $= {side}^3 = {side**3}$ cubic centimeters. Mass $=$ density $\\times$ volume $= {num(d)} \\times {side**3} = {num(mass)}$ grams."
    return item(RR, "Density, volume, and mass", 2, ["units"], stem, ex, grid=mass)

def rr_proportion(r):
    a, b = r.choice([(3, 45), (4, 60), (5, 35), (6, 90), (7, 56), (8, 120)])
    c = r.randint(9, 30)
    ans = F(b * c, a)
    if ans.denominator != 1: raise Retry()
    ctx = r.choice([("A printer prints", "pages in", "minutes", "minutes", "pages"), ("A recipe uses", "grams of flour for every", "eggs", "eggs", "grams of flour")])
    stem = f"A cyclist rides ${b}$ kilometers in ${a}$ hours at a constant speed. At this speed, how many kilometers does the cyclist ride in ${c}$ hours?"
    ex = f"Speed $= {b} \\div {a} = {num(F(b, a))}$ kilometers per hour, so in ${c}$ hours the cyclist rides ${num(F(b, a))} \\times {c} = {num(ans)}$ kilometers."
    return item(RR, "Unit rate, then scale up", 1, ["setup"], stem, ex, grid=ans)

# ---------- percentages ----------
def pc_successive(r):
    p, q = r.choice([(20, 20), (25, 20), (10, 10), (50, 50), (30, 10), (40, 25), (20, 25), (60, 40)])
    up_first = r.random() < .5
    net = (1 + F(p, 100)) * (1 - F(q, 100)) if up_first else (1 - F(p, 100)) * (1 + F(q, 100))
    pct = (net - 1) * 100
    stem = f"The price of a jacket was {'increased' if up_first else 'decreased'} by ${p}\\%$, and then the new price was {'decreased' if up_first else 'increased'} by ${q}\\%$. The final price is what percent of the original price?"
    ans = net * 100
    ex = f"Multiply the factors: ${float(1 + (p if up_first else -p)/100):g} \\times {float(1 + (-q if up_first else q)/100):g} = {float(net):g}$, so the final price is ${num(ans)}\\%$ of the original. The changes don't cancel because the second percent applies to a different amount."
    return item(PC, "Successive percent changes", 3, ["percent"], stem, ex, grid=ans)

def pc_original(r):
    d = r.choice([15, 20, 25, 30, 35, 40, 60]); orig = r.choice([40, 60, 80, 120, 160, 200, 240, 360])
    sale = orig * (100 - d) // 100
    if sale * 100 != orig * (100 - d): raise Retry()
    stem = f"After a ${d}\\%$ discount, a pair of headphones costs ${sale}$ dollars. What was the price, in dollars, before the discount?"
    ex = f"The sale price is ${100-d}\\%$ of the original: ${float((100-d)/100):g}p = {sale}$, so $p = {orig}$. Adding ${d}\\%$ of ${sale}$ back on gives the wrong answer, because the discount was taken from the original price."
    return item(PC, "Working backward from a discount", 2, ["percent"], stem, ex, correct=orig, wrongs=[round(sale * (1 + d / 100), 2), sale + d, round(sale / (d / 100), 2)], fmt=lambda v: f"${num(v) if not isinstance(v, float) else f'{v:g}'}$")

def pc_chain(r):
    p, q = r.choice([(40, 50), (20, 30), (60, 25), (75, 80), (150, 40), (120, 50), (30, 70)])
    ans = F(p * q, 100)
    stem = f"The number $a$ is ${p}\\%$ of $b$, and $b$ is ${q}\\%$ of $c$. The number $a$ is what percent of $c$?"
    ex = f"$a = {float(p/100):g}b$ and $b = {float(q/100):g}c$, so $a = {float(p/100):g}({float(q/100):g}c) = {float(p*q/10000):g}c$, which is ${num(ans)}\\%$ of $c$."
    return item(PC, "A percent of a percent", 3, ["percent"], stem, ex, grid=ans)

def pc_overlap(r):
    t = r.choice([400, 500, 600, 800, 1200]); a = r.choice([30, 40, 45, 60]); b = r.choice([20, 25, 50])
    both = t * a * b // 10000
    if both * 10000 != t * a * b: raise Retry()
    stem = f"Of the ${t}$ students at a school, ${a}\\%$ play a sport. Of the students who play a sport, ${b}\\%$ are also in the band. How many students both play a sport and are in the band?"
    ex = f"Players: ${float(a/100):g} \\times {t} = {t*a//100}$. Of those, ${b}\\%$ are in the band: ${float(b/100):g} \\times {t*a//100} = {both}$."
    return item(PC, "Percent of a subgroup", 2, ["percent"], stem, ex, grid=both)

def pc_change_back(r):
    p = r.choice([20, 25, 50, 60, 100, 150])
    back = F(p, 100 + p) * 100
    stem = f"A stock's price rose by ${p}\\%$. By what percent must the new price fall to return to the original price?"
    ex = f"Let the original be $100$. The new price is ${100+p}$. Falling back to $100$ is a drop of ${p}$ out of ${100+p}$: $\\dfrac{{{p}}}{{{100+p}}} = {num(back)}\\%$. It is less than ${p}\\%$ because the drop is measured from a bigger number."
    return item(PC, "Undoing a percent increase", 4, ["percent"], stem, ex, grid=back)

# ---------- one-variable data ----------
def d1_add_value(r):
    n, m = r.randint(5, 14), r.randint(60, 90)
    newm = r.randint(m - 4, m + 5)
    x = newm * (n + 1) - n * m
    if x < 0 or x > 100 or newm == m: raise Retry()
    stem = f"The mean score of ${n}$ students on a quiz was ${m}$. After one more student took the quiz, the mean score of all ${n+1}$ students was ${newm}$. What was the new student's score?"
    ex = f"Totals: ${n} \\times {m} = {n*m}$ before and ${n+1} \\times {newm} = {newm*(n+1)}$ after. The new score is the difference: ${x}$."
    return item(D1, "Missing value from a changed mean", 2, ["setup"], stem, ex, grid=x)

def d1_combined_mean(r):
    n1, n2 = r.randint(10, 30), r.randint(10, 30)
    m1, m2 = r.randint(60, 80), r.randint(75, 95)
    cm = F(n1 * m1 + n2 * m2, n1 + n2)
    if cm.denominator not in (1, 2, 4, 5): raise Retry()
    stem = f"A class of ${n1}$ students had a mean test score of ${m1}$, and a class of ${n2}$ students had a mean score of ${m2}$ on the same test. What is the mean score of all ${n1+n2}$ students?"
    ex = f"Combine totals, not means: $\\dfrac{{{n1}({m1}) + {n2}({m2})}}{{{n1 + n2}}} = \\dfrac{{{n1*m1 + n2*m2}}}{{{n1+n2}}} = {num(cm)}$. Averaging ${m1}$ and ${m2}$ only works when the classes are the same size."
    return item(D1, "Weighted mean of two groups", 3, ["concept"], stem, ex, grid=cm)

def d1_freq_median(r):
    vals = sorted(r.sample(range(1, 9), 5)); freqs = [r.randint(1, 9) for _ in vals]
    N = sum(freqs); data = [v for v, f in zip(vals, freqs) for _ in range(f)]
    med = F(data[(N - 1) // 2] + data[N // 2], 2)
    stem = f"The frequency table shows the number of books read last month by each student in a group. What is the median number of books read?"
    ex = f"There are ${N}$ students. The median is the {'middle value, the ' + str((N+1)//2) + 'th' if N % 2 else 'average of the ' + str(N//2) + 'th and ' + str(N//2 + 1) + 'th values'} when the data are listed in order. Counting through the frequencies gives ${num(med)}$. Note that the median is a data value (or the average of two), not a frequency."
    it = item(D1, "Median from a frequency table", 3, ["misread"], stem, ex, grid=med)
    it["figure"] = table("", ["Books read", "Number of students"], [[str(v), str(f)] for v, f in zip(vals, freqs)])
    return it

def d1_outlier_effect(r):
    data = sorted(r.sample(range(10, 40), 7)); out = r.choice([90, 120, 150, 5, 0])
    if out < 10: data = sorted(r.sample(range(40, 70), 7))
    big = out > data[-1]
    stem = f"A data set consists of the values {', '.join(str(x) for x in data)}. The value ${out}$ is then added to the data set. Which statement about the new data set is true?"
    right = f"The mean {'increases' if big else 'decreases'} more than the median does."
    wr = [f"The median {'increases' if big else 'decreases'} more than the mean does.", "The mean and the median change by the same amount.", "The mean changes but the median stays exactly the same."]
    om, nm = F(sum(data), 7), F(sum(data) + out, 8)
    omed, nmed = data[3], F(data[3] + data[4] if big else data[2] + data[3], 2)
    if nmed == omed: raise Retry()
    ex = f"The mean moves from ${num(om)}$ to ${num(nm)}$, a big shift, because it uses every value. The median moves only from ${omed}$ to ${num(nmed)}$, because it depends on position, and one extreme value shifts the middle by only half a step."
    return item(D1, "An extreme value pulls the mean, not the median", 3, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def d1_sd_compare(r):
    c = r.randint(20, 80); s1 = r.choice([2, 3, 4, 5])
    A = [c - 2 * s1, c - s1, c, c + s1, c + 2 * s1]
    B = [c - s1, c, c, c, c + s1]
    stem = f"Data set A is {', '.join(map(str, A))}. Data set B is {', '.join(map(str, B))}. Which statement correctly compares the two data sets?"
    right = "They have the same mean, and A has a greater standard deviation."
    wr = ["They have the same mean, and B has a greater standard deviation.", "They have the same mean and the same standard deviation.", "A has a greater mean and a greater standard deviation."]
    ex = f"Both are centered at ${c}$, so the means are equal. A's values sit farther from ${c}$ (up to ${2*s1}$ away) while B's cluster at ${c}$, so A is more spread out and has the greater standard deviation."
    return item(D1, "Same center, different spread", 2, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

# ---------- two-variable data ----------
def d2_interpret(r):
    b = r.choice([1.8, 2.4, 3.5, 0.6, 12.5, 4.2]); a = r.choice([5, 12, 20, 35, 48])
    ctx = r.choice([("the predicted height, in centimeters, of a plant", "days after planting", "centimeters", "day"),
                    ("the predicted price, in dollars, of a ticket", "weeks before the event", "dollars", "week"),
                    ("the predicted number of visitors to a museum", "degrees Celsius of the day's high temperature", "visitors", "degree")])
    stem = f"A scatterplot of data is modeled by the line of best fit $y = {a} + {b:g}x$, where $y$ is {ctx[0]} and $x$ is the number of {ctx[1]}. Which is the best interpretation of ${b:g}$?"
    right = f"For each additional {ctx[3]}, the model predicts an increase of ${b:g}$ {ctx[2]}."
    wr = [f"For each additional {ctx[3]}, the {ctx[2].split()[0]} increases by exactly ${b:g}$ for every data point.", f"The model predicts ${b:g}$ {ctx[2]} when $x = 0$.", f"The model predicts ${a}$ {ctx[2]} for each additional {ctx[3]}."]
    ex = f"The slope of a line of best fit is the predicted change in $y$ per unit of $x$. It is a prediction, not an exact rule for every point, and ${a}$ (not ${b:g}$) is the predicted value at $x = 0$."
    return item(D2, "Slope of a line of best fit", 2, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def d2_predict(r):
    a, b = r.choice([(2.5, 1.2), (12, 0.8), (40, -1.5), (3, 2.25), (100, -4)])
    x = r.choice([10, 12, 15, 20, 24, 30])
    y = a + b * x
    stem = f"The line of best fit for a set of data is $y = {a:g} {'+' if b>0 else '-'} {abs(b):g}x$. One data point is $({x}, {y + r.choice([-3, -2, 2, 3, 4]):g})$. What value does the line of best fit predict for $y$ when $x = {x}$?"
    ex = f"Substitute: $y = {a:g} {'+' if b>0 else '-'} {abs(b):g}({x}) = {y:g}$. The data point's actual $y$-value doesn't matter; the question asks for the model's prediction."
    return item(D2, "Model prediction versus an actual point", 2, ["misread"], stem, ex, grid=F(y).limit_denominator(100))

def d2_exp_model(r):
    a = r.choice([50, 80, 120, 200]); b = r.choice([F(3, 2), 2, F(5, 4), F(6, 5)]); x = r.choice([2, 3])
    y = a * b ** x
    if y.denominator != 1: raise Retry()
    stem = f"An exponential model for a data set is $y = {a}({float(b):g})^x$. According to the model, what is the value of $y$ when $x = {x}$?"
    ex = f"$y = {a}({float(b):g})^{{{x}}} = {a} \\times {float(b**x):g} = {num(y)}$."
    return item(D2, "Evaluating an exponential model", 2, ["concept"], stem, ex, grid=y)

# ---------- probability ----------
def pr_table(r):
    a, b, c, d = [r.randint(8, 60) for _ in range(4)]
    rowlab = r.choice([("Grade 10", "Grade 11"), ("Morning", "Evening"), ("Online", "In person")])
    collab = r.choice([("Yes", "No"), ("Passed", "Did not pass")])
    ask = r.choice(["given_row", "given_col"])
    tab = table("", ["", collab[0], collab[1], "Total"], [[rowlab[0], a, b, a + b], [rowlab[1], c, d, c + d], ["Total", a + c, b + d, a + b + c + d]])
    if ask == "given_row":
        p = F(c, c + d)
        stem = f"The table summarizes responses from a survey. If one of the {rowlab[1]} respondents is selected at random, what is the probability that the respondent answered \"{collab[0]}\"?"
        ex = f"Restrict to the {rowlab[1]} row: ${c}$ of its ${c + d}$ respondents answered \"{collab[0]}\", so the probability is $\\dfrac{{{c}}}{{{c+d}}}$. Dividing by the grand total ${a+b+c+d}$ answers a different question."
    else:
        p = F(c, a + c)
        stem = f"The table summarizes responses from a survey. If one of the respondents who answered \"{collab[0]}\" is selected at random, what is the probability that the respondent is in the {rowlab[1]} group?"
        ex = f"Restrict to the \"{collab[0]}\" column: ${c}$ of its ${a + c}$ respondents are in the {rowlab[1]} group, so the probability is $\\dfrac{{{c}}}{{{a+c}}}$."
    it = item(PR, "Conditional probability from a two-way table", 3, ["misread"], stem, ex, grid=p)
    it["figure"] = tab
    return it

def pr_no_replace(r):
    red, blue = r.randint(3, 9), r.randint(3, 9)
    n = red + blue
    p = F(red, n) * F(red - 1, n - 1)
    stem = f"A bag contains ${red}$ red tiles and ${blue}$ blue tiles. Two tiles are drawn at random without replacement. What is the probability that both tiles are red?"
    ex = f"First draw: $\\dfrac{{{red}}}{{{n}}}$. One red tile is gone, so the second draw is $\\dfrac{{{red-1}}}{{{n-1}}}$. Multiply: ${num(p)}$."
    return item(PR, "Two draws without replacement", 3, ["concept"], stem, ex, grid=p)

def pr_complement(r):
    p = r.choice([F(1, 6), F(1, 4), F(1, 5), F(1, 3), F(2, 5)]); n = r.choice([2, 3])
    ans = 1 - (1 - p) ** n
    stem = f"Each time a game is played, the probability of winning a prize is ${num(p)}$, independent of other plays. If the game is played ${n}$ times, what is the probability of winning at least one prize?"
    ex = f"Use the complement: the chance of no prizes is $\\left({num(1 - p)}\\right)^{{{n}}} = {num((1-p)**n)}$, so the chance of at least one is $1 - {num((1-p)**n)} = {num(ans)}$."
    return item(PR, "At least one: use the complement", 4, ["concept"], stem, ex, grid=ans)

# ---------- inference & claims ----------
def in_moe(r):
    est, moe = r.choice([(42, 3), (58, 4), (31, 2.5), (65, 3.5), (24, 2)])
    stem = f"A random sample of residents of a city was surveyed, and ${est}\\%$ said they support a new park. The margin of error for the estimate is ${moe:g}$ percentage points. Which conclusion is most appropriate?"
    right = f"It is plausible that between ${est - moe:g}\\%$ and ${est + moe:g}\\%$ of all residents of the city support the new park."
    wr = [f"Exactly ${est}\\%$ of all residents of the city support the new park.", f"Between ${est - moe:g}\\%$ and ${est + moe:g}\\%$ of residents of every city in the country support new parks.", f"The true percent of residents who support the park cannot be greater than ${est}\\%$."]
    ex = "A margin of error gives a range of plausible values for the whole population the sample came from. It doesn't make the estimate exact, and it can't be extended beyond that city."
    return item(IN, "What a margin of error allows you to say", 3, ["scope"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

def in_moe_size(r):
    stem = "Two researchers estimate the same population mean using random samples. Researcher A uses a sample of 200 people and Researcher B uses a sample of 800 people from the same population. Which statement is most likely true?"
    right = "Researcher B's estimate has a smaller margin of error."
    wr = ["Researcher A's estimate has a smaller margin of error.", "Both estimates have the same margin of error because they come from the same population.", "Researcher B's estimate must equal the population mean exactly."]
    ex = "Larger random samples give more precise estimates, so the margin of error shrinks as the sample size grows. No sample guarantees an exact match with the population."
    it = item(IN, "Sample size and precision", 2, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)
    return it

def cl_causation(r):
    ctx = r.choice([("students who chose to use a study app", "higher test scores", "Students were not randomly assigned to use the app."),
                    ("people who chose to drink green tea daily", "lower blood pressure", "The people chose whether to drink green tea."),
                    ("schools that chose to start later in the morning", "higher attendance", "The schools chose their own start times.")])
    design = r.choice(["observational", "random"])
    if design == "observational":
        stem = f"A study found that {ctx[0]} had, on average, {ctx[1]} than those who did not. {ctx[2]} Which conclusion is best supported?"
        right = f"There is an association, but the study does not show that one causes the other."
        wr = [f"The study proves that the behavior causes {ctx[1]}.", "The results apply only to the single person with the highest value.", "There is no relationship between the two variables."]
        ex = "Without random assignment, other differences between the groups could explain the result, so the study shows an association, not cause and effect."
    else:
        stem = f"Researchers randomly assigned volunteers to two groups, and one group was given the treatment. The treated group showed {ctx[1]} on average. The volunteers were not a random sample of any larger population. Which conclusion is best supported?"
        right = "The treatment likely caused the difference for these volunteers, but the result may not generalize to a larger population."
        wr = ["The treatment causes the difference for everyone in the country.", "The study shows only an association, not causation.", "No conclusion can be drawn about the volunteers."]
        ex = "Random assignment supports a cause-and-effect conclusion for the people studied. Generalizing to a population requires random sampling from it, which didn't happen."
    return item(CL, "Random assignment versus random sampling", 3, ["scope"], stem, ex, correct=right, wrongs=wr, fmt=lambda s: s)

TEMPLATES = [
    (rr_units, 10), (rr_area_units, 10), (rr_ratio_part, 12), (rr_work, 10), (rr_mix, 10), (rr_scale_area, 10), (rr_density, 10), (rr_proportion, 6),
    (pc_successive, 10), (pc_original, 10), (pc_chain, 8), (pc_overlap, 8), (pc_change_back, 6),
    (d1_add_value, 10), (d1_combined_mean, 10), (d1_freq_median, 10), (d1_outlier_effect, 8), (d1_sd_compare, 6),
    (d2_interpret, 10), (d2_predict, 10), (d2_exp_model, 6),
    (pr_table, 14), (pr_no_replace, 10), (pr_complement, 8),
]
