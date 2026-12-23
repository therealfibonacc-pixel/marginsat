"""Command of Evidence (Quantitative): generated so every number in every choice is computed from the table."""
import random
SHUFFLE = True
R = random.Random("coeq-margin-2026")

def table(caption, head, rows):
    h = "".join(f'<th scope="col">{x}</th>' for x in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tablewrap"><table class="data"><caption>{caption}</caption><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

def fmt(x):
    return (f"{x:,.2f}".rstrip("0").rstrip(".")) if isinstance(x, float) else f"{x:,}"

ITEMS = []
PL = {"variety": "varieties", "species": "species", "strain": "strains", "kind": "kinds"}
import collections, re as _re
SEEN, CNT = set(), collections.Counter()
def add(sub, t, tr, p, q, fig, c, e):
    key = _re.sub(r"\W+", "", p + q).lower()[:140]
    if key in SEEN: return
    SEEN.add(key); CNT[sub] += 1
    ITEMS.append(dict(s="COEQ", sub=sub, t=t, tr=tr, p=p, q=q, fig=fig, c=c, a="A", e=e))
def upto(n, sub):
    for k in range(n * 10):
        if CNT[sub] >= n: return
        yield k

# ---------- 1. share lost vs. amount lost (the classic trap) ----------
CTX1 = [
 ("plant physiologist", "two varieties of rice", "variety", "Mean Grain Yield (tons per hectare)", "Normal watering", "Drought", "drought tolerant", "yield"),
 ("ecologist", "two species of coral", "species", "Mean Growth (millimeters per year)", "Normal temperature", "Heat wave", "heat tolerant", "growth"),
 ("agronomist", "two strains of wheat", "strain", "Mean Yield (bushels per acre)", "Standard soil", "Salty soil", "salt tolerant", "yield"),
 ("marine biologist", "two kinds of seagrass", "kind", "Mean Shoot Density (shoots per square meter)", "Clear water", "Cloudy water", "tolerant of low light", "shoot density"),
 ("forester", "two species of pine", "species", "Mean Height Growth (centimeters per year)", "Average rainfall", "Low rainfall", "drought tolerant", "growth"),
]
for k in upto(16, "Share lost, not amount lost"):
    who, things, unit, cap, c1, c2, trait, meas = CTX1[k % len(CTX1)]
    names = R.choice([("K", "M"), ("A", "B"), ("Delta", "Sigma"), ("R-4", "T-9"), ("Gold", "Coastal")])
    while True:
        a1 = R.choice([5, 6, 8, 10, 12, 15, 20, 40, 50]); b1 = a1 + R.choice([1, 2, 3, 4, 5]) * (a1 // 5)
        la = R.choice([10, 15, 20, 25]); lb = R.choice([30, 35, 40, 50])
        a2, b2 = a1 * (100 - la) / 100, b1 * (100 - lb) / 100
        if a2 > b2 or b1 - b2 <= a1 - a2: continue  # want: B still... ensure A loses less share
        break
    A, B = names
    name = R.choice(["Nadia Petrov", "Kofi Mensah", "Lucía Romero", "Ingrid Solberg", "Arjun Mehta", "Mei Tanaka", "Tomás Ortega", "Amara Eze"])
    last = name.split()[-1]
    p = (f"{who.capitalize()} {name} grew {things} under two conditions and measured {meas}. "
         f"{last} concluded that {unit} {A} is more {trait} than {unit} {B}: although {A} has lower {meas} than {B} under normal conditions, "
         f"it loses a smaller share of its {meas} under stress.")
    fig = table(cap, [unit.capitalize(), c1, c2], [[A, fmt(a1), fmt(a2)], [B, fmt(b1), fmt(b2)]])
    q = f"Which choice most effectively uses data from the table to support {last}'s conclusion?"
    right = f"Under the {c2.lower()} condition, {A}'s {meas} fell by {la}% from its normal level, while {B}'s fell by {lb}%."
    w1 = f"Under the {c1.lower()} condition, {B}'s {meas} was {fmt(b1 - a1)} higher than {A}'s."
    w2 = f"Under the {c2.lower()} condition, {A}'s {meas} was {fmt(a2)}, while {B}'s was {fmt(b2)}."
    w3 = f"Both {PL[unit]} had lower {meas} under the {c2.lower()} condition than under the {c1.lower()} condition."
    e = (f"The conclusion is about the <i>share</i> lost. {A}: {fmt(round(a1 - a2, 2))} out of {fmt(a1)} is {la}%. {B}: {fmt(round(b1 - b2, 2))} out of {fmt(b1)} is {lb}%. "
         f"Only the first choice compares shares. The others give accurate numbers that don't address the proportion lost.")
    add("Share lost, not amount lost", 4, ["half"], p, q, fig, [right, w1, w2, w3], e)

# ---------- 2. claim about a trend over years ----------
CTX2 = [
 ("Annual Visitors to Three National Parks (thousands)", ["Park"], "number of visitors"),
 ("Bird Counts at Three Wetland Sites", ["Site"], "bird count"),
 ("Average Monthly Rainfall in Three Cities (millimeters)", ["City"], "rainfall"),
 ("Students Enrolled in Computer Science at Three Schools", ["School"], "enrollment"),
]
for k in upto(16, "'Only' and 'every' in a trend claim"):
    cap, head, meas = CTX2[k % len(CTX2)]
    years = [2010, 2014, 2018, 2022] if k % 2 else [2005, 2010, 2015, 2020]
    labels = R.sample(["North", "South", "East", "West", "Ridge", "Delta", "Harbor", "Valley"], 3)
    rows, kinds = [], ["up", "down", "mixed"]; R.shuffle(kinds)
    for lab, kind in zip(labels, kinds):
        base = R.randint(20, 90)
        if kind == "up": vals = sorted(R.sample(range(base, base + 80), 4))
        elif kind == "down": vals = sorted(R.sample(range(base, base + 80), 4), reverse=True)
        else:
            v = sorted(R.sample(range(base, base + 80), 4)); vals = [v[1], v[3], v[0], v[2]]
        rows.append((lab, kind, vals))
    up = next(r for r in rows if r[1] == "up"); down = next(r for r in rows if r[1] == "down"); mix = next(r for r in rows if r[1] == "mixed")
    researcher = R.choice(["A researcher", "An analyst", "A student"])
    p = f"{researcher} examining the data claims that, of the three locations in the table, only {up[0]} showed an increase in {meas} in every period shown."
    fig = table(cap, [head[0]] + [str(y) for y in years], [[r[0]] + [str(v) for v in r[2]] for r in rows])
    q = "Which choice most effectively uses data from the table to support the claim?"
    right = f"{up[0]}'s {meas} rose from {up[2][0]} in {years[0]} to {up[2][1]}, {up[2][2]}, and {up[2][3]}, while {mix[0]} and {down[0]} each had at least one decrease."
    w1 = f"{up[0]}'s {meas} was {up[2][3]} in {years[3]}, higher than in {years[0]}."
    w2 = f"{down[0]}'s {meas} fell in every period, from {down[2][0]} in {years[0]} to {down[2][3]} in {years[3]}."
    w3 = f"{mix[0]}'s {meas} was {mix[2][1]} in {years[1]} and {mix[2][3]} in {years[3]}."
    e = (f"The claim has two parts: {up[0]} increased in <i>every</i> period, and it was the <i>only</i> location to do so. "
         f"The first choice shows both. Comparing only the first and last years doesn't show every period, and the other choices describe single locations without the comparison.")
    add("'Only' and 'every' in a trend claim", 4, ["half"], p, q, fig, [right, w1, w2, w3], e)

# ---------- 3. complete the statement with the right cell ----------
CTX3 = [
 ("Energy Use by Appliance (kilowatt-hours per year)", ["Appliance", "Older model", "Newer model"], ["Refrigerator", "Dishwasher", "Clothes dryer", "Water heater"], "energy use"),
 ("Calories Burned per Hour by Activity", ["Activity", "60 kg person", "80 kg person"], ["Swimming", "Cycling", "Hiking", "Rowing"], "calories burned"),
 ("Average Commute Time (minutes)", ["Mode", "City A", "City B"], ["Bus", "Train", "Car", "Bicycle"], "commute time"),
]
for k in upto(16, "Matching the statement to the right row"):
    cap, head, labs, meas = CTX3[k % len(CTX3)]
    vals = [(R.randint(30, 400), R.randint(30, 400)) for _ in labs]
    diffs = [abs(a - b) for a, b in vals]
    if len(set(diffs)) < 4: continue
    i = diffs.index(max(diffs))
    fig = table(cap, head, [[l, str(a), str(b)] for l, (a, b) in zip(labs, vals)])
    art = "" if k % 3 == 1 else "the "
    p = f"A report on the data notes that {art}{labs[i].lower()} showed the largest difference in {meas} between the two columns in the table: ___"
    q = "Which choice most effectively uses data from the table to complete the statement?"
    a, b = vals[i]
    right = f"{a} for the {head[1].lower()} compared with {b} for the {head[2].lower()}."
    others = [j for j in range(4) if j != i]
    ch = [right] + [f"{vals[j][0]} for the {head[1].lower()} compared with {vals[j][1]} for the {head[2].lower()}." for j in others[:3]]
    e = f"The {labs[i].lower()} row differs by {diffs[i]}, the largest gap in the table. The other choices quote real values, but from other rows, so they don't describe {art}{labs[i].lower()}."
    p = p.replace("___", "___")
    add("Matching the statement to the right row", 3, ["misread"], p, q, fig, ch, e)

# ---------- 4. weaken a claim with data ----------
CTX4 = [("Reading Scores Before and After a Program", "students in the program", "Average score"), ("Tree Seedling Survival After Planting", "seedlings planted with mulch", "Survival rate (%)"), ("Quiz Scores Before and After a Tutoring Program", "students who received tutoring", "Average quiz score")]
for k in upto(14, "Data that weaken a causal claim"):
    cap, grp, col = CTX4[k % 3]
    g1 = R.randint(50, 80); g2 = g1 + R.randint(4, 12); c1 = g1 + R.randint(-3, 3); c2 = c1 + (g2 - g1) + R.randint(-1, 2)
    if c2 - c1 < g2 - g1 - 1: continue
    fig = table(cap, ["Group", "Start", "End"], [["Program group", str(g1), str(g2)], ["Comparison group", str(c1), str(c2)]])
    p = f"A school official claims that a new program caused the improvement seen among {grp}, since the program group's results rose from {g1} to {g2}."
    q = "Which choice best describes data from the table that weaken the official's claim?"
    right = f"The comparison group, which did not take part in the program, improved by about as much, rising from {c1} to {c2}."
    w1 = f"The program group's results rose by {g2 - g1} points from the start to the end."
    w2 = f"The program group ended with a result of {g2}."
    w3 = f"Both groups began with results between {min(g1, c1)} and {max(g1, c1)}."
    e = f"If a group without the program improved just as much ({c2 - c1} versus {g2 - g1}), the program may not be the cause. The other choices describe the program group's gain or the starting points, which don't challenge the claim."
    if len(set([right, w1, w2, w3])) < 4: continue
    add("Data that weaken a causal claim", 4, ["reverse"], p, q, fig, [right, w1, w2, w3], e)

# ---------- 5. percent vs. count in a survey table ----------
for k in upto(14, "Rate versus raw count"):
    n1, n2 = R.choice([(200, 800), (150, 600), (300, 900), (250, 1000)])
    p1 = R.choice([40, 45, 50, 55, 60]); p2 = p1 - R.choice([10, 15, 20])
    k1, k2 = n1 * p1 // 100, n2 * p2 // 100
    if k1 >= k2: continue
    groups = R.choice([("Rural residents", "Urban residents"), ("Seniors", "Juniors"), ("Small businesses", "Large businesses")])
    topic = R.choice(["support a new recycling program", "use public transit weekly", "own an electric vehicle", "volunteer monthly"])
    fig = table(f"Survey Results: Respondents Who Said They {topic.title()}", ["Group", "Respondents", "Number who said yes", "Percent who said yes"],
                [[groups[0], str(n1), str(k1), f"{p1}%"], [groups[1], str(n2), str(k2), f"{p2}%"]])
    p = f"A journalist writes that {groups[0].lower()} were more likely than {groups[1].lower()} to {topic}."
    q = "Which choice most effectively uses data from the table to support the journalist's statement?"
    right = f"{p1}% of {groups[0].lower()} said yes, compared with {p2}% of {groups[1].lower()}."
    w1 = f"{k2} {groups[1].lower()} said yes, compared with {k1} {groups[0].lower()}."
    w2 = f"The survey included {n2} {groups[1].lower()} and {n1} {groups[0].lower()}."
    w3 = f"More than {min(p1, p2) - 5}% of each group said yes."
    e = f"\"More likely\" is about rates, not counts. {groups[0]} had the higher percentage ({p1}% versus {p2}%), even though fewer of them said yes in total ({k1} versus {k2}), because fewer were surveyed."
    add("Rate versus raw count", 4, ["misread"], p, q, fig, [right, w1, w2, w3], e)
