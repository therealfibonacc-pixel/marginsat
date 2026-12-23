from core import *
import math as M

AV = "Area and volume"
LT = "Lines, angles, and triangles"
RT = "Right triangles and trigonometry"
CI = "Circles"

# ---------- area and volume ----------
def av_scale_volume(r):
    k = r.choice([2, 3, F(1, 2), F(3, 2), 4]); v = r.choice([12, 18, 24, 40, 54, 64, 81])
    nv = v * k ** 3
    if nv.denominator != 1: raise Retry()
    shape = r.choice(["rectangular prism", "cylinder", "cone", "square pyramid"])
    stem = f"A {shape} has a volume of ${v}$ cubic inches. Every length of the {shape} (each dimension) is multiplied by ${num(k)}$ to make a new {shape}. What is the volume of the new {shape}, in cubic inches?"
    ex = f"Scaling every length by ${num(k)}$ scales volume by $\\left({num(k)}\\right)^3 = {num(F(k)**3)}$. So the new volume is ${v} \\times {num(F(k)**3)} = {num(nv)}$."
    return item(AV, "Volume scales by the cube of the length factor", 3, ["concept"], stem, ex, grid=nv)

def av_cylinder_cone(r):
    rad, h = r.randint(2, 9), r.randint(3, 15)
    which = r.choice(["cone", "cylinder", "sphere"])
    if which == "cone":
        v = F(rad * rad * h, 3); stem = f"A right circular cone has a radius of ${rad}$ centimeters and a height of ${h}$ centimeters. What is the volume of the cone, in cubic centimeters?"
        ex = f"$V = \\tfrac13\\pi r^2 h = \\tfrac13\\pi({rad})^2({h}) = {num(v)}\\pi$."
        wr = [rad * rad * h, F(rad * h, 3) * 2, F(2 * rad * rad * h, 3)]
    elif which == "cylinder":
        v = F(rad * rad * h); stem = f"A right circular cylinder has a diameter of ${2*rad}$ meters and a height of ${h}$ meters. What is the volume of the cylinder, in cubic meters?"
        ex = f"The radius is half the diameter, ${rad}$. $V = \\pi r^2 h = \\pi({rad})^2({h}) = {num(v)}\\pi$."
        wr = [4 * rad * rad * h, 2 * rad * h, 2 * rad * rad * h]
    else:
        v = F(4 * rad ** 3, 3); stem = f"A sphere has a radius of ${rad}$ feet. What is the volume of the sphere, in cubic feet?"
        ex = f"$V = \\tfrac43\\pi r^3 = \\tfrac43\\pi({rad})^3 = {num(v)}\\pi$."
        wr = [4 * rad * rad, F(4 * rad ** 2, 3), rad ** 3]
    return item(AV, f"Volume of a {which}", 2, ["concept"], stem, ex, correct=v, wrongs=wr, fmt=lambda x: f"${num(F(x))}\\pi$")

def av_rect_relation(r):
    w = r.randint(3, 15); extra = r.randint(2, 9); mult = r.choice([2, 3])
    l = mult * w + extra
    P = 2 * (l + w); A = l * w
    stem = f"The length of a rectangle is ${extra}$ more than ${mult}$ times its width. The perimeter of the rectangle is ${P}$ centimeters. What is the area of the rectangle, in square centimeters?"
    ex = f"Let the width be $w$: $2(w + {mult}w + {extra}) = {P}$, so ${2*(mult+1)}w + {2*extra} = {P}$ and $w = {w}$. The length is ${l}$, so the area is ${l} \\times {w} = {A}$."
    return item(AV, "Area from a perimeter condition", 2, ["wrong-goal"], stem, ex, grid=A)

def av_cube(r):
    s = r.randint(2, 9)
    ask = r.choice(["v_from_sa", "sa_from_v"])
    if ask == "v_from_sa":
        stem = f"A cube has a total surface area of ${6*s*s}$ square inches. What is the volume of the cube, in cubic inches?"
        ex = f"Six equal faces: each face is ${6*s*s} \\div 6 = {s*s}$ square inches, so each edge is ${s}$ inches. Volume $= {s}^3 = {s**3}$."
        return item(AV, "Cube: surface area to volume", 2, ["setup"], stem, ex, grid=s ** 3)
    stem = f"A cube has a volume of ${s**3}$ cubic centimeters. What is the total surface area of the cube, in square centimeters?"
    ex = f"Edge $= \\sqrt[3]{{{s**3}}} = {s}$. Surface area $= 6({s})^2 = {6*s*s}$."
    return item(AV, "Cube: volume to surface area", 2, ["setup"], stem, ex, grid=6 * s * s)

