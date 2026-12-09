"""Reasoning generators E: statement-based, insert-missing-number,
decision-making, calendar.

Original SSC-style items. Every row carries `_params` with a `kind` plus
enough structured data for an independent auditor to recompute the answer
without trusting `correct_option`:

- statement_based: template_id + subtype + verdict. The auditor rule table
  is the template bank below keyed by template_id; each template's verdict
  is fixed by construction (entailment / necessary-assumption /
  relevance+significance / data entailment / proportionate action /
  causal link), and params echo it as `verdict`.
- insert_missing_number: grid (missing cell = None) + rule spec
  {operation, orientation, operands_positions, target_position,
  multiplier/divisor/add_const/constant}. Operations: sum_const
  (target = constant - sum of other two cells in the line),
  add_mul ((a+b)*multiplier), mul_div (a*b/divisor), diff_mul
  ((a-b)*multiplier), square_plus_second (a*a+b), square_sum (a*a+b*b),
  product_minus_sum (a*b-(a+b)), product_plus_const (a*b+add_const),
  square_diff (a*a-b*b), mul_add (a*multiplier+b+add_const),
  digit_sum (sum of decimal digits of a plus that of b).
  For `row` orientation operands are in the target's row; for `col`
  they are the two cells above the target in its column.
- decision_making: candidates (name -> attribute dict), criteria list
  {field, op, value} with op in >=, <=, ==, optional exception
  {field, relaxed_value, condition_field, condition_value}, and query
  {type: all_meet | top_by_policy, policy:[{field,direction}]}.
  The auditor filters/sorts candidates itself and compares with `answer`.
- calendar: subtype + ISO dates / years / offsets. The auditor uses
  Python datetime (proleptic Gregorian) as ground truth:
  day_of_week, plus_days_weekday (date+offset_days), interval_days
  ((d2-d1).days), leap_count (calendar.isleap over inclusive range),
  feb_days, same_date_weekday (weekday of date with year+shift),
  month_first_weekday, month_last_weekday, day_of_year_weekday
  (Jan 1 + (nth-1) days), repeat_year (first later year with same
  leap status and same Jan-1 weekday).
"""
from __future__ import annotations

import calendar as _cal
import random
from datetime import date, timedelta

from reasoning_completion_common import NEW_QUOTAS, add_reason, pick3

SCORE_BASE = {"EASY": 0, "MEDIUM": 2, "HARD": 4, "ADVANCED": 6}
NAMES = ["Aarav", "Meera", "Rohan", "Priya", "Kabir", "Ananya", "Vikram", "Sneha",
         "Arjun", "Divya", "Ravi", "Kavita", "Nikhil", "Isha", "Manoj", "Reema",
         "Aditya", "Pooja", "Karan", "Lata", "Dev", "Farhan", "Gauri", "Harsh"]