def av_triangle_area(r):
    a, b, c = r.choice([(6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (7, 24, 25), (12, 16, 20)])
    h = F(a * b, c)
    stem = f"A right triangle has legs of lengths ${a}$ and ${b}$. What is the length of the altitude drawn from the right angle to the hypotenuse?"
    ex = f"The hypotenuse is $\\sqrt{{{a}^2 + {b}^2}} = {c}$. The area is $\\tfrac12({a})({b}) = {a*b//2}$, and also $\\tfrac12({c})h$. So $h = \\dfrac{{{a*b}}}{{{c}}} = {num(h)}$."
    return item(AV, "Altitude to the hypotenuse, using area twice", 4, ["concept"], stem, ex, grid=h)

def av_composite(r):
    s = r.choice([4, 6, 8, 10, 12])
    stem = f"A square has a side length of ${s}$. A semicircle is drawn on the outside of one side, with that side as its diameter. What is the total area of the figure?"
    ex = f"Square: ${s}^2 = {s*s}$. Semicircle radius ${s//2}$: $\\tfrac12\\pi({s//2})^2 = {num(F(s*s, 8))}\\pi$. Total: ${s*s} + {num(F(s*s, 8))}\\pi$."
    right = f"${s*s} + {num(F(s*s, 8))}\\pi$"
    wr = [f"${s*s} + {num(F(s*s, 4))}\\pi$", f"${s*s} + {num(F(s*s, 2))}\\pi$", f"${s*s} + {s}\\pi$"]
    return item(AV, "Square plus a semicircle", 3, ["half"], stem, ex, correct=right, wrongs=wr, fmt=lambda x: x)

# ---------- lines, angles, triangles ----------
def lt_parallel(r):
    x = r.randint(12, 40); a, b = r.choice([2, 3, 4]), r.choice([1, 2, 3, 5])
    if a == b: raise Retry()
    c = r.randint(-20, 30)
    m1 = a * x + c
    rel = r.choice(["corresponding", "same-side interior"])
    if rel == "corresponding":
        d = m1 - b * x
        stem = f"Two parallel lines are cut by a transversal. Two corresponding angles have measures $({a}x{plus(c)})^\\circ$ and $({b}x{plus(d)})^\\circ$. What is the value of $x$?"
        ex = f"Corresponding angles are equal: ${a}x{plus(c)} = {b}x{plus(d)}$, so ${a-b}x = {d - c}$ and $x = {x}$."
        if not (0 < m1 < 180): raise Retry()
    else:
        d = 180 - m1 - b * x
        stem = f"Two parallel lines are cut by a transversal. Two same-side interior angles have measures $({a}x{plus(c)})^\\circ$ and $({b}x{plus(d)})^\\circ$. What is the value of $x$?"
        ex = f"Same-side interior angles add to $180^\\circ$: ${a+b}x {plus(c+d)} = 180$, so $x = {x}$."
        if not (0 < m1 < 180): raise Retry()
    return item(LT, "Angle pairs with parallel lines", 2, ["concept"], stem, ex, grid=x)

def lt_exterior(r):
    a, b = r.randint(25, 80), r.randint(25, 80)
    if a + b >= 170: raise Retry()
    stem = f"In triangle $PQR$, the measure of angle $P$ is ${a}^\\circ$ and the measure of angle $Q$ is ${b}^\\circ$. Side $QR$ is extended past $R$ to point $S$. What is the measure, in degrees, of angle $PRS$?"
    ex = f"An exterior angle equals the sum of the two remote interior angles: ${a} + {b} = {a+b}$. (Angle $PRQ$ is ${180-a-b}^\\circ$, and it is supplementary to angle $PRS$.)"
    return item(LT, "Exterior angle of a triangle", 2, ["concept"], stem, ex, grid=a + b)

def lt_similar(r):
    k = r.choice([F(3, 2), 2, F(5, 2), 3, F(4, 3), F(5, 3)])
    a = r.randint(2, 12); b = r.randint(3, 14)
    A, B = a * k, b * k
    if A.denominator != 1 or B.denominator != 1: raise Retry()
    stem = f"Triangle $ABC$ is similar to triangle $DEF$, with $A$ corresponding to $D$ and $B$ corresponding to $E$. If $AB = {a}$, $BC = {b}$, and $DE = {num(A)}$, what is the length of $EF$?"
    ex = f"The scale factor from $ABC$ to $DEF$ is $\\dfrac{{DE}}{{AB}} = \\dfrac{{{num(A)}}}{{{a}}} = {num(k)}$. So $EF = {num(k)}({b}) = {num(B)}$."
    return item(LT, "Corresponding sides of similar triangles", 2, ["setup"], stem, ex, grid=B)

def lt_polygon(r):
    n = r.choice([5, 6, 8, 9, 10, 12, 15, 18, 20])
    ask = r.choice(["interior", "sum", "n_from_ext"])
    if ask == "interior":
        v = F(180 * (n - 2), n); stem = f"What is the measure, in degrees, of each interior angle of a regular polygon with ${n}$ sides?"
        ex = f"The interior angles sum to $(n - 2) \\times 180 = {180*(n-2)}$. Divided equally among ${n}$ angles: ${num(v)}$."
    elif ask == "sum":
        v = 180 * (n - 2); stem = f"What is the sum, in degrees, of the interior angles of a polygon with ${n}$ sides?"
        ex = f"$(n - 2) \\times 180 = {n-2} \\times 180 = {v}$."
    else:
        v = n; stem = f"Each exterior angle of a regular polygon measures ${num(F(360, n))}^\\circ$. How many sides does the polygon have?"
        ex = f"The exterior angles of any polygon add to $360^\\circ$, so the number of sides is $360 \\div {num(F(360, n))} = {n}$."
    return item(LT, "Angles of polygons", 3, ["concept"], stem, ex, grid=v)

def lt_isosceles(r):
    v = r.randint(20, 140)
    if (180 - v) % 2: raise Retry()
    stem = f"In isosceles triangle $ABC$, $AB = AC$ and the measure of angle $A$ is ${v}^\\circ$. What is the measure, in degrees, of angle $B$?"
    ex = f"Base angles of an isosceles triangle are equal, and the angles add to $180$: $\\dfrac{{180 - {v}}}{{2}} = {(180-v)//2}$."
    return item(LT, "Base angles of an isosceles triangle", 1, ["concept"], stem, ex, grid=(180 - v) // 2)

# ---------- right triangles and trig ----------
def rt_cofunction(r):
    a, c = r.randint(5, 40), r.randint(5, 40)
    # sin((a x + ?)) = cos(...) -> sum 90
    x = r.randint(3, 15); p, q = r.choice([2, 3, 4]), r.choice([1, 2, 3])
    b = r.randint(-10, 20)
    d = 90 - (p + q) * x - b
    if d < -30 or d > 60: raise Retry()
    stem = f"In a right triangle, $\\sin({p}x{plus(b)})^\\circ = \\cos({q}x{plus(d)})^\\circ$, where both angles are acute. What is the value of $x$?"
    ex = f"$\\sin \\theta = \\cos(90^\\circ - \\theta)$, so the two angles are complementary: ${p}x{plus(b)} + {q}x{plus(d)} = 90$, giving ${p+q}x = {90 - b - d}$ and $x = {x}$."
    return item(RT, "Sine and cosine of complementary angles", 3, ["concept"], stem, ex, grid=x)

def rt_tan_from_sin(r):
    a, b, c = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)])
    if r.random() < .5: a, b = b, a
    stem = f"In right triangle $XYZ$, angle $Z$ is the right angle and $\\sin X = \\dfrac{{{a}}}{{{c}}}$. What is the value of $\\tan X$?"
    ex = f"$\\sin X = \\dfrac{{\\text{{opposite}}}}{{\\text{{hypotenuse}}}}$, so take opposite $= {a}$ and hypotenuse $= {c}$. The adjacent side is $\\sqrt{{{c}^2 - {a}^2}} = {b}$, so $\\tan X = \\dfrac{{{a}}}{{{b}}}$."
    return item(RT, "One trig ratio to another", 3, ["setup"], stem, ex, correct=F(a, b), wrongs=[F(b, a), F(b, c), F(c, b)])

def rt_special(r):
    s = r.choice([4, 6, 8, 10, 12, 14])
    kind = r.choice(["30", "45"])
    if kind == "30":
        stem = f"In a right triangle with a $30^\\circ$ angle, the side opposite the $30^\\circ$ angle has length ${s}$. What is the length of the side opposite the $60^\\circ$ angle?"
        right = f"${s}\\sqrt{{3}}$"; wr = [f"${2*s}$", f"${s}\\sqrt{{2}}$", f"$\\dfrac{{{s}\\sqrt{{3}}}}{{3}}$" if s % 3 else f"${s//3}\\sqrt{{3}}$"]
        ex = f"A $30$-$60$-$90$ triangle has sides in the ratio $1 : \\sqrt{{3}} : 2$. The short leg is ${s}$, so the longer leg is ${s}\\sqrt{{3}}$ (and the hypotenuse is ${2*s}$)."
    else:
        stem = f"An isosceles right triangle has a hypotenuse of length ${s}$. What is the length of each leg?"
        right = f"${s//2}\\sqrt{{2}}$"; wr = [f"${s//2}$", f"${s}\\sqrt{{2}}$", f"${s*s//2}$"]
        ex = f"The sides of a $45$-$45$-$90$ triangle are in the ratio $1 : 1 : \\sqrt{{2}}$, so each leg is $\\dfrac{{{s}}}{{\\sqrt{{2}}}} = {s//2}\\sqrt{{2}}$."
    return item(RT, "Special right triangles", 3, ["concept"], stem, ex, correct=right, wrongs=wr, fmt=lambda x: x)