TOWNS = ["Rampur", "Alipur", "Keshavpur", "Bhojpur", "Jhalda"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def score_for(diff, i):
    return SCORE_BASE[diff] + (i % 2)


def num_distractors(ans, rng, offsets=(1, -1, 2, -2, 3, -3, 5, 10)):
    pool = []
    for o in offsets:
        v = ans + o
        if v >= 0 and v != ans and str(v) not in pool:
            pool.append(str(v))
    rng.shuffle(pool)
    # Prefer close distractors: sort by distance before truncating to rng choice.
    pool.sort(key=lambda s: abs(int(s) - ans))
    return pool[:3] if len(pool) >= 3 else pool


def clean_str_distractors(ans, pool, rng):
    pool = [str(p) for p in pool if str(p) != ans and str(p) not in ()]
    uniq = []
    for p in pool:
        if p not in uniq:
            uniq.append(p)
    rng.shuffle(uniq)
    return uniq[:3]


def add_spec(cands, seen, slug, diff, idx, rng, spec):
    """spec = (text, answer, distractors, explanation, family, params)"""
    if not spec:
        return False
    text, ans, dist, expl, fam, params = spec
    text = " ".join(text.split())
    if text in seen or len(dist) < 3 or len({ans, *dist[:3]}) < 4:
        return False
    before = len(cands)
    add_reason(cands, slug, diff, text, ans, list(dist[:3]), expl, fam,
               params, rng=rng, score=score_for(diff, idx))
    if len(cands) == before:
        return False
    seen.add(text)
    return True


# ================================================================ statement
# Each template: (template_id, verdict, stem, claim1, claim2, explanation)
# verdict codes per subtype are mapped to option labels in _stmt_options.

def _slots(v):
    name = NAMES[(v * 7 + 3) % len(NAMES)]
    name2 = NAMES[(v * 11 + 8) % len(NAMES)]
    if name2 == name:
        name2 = NAMES[(NAMES.index(name) + 5) % len(NAMES)]
    return {
        "name": name, "name2": name2,
        "town": TOWNS[v % len(TOWNS)],
        "town2": TOWNS[(v + 2) % len(TOWNS)],
        "n": 4 + (v * 3) % 70,
    }


CONCLUSION_T = [
    ("conc_all_member_only1", "only1",
     "All students who complete the foundation course are issued a completion certificate. {name} has completed the foundation course.",
     "{name} has been issued a completion certificate.",
     "{name} obtained the highest score in the foundation course.",
     "Everyone who completes the course is issued a certificate, and {name} has completed it, so conclusion I is entailed; nothing about the highest score is stated."),
    ("conc_contrapositive_only2", "only2",
     "Every person whose name is on the approved driving register has passed the vision test. {name2} has not passed the vision test.",
     "{name2} holds a driving licence entered in the approved register.",
     "{name2} does not hold a driving licence entered in the approved register.",
     "If a name is in the register then the vision test was passed; since {name2} has not passed it, the name cannot be in the register, so only II follows by contraposition."),
    ("conc_chain_both", "both",
     "All members of the honours society are invited to the award ceremony. All invitees at the award ceremony receive a medal. {name} is a member of the honours society.",
     "{name} is invited to the award ceremony.",
     "{name} receives a medal at the award ceremony.",
     "{name} is in the honours society, hence invited, and every invitee receives a medal, so both conclusions are entailed step by step."),
    ("conc_some_neither", "neither",
     "Some students in the school use the library daily. {name} is a student in the school.",
     "{name} uses the library daily.",
     "{name} never uses the library.",
     "'Some students' does not say which students, so neither daily use nor complete non-use for {name} is guaranteed."),
    ("conc_converse_neither", "neither",
     "All members of the robotics club attend the science workshop. {name} attended the science workshop.",
     "{name} is a member of the robotics club.",
     "{name} has won a national science prize.",
     "Attending the workshop does not conversely prove club membership, and no national prize is mentioned, so neither conclusion follows."),
    ("conc_enum_only1", "only1",
     "Every bus in the green fleet has a GPS unit. Bus {n} belongs to the green fleet.",
     "Bus {n} has a GPS unit.",
     "Every bus fitted with a GPS unit belongs to the green fleet.",
     "Bus {n} is in the green fleet and every such bus has GPS, so I follows; the converse in II is not stated."),
]

ASSUMPTION_T = [
    ("assump_extra_class_only1", "only1",
     "The school in {town} will hold extra morning lessons for students who scored below the pass mark in mathematics.",
     "Some students need additional lessons in mathematics.",
     "Mathematics is the hardest subject for every student.",
     "Extra lessons for those below the pass mark presuppose that some students need extra help; the universal claim in II is not needed for the decision."),
    ("assump_stagger_only2", "only2",
     "The office in {town} will stagger lunch breaks so that staff are not all away at the same time.",
     "Every employee wants lunch at exactly the same time.",
     "Work can continue when not all staff are away together.",
     "Staggering presupposes that work continuing with staggered breaks is acceptable and useful (II); that everyone demands the same lunch time (I) is not presupposed."),
    ("assump_hoarding_neither", "neither",
     "A health clinic in {town} displays a hoarding advising a twenty-minute walk each day.",
     "No resident of {town} owns any footwear.",
     "Walking alone cures every disease.",
     "Neither extreme is presupposed: the advice needs neither universal barefootedness nor a cure-all claim to be put up."),
    ("assump_library_both", "both",
     "The library in {town} will stay open until 9 p.m. during the examination month.",
     "Students want to use the library in the evening during the examination month.",
     "The library can be kept open and supervised in the evening.",
     "Opening late presupposes both evening demand from students and the feasibility of supervising the library then."),
    ("assump_guards_only1", "only1",
     "A factory in {town} will install guards on its moving belts after two minor injuries near the belts.",
     "Unguarded moving belts can injure workers.",
     "Every belt in every factory causes injuries.",
     "Installing guards presupposes that unguarded belts are a source of injury (I); the universal claim in II is far stronger than needed."),
    ("assump_trees_only2", "only2",
     "The town of {town} will run a tree-plantation drive along the school road.",
     "Planting a tree instantly removes all air pollution.",
     "Saplings planted along the road can grow if they are watered and protected.",
     "A plantation drive presupposes that saplings can grow with care (II); instantaneous removal of all pollution (I) is not presupposed."),
]

ARGUMENT_T = [
    ("arg_market_only1", "only1",
     "Should vehicles be barred from the narrow market lanes in {town} during peak evening hours?",
     "Yes, because peak-hour vehicles crowd the lanes and slow emergency vehicles.",
     "No, because the shop boards in those lanes are multi-coloured.",
     "Argument I is directly relevant to safety and emergency access, which are significant; argument II about board colours is trivial and irrelevant to the decision."),
    ("arg_bottles_only2", "only2",
     "Should the school in {town} replace plastic water bottles with refillable bottles?",
     "No, because plastic bottles are available in several colours.",
     "Yes, because discarded plastic bottles block drains and litter the campus.",
     "Argument II identifies a real campus problem (blocked drains and litter) and is strong; argument I cites only bottle colours, which is irrelevant."),
    ("arg_footbridge_both", "both",
     "Should {town} build a footbridge over the busy crossing near the school?",
     "Yes, because pedestrians crossing the heavy traffic face a serious risk of accidents.",
     "No, because the bridge would need substantial funds and continuing maintenance.",
     "Both arguments bear directly on the decision: I cites accident risk and II cites the substantial cost and upkeep, so both are strong."),
    ("arg_uniform_neither", "neither",
     "Should the uniform colour at the school in {town} be changed next term?",
     "Yes, a new uniform colour can change the amount of monsoon rain.",
     "No, changing the colour will make every lesson longer.",
     "Neither argument is relevant: uniform colour affects neither rainfall nor lesson duration, so neither is strong."),
    ("arg_canteen_only1", "only1",
     "Should the canteen in {town} stop selling deep-fried snacks every day?",
     "Yes, because daily deep-fried snacks add excess oil and salt to the regular diet.",
     "No, because fried snacks are usually served on bright plates.",
     "Argument I is relevant and significant (dietary oil and salt); argument II about plate colour is trivial and irrelevant."),
    ("arg_helmet_only2", "only2",
     "Should workers on the construction floor in {town} be given safety helmets?",
     "No, because helmets look unfamiliar to new workers.",
     "Yes, because helmets reduce the severity of head injuries from falling objects.",
     "Argument II addresses a serious injury risk and is strong; argument I appeals only to unfamiliar appearance, which is trivial beside safety."),
]

INFERENCE_T = [
    ("infer_daily_only1", "only1",
     "In a survey of students in {town}, those who revised daily scored higher on average in the term test than those who revised irregularly.",
     "In the survey, daily revision was associated with higher average scores.",
     "Daily revision guarantees a top rank to every student.",
     "The survey supports an average association (I) but guarantees nothing for every individual, so II does not follow."),
    ("infer_theatre_neither", "neither",
     "A theatre in {town} reported higher ticket sales in the week after its advertisement campaign.",
     "The advertisement was the only cause of the rise in ticket sales.",
     "Every show in that week was sold out.",
     "Sales rose in that week, but a sole-cause claim and a sold-out claim go beyond what is reported, so neither inference is warranted."),
    ("infer_sport_both", "both",
     "In a class of 50 students in {town}, 30 play cricket, 20 play football and 10 play both games.",
     "40 students play at least one of the two games.",
     "20 students play cricket only.",
     "At least one game: 30 + 20 - 10 = 40; cricket only: 30 - 10 = 20. Both figures follow directly from the data."),
    ("infer_sport_only1", "only1",
     "In a class of 60 students in {town}, 35 play cricket, 25 play football and 15 play both games.",
     "45 students play at least one of the two games.",
     "50 students play at least one of the two games.",
     "35 + 25 - 15 = 45, so I is correct and the figure of 50 in II is not; only I follows."),
    ("infer_plants_only2", "only2",
     "Two similar seed beds in {town} received the same sunlight; bed A was watered daily and bed B was not watered. After three weeks the plants in bed A were taller on average.",
     "Watering is the only factor that can ever affect the height of a plant.",
     "In this trial, the daily-watered bed grew taller on average than the unwatered bed.",
     "II merely restates the trial outcome, whereas I makes an unlimited claim that no single trial can support."),
    ("infer_library_neither", "neither",
     "Library membership in {town} rose after a book exhibition was held there.",
     "Every resident of {town} visited the exhibition.",
     "The library in {town} will have no members next year.",
     "Neither a universal visit claim nor a future collapse is reported in the statement, so neither inference follows."),
]

COURSE_T = [
    ("course_traffic_only1", "only1",
     "Heavy traffic piles up outside the school in {town} at closing time and delays the buses.",
     "Deploy trained volunteers to guide vehicles for half an hour at closing time.",
     "Ban every vehicle from the whole of {town} permanently.",
     "Action I addresses the closing-time problem proportionately; II is a permanent extreme measure that the problem does not warrant."),
    ("course_water_only2", "only2",
     "Public taps in {town} leak through the day while the town faces a dry month.",
     "Stop all residents from drinking water at public taps altogether.",
     "Repair the leaking taps promptly and ration the supply during the dry month.",
     "Action II fixes the leaks and manages scarcity proportionately; I denies drinking water altogether and is disproportionate."),
    ("course_flood_both", "both",
     "Low-lying streets in {town} flood whenever the river rises suddenly.",
     "Send advance flood alerts to residents of the low-lying streets.",
     "Keep boats and relief teams ready near the low-lying streets.",
     "Both actions are appropriate responses: warning residents and keeping rescue resources ready."),
    ("course_cut_neither", "neither",
     "A short power cut interrupted one evening class at the coaching centre in {town}.",
     "Close the coaching centre permanently.",
     "Stop all examinations forever.",
     "A single brief interruption warrants neither permanent closure nor abolishing examinations; both actions are disproportionate."),
    ("course_dogs_only1", "only1",
     "Stray dogs chase cyclists near the market in {town}.",
     "Run a vaccination and sterilisation programme and create a designated feeding point away from the road.",
     "Remove every dog from {town} overnight.",
     "Action I is a proportionate, sustained remedy; II is an indiscriminate overnight extreme."),
    ("course_garbage_only2", "only2",
     "Garbage overflows near the market in {town} because the bins are not cleared daily.",
     "Fine every shopkeeper heavily regardless of whether their shop littered.",
     "Clear the bins daily and place covered bins at the market corners.",
     "Action II targets the actual cause (uncleared bins); I punishes regardless of behaviour and is disproportionate."),
]

CAUSE_T = [
    ("ce_rain_traffic", "cause_effect",
     "Consider these two events in {town}.",
     "Heavy overnight rain flooded the low-lying roads.",
     "Vehicles crawled through {town} for several hours the next morning.",
     "The overnight flooding preceded and explains the crawling traffic the next morning, so I is the cause and II the effect."),
    ("ce_traffic_rain", "effect_cause",
     "Consider these two events in {town}.",
     "Vehicles crawled through {town} for several hours this morning.",
     "Heavy overnight rain had flooded the low-lying roads.",
     "The flooding from the overnight rain explains this morning's crawling traffic, so II is the cause and I the effect."),
    ("ce_drought_common", "common_cause",
     "Consider these two events during the same rainless weeks in the countryside around {town}.",
     "Water levels in the wells kept falling.",
     "Young crops in the fields wilted.",
     "Both falling well levels and wilting crops appeared during the same rainless weeks; both are effects of the prolonged absence of rain, a common cause."),
    ("ce_independent", "independent",
     "Consider these two events in {town} in the same week.",
     "The school declared a holiday because its water supply was under maintenance.",
     "Prices of onions rose in the market.",
     "No causal link or common cause connects a school holiday for maintenance with onion prices, so the two events are independent."),
    ("ce_overtime_errors", "cause_effect",
     "Consider these two events at the workshop in {town}.",
     "Workers were put on continuous double shifts for a week.",
     "Mistakes on the evening jobs rose noticeably that week.",
     "Continuous double shifts precede and explain the rise in evening mistakes through fatigue, so I is the cause and II the effect."),
    ("ce_independent2", "independent",
     "Consider these two events in {town} in the same month.",
     "The town library extended its morning hours.",
     "A new bakery opened near the bus stand.",
     "Library hours and a bakery opening have no causal or common-cause connection, so the two events are independent."),
]

STMT_BANKS = {
    "conclusion": CONCLUSION_T, "assumption": ASSUMPTION_T, "argument": ARGUMENT_T,
    "inference": INFERENCE_T, "course-of-action": COURSE_T, "cause-effect": CAUSE_T,
}
STMT_Q = {
    "conclusion": "Which of the following conclusions logically follows?",
    "assumption": "Which of the following assumptions is implicit?",
    "argument": "Which of the following arguments is strong?",
    "inference": "Which of the following inferences can be drawn?",
    "course-of-action": "Which of the following courses of action is appropriate?",
    "cause-effect": "What is the causal relationship between I and II?",
}
STMT_LABELS = {
    "conclusion": {"only1": "Only I follows", "only2": "Only II follows",
                   "both": "Both I and II follow", "neither": "Neither I nor II follows"},
    "assumption": {"only1": "Only I is implicit", "only2": "Only II is implicit",
                   "both": "Both I and II are implicit", "neither": "Neither I nor II is implicit"},
    "argument": {"only1": "Only argument I is strong", "only2": "Only argument II is strong",
                 "both": "Both arguments I and II are strong", "neither": "Neither argument I nor II is strong"},
    "inference": {"only1": "Only I can be inferred", "only2": "Only II can be inferred",
                  "both": "Both I and II can be inferred", "neither": "Neither I nor II can be inferred"},
    "course-of-action": {"only1": "Only I is appropriate", "only2": "Only II is appropriate",
                         "both": "Both I and II are appropriate", "neither": "Neither I nor II is appropriate"},
    "cause-effect": {"cause_effect": "I is the cause and II is the effect",
                     "effect_cause": "II is the cause and I is the effect",
                     "independent": "I and II are independent events",
                     "common_cause": "I and II are effects of a common cause"},
}
STMT_CYCLE = ["conclusion", "argument", "assumption", "inference",
              "course-of-action", "cause-effect", "argument", "conclusion",
              "cause-effect", "assumption", "course-of-action", "inference"]


def _stmt_spec(subtype, template, variant, rng):
    tid, verdict, stem, c1, c2, expl = template
    s = _slots(variant)
    stem, c1, c2, expl = (x.format(**s) for x in (stem, c1, c2, expl))
    labels = STMT_LABELS[subtype]
    ans = labels[verdict]
    dist = pick3(rng, [v for k, v in labels.items() if k != verdict], exclude=(ans,))
    claim_lab = "Conclusion" if subtype == "conclusion" else "Statement II" if subtype == "cause-effect" else "Claim"
    if subtype == "cause-effect":
        body = f"I. {c1} II. {c2}"
    elif subtype == "conclusion":
        body = f"Conclusions: I. {c1} II. {c2}"
    elif subtype == "assumption":
        body = f"Assumptions: I. {c1} II. {c2}"
    elif subtype == "argument":
        body = f"Arguments: I. {c1} II. {c2}"
    elif subtype == "inference":
        body = f"Inferences: I. {c1} II. {c2}"
    else:
        body = f"Courses of action: I. {c1} II. {c2}"
    text = f"Statement: {stem} {body} {STMT_Q[subtype]}"
    full_expl = expl + f" Therefore, the correct answer is {ans}."
    params = {
        "kind": "statement_based", "subtype": subtype, "template_id": tid,
        "verdict": verdict, "statement": stem, "claim1": c1, "claim2": c2,
        "answer": ans, "variant": variant,
        "auditor_rule": f"template {tid} has fixed verdict {verdict} by construction",
    }
    return text, ans, dist, full_expl, f"stmt_{subtype}_{tid}", params


def statement_candidates():
    slug = "statement-based-questions"
    cands, seen = [], set()
    rng = random.Random(3501)
    counters = {k: 0 for k in STMT_BANKS}
    variants = {}
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        quota = NEW_QUOTAS[slug][diff]
        assert quota >= 0
        made = 0
        i = 0
        while made < quota:
            subtype = STMT_CYCLE[i % len(STMT_CYCLE)]
            i += 1
            bank = STMT_BANKS[subtype]
            tmpl = bank[counters[subtype] % len(bank)]
            counters[subtype] += 1
            for _ in range(60):
                vkey = tmpl[0]
                variant = variants.get(vkey, 0)
                variants[vkey] = variant + 1
                spec = _stmt_spec(subtype, tmpl, variant, rng)
                if add_spec(cands, seen, slug, diff, made, rng, spec):
                    made += 1
                    break
            else:
                raise RuntimeError(f"statement slot stuck {diff} {made}")
    assert len(cands) == sum(NEW_QUOTAS[slug].values())
    return cands


# ================================================================ insert number
INSERT_OPS_DOC = "see module docstring for operation semantics"


def _extra_for(rng, op, diff):
    """Fixed rule parameters for the whole grid (chosen once per item)."""
    if op == "mul_div":
        return {"divisor": rng.choice([2, 3, 4, 5])}
    if op == "diff_mul":
        return {"multiplier": rng.choice([2, 3, 4, 5])}
    if op == "add_mul":
        return {"multiplier": 2 if diff == "EASY" else rng.choice([2, 3, 4])}
    if op == "mul_add":
        return {"multiplier": rng.choice([2, 3, 4]), "add_const": rng.randint(1, 9)}
    if op == "product_plus_const":
        return {"add_const": rng.randint(1, 12)}
    return {}


def _pair(rng, op, diff, extra):
    """Return (a, b) operands for one complete line under fixed `extra`."""
    if op == "digit_sum":
        return rng.randint(11, 99), rng.randint(11, 99)
    if op in ("square_plus_second", "square_sum", "square_diff"):
        lo, hi = (2, 9) if diff in ("EASY", "MEDIUM") else (3, 12)
        return rng.randint(lo, hi), rng.randint(lo, hi)
    if op == "mul_div":
        return extra["divisor"] * rng.randint(2, 12), rng.randint(2, 12)
    if op == "diff_mul":
        b = rng.randint(2, 15)
        return b + rng.randint(2, 12), b
    if op == "add_mul":
        hi = 12 if diff == "EASY" else 20
        return rng.randint(2, hi), rng.randint(2, hi)
    if op == "mul_add":
        return rng.randint(3, 12), rng.randint(2, 15)
    if op == "product_plus_const":
        return rng.randint(3, 14), rng.randint(3, 14)
    if op == "product_minus_sum":
        return rng.randint(4, 14), rng.randint(3, 12)
    # sum_const handled by caller (needs a shared constant)
    hi = 14 if diff == "EASY" else 25
    return rng.randint(2, hi), rng.randint(2, hi - 2)


def _apply_op(op, a, b, extra):
    if op == "add_mul":
        return (a + b) * extra["multiplier"]
    if op == "mul_div":
        return a * b // extra["divisor"]
    if op == "diff_mul":
        return (a - b) * extra["multiplier"]
    if op == "square_plus_second":
        return a * a + b
    if op == "square_sum":
        return a * a + b * b
    if op == "product_minus_sum":
        return a * b - (a + b)
    if op == "product_plus_const":
        return a * b + extra["add_const"]
    if op == "square_diff":
        a, b = max(a, b), min(a, b)
        return a * a - b * b
    if op == "mul_add":
        return a * extra["multiplier"] + b + extra["add_const"]
    if op == "digit_sum":
        return sum(map(int, str(a))) + sum(map(int, str(b)))
    raise ValueError(op)


def _op_words(op, extra):
    words = {
        "square_plus_second": "third number = first squared + second",
        "square_sum": "third number = first squared + second squared",
        "product_minus_sum": "third number = (first x second) - (first + second)",
        "square_diff": "third number = first squared - second squared",
        "digit_sum": "third number = sum of digits of first + sum of digits of second",
    }
    if op in words:
        return words[op]
    if op == "add_mul":
        return f"third number = (first + second) x {extra['multiplier']}"
    if op == "mul_div":
        return f"third number = (first x second) / {extra['divisor']}"
    if op == "diff_mul":
        return f"third number = (first - second) x {extra['multiplier']}"
    if op == "product_plus_const":
        return f"third number = (first x second) + {extra['add_const']}"
    if op == "mul_add":
        return f"third number = first x {extra['multiplier']} + second + {extra['add_const']}"
    raise ValueError(op)


def _insert_spec(rng, pat, diff):
    orientation, _, op = pat.partition("_") if pat.startswith(("row_", "col_")) else ("row", "", pat)
    if pat.startswith("row_"):
        orientation, op = "row", pat[4:]
    elif pat.startswith("col_"):
        orientation, op = "col", pat[4:]
    nlines = 3 if diff in ("EASY", "MEDIUM") else 4
    if orientation == "col":
        nlines = 3  # a column pattern is a 3-row grid; lines are its 3 columns
    lines, extra = [], {}
    if op == "sum_const":
        const = rng.randint(18, 40) if diff != "EASY" else rng.randint(12, 24)
        for _ in range(nlines):
            a = rng.randint(2, const // 3)
            b = rng.randint(2, const - a - 2)
            lines.append([a, b, const - a - b])
        extra = {"constant": const}
    else:
        extra = _extra_for(rng, op, diff)
        for _ in range(nlines):
            a, b = _pair(rng, op, diff, extra)
            if op == "square_diff" and b > a:
                a, b = b, a
            c = _apply_op(op, a, b, extra)
            if c <= 0:
                return None
            lines.append([a, b, c])
    miss_line = nlines - 1
    ans = lines[miss_line][2]
    missing_operands = lines[miss_line][:2]
    if orientation == "row":
        grid = [row[:] for row in lines]
        grid[miss_line][2] = None
        operands_positions = [[miss_line, 0], [miss_line, 1]]
        target_position = [miss_line, 2]
    else:
        # lines are columns; grid rows x cols
        grid = [[lines[c][r] for c in range(3)] for r in range(3)]
        mc = 2
        grid[2][mc] = None
        operands_positions = [[0, mc], [1, mc]]
        target_position = [2, mc]
    grid_txt = "; ".join(", ".join("?" if v is None else str(v) for v in row) for row in grid)
    if op == "sum_const":
        rule_txt = f"in each {'row' if orientation == 'row' else 'column'} the three numbers add up to {extra['constant']}"
        expl = (f"In each {'row' if orientation == 'row' else 'column'} the numbers add to {extra['constant']}; "
                f"the incomplete line has {missing_operands[0]} and {missing_operands[1]}, so the missing number is {ans}.")
    else:
        rule_txt = _op_words(op, extra)
        expl = (f"In each {'row' if orientation == 'row' else 'column'} the {rule_txt}; applied to "
                f"{missing_operands[0]} and {missing_operands[1]} it gives {ans}, so the missing number is {ans}.")
    dist = num_distractors(ans, rng)
    if len(dist) < 3:
        return None
    text = (f"Find the missing number in the following pattern, where the same rule applies "
            f"to every complete {'row' if orientation == 'row' else 'column'}: {grid_txt}")
    rule = {"operation": op, "orientation": orientation,
            "operands_positions": operands_positions, "target_position": target_position}
    rule.update(extra)
    params = {"kind": "insert_missing_number", "grid": grid, "rule": rule,
              "missing_position": target_position, "answer": str(ans),
              "auditor_operation_doc": INSERT_OPS_DOC}
    fam = f"insert_{orientation}_{op}"
    return text, str(ans), dist, expl, fam, params


INSERT_PLANS = {
    "EASY": ["row_sum_const", "col_sum_const", "row_add_mul", "row_sum_const", "col_sum_const",
             "row_square_plus_second", "row_add_mul", "row_sum_const", "col_sum_const", "row_add_mul"],
    "MEDIUM": ["row_sum_const", "row_add_mul", "row_mul_div", "row_diff_mul", "col_sum_const",
               "row_add_mul", "row_mul_div", "row_product_minus_sum", "row_square_plus_second",
               "row_digit_sum", "row_add_mul", "col_sum_const", "row_mul_div", "row_diff_mul",
               "row_add_mul", "row_product_minus_sum", "row_mul_div", "col_add_mul",
               "row_digit_sum", "row_square_plus_second", "row_add_mul", "row_mul_div",
               "row_diff_mul", "col_sum_const", "row_add_mul", "row_mul_div",
               "col_mul_div", "row_product_minus_sum", "row_add_mul", "row_diff_mul"],
    "HARD": ["row_mul_div", "row_add_mul", "row_square_sum", "row_product_plus_const",
             "row_mul_add", "col_mul_div", "row_digit_sum", "row_square_diff",
             "row_add_mul", "row_mul_div", "row_product_minus_sum", "col_add_mul",
             "row_square_sum", "row_mul_add", "row_product_plus_const", "row_digit_sum",
             "row_mul_div", "row_square_diff", "col_mul_div", "row_add_mul"],
    "ADVANCED": ["row_square_diff", "row_mul_add", "row_product_minus_sum", "col_add_mul",
                 "row_mul_add", "row_square_diff", "row_product_plus_const", "col_mul_div",
                 "row_mul_add", "row_square_sum"],
}


def insert_candidates():
    slug = "insert-the-missing-number"
    cands, seen = [], set()
    rng = random.Random(3502)
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        pats = INSERT_PLANS[diff]
        assert len(pats) == NEW_QUOTAS[slug][diff], (diff, len(pats))
        for i, pat in enumerate(pats):
            for _ in range(80):
                spec = _insert_spec(rng, pat, diff)
                if spec and add_spec(cands, seen, slug, diff, i, rng, spec):
                    break
            else:
                raise RuntimeError(f"insert slot stuck {diff} {i} {pat}")
    return cands


# ================================================================ decision
def _fmt(field, v):
    s = field["fmt"].format(v=v)
    return s.replace("1 years", "1 year") if v == 1 else s


def _sat_val(rng, f):
    if "values" in f:
        return f["required"]
    if f["op"] == ">=":
        return rng.randint(f["thr"], f["hi"])
    if f["op"] == "<=":
        return rng.randint(f["lo"], f["thr"])
    return f["thr"]  # numeric ==


def _fail_val(rng, f, cur=None):
    if "values" in f:
        return rng.choice([v for v in f["values"] if v != f["required"]])
    if f["op"] == ">=":
        return rng.randint(f["lo"], f["thr"] - 1)
    if f["op"] == "<=":
        return rng.randint(f["thr"] + 1, f["hi"])
    return f["thr"] + rng.randint(1, 3)


def _rand_val(rng, f):
    if "values" in f:
        return rng.choice(f["values"])
    return rng.randint(f["lo"], f["hi"])


def _pass_val(attrs, crit):
    v, t, op = attrs[crit["field"]], crit["value"], crit["op"]
    return v >= t if op == ">=" else v <= t if op == "<=" else v == t


def _crit_text(f, crit):
    if crit["op"] == "==" and "values" in f:
        return f"{f['label']} is {crit['value']}"
    if crit["op"] == "==":
        return f"{f['label']} is exactly {_fmt(f, crit['value'])}"
    word = "at least" if crit["op"] == ">=" else "at most"
    return f"{f['label']} {word} {_fmt(f, crit['value'])}"


DECISION_DOMAINS = [
    {"id": "scholarship", "intro": "the scholarship for a postgraduate diploma in {town}",
     "fields": [
         {"key": "age", "label": "age", "fmt": "{v} years", "op": "<=", "thr": 28, "lo": 19, "hi": 36},
         {"key": "marks", "label": "marks", "fmt": "{v}%", "op": ">=", "thr": 65, "lo": 35, "hi": 98},
         {"key": "attendance", "label": "attendance", "fmt": "{v}%", "op": ">=", "thr": 75, "lo": 40, "hi": 99},
         {"key": "income", "label": "annual family income", "fmt": "Rs {v} lakh", "op": "<=", "thr": 6, "lo": 1, "hi": 12},
         {"key": "district", "label": "district", "fmt": "{v}", "op": "==", "values": ["North", "South", "East", "West"], "required": "North"},
     ]},
    {"id": "clerk_post", "intro": "the junior clerk post in {town}",
     "fields": [
         {"key": "age", "label": "age", "fmt": "{v} years", "op": "<=", "thr": 27, "lo": 18, "hi": 35},
         {"key": "grad_marks", "label": "graduation marks", "fmt": "{v}%", "op": ">=", "thr": 55, "lo": 30, "hi": 95},
         {"key": "typing", "label": "typing speed", "fmt": "{v} wpm", "op": ">=", "thr": 35, "lo": 10, "hi": 70},
         {"key": "experience", "label": "experience", "fmt": "{v} years", "op": ">=", "thr": 2, "lo": 0, "hi": 10},
         {"key": "language", "label": "language", "fmt": "{v}", "op": "==", "values": ["Hindi", "English", "Punjabi"], "required": "Hindi"},
     ]},
    {"id": "workshop", "intro": "the science workshop seats in {town}",
     "fields": [
         {"key": "age", "label": "age", "fmt": "{v} years", "op": "<=", "thr": 18, "lo": 12, "hi": 24},
         {"key": "science_marks", "label": "science marks", "fmt": "{v}%", "op": ">=", "thr": 70, "lo": 35, "hi": 98},
         {"key": "attendance", "label": "attendance", "fmt": "{v}%", "op": ">=", "thr": 80, "lo": 45, "hi": 99},
         {"key": "distance", "label": "home-to-centre distance", "fmt": "{v} km", "op": "<=", "thr": 15, "lo": 2, "hi": 32},
         {"key": "project", "label": "project submitted", "fmt": "{v}", "op": "==", "values": ["Yes", "No"], "required": "Yes"},
     ]},
    {"id": "hostel", "intro": "the hostel allotment in {town}",
     "fields": [
         {"key": "distance", "label": "home distance", "fmt": "{v} km", "op": ">=", "thr": 25, "lo": 5, "hi": 80},
         {"key": "income", "label": "annual family income", "fmt": "Rs {v} lakh", "op": "<=", "thr": 8, "lo": 1, "hi": 15},
         {"key": "marks", "label": "marks", "fmt": "{v}%", "op": ">=", "thr": 60, "lo": 30, "hi": 97},
         {"key": "attendance", "label": "attendance", "fmt": "{v}%", "op": ">=", "thr": 75, "lo": 40, "hi": 99},
         {"key": "sibling", "label": "sibling already in hostel", "fmt": "{v}", "op": "==", "values": ["Yes", "No"], "required": "No"},
     ]},
    {"id": "apprentice", "intro": "the apprentice intake in {town}",
     "fields": [
         {"key": "age", "label": "age", "fmt": "{v} years", "op": "<=", "thr": 32, "lo": 18, "hi": 42},
         {"key": "training_years", "label": "training", "fmt": "{v} years", "op": ">=", "thr": 2, "lo": 0, "hi": 8},
         {"key": "fitness", "label": "fitness score", "fmt": "{v}", "op": ">=", "thr": 70, "lo": 35, "hi": 98},
         {"key": "safety", "label": "safety test score", "fmt": "{v}", "op": ">=", "thr": 65, "lo": 30, "hi": 97},
         {"key": "trade", "label": "trade", "fmt": "{v}", "op": "==", "values": ["Electrician", "Plumber", "Fitter"], "required": "Electrician"},
     ]},
    {"id": "distinction", "intro": "the training distinction in {town}",
     "fields": [
         {"key": "attendance", "label": "attendance", "fmt": "{v}%", "op": ">=", "thr": 90, "lo": 55, "hi": 100},
         {"key": "score", "label": "final score", "fmt": "{v}%", "op": ">=", "thr": 80, "lo": 40, "hi": 99},
         {"key": "project", "label": "project submitted", "fmt": "{v}", "op": "==", "values": ["Yes", "No"], "required": "Yes"},
         {"key": "arrears", "label": "fee arrears", "fmt": "{v}", "op": "==", "thr": 0, "lo": 0, "hi": 3},
         {"key": "conduct", "label": "conduct grade", "fmt": "{v}", "op": "==", "values": ["Good", "Average", "Poor"], "required": "Good"},
     ]},
]

EXCEPTION_DOMAIN = {
    "id": "age_relaxation",
    "intro": "the laboratory assistant post in {town}",
    "fields": [
        {"key": "age", "label": "age", "fmt": "{v} years", "op": "<=", "thr": 28, "lo": 19, "hi": 38},
        {"key": "marks", "label": "marks", "fmt": "{v}%", "op": ">=", "thr": 60, "lo": 32, "hi": 97},
        {"key": "attendance", "label": "attendance", "fmt": "{v}%", "op": ">=", "thr": 72, "lo": 38, "hi": 99},
        {"key": "experience", "label": "experience", "fmt": "{v} years", "op": ">=", "thr": 1, "lo": 0, "hi": 9},
        {"key": "category", "label": "category", "fmt": "{v}", "op": "==", "values": ["General", "Sports", "OBC"], "required": "General"},
    ],
}


def _cand_line(name, fields, attrs):
    parts = [f"{f['label']} {_fmt(f, attrs[f['key']])}" for f in fields]
    return f"{name}: " + ", ".join(parts)


def _decision_eligibility(rng, diff, variant):
    dom = DECISION_DOMAINS[variant % len(DECISION_DOMAINS)]
    k = {"EASY": 2, "MEDIUM": 3, "HARD": 4, "ADVANCED": 4}[diff]
    ncand = {"EASY": 4, "MEDIUM": 5, "HARD": 6, "ADVANCED": 6}[diff]
    start = variant % len(dom["fields"])
    sel = [dom["fields"][(start + j) % len(dom["fields"])] for j in range(k)]
    criteria = [{"field": f["key"], "op": f["op"],
                 "value": f["required"] if "values" in f else f["thr"]} for f in sel]
    fmap = {f["key"]: f for f in dom["fields"]}
    names = rng.sample(NAMES, ncand)
    winner = names[0]
    cands = []
    # winner
    attrs = {}
    for f in dom["fields"]:
        attrs[f["key"]] = _sat_val(rng, f) if f in sel else _rand_val(rng, f)
    cands.append({"name": winner, "attrs": attrs})
    fail_reasons = {}
    for j, nm in enumerate(names[1:], start=1):
        attrs = {}
        bad = sel[j % len(sel)]
        for f in dom["fields"]:
            if f["key"] == bad["key"]:
                attrs[f["key"]] = _fail_val(rng, f)
            elif f in sel:
                attrs[f["key"]] = _sat_val(rng, f)
            else:
                attrs[f["key"]] = _rand_val(rng, f)
        cands.append({"name": nm, "attrs": attrs})
        fail_reasons[nm] = _crit_text(bad, {"field": bad["key"], "op": bad["op"],
                                            "value": bad["required"] if "values" in bad else bad["thr"]})
    rng.shuffle(cands)
    crit_txt = "; ".join(_crit_text(fmap[c["field"]], c) for c in criteria)
    table = " ".join(_cand_line(c["name"], dom["fields"], c["attrs"]) + "." for c in cands)
    town = rng.choice(TOWNS)
    if dom["id"] == "distinction":
        q = ("A trainee is awarded the distinction only if every one of the following "
             "conditions holds: " + crit_txt + ". " + table +
             " Who is awarded the distinction?")
        fam = "decision_consequence"
        outcome = "awarded the distinction"
    else:
        q = ("Candidates are selected for " + dom["intro"].format(town=town) +
             " only if they meet every criterion: " + crit_txt + ". " + table +
             " Who meets all the criteria?")
        fam = "decision_eligibility"
        outcome = "meets all the criteria"
    losers_txt = "; ".join(f"{n} fails the criterion '{r}'" for n, r in fail_reasons.items())
    expl = (f"{winner} satisfies every stated criterion; the others do not ({losers_txt}), "
            f"so {winner} is the one who {outcome}: {winner}.")
    dist = pick3(rng, [c["name"] for c in cands], exclude=(winner,))
    params = {"kind": "decision_making", "subtype": dom["id"], "candidates": cands,
              "criteria": criteria, "exception": None,
              "query": {"type": "all_meet"}, "eligible": [winner], "answer": winner}
    return q, winner, dist, expl, fam, params


def _decision_exception(rng, diff, variant):
    dom = EXCEPTION_DOMAIN
    age_f = dom["fields"][0]
    sel_keys = ["age", "marks", "attendance", "experience"]
    if diff == "EASY":
        sel_keys = ["age", "marks", "experience"]
    sel = [f for f in dom["fields"] if f["key"] in sel_keys]
    criteria = [{"field": f["key"], "op": f["op"],
                 "value": f["required"] if "values" in f else f["thr"]} for f in sel]
    relaxed = age_f["thr"] + 2
    exception = {"field": "age", "relaxed_value": relaxed,
                 "condition_field": "category", "condition_value": "Sports"}
    ncand = 5 if diff in ("EASY", "MEDIUM") else 6
    names = rng.sample(NAMES, ncand)
    winner = names[0]
    cands = []
    attrs = {f["key"]: _sat_val(rng, f) for f in sel}
    attrs["age"] = age_f["thr"] + 1
    attrs["category"] = "Sports"
    cands.append({"name": winner, "attrs": attrs})
    fail_reasons = {names[1]: "age at most " + _fmt(age_f, age_f["thr"]) +
                    " (the relaxation to " + _fmt(age_f, relaxed) +
                    " applies only to the Sports category)"}
    attrs = {f["key"]: _sat_val(rng, f) for f in sel}
    attrs["age"] = age_f["thr"] + 1
    attrs["category"] = rng.choice(["General", "OBC"])
    cands.append({"name": names[1], "attrs": attrs})
    other_sel = [f for f in sel if f["key"] != "age"]
    for j, nm in enumerate(names[2:], start=2):
        bad = other_sel[j % len(other_sel)]
        attrs = {f["key"]: _sat_val(rng, f) for f in sel}
        attrs[bad["key"]] = _fail_val(rng, bad)
        attrs["category"] = rng.choice(dom["fields"][4]["values"])
        cands.append({"name": nm, "attrs": attrs})
        fail_reasons[nm] = _crit_text(bad, {"field": bad["key"], "op": bad["op"],
                                            "value": bad["required"] if "values" in bad else bad["thr"]})
    rng.shuffle(cands)
    fmap = {f["key"]: f for f in dom["fields"]}
    crit_txt = "; ".join(_crit_text(fmap[c["field"]], c) for c in criteria[:1]) + \
        "; " + "; ".join(_crit_text(fmap[c["field"]], c) for c in criteria[1:])
    town = rng.choice(TOWNS)
    table = " ".join(_cand_line(c["name"], dom["fields"], c["attrs"]) + "." for c in cands)
    q = (f"Candidates are selected for {dom['intro'].format(town=town)} only if they meet every "
         f"criterion: {crit_txt}; however, the age limit is relaxed to {_fmt(age_f, relaxed)} "
         f"for candidates in the Sports category. {table} Who meets all the criteria, "
         f"taking the relaxation into account?")
    losers_txt = "; ".join(f"{n} fails '{r}'" for n, r in fail_reasons.items())
    expl = (f"{winner} is {_fmt(age_f, attrs_age(cands, winner))} but is in the Sports category, so the "
            f"relaxation to {_fmt(age_f, relaxed)} applies and every other criterion is met; the others "
            f"do not qualify ({losers_txt}), so the answer is {winner}.")
    dist = pick3(rng, [c["name"] for c in cands], exclude=(winner,))
    params = {"kind": "decision_making", "subtype": "eligibility_exception",
              "candidates": cands, "criteria": criteria, "exception": exception,
              "query": {"type": "all_meet_with_exception"}, "eligible": [winner], "answer": winner}
    return q, winner, dist, expl, "decision_exception", params


def attrs_age(cands, name):
    for c in cands:
        if c["name"] == name:
            return c["attrs"]["age"]
    return 0


def _decision_priority(rng, diff, variant):
    town = rng.choice(TOWNS)
    names = rng.sample(NAMES, 5 if diff in ("EASY", "MEDIUM") else 6)
    # policy variants
    policies = [
        ([{"field": "score", "direction": "desc"}, {"field": "experience", "direction": "desc"},
          {"field": "age", "direction": "asc"}],
         "highest score first; if scores are tied, greater experience first; if still tied, younger age first"),
        ([{"field": "experience", "direction": "desc"}, {"field": "score", "direction": "desc"},
          {"field": "age", "direction": "asc"}],
         "greater experience first; if tied, highest score first; if still tied, younger age first"),
    ]
    policy, policy_txt = policies[variant % len(policies)]
    top_score = rng.randint(84, 96)
    vals = []
    # winner
    vals.append((top_score, rng.randint(5, 9), rng.randint(24, 30)))
    # rival ties the primary key when primary is score/experience handled below
    if policy[0]["field"] == "score":
        vals.append((top_score, vals[0][1] - rng.randint(1, 3), rng.randint(24, 34)))
        for _ in range(len(names) - 2):
            vals.append((top_score - rng.randint(2, 12), rng.randint(1, 9), rng.randint(23, 38)))
    else:
        top_exp = vals[0][1]
        vals[0] = (rng.randint(82, 94), top_exp, vals[0][2])
        vals.append((vals[0][0] - rng.randint(2, 9), top_exp, rng.randint(24, 36)))
        for _ in range(len(names) - 2):
            vals.append((rng.randint(70, 96), top_exp - rng.randint(1, 5), rng.randint(24, 38)))
    cands = [{"name": nm, "attrs": {"score": s, "experience": e, "age": a}}
             for nm, (s, e, a) in zip(names, vals)]
    # verify unique winner under policy
    def keyfn(c):
        out = []
        for p in policy:
            v = c["attrs"][p["field"]]
            out.append(-v if p["direction"] == "desc" else v)
        return tuple(out)
    ranked = sorted(cands, key=keyfn)
    if keyfn(ranked[0]) == keyfn(ranked[1]):
        return None
    winner = ranked[0]["name"]
    rng.shuffle(cands)
    table = " ".join(
        f"{c['name']}: score {c['attrs']['score']}, experience {c['attrs']['experience']} years, "
        f"age {c['attrs']['age']} years." for c in cands)
    q = (f"Applications for the senior assistant post in {town} are ranked by this policy: "
         f"{policy_txt}. {table} Who gets the first offer under the stated policy?")
    w = ranked[0]["attrs"]
    runner = ranked[1]["attrs"]
    expl = (f"Under the policy ({policy_txt}), {winner} (score {w['score']}, experience "
            f"{w['experience']} years, age {w['age']} years) ranks above the next candidate "
            f"(score {runner['score']}, experience {runner['experience']} years, age "
            f"{runner['age']} years), so the first offer goes to {winner}.")
    dist = pick3(rng, [c["name"] for c in cands], exclude=(winner,))
    params = {"kind": "decision_making", "subtype": "priority_by_policy",
              "candidates": cands,
              "criteria": [{"field": "score", "op": ">=", "value": 55}],
              "exception": None,
              "query": {"type": "top_by_policy", "policy": policy}, "answer": winner}
    return q, winner, dist, expl, "decision_priority", params


DECISION_PLANS = {
    "EASY": ["eligibility", "priority"],
    "MEDIUM": ["eligibility", "eligibility", "priority", "eligibility", "exception"],
    "HARD": ["eligibility", "exception", "priority", "eligibility", "exception"],
    "ADVANCED": ["exception", "priority", "eligibility", "exception", "priority"],
}


def decision_candidates():
    slug = "decision-making"
    cands, seen = [], set()
    rng = random.Random(3503)
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        quota = NEW_QUOTAS[slug][diff]
        plan = DECISION_PLANS[diff]
        made = 0
        variant = 0
        while made < quota:
            fam = plan[made % len(plan)]
            done = False
            for _ in range(80):
                variant += 1
                if fam == "eligibility":
                    spec = _decision_eligibility(rng, diff, variant)
                elif fam == "exception":
                    spec = _decision_exception(rng, diff, variant)
                else:
                    spec = _decision_priority(rng, diff, variant)
                if spec and add_spec(cands, seen, slug, diff, made, rng, spec):
                    done = True
                    break
            if not done:
                raise RuntimeError(f"decision slot stuck {diff} {made} {fam}")
            made += 1
    assert len(cands) == sum(NEW_QUOTAS[slug].values())
    return cands


# ================================================================ calendar
def _rand_date(rng, ylo=1900, yhi=2100):
    y = rng.randint(ylo, yhi)
    m = rng.randint(1, 12)
    d = rng.randint(1, _cal.monthrange(y, m)[1])
    return date(y, m, d)


def _long(d):
    return d.strftime("%d %B %Y").lstrip("0")


def _weekday_distractors(ans, rng):
    return pick3(rng, WEEKDAYS, exclude=(ans,))


def _cal_spec(rng, fam, diff):
    if fam == "day_of_week":
        d = _rand_date(rng)
        ans = WEEKDAYS[d.weekday()]
        text = f"What day of the week was {_long(d)}?"
        expl = f"By the Gregorian calendar, {_long(d)} fell on a {ans}, so the answer is {ans}."
        params = {"kind": "calendar", "subtype": fam, "date": d.isoformat(), "answer": ans}
        return text, ans, _weekday_distractors(ans, rng), expl, f"cal_{fam}", params
    if fam == "plus_days":
        d = _rand_date(rng)
        off = rng.choice([7, 14, 30, 45, 60, 90, 100, 180, 365, 366]) if diff != "ADVANCED" \
            else rng.choice([400, 500, 730, 731, 1000])
        if diff == "EASY":
            off = rng.choice([7, 14, 21, 30])
        t = d + timedelta(days=off)
        if t.year > 2100:
            return None
        ans = WEEKDAYS[t.weekday()]
        text = f"What day of the week falls exactly {off} days after {_long(d)}?"
        expl = (f"{_long(d)} plus {off} day(s) is {_long(t)}, which is a {ans}; "
                f"so the answer is {ans}.")
        params = {"kind": "calendar", "subtype": fam, "date": d.isoformat(),
                  "offset_days": off, "target_date": t.isoformat(), "answer": ans}
        return text, ans, _weekday_distractors(ans, rng), expl, f"cal_{fam}", params
    if fam == "interval_days":
        d1 = _rand_date(rng)
        span = rng.choice([30, 60, 90, 180, 365, 400, 730]) if diff in ("EASY", "MEDIUM") \
            else rng.choice([365, 730, 1000, 1500, 2000])
        d2 = d1 + timedelta(days=span)
        if d2.year > 2100:
            d1 = date(1950, 1, 1)
            d2 = d1 + timedelta(days=span)
        ans = (d2 - d1).days
        text = f"How many days are there between {_long(d1)} and {_long(d2)}?"
        expl = (f"From {_long(d1)} to {_long(d2)} is exactly {ans} day(s) in the Gregorian "
                f"calendar, so the answer is {ans}.")
        params = {"kind": "calendar", "subtype": fam, "start_date": d1.isoformat(),
                  "end_date": d2.isoformat(), "answer": str(ans)}
        return text, str(ans), num_distractors(ans, rng, (1, -1, 7, -7, 30, -30, 365)), expl, f"cal_{fam}", params
    if fam == "leap_count":
        y1 = rng.randint(1905, 2060)
        y2 = y1 + rng.choice([9, 14, 19, 24, 39])
        ans = sum(1 for y in range(y1, y2 + 1) if _cal.isleap(y))
        text = f"How many leap years are there from {y1} to {y2} inclusive?"
        expl = (f"Counting the years divisible by 4 (excluding century years not divisible by 400) "
                f"between {y1} and {y2} inclusive gives {ans} leap year(s).")
        params = {"kind": "calendar", "subtype": fam, "start_year": y1, "end_year": y2,
                  "answer": str(ans)}
        return text, str(ans), num_distractors(ans, rng, (1, -1, 2, -2)), expl, f"cal_{fam}", params
    if fam == "feb_days":
        y = rng.randint(1900, 2100)
        ans = 29 if _cal.isleap(y) else 28
        text = f"How many days were there in February {y}?"
        why = (f"{y} is divisible by 400" if y % 400 == 0 else
               f"{y} is divisible by 4 and is not a century year" if _cal.isleap(y) else
               f"{y} is not a leap year")
        expl = f"February {y} had {ans} days because {why}; so the answer is {ans}."
        params = {"kind": "calendar", "subtype": fam, "year": y, "answer": str(ans)}
        dist = pick3(rng, ["26", "27", "28", "29", "30", "31"], exclude=(str(ans),))
        return text, str(ans), dist, expl, f"cal_{fam}", params
    if fam == "same_date_shift":
        d = _rand_date(rng)
        if d.month == 2 and d.day > 28:
            d = d.replace(day=28)
        shift = rng.choice([1, 2, 3, 4, 5, 8, 10])
        if d.year + shift > 2100:
            return None
        t = d.replace(year=d.year + shift)
        ans = WEEKDAYS[t.weekday()]
        text = (f"What day of the week is {_long(t)}, the same calendar date {shift} year(s) "
                f"after {_long(d)}?")
        expl = (f"{_long(t)} falls on a {ans} in the Gregorian calendar, so the answer is {ans}.")
        params = {"kind": "calendar", "subtype": fam, "date": d.isoformat(),
                  "year_shift": shift, "target_date": t.isoformat(), "answer": ans}
        return text, ans, _weekday_distractors(ans, rng), expl, f"cal_{fam}", params
    if fam == "month_bounds":
        y = rng.randint(1900, 2100)
        m = rng.randint(1, 12)
        last = rng.random() < 0.5
        d = date(y, m, _cal.monthrange(y, m)[1] if last else 1)
        ans = WEEKDAYS[d.weekday()]
        which = "last" if last else "first"
        text = f"What day of the week was the {which} day of {_cal.month_name[m]} {y}?"
        expl = f"The {which} day of {_cal.month_name[m]} {y} is {_long(d)}, a {ans}; so the answer is {ans}."
        params = {"kind": "calendar", "subtype": fam, "year": y, "month": m,
                  "which": which, "date": d.isoformat(), "answer": ans}
        return text, ans, _weekday_distractors(ans, rng), expl, f"cal_{fam}", params
    if fam == "day_of_year":
        y = rng.randint(1900, 2100)
        nth = rng.randint(50, 340)
        d = date(y, 1, 1) + timedelta(days=nth - 1)
        ans = WEEKDAYS[d.weekday()]
        suffix = "th" if 11 <= nth % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(nth % 10, "th")
        ordinal = f"{nth}{suffix}"
        text = f"The {ordinal} day of the year {y} falls on which day of the week?"
        expl = f"Day {nth} of {y} is {_long(d)}, a {ans}; so the answer is {ans}."
        params = {"kind": "calendar", "subtype": fam, "year": y, "nth_day": nth,
                  "date": d.isoformat(), "answer": ans}
        return text, ans, _weekday_distractors(ans, rng), expl, f"cal_{fam}", params
    if fam == "repeat_year":
        y = rng.randint(1995, 2085)
        def same_cal(yy):
            return _cal.isleap(yy) == _cal.isleap(y) and date(yy, 1, 1).weekday() == date(y, 1, 1).weekday()
        ans_y = next((yy for yy in range(y + 1, y + 45) if same_cal(yy)), None)
        if ans_y is None or ans_y > 2100:
            return None
        cands = [yy for yy in (ans_y + d for d in (1, -1, 2, -2, 3, -3, 4, 5, -4, 6, 7, -5, 8))
                 if yy > y and not same_cal(yy)]
        if len(cands) < 3:
            return None
        dist = [str(v) for v in rng.sample(cands, 3)]
        text = f"The calendar of the year {y} will first repeat in which year?"
        expl = (f"The year {ans_y} has the same leap-year status and the same 1 January weekday "
                f"as {y}, and no earlier year does, so the first repetition is {ans_y}.")
        params = {"kind": "calendar", "subtype": fam, "year": y, "answer": str(ans_y),
                  "jan1_weekday": WEEKDAYS[date(y, 1, 1).weekday()], "is_leap": _cal.isleap(y)}
        return text, str(ans_y), dist, expl, f"cal_{fam}", params
    return None


CAL_PLANS = {
    "EASY": ["day_of_week", "feb_days", "plus_days", "day_of_week", "month_bounds",
             "leap_count", "day_of_week", "plus_days", "same_date_shift", "feb_days"],
    "MEDIUM": ["day_of_week", "plus_days", "interval_days", "leap_count", "same_date_shift",
               "month_bounds", "day_of_week", "day_of_year", "feb_days", "plus_days",
               "interval_days", "leap_count", "same_date_shift", "month_bounds",
               "day_of_week", "plus_days", "day_of_year", "interval_days", "feb_days",
               "leap_count", "same_date_shift", "day_of_week", "plus_days", "month_bounds",
               "interval_days", "day_of_year", "leap_count", "feb_days", "same_date_shift",
               "day_of_week"],
    "HARD": ["plus_days", "interval_days", "same_date_shift", "repeat_year", "day_of_year",
             "leap_count", "month_bounds", "day_of_week", "interval_days", "plus_days",
             "same_date_shift", "repeat_year", "day_of_year", "leap_count", "feb_days",
             "interval_days", "plus_days", "same_date_shift", "repeat_year", "month_bounds"],
    "ADVANCED": ["repeat_year", "interval_days", "plus_days", "same_date_shift", "day_of_year",
                 "repeat_year", "leap_count", "interval_days", "plus_days", "same_date_shift"],
}


def calendar_candidates():
    slug = "calendar-recorded"
    cands, seen = [], set()
    rng = random.Random(3504)
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        pats = CAL_PLANS[diff]
        assert len(pats) == NEW_QUOTAS[slug][diff], (diff, len(pats))
        for i, fam in enumerate(pats):
            for _ in range(120):
                spec = _cal_spec(rng, fam, diff)
                if spec and add_spec(cands, seen, slug, diff, i, rng, spec):
                    break
            else:
                raise RuntimeError(f"calendar slot stuck {diff} {i} {fam}")
    return cands


# ================================================================ assembly
def all_candidates():
    return (statement_candidates() + insert_candidates()
            + decision_candidates() + calendar_candidates())


def reasoning_gen_e_candidates():
    return all_candidates()


def generate_candidates():
    return all_candidates()


def candidates():
    return all_candidates()


def _recompute_insert(p):
    grid, rule = p["grid"], p["rule"]
    op, orient = rule["operation"], rule["orientation"]
    tr, tc = rule["target_position"]
    (r1, c1), (r2, c2) = rule["operands_positions"]
    a, b = grid[r1][c1], grid[r2][c2]
    assert a is not None and b is not None
    if op == "sum_const":
        line = [grid[tr][j] for j in range(3)] if orient == "row" else [grid[i][tc] for i in range(3)]
        val = rule["constant"] - sum(v for v in line if v is not None)
        lines = grid if orient == "row" else [[grid[r][c] for r in range(3)] for c in range(3)]
        for cells in lines:
            if None not in cells:
                assert sum(cells) == rule["constant"], (cells, rule)
    else:
        val = _apply_op(op, a, b, rule)
        # every complete line must satisfy the same rule
        if orient == "row":
            for r, row in enumerate(grid):
                if None not in row:
                    assert _apply_op(op, row[0], row[1], rule) == row[2], (op, row, rule)
        else:
            for cidx in range(3):
                colvals = [grid[r][cidx] for r in range(3)]
                if None not in colvals:
                    assert _apply_op(op, colvals[0], colvals[1], rule) == colvals[2], (op, colvals, rule)
    return str(val) == p["answer"]


def _recompute_decision(p):
    def passes(cand):
        attrs = cand["attrs"]
        exc = p.get("exception")
        for crit in p["criteria"]:
            if exc and crit["field"] == exc["field"]:
                if _pass_val(attrs, crit):
                    continue
                if attrs.get(exc["condition_field"]) == exc["condition_value"] \
                        and attrs[crit["field"]] <= exc["relaxed_value"]:
                    continue
                return False
            if not _pass_val(attrs, crit):
                return False
        return True
    if p["query"]["type"] == "top_by_policy":
        def keyfn(c):
            return tuple(-c["attrs"][pol["field"]] if pol["direction"] == "desc"
                         else c["attrs"][pol["field"]] for pol in p["query"]["policy"])
        ranked = sorted(p["candidates"], key=keyfn)
        assert keyfn(ranked[0]) != keyfn(ranked[1])
        return ranked[0]["name"] == p["answer"]
    eligible = [c["name"] for c in p["candidates"] if passes(c)]
    return eligible == p["eligible"] == [p["answer"]]


def _recompute_calendar(p):
    st, ans = p["subtype"], p["answer"]
    if st == "day_of_week":
        return WEEKDAYS[date.fromisoformat(p["date"]).weekday()] == ans
    if st == "plus_days":
        d = date.fromisoformat(p["date"]) + timedelta(days=p["offset_days"])
        return WEEKDAYS[d.weekday()] == ans and d.isoformat() == p["target_date"]
    if st == "interval_days":
        d = (date.fromisoformat(p["end_date"]) - date.fromisoformat(p["start_date"])).days
        return str(d) == ans
    if st == "leap_count":
        return str(sum(1 for y in range(p["start_year"], p["end_year"] + 1) if _cal.isleap(y))) == ans
    if st == "feb_days":
        return str(_cal.monthrange(p["year"], 2)[1]) == ans
    if st == "same_date_shift":
        d = date.fromisoformat(p["date"]).replace(year=date.fromisoformat(p["date"]).year + p["year_shift"])
        return WEEKDAYS[d.weekday()] == ans and d.isoformat() == p["target_date"]
    if st == "month_bounds":
        return WEEKDAYS[date.fromisoformat(p["date"]).weekday()] == ans
    if st == "day_of_year":
        d = date(p["year"], 1, 1) + timedelta(days=p["nth_day"] - 1)
        return WEEKDAYS[d.weekday()] == ans and d.isoformat() == p["date"]
    if st == "repeat_year":
        y = p["year"]
        def same(yy):
            return _cal.isleap(yy) == _cal.isleap(y) and date(yy, 1, 1).weekday() == date(y, 1, 1).weekday()
        first = next(yy for yy in range(y + 1, y + 60) if same(yy))
        return str(first) == ans
    return False


def _recompute_row(r):
    p = r["_params"]
    kind = p["kind"]
    if kind == "statement_based":
        bank = {t[0]: t[1] for t in STMT_BANKS[p["subtype"]]}
        return bank[p["template_id"]] == p["verdict"] and STMT_LABELS[p["subtype"]][p["verdict"]] == p["answer"]
    if kind == "insert_missing_number":
        return _recompute_insert(p)
    if kind == "decision_making":
        return _recompute_decision(p)
    if kind == "calendar":
        return _recompute_calendar(p)
    return False


def _verify(rows):
    from collections import Counter
    got = Counter((r["chapter_slug"], r["difficulty"]) for r in rows)
    for slug in ("statement-based-questions", "insert-the-missing-number",
                 "decision-making", "calendar-recorded"):
        for diff, quota in NEW_QUOTAS[slug].items():
            assert got[(slug, diff)] == quota, (slug, diff, got[(slug, diff)], quota)
    texts = [r["question_text"] for r in rows]
    assert len(texts) == len(set(texts)), "duplicate question texts"
    bands = {"EASY": (0, 1), "MEDIUM": (2, 3), "HARD": (4, 5), "ADVANCED": (6, 99)}
    for r in rows:
        opts = list(r["options"].values())
        assert len(opts) == 4 and len(set(opts)) == 4, r["question_text"]
        ans = r["options"][r["correct_option"]]
        assert ans in r["explanation"], (r["question_text"], ans)
        lo, hi = bands[r["difficulty"]]
        assert lo <= r["_score"] <= hi, (r["difficulty"], r["_score"])
        assert r["_params"].get("kind"), r["question_text"]
        assert _recompute_row(r), (r["question_text"], r["_params"])
    fams = Counter(r["_family"] for r in rows)
    return got, fams


if __name__ == "__main__":
    rows = all_candidates()
    got, fams = _verify(rows)
    print(f"total={len(rows)}")
    for slug in ("statement-based-questions", "insert-the-missing-number",
                 "decision-making", "calendar-recorded"):
        print(slug, {d: got[(slug, d)] for d in ("EASY", "MEDIUM", "HARD", "ADVANCED")},
              "n=", sum(got[(slug, d)] for d in NEW_QUOTAS[slug]))
    print("families:", dict(sorted(fams.items())))
    print("all checks passed: quotas, unique texts, 4 distinct options, "
          "explanation contains answer, score bands, _params.kind present")