def rt_distance(r):
    a, b, c = r.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (12, 16, 20), (7, 24, 25)])
    x1, y1 = r.randint(-8, 6), r.randint(-8, 6)
    sx, sy = r.choice([1, -1]), r.choice([1, -1])
    x2, y2 = x1 + sx * a, y1 + sy * b
    stem = f"What is the distance between the points $({x1}, {y1})$ and $({x2}, {y2})$ in the $xy$-plane?"
    ex = f"The horizontal change is ${a}$ and the vertical change is ${b}$, so the distance is $\\sqrt{{{a}^2 + {b}^2}} = \\sqrt{{{c*c}}} = {c}$."
    return item(RT, "Distance as a hypotenuse", 2, ["setup"], stem, ex, grid=c)

def rt_radians(r):
    deg = r.choice([30, 45, 60, 120, 135, 150, 210, 225, 240, 270, 300, 315])
    rad = F(deg, 180)
    ask = r.choice(["to_rad", "to_deg"])
    if ask == "to_deg":
        stem = f"An angle measures $\\dfrac{{{rad.numerator if rad.numerator != 1 else ''}\\pi}}{{{rad.denominator}}}$ radians. What is the measure of the angle in degrees?"
        ex = f"Multiply by $\\dfrac{{180^\\circ}}{{\\pi}}$: $\\dfrac{{{rad.numerator if rad.numerator != 1 else ''}\\pi}}{{{rad.denominator}}} \\cdot \\dfrac{{180}}{{\\pi}} = {deg}$."
        return item(RT, "Radians to degrees", 2, ["units"], stem, ex, grid=deg)
    stem = f"An angle measures ${deg}^\\circ$. Its measure in radians is $k\\pi$. What is the value of $k$?"
    ex = f"Multiply by $\\dfrac{{\\pi}}{{180}}$: ${deg} \\cdot \\dfrac{{\\pi}}{{180}} = {num(rad)}\\pi$, so $k = {num(rad)}$."
    return item(RT, "Degrees to radians", 3, ["units"], stem, ex, grid=rad)

def rt_ladder(r):
    a, b, c = r.choice([(6, 8, 10), (5, 12, 13), (9, 12, 15), (12, 16, 20), (8, 15, 17), (15, 20, 25)])
    stem = f"A ${c}$-foot ladder leans against a vertical wall. The bottom of the ladder is ${a}$ feet from the base of the wall. How high up the wall, in feet, does the top of the ladder reach?"
    ex = f"The ladder is the hypotenuse: $h = \\sqrt{{{c}^2 - {a}^2}} = \\sqrt{{{c*c - a*a}}} = {b}$."
    return item(RT, "Pythagorean theorem in context", 1, ["setup"], stem, ex, grid=b)

def rt_trig_height(r):
    a, b, c = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)])
    k = r.choice([2, 3, 4, 5, 10])
    stem = f"From a point on level ground ${b*k}$ meters from the base of a tree, the angle of elevation to the top of the tree is $\\theta$, where $\\tan\\theta = \\dfrac{{{a}}}{{{b}}}$. How tall is the tree, in meters?"
    ex = f"$\\tan\\theta = \\dfrac{{\\text{{height}}}}{{\\text{{distance}}}}$, so height $= {b*k} \\times \\dfrac{{{a}}}{{{b}}} = {a*k}$."
    return item(RT, "Angle of elevation with tangent", 2, ["setup"], stem, ex, grid=a * k)

# ---------- circles ----------
def ci_complete_square(r):
    h, k, rad = r.randint(-7, 7), r.randint(-7, 7), r.randint(2, 9)
    D, E = -2 * h, -2 * k
    Fc = h * h + k * k - rad * rad
    ask = r.choice(["r", "h", "k"])
    eq = f"x^2 + y^2{(' + ' + str(D) + 'x') if D>0 else (' - ' + str(-D) + 'x') if D<0 else ''}{(' + ' + str(E) + 'y') if E>0 else (' - ' + str(-E) + 'y') if E<0 else ''}{plus(Fc) if Fc else ''} = 0"
    if ask == "r":
        stem = f"The equation ${eq}$ defines a circle in the $xy$-plane. What is the radius of the circle?"; ans = rad
    elif ask == "h":
        if h == 0: raise Retry()
        stem = f"The equation ${eq}$ defines a circle in the $xy$-plane. What is the $x$-coordinate of the center of the circle?"; ans = h
    else:
        if k == 0: raise Retry()
        stem = f"The equation ${eq}$ defines a circle in the $xy$-plane. What is the $y$-coordinate of the center of the circle?"; ans = k
    ex = f"Complete the square in $x$ and in $y$: $(x{plus(-h)})^2 + (y{plus(-k)})^2 = {h*h} + {k*k}{plus(-Fc)} = {rad*rad}$. The center is $({h}, {k})$ and the radius is $\\sqrt{{{rad*rad}}} = {rad}$."
    return item(CI, "Circle equation by completing the square", 3 if ask != "r" else 4, ["sign"], stem, ex, grid=ans)

def ci_arc_sector(r):
    rad = r.choice([3, 4, 5, 6, 8, 9, 10, 12]); ang = r.choice([30, 40, 45, 60, 72, 90, 120, 135, 150])
    ask = r.choice(["arc", "sector"])
    frac = F(ang, 360)
    if ask == "arc":
        v = frac * 2 * rad; stem = f"A circle has a radius of ${rad}$. What is the length of an arc of the circle intercepted by a central angle of ${ang}^\\circ$?"
        ex = f"The arc is $\\dfrac{{{ang}}}{{360}} = {num(frac)}$ of the circumference $2\\pi({rad}) = {2*rad}\\pi$: ${num(frac)} \\times {2*rad}\\pi = {num(v)}\\pi$."
        wr = [frac * rad * rad, frac * rad, v * 2]
    else:
        v = frac * rad * rad; stem = f"A circle has a radius of ${rad}$. What is the area of a sector of the circle with a central angle of ${ang}^\\circ$?"
        ex = f"The sector is $\\dfrac{{{ang}}}{{360}} = {num(frac)}$ of the circle's area $\\pi({rad})^2 = {rad*rad}\\pi$: ${num(frac)} \\times {rad*rad}\\pi = {num(v)}\\pi$."
        wr = [frac * 2 * rad, frac * rad, v * 2]
    return item(CI, f"{'Arc length' if ask == 'arc' else 'Sector area'} from a central angle", 2, ["half"], stem, ex, correct=v, wrongs=wr, fmt=lambda x: f"${num(F(x))}\\pi$")

def ci_inscribed(r):
    c = r.choice([40, 50, 64, 70, 80, 96, 100, 110, 124, 140])
    ask = r.choice(["inscribed", "central"])
    if ask == "inscribed":
        stem = f"Points $A$, $B$, and $C$ lie on a circle with center $O$. If the measure of central angle $AOB$ is ${c}^\\circ$ and $C$ is on the major arc, what is the measure, in degrees, of inscribed angle $ACB$?"
        ex = f"An inscribed angle is half the central angle that intercepts the same arc: ${c} \\div 2 = {c//2}$."
        return item(CI, "Inscribed angle is half the central angle", 2, ["concept"], stem, ex, grid=c // 2)
    stem = f"Points $A$, $B$, and $C$ lie on a circle with center $O$, and $C$ is on the major arc. If inscribed angle $ACB$ measures ${c//2}^\\circ$, what is the measure, in degrees, of central angle $AOB$?"
    ex = f"The central angle is twice the inscribed angle on the same arc: $2 \\times {c//2} = {c}$."
    return item(CI, "Central angle from an inscribed angle", 2, ["concept"], stem, ex, grid=c)

def ci_tangent(r):
    a, b, c = r.choice([(5, 12, 13), (8, 15, 17), (3, 4, 5), (7, 24, 25), (20, 21, 29)])
    k_ = r.choice([1, 2, 3]); a, b, c = a * k_, b * k_, c * k_
    stem = f"Line $\\ell$ is tangent to a circle with center $O$ at point $T$. Point $P$ lies on $\\ell$, the radius of the circle is ${a}$, and $OP = {c}$. What is the length of $PT$?"
    ex = f"A radius drawn to a point of tangency is perpendicular to the tangent line, so triangle $OTP$ has a right angle at $T$. $PT = \\sqrt{{{c}^2 - {a}^2}} = {b}$."
    return item(CI, "Tangent line meets the radius at a right angle", 3, ["concept"], stem, ex, grid=b)

def ci_chord(r):
    a, b, c = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (4, 3, 5), (12, 5, 13)])
    k_ = r.choice([1, 2, 3]); a, b, c = a * k_, b * k_, c * k_
    stem = f"A chord of a circle has length ${2*b}$, and its midpoint is ${a}$ units from the center of the circle. What is the radius of the circle?"
    ex = f"The segment from the center to the chord's midpoint is perpendicular to the chord and splits it into halves of length ${b}$. The radius is the hypotenuse: $\\sqrt{{{a}^2 + {b}^2}} = {c}$."
    return item(CI, "Chord, distance to center, and radius", 3, ["half"], stem, ex, grid=c)

def ci_point_inside(r):
    h, k, rad = r.randint(-4, 4), r.randint(-4, 4), r.randint(3, 7)
    pts = [(h + dx, k + dy) for dx in range(-8, 9) for dy in range(-8, 9)]
    inside = [p for p in pts if (p[0]-h)**2 + (p[1]-k)**2 < rad * rad and (p[0]-h)**2 + (p[1]-k)**2 > (rad - 2) ** 2]
    outside = [p for p in pts if (rad + 2) ** 2 > (p[0]-h)**2 + (p[1]-k)**2 > rad * rad]
    if not inside or len(outside) < 3: raise Retry()
    g = r.choice(inside); bads = r.sample(outside, 3)
    stem = f"A circle in the $xy$-plane has equation $(x{plus(-h)})^2 + (y{plus(-k)})^2 = {rad*rad}$. Which point lies inside the circle?"
    d = (g[0]-h)**2 + (g[1]-k)**2
    ex = f"A point is inside when $(x{plus(-h)})^2 + (y{plus(-k)})^2 < {rad*rad}$. For $({g[0]}, {g[1]})$ the sum is ${d}$, which is less than ${rad*rad}$. Each other point gives a sum greater than ${rad*rad}$."
    return item(CI, "Inside, on, or outside a circle", 3, ["sign"], stem, ex, correct=g, wrongs=bads, fmt=lambda p: f"$({p[0]}, {p[1]})$")

TEMPLATES = [
    (av_scale_volume, 8), (av_cylinder_cone, 10), (av_rect_relation, 8), (av_cube, 8), (av_triangle_area, 6), (av_composite, 5),
    (lt_parallel, 10), (lt_exterior, 8), (lt_similar, 8), (lt_polygon, 10), (lt_isosceles, 4),
    (rt_cofunction, 12), (rt_tan_from_sin, 10), (rt_special, 10), (rt_distance, 10), (rt_radians, 10), (rt_ladder, 4), (rt_trig_height, 8),
    (ci_complete_square, 16), (ci_arc_sector, 14), (ci_inscribed, 10), (ci_tangent, 8), (ci_chord, 8), (ci_point_inside, 8),
]
