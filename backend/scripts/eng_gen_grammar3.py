"""English generators: Conjunction, Narration, Question Tag, Preposition.

SSC-level original items.  Each unit yields exactly 20/30/40 items in
parts 1/2/3 (90 per unit).  Params use only the kinds specified for this
file; extra keys (sent/reported, modal, direct_person ...) merely restate
the stem so an auditor can recompute the shift/tag/collocation.
"""
from __future__ import annotations

import random

from adv_completion_common import NAMES
from eng_completion_common import add_eng, pick3

MALE = ["Aarav", "Akash", "Arjun", "Chirag", "Farhan", "Gopal", "Hari", "Imran",
        "Karan", "Kunal", "Madan", "Nikhil", "Ravi", "Rohan", "Sahil", "Shiv",
        "Sohan", "Tarun", "Varun", "Vikas", "Yash", "Kabir", "Dev", "Yuvraj", "Om", "Bala"]
FEMALE = ["Aditi", "Ananya", "Asha", "Bina", "Divya", "Gauri", "Heena", "Ira",
          "Jaya", "Kavita", "Lakshmi", "Meera", "Naina", "Nisha", "Pari", "Pooja",
          "Priya", "Rani", "Rekha", "Ritu", "Sanvi", "Seema", "Simran", "Sneha",
          "Sunita", "Uma", "Veena", "Zara", "Tara", "Mala", "Rhea", "Indu", "Tina"]
CITIES = ["Jaipur", "Delhi", "Lucknow", "Patna", "Indore", "Nagpur", "Surat",
          "Bhopal", "Kanpur", "Agra", "Udaipur", "Mysuru", "Kochi", "Pune"]
OBJECTS = ["novel", "notebook", "bicycle", "umbrella", "watch", "camera",
           "dictionary", "laptop", "guitar", "pen", "bag", "clock"]
# (base, past, past_participle, -ing, 3rd_sg, object)
VERBS = [
    ("write", "wrote", "written", "writing", "writes", "poems"),
    ("buy", "bought", "bought", "buying", "buys", "a notebook"),
    ("sing", "sang", "sung", "singing", "sings", "a folk song"),
    ("teach", "taught", "taught", "teaching", "teaches", "mathematics"),
    ("build", "built", "built", "building", "builds", "a small bridge"),
    ("draw", "drew", "drawn", "drawing", "draws", "a picture"),
    ("eat", "ate", "eaten", "eating", "eats", "lunch"),
    ("make", "made", "made", "making", "makes", "a paper boat"),
    ("take", "took", "taken", "taking", "takes", "a photograph"),
    ("give", "gave", "given", "giving", "gives", "a gift"),
    ("bring", "brought", "brought", "bringing", "brings", "a gift"),
    ("finish", "finished", "finished", "finishing", "finishes", "the work"),
    ("help", "helped", "helped", "helping", "helps", "the old man"),
    ("visit", "visited", "visited", "visiting", "visits", "the museum"),
    ("paint", "painted", "painted", "painting", "paints", "the wall"),
    ("prepare", "prepared", "prepared", "preparing", "prepares", "lunch"),
    ("open", "opened", "opened", "opening", "opens", "the window"),
    ("close", "closed", "closed", "closing", "closes", "the door"),
    ("answer", "answered", "answered", "answering", "answers", "the question"),
    ("complete", "completed", "completed", "completing", "completes", "the form"),
    ("carry", "carried", "carried", "carrying", "carries", "the bag"),
    ("solve", "solved", "solved", "solving", "solves", "the sum"),
    ("read", "read", "read", "reading", "reads", "a novel"),
    ("fix", "fixed", "fixed", "fixing", "fixes", "the cycle"),
]


def _slots(i):
    return {
        "x": NAMES[i % len(NAMES)],
        "y": NAMES[(i + 23) % len(NAMES)],
        "z": NAMES[(i + 41) % len(NAMES)],
        "city": CITIES[i % len(CITIES)],
        "o": OBJECTS[i % len(OBJECTS)],
        "o2": OBJECTS[(i + 5) % len(OBJECTS)],
        "subj": "he" if i % 2 == 0 else "she",
    }


def _gender_name(i, male):
    lst = MALE if male else FEMALE
    return lst[(i // 2 + (0 if male else 3)) % len(lst)]


def _distinct(pool, ans, n=3):
    out = []
    for p in pool:
        if p != ans and p not in out:
            out.append(p)
    return out[:n]


def _fill(template, i, extra=None):
    s = _slots(i)
    if extra:
        s.update(extra)
    return template.format(**s)


# ---------------------------------------------------------------- conjunction
CORR_TEMPLATES = {
    "either...or": [
        "Only one choice is allowed: {x} may take ___ the bus ___ the train to {city}.",
        "{x} may choose only one drink: ___ tea ___ coffee.",
        "{x} will stay ___ in {city} ___ at home this weekend.",
        "Only one pupil will get the prize: it may go to ___ {x} ___ {y}.",
        "{x} can sit ___ near the window ___ near the door in the hall.",
        "We must reach the island by ___ the bridge ___ the ferry.",
    ],
    "neither...nor": [
        "___ {x} nor {y} was present in the hall today.",
        "{x} liked ___ tea nor coffee that morning.",
        "___ the guard nor the driver was awake at night.",
        "{x} had ___ money nor time for the journey to {city}.",
        "___ the books nor the pen was on the table in the room.",
        "___ {x} nor {y} knew the answer to the question.",
    ],
    "both...and": [
        "{x} is ___ a singer ___ a writer.",
        "{x} bought ___ rice ___ wheat from the market in {city}.",
        "The hall is ___ clean ___ bright in the morning.",
        "{x} speaks ___ Hindi ___ English fluently.",
        "___ patience ___ courage helped {x} succeed in life.",
        "{x} kept ___ the keys ___ the purse safely in a bag.",
    ],
    "not only...but also": [
        "{x} is ___ a teacher ___ a writer in {city}.",
        "{x} ___ sings well ___ dances well on the stage.",
        "The book is ___ useful ___ interesting for {x}.",
        "{x} ___ helps the poor ___ teaches children free of cost.",
        "___ brave ___ kind, {x} helped everyone in {city}.",
        "{x} reads ___ novels ___ poems in the library.",
    ],
    "whether...or": [
        "I do not know ___ {x} will come ___ not today.",
        "Tell me ___ {x} passed ___ failed the test.",
        "We do not know ___ the shop in {city} is open ___ closed.",
        "She asked ___ tea ___ coffee was ready for {x}.",
        "No one knows ___ {x} wants tea ___ coffee.",
        "We debated ___ to stay ___ to leave early today.",
    ],
}
CORR_WRONG = {
    "either...or": ["neither...nor", "both...and", "not only...but also"],
    "neither...nor": ["either...or", "both...and", "not only...but also"],
    "both...and": ["either...or", "neither...nor", "whether...or"],
    "not only...but also": ["either...or", "neither...nor", "whether...or"],
    "whether...or": ["neither...nor", "both...and", "not only...but also"],
}
# logic -> [(answer, template), ...]
LOGIC_BANK = {
    "cause": [
        ("because", "{x} stayed at home ___ illness was severe."),
        ("because", "The match was cancelled ___ it rained heavily in {city}."),
        ("because", "Roads were flooded ___ it had rained all night."),
        ("because", "{x} apologised ___ the window had been broken."),
        ("so", "{x} worked hard, ___ the result was excellent."),
        ("so", "It rained heavily, ___ the match was cancelled."),
        ("so", "{x} forgot the key, ___ the door remained locked."),
        ("so", "The roads were wet, ___ traffic moved slowly."),
    ],
    "contrast": [
        ("although", "{x} went to the office ___ it was raining."),
        ("although", "{x} smiled ___ the news was sad."),
        ("although", "The journey was long ___ everyone enjoyed it."),
        ("although", "{x} continued working ___ the day was tiring."),
        ("but", "{x} is poor, ___ honest."),
        ("but", "It rained heavily, ___ the match continued in {city}."),
        ("but", "The road was narrow, ___ traffic moved smoothly."),
        ("but", "{x} failed twice, ___ never lost courage."),
    ],
    "condition": [
        ("if", "{x} will succeed ___ hard work is done daily."),
        ("if", "Please call {y} ___ help is needed at home."),
        ("if", "You will fail the test ___ you do not study regularly."),
        ("if", "The crop will grow well ___ it rains in time."),
        ("unless", "You will miss the train ___ you leave now."),
        ("unless", "{x} cannot enter the hall ___ a pass is shown."),
        ("unless", "She will not recover ___ complete rest is taken."),
        ("unless", "Do not speak ___ permission is given by {x}."),
    ],
    "time": [
        ("when", "Please call {x} ___ you reach home."),
        ("when", "{x} was reading in {city} ___ the bell rang."),
        ("when", "{x} smiled ___ a child gave a flower in {city}."),
        ("when", "Everyone stood up ___ the teacher entered the hall."),
        ("when", "{x} reached the station ___ the train had left."),
        ("when", "The lights failed ___ we were having dinner."),
    ],
    "purpose": [
        ("so that", "{x} studies daily ___ success may come in the examination."),
        ("so that", "Save money ___ a bicycle can be bought for {x}."),
        ("so that", "He spoke slowly ___ everyone could understand him."),
        ("so that", "Sit near the board ___ the writing can be seen clearly."),
        ("so that", "{x} wrote neatly ___ the teacher could read the copy."),
        ("so that", "Lock the gate ___ the dog cannot run out."),
    ],
    "addition": [
        ("also", "{x} can swim well and can ___ ride a bicycle."),
        ("also", "The city is old and ___ very crowded."),
        ("also", "She bought rice and ___ vegetables from the market."),
        ("also", "{x} writes poems and ___ essays for the school magazine."),
        ("also", "The hall is big and ___ well lit in {city}."),
        ("also", "{x} plays football and ___ cricket in winter."),
    ],
    "example": [
        ("for example", "{x} likes games ___ , cricket and hockey, very much."),
        ("for example", "Some animals, ___ , the tiger and the elephant, live in forests."),
        ("for example", "He avoids junk food ___ , chips and burgers, at home."),
        ("for example", "Many colours, ___ , red and blue, are used in a painting by {x}."),
        ("for example", "Some festivals, ___ , Diwali and Holi, are loved by {x}."),
        ("for example", "Healthy drinks, ___ , milk and juice, are served to {x}."),
    ],
}
LOGIC_WRONG = {
    "because": ["although", "unless", "moreover"],
    "so": ["because", "although", "unless"],
    "although": ["because", "moreover", "unless"],
    "but": ["because", "moreover", "unless"],
    "if": ["because", "although", "moreover"],
    "unless": ["because", "although", "moreover"],
    "when": ["because", "although", "unless"],
    "so that": ["because", "although", "unless"],
    "also": ["because", "although", "for example"],
    "for example": ["because", "although", "moreover"],
}


def conjunction_candidates():
    cands = []
    rng = random.Random(3301)
    corr_plan = {
        1: [("either...or", 3), ("neither...nor", 3), ("both...and", 3), ("not only...but also", 3)],
        2: [("whether...or", 3), ("either...or", 2), ("neither...nor", 2), ("both...and", 1)],
        3: [("not only...but also", 3), ("neither...nor", 3), ("both...and", 2),
            ("either...or", 2), ("whether...or", 2)],
    }
    logic_plan = {
        1: [("cause", 2), ("contrast", 2), ("condition", 2), ("time", 2)],
        2: [("cause", 4), ("contrast", 4), ("condition", 4), ("time", 3),
            ("purpose", 3), ("addition", 2), ("example", 2)],
        3: [("cause", 4), ("contrast", 4), ("condition", 4), ("time", 4),
            ("purpose", 4), ("addition", 4), ("example", 4)],
    }
    counters = {}
    for part in (1, 2, 3):
        for pair, n in corr_plan[part]:
            for _ in range(n):
                k = counters.get(("c", pair), 0)
                counters[("c", pair)] = k + 1
                i = part * 100 + k * 7 + (hash(pair) % 13)
                first, second = pair.split("...")
                tmpl = CORR_TEMPLATES[pair][k % len(CORR_TEMPLATES[pair])]
                sent = _fill(tmpl, i).replace("___", first, 1).replace("___", second, 1)
                if tmpl.startswith("___"):
                    sent = sent[0].upper() + sent[1:]
                add_eng(cands, "conjunction", part,
                        f'Choose the correct pair to complete: "{sent}"',
                        pair, CORR_WRONG[pair],
                        f'The correct correlative pair is "{pair}".',
                        "conj_correlative", {"kind": "correlative", "answer": pair}, rng=rng)
        for logic, n in logic_plan[part]:
            for _ in range(n):
                k = counters.get(("l", logic), 0)
                counters[("l", logic)] = k + 1
                i = part * 200 + k * 11 + len(logic)
                entries = LOGIC_BANK[logic]
                ans, tmpl = entries[k % len(entries)]
                sent = _fill(tmpl, i).replace("___", ans, 1)
                add_eng(cands, "conjunction", part,
                        f'Choose the correct connector showing {logic}: "{_fill(tmpl, i)}"',
                        ans, LOGIC_WRONG[ans],
                        f'The sense is {logic}, so "{ans}" fits the sentence.',
                        "conj_logic", {"kind": "logic_connector", "logic": logic, "answer": ans},
                        rng=rng)
    return cands


# ------------------------------------------------------------------ narration
WORD_BANK = [
    ("now", "then", "I am busy now.", "{x} said that {subj} was busy ___."),
    ("today", "that day", "I will come today.", "{x} said that {subj} would come ___."),
    ("yesterday", "the previous day", "I met {y} yesterday.", "{x} said that {subj} had met {y} ___."),
    ("tomorrow", "the next day", "I will visit {city} tomorrow.", "{x} said that {subj} would visit {city} ___."),
    ("here", "there", "I live here.", "{x} said that {subj} lived ___."),
    ("ago", "before", "I saw this film two days ago.", "{x} said that {subj} had seen that film two days ___."),
    ("this", "that", "I like this {o}.", "{x} said that {subj} liked ___ {o}."),
    ("tonight", "that night", "I will study tonight.", "{x} said that {subj} would study ___."),
    ("last night", "the previous night", "I slept early last night.", "{x} said that {subj} had slept early ___."),
    ("next week", "the following week", "I will return next week.", "{x} said that {subj} would return ___."),
]
WORD_POOL = ["now", "today", "yesterday", "tomorrow", "here", "then", "that day",
             "the next day", "there", "before", "that night", "the previous day"]
PHRASES = ["finish the work", "bring the notebook", "write a letter", "carry the bag",
           "solve the sum", "read the novel", "complete the form", "paint the wall"]


def _narr_add(cands, slug, part, text, ans, wrong, expl, family, params, rng):
    return add_eng(cands, slug, part, text, ans, wrong, expl, family, params, rng=rng)


def _word_items(cands, part, n, start, rng):
    for j in range(n):
        k = start + j
        word, ans, direct_t, reported_t = WORD_BANK[k % len(WORD_BANK)]
        name = _gender_name(k, k % 2 == 0)
        extra = {"x": name, "subj": "he" if k % 2 == 0 else "she"}
        direct = _fill(direct_t, k * 3 + 1, extra)
        reported_blank = _fill(reported_t, k * 3 + 1, extra)
        reported = reported_blank.replace("___", ans, 1)
        wrong = _distinct([word] + WORD_POOL, ans)
        _narr_add(cands, "narration", part,
                  f'{name} said, "{direct}" Choose the reported-speech word for the blank in '
                  f'"{reported_blank}"',
                  ans, wrong, f'In reported speech, "{word}" changes to "{ans}".',
                  "narr_word",
                  {"kind": "narration_word", "word": word, "answer": ans,
                   "sent": f'{name} said, "{direct}"', "reported": reported}, rng)


def _backshift_items(cands, part, n, start, rng):
    tenses = ["present_simple", "present_continuous", "past_simple",
              "future_will", "modal_can", "present_perfect"]
    for j in range(n):
        k = start + j
        tense = tenses[k % len(tenses)]
        base, past, pp, ing, _3sg, obj = VERBS[(k * 5 + 2) % len(VERBS)]
        name = _gender_name(k + 5, k % 2 == 1)
        subj = "he" if k % 2 == 1 else "she"
        if tense == "present_simple":
            direct = f"I {base} {obj} every day."
            ans, wrong = past, _distinct([_3sg, f"will {base}", f"has {pp}", base, "shall " + base], past)
        elif tense == "present_continuous":
            direct = f"I am {ing} {obj}."
            ans, wrong = f"was {ing}", _distinct([f"is {ing}", f"am {ing}", f"will be {ing}", f"had been {ing}"], f"was {ing}")
        elif tense == "past_simple":
            direct = f"I {past} {obj} yesterday."
            ans, wrong = f"had {pp}", _distinct([past, base, f"will {base}", pp], f"had {pp}")
        elif tense == "future_will":
            direct = f"I will {base} {obj} tomorrow."
            ans, wrong = f"would {base}", _distinct([f"will {base}", base, f"would be {ing}"], f"would {base}")
        elif tense == "modal_can":
            direct = f"I can {base} {obj}."
            ans, wrong = f"could {base}", _distinct([f"can {base}", base, f"will {base}"], f"could {base}")
        else:  # present_perfect
            direct = f"I have {pp} {obj}."
            ans, wrong = f"had {pp}", _distinct([f"has {pp}", pp, f"have {pp}"], f"had {pp}")
        reported_blank = f"{name} said that {subj} ___ {obj}." if tense != "present_simple" else f"{name} said that {subj} ___ {obj} every day."
        if tense == "past_simple":
            reported_blank = f"{name} said that {subj} ___ {obj} the previous day."
        if tense == "future_will":
            reported_blank = f"{name} said that {subj} ___ {obj} the next day."
        reported = reported_blank.replace("___", ans, 1)
        wrong = [w for w in wrong if w != ans][:3]
        while len(wrong) < 3:
            wrong.append("shall " + base if ans != "shall " + base else base + "s")
            wrong = list(dict.fromkeys(wrong))
        _narr_add(cands, "narration", part,
                  f'{name} said, "{direct}" In reported speech, which verb form fills the blank in '
                  f'"{reported_blank}"?',
                  ans, wrong, f'{tense} shifts in reported speech, giving "{ans}".',
                  "narr_backshift",
                  {"kind": "narration_backshift", "tense": tense, "answer": ans,
                   "sent": f'{name} said, "{direct}"', "reported": reported}, rng)


def _pronoun_items(cands, part, cases, start, rng):
    for j, case in enumerate(cases):
        k = start + j
        phrase = PHRASES[k % len(PHRASES)]
        if case == "he_from_I":
            sp, li = _gender_name(k, True), _gender_name(k + 2, False)
            subj, ans = "her", "he"  # subj unused placeholder guard
            direct = f"I will {phrase}."
            blank = f"{sp} told {li} that ___ would {phrase}."
            ans, wrong = "he", ["she", "you", "I"]
            reported = blank.replace("___", ans)
            exp = 'The speaker refers to himself in the third person: "he".'
        elif case == "she_from_I":
            sp, li = _gender_name(k, False), _gender_name(k + 2, True)
            direct = f"I will {phrase}."
            blank = f"{sp} told {li} that ___ would {phrase}."
            ans, wrong = "she", ["he", "you", "I"]
            reported = blank.replace("___", ans)
            exp = 'The speaker refers to herself in the third person: "she".'
        elif case == "they_from_we":
            sp = f"{_gender_name(k, True)} and {_gender_name(k, False)}"
            li = _gender_name(k + 4, k % 2 == 0)
            direct = f"We will {phrase}."
            blank = f"{sp} said to {li} that ___ would {phrase}."
            ans, wrong = "they", ["we", "he", "she"]
            reported = blank.replace("___", ans)
            exp = 'Plural speakers in reported speech become "they".'
        elif case == "he_from_you":
            sp, li = _gender_name(k, False), _gender_name(k + 2, True)
            direct = f"You must {phrase}."
            blank = f"{sp} told {li} that ___ must {phrase}."
            ans, wrong = "he", ["she", "you", "I"]
            reported = blank.replace("___", ans)
            exp = 'The listener addressed as "you" becomes "he" in reported speech.'
        elif case == "she_from_you":
            sp, li = _gender_name(k, True), _gender_name(k + 2, False)
            direct = f"You must {phrase}."
            blank = f"{sp} told {li} that ___ must {phrase}."
            ans, wrong = "she", ["he", "you", "I"]
            reported = blank.replace("___", ans)
            exp = 'The listener addressed as "you" becomes "she" in reported speech.'
        elif case == "his":
            sp = _gender_name(k, True)
            obj = OBJECTS[k % len(OBJECTS)]
            direct = f"This is my {obj}."
            blank = f"{sp} said that this was ___ {obj}."
            ans, wrong = "his", ["her", "your", "my"]
            reported = blank.replace("___", ans)
            exp = '"my" of a male speaker becomes "his" in reported speech.'
        elif case == "her_poss":
            sp = _gender_name(k, False)
            obj = OBJECTS[k % len(OBJECTS)]
            direct = f"This is my {obj}."
            blank = f"{sp} said that this was ___ {obj}."
            ans, wrong = "her", ["his", "your", "my"]
            reported = blank.replace("___", ans)
            exp = '"my" of a female speaker becomes "her" in reported speech.'
        elif case == "object_you":
            male_sp = (k % 2 == 0)
            sp = _gender_name(k, male_sp)
            li = _gender_name(k + 2, not male_sp)
            ans = "him" if not male_sp else "her"
            direct = f"I will {phrase} for you."
            blank = f"{sp} told {li} that {'he' if male_sp else 'she'} would {phrase} for ___."
            wrong = [w for w in ["him", "her", "you", "me"] if w != ans]
            reported = blank.replace("___", ans)
            exp = f'The listener addressed as "you" becomes "{ans}" as object here.'
        else:
            continue
        sent = f'{sp} said to {li}, "{direct}"' if "told" in blank else f'{sp} said, "{direct}"'
        if case in ("his", "her_poss"):
            sent = f'{sp} said, "{direct}"'
        _narr_add(cands, "narration", part,
                  f'{sent} In the reported form "{blank}", which pronoun fills the blank?',
                  ans, wrong, exp, "narr_pronoun",
                  {"kind": "narration_pronoun", "speaker_person": 1, "listener_person": 2,
                   "direct_person": 2 if "_from_you" in case or case == "object_you" else 1,
                   "target_person": 3, "answer": ans, "sent": sent, "reported": reported}, rng)


def _question_items(cands, part, n, start, rng):
    for j in range(n):
        k = start + j
        base, past, pp, ing, _3sg, obj = VERBS[(k * 3 + 1) % len(VERBS)]
        male_student = (k % 2 == 0)
        student = _gender_name(k, male_student)
        asker = _gender_name(k + 3, not male_student)
        subj = "he" if male_student else "she"
        kind = k % 8
        if kind == 0:
            direct = "Are you ready for the test?"
            ans = f"whether {subj} was ready for the test"
            wrong = [f"whether was {subj} ready for the test", f"that {subj} is ready for the test",
                     f"whether {subj} is ready for the test"]
        elif kind == 1:
            direct = f"Did you {base} {obj}?"
            ans = f"whether {subj} had {pp} {obj}"
            wrong = [f"whether {subj} {past} {obj}", f"whether did {subj} {base} {obj}",
                     f"that {subj} had {pp} {obj}"]
        elif kind == 2:
            direct = f"Have you {pp} {obj}?"
            ans = f"whether {subj} had {pp} {obj}"
            wrong = [f"whether {subj} has {pp} {obj}", f"whether had {subj} {pp} {obj}",
                     f"that {subj} has {pp} {obj}"]
        elif kind == 3:
            direct = f"Can you {base} {obj}?"
            ans = f"whether {subj} could {base} {obj}"
            wrong = [f"whether {subj} can {base} {obj}", f"whether could {subj} {base} {obj}",
                     f"that {subj} could {base} {obj}"]
        elif kind == 4:
            direct = f"Will you {base} {obj}?"
            ans = f"whether {subj} would {base} {obj}"
            wrong = [f"whether {subj} will {base} {obj}", f"whether would {subj} {base} {obj}",
                     f"that {subj} will {base} {obj}"]
        elif kind == 5:
            dobj = OBJECTS[k % len(OBJECTS)]
            direct = "Where do you live?"
            ans = f"where {subj} lived"
            wrong = [f"where does {subj} live", f"where did {subj} live", f"that {subj} lives there"]
        elif kind == 6:
            direct = "Why did you come late?"
            ans = f"why {subj} had come late"
            wrong = [f"why did {subj} come late", f"why {subj} came late yesterday", f"why does {subj} come late"]
        else:
            direct = f"What are you {ing}?"
            ans = f"what {subj} was {ing}"
            wrong = [f"what is {subj} {ing}", f"what {subj} is {ing}", f"that {subj} was {ing}"]
        wrong = _distinct(wrong, ans)
        sent = f'{asker} asked {student}, "{direct}"'
        _narr_add(cands, "narration", part,
                  f'{sent} Choose the correct reported clause after "asked" (past reporting verb):',
                  ans, wrong, f'The reported clause is "{ans}".',
                  "narr_question",
                  {"kind": "narration_question", "answer": ans, "sent": sent,
                   "reported": f"{asker} asked {student} {ans}."}, rng)


def _imperative_items(cands, part, n, start, rng):
    pos_phrases = ["sit down", "open the window", "close the door", "bring a pen",
                   "stand up", "listen carefully", "wait near the door", "stop talking"]
    neg_phrases = ["shout in the hall", "run in the corridor", "touch the wire", "leave the class"]
    for j in range(n):
        k = start + j
        negative = (j % 4 == 3)
        male_listener = (k % 2 == 0)
        speaker = _gender_name(k, not male_listener)
        listener = _gender_name(k + 2, male_listener)
        pron = "him" if male_listener else "her"
        if negative:
            phrase = neg_phrases[(k // 4) % len(neg_phrases)]
            direct = f"Do not {phrase}."
            ans = f"told {pron} not to {phrase}"
            wrong = [f"told {pron} not {phrase}", f"told {pron} that do not {phrase}",
                     f"tell {pron} not to {phrase}"]
            reported = f"{speaker} {ans}."
        else:
            phrase = pos_phrases[k % len(pos_phrases)]
            direct = phrase[0].upper() + phrase[1:] + "."
            ans = f"told {pron} to {phrase}"
            wrong = [f"told {pron} {phrase}", f"told {pron} that {phrase}",
                     f"tell {pron} to {phrase}"]
            reported = f"{speaker} {ans}."
        _narr_add(cands, "narration", part,
                  f'{speaker} said to {listener}, "{direct}" Choose the reported form with "told":',
                  ans, _distinct(wrong, ans),
                  f'The imperative is reported as "{ans}".',
                  "narr_imperative",
                  {"kind": "narration_imperative", "answer": ans,
                   "sent": f'{speaker} said to {listener}, "{direct}"', "reported": reported}, rng)


def narration_candidates():
    cands = []
    rng = random.Random(3302)
    _word_items(cands, 1, 10, 0, rng)
    _backshift_items(cands, 1, 10, 0, rng)
    _word_items(cands, 2, 6, 10, rng)
    _backshift_items(cands, 2, 8, 10, rng)
    _pronoun_items(cands, 2, ["he_from_I", "she_from_I", "he_from_you", "she_from_you",
                              "he_from_I", "she_from_I", "his", "object_you"], 0, rng)
    _question_items(cands, 2, 8, 0, rng)
    _word_items(cands, 3, 4, 16, rng)
    _backshift_items(cands, 3, 6, 18, rng)
    _pronoun_items(cands, 3, ["they_from_we", "they_from_we", "he_from_I", "she_from_I",
                              "her_poss", "object_you", "he_from_you", "she_from_you"], 20, rng)
    _question_items(cands, 3, 10, 8, rng)
    _imperative_items(cands, 3, 12, 0, rng)
    return cands


# --------------------------------------------------------------- question tag
BE_NEG = {"is": "isn't", "are": "aren't", "was": "wasn't", "were": "weren't"}
MODAL_NEG = {"can": "can't", "could": "couldn't", "will": "won't", "would": "wouldn't",
             "must": "mustn't", "should": "shouldn't", "shall": "shan't"}


def _tag_add(cands, part, stmt, ans, polarity, aux, pronoun, expl, rng, modal=None):
    params = {"kind": "tag", "polarity": polarity, "aux": aux,
              "subject_pronoun": pronoun, "answer": ans, "statement": stmt}
    if modal:
        params["modal"] = modal
    add_eng(cands, "question-tag", part, f'Choose the correct question tag: "{stmt}" ___',
            ans, _tag_wrong(ans, rng), expl, "qtag", params, rng=rng)


def _tag_wrong(ans, rng):
    pool = ["isn't he", "aren't they", "doesn't she", "didn't he", "haven't they",
            "can't she", "won't he", "is he", "are they", "does she", "hasn't he",
            "couldn't they", "shall we", "will you", "aren't I"]
    return _distinct(pick3(rng, list(pool), exclude=[ans]), ans)


def _be_items(cands, part, n, start, rng, negative_statement=False):
    pres = ["a teacher", "a doctor", "ready for the test", "very busy today",
            "honest and kind", "happy with the result"]
    pastp = ["ill yesterday", "busy yesterday", "absent that day", "ready for the journey"]
    plurals = ["The students", "The teachers", "The children", "The players"]
    its = [("The cat", "is", "asleep on the chair"), ("The dog", "was", "near the door"),
           ("The book", "is", "on the table"), ("The car", "was", "outside the hall")]
    for j in range(n):
        k = start + j
        typ = k % 5
        if typ == 0:
            name, form, pron = _gender_name(k, True), ("is" if k % 10 < 5 else "was"), "he"
            pred = pres[k % len(pres)] if form == "is" else pastp[k % len(pastp)]
        elif typ == 1:
            name, form, pron = _gender_name(k, False), ("is" if k % 10 < 5 else "was"), "she"
            pred = pres[k % len(pres)] if form == "is" else pastp[k % len(pastp)]
        elif typ == 2:
            name, form, pron = plurals[k % 4], ("are" if k % 10 < 5 else "were"), "they"
            pred = (pres[k % len(pres)] if form == "are" else pastp[k % len(pastp)])
            if form == "are":
                pred = ["ready for the test", "absent today", "happy with the result", "busy in the hall"][k % 4]
        elif typ == 3:
            name, form, pred = its[k % len(its)]
            pron = "it"
        else:
            name, form, pron = "You", "are", "you"
            you_preds = ["ready for the test", "busy today", "happy today",
                         "a student", "honest and kind", "present in the hall"]
            pred = you_preds[(k // 5) % len(you_preds)]
        stmt = f"{name} {form} {pred}."
        ans = f"{BE_NEG[form]} {pron}"
        _tag_add(cands, part, stmt, ans, "negative", "be", pron,
                 f'The statement is positive, so the tag is "{ans}".', rng)


def _have_items(cands, part, n, start, rng):
    done = [("completed", "the work"), ("finished", "lunch"), ("written", "a letter"),
            ("bought", "a notebook"), ("read", "a novel"), ("seen", "the film"),
            ("done", "the homework"), ("prepared", "lunch"), ("opened", "the window"),
            ("answered", "the question")]
    for j in range(n):
        k = start + j
        pp, obj = done[k % len(done)]
        typ = k % 4
        if typ == 0:
            name, form, pron = _gender_name(k, True), "has", "he"
        elif typ == 1:
            name, form, pron = _gender_name(k, False), "has", "she"
        elif typ == 2:
            name, form, pron = ["The students", "The teachers", "The children"][k % 3], "have", "they"
        else:
            name, form, pron = "I", "have", "I"
        stmt = f"{name} {form} {pp} {obj}."
        neg = "hasn't" if form == "has" else "haven't"
        ans = f"{neg} {pron}"
        _tag_add(cands, part, stmt, ans, "negative", "have", pron,
                 f'The statement is positive, so the tag is "{ans}".', rng)


def _modal_items(cands, part, n, start, rng):
    phrases = [("swim", "across the pool"), ("sing", "a folk song"), ("drive", "a bus"),
               ("type", "a letter"), ("solve", "this sum"), ("draw", "a picture"),
               ("cook", "lunch"), ("read", "a novel"), ("lift", "this box"), ("speak", "French")]
    modals = ["can", "could", "will", "would", "must", "should"]
    for j in range(n):
        k = start + j
        modal = modals[k % len(modals)]
        base, obj = phrases[k % len(phrases)]
        typ = k % 3
        if typ == 0:
            name, pron = _gender_name(k, True), "he"
        elif typ == 1:
            name, pron = _gender_name(k, False), "she"
        else:
            name, pron = "They", "they"
            stmt = f"{name} {modal} {base} {obj}."
            ans = f"{MODAL_NEG[modal]} they"
            _tag_add(cands, part, stmt, ans, "negative", "modal", pron,
                     f'The statement is positive, so the tag is "{ans}".', rng, modal=modal)
            continue
        stmt = f"{name} {modal} {base} {obj}."
        ans = f"{MODAL_NEG[modal]} {pron}"
        _tag_add(cands, part, stmt, ans, "negative", "modal", pron,
                 f'The statement is positive, so the tag is "{ans}".', rng, modal=modal)


def _do_items(cands, part, n, start, rng):
    phrases = [("play", "chess"), ("sing", "songs"), ("write", "poems"), ("visit", "museums")]
    for j in range(n):
        k = start + j
        base, past, pp, ing, third, obj = VERBS[(k * 4 + 1) % len(VERBS)]
        typ = k % 4
        if typ == 0:  # present plural
            name = ["The students", "The teachers", "The children", "The players"][(k // 4) % 4]
            b2, o2 = phrases[(k // 4) % len(phrases)]
            stmt, ans, pron = f"{name} {b2} {o2} daily.", "don't they", "they"
        elif typ == 1:  # present singular
            male = k % 8 < 4
            name = _gender_name(k, male)
            pron = "he" if male else "she"
            stmt, ans = f"{name} {third} {obj} daily.", f"doesn't {pron}"
        elif typ == 2:  # I / you present
            name = "I" if k % 8 == 2 else "You"
            pron = "I" if name == "I" else "you"
            stmt, ans = f"{name} {base} {obj} daily.", f"don't {pron}"
        else:  # past did
            male = k % 8 == 3
            name, pron = (_gender_name(k, True), "he") if male else ("The students", "they")
            stmt, ans = f"{name} {past} {obj} yesterday.", f"didn't {pron}"
        _tag_add(cands, part, stmt, ans, "negative", "do", pron,
                 f'The statement is positive, so the tag is "{ans}".', rng)


def question_tag_candidates():
    cands = []
    rng = random.Random(3303)
    _be_items(cands, 1, 20, 0, rng)
    _have_items(cands, 2, 10, 0, rng)
    _modal_items(cands, 2, 10, 0, rng)
    _do_items(cands, 2, 10, 0, rng)
    # Part 3 specials (40)
    preds = ["ready", "a student", "tired", "happy", "late", "busy"]
    for i, p in enumerate(preds):
        _tag_add(cands, 3, f"I am {p}.", "aren't I", "negative", "be", "I",
                 'Special tag after "I am" is "aren\'t I".', rng)
    lets = ["go for a walk", "start the work", "leave now", "sit down", "begin the journey", "wait here"]
    for ph in lets:
        _tag_add(cands, 3, f"Let's {ph}.", "shall we", "positive", "modal", "we",
                 'After "Let\'s", the tag is "shall we".', rng, modal="shall")
    imps = ["Open the window", "Sit down", "Listen carefully", "Bring a pen",
            "Don't shout", "Do not run in the hall"]
    for ph in imps:
        _tag_add(cands, 3, f"{ph}.", "will you", "positive", "modal", "you",
                 'An imperative takes the tag "will you".', rng, modal="will")
    every = [("Everybody", "is", "ready"), ("Everyone", "is", "present"),
             ("Everybody", "has", "finished the work"), ("Everyone", "has", "brought a notebook"),
             ("Everybody", "can", "swim well"), ("Everyone", "can", "solve this sum")]
    for subj, form, pred in every:
        if form == "is":
            ans = "aren't they"
        elif form == "has":
            ans = "haven't they"
        else:
            ans = "can't they"
        aux = "be" if form == "is" else ("have" if form == "has" else "modal")
        _tag_add(cands, 3, f"{subj} {form} {pred}.", ans, "negative", aux, "they",
                 f'"{subj}" takes the pronoun they, so the tag is "{ans}".', rng,
                 modal="can" if form == "can" else None)
    neg_stmts = [
        (f"{_gender_name(1, True)} is not a teacher.", "is he", "be", "he"),
        (f"{_gender_name(2, False)} is not ready for the test.", "is she", "be", "she"),
        ("The students are not ready today.", "are they", "be", "they"),
        (f"{_gender_name(3, True)} has not finished the work.", "has he", "have", "he"),
        ("I do not know the answer.", "do I", "do", "I"),
        (f"{_gender_name(4, False)} does not sing well.", "does she", "do", "she"),
        (f"{_gender_name(5, True)} cannot swim across the pool.", "can he", "modal", "he"),
        ("The children did not come yesterday.", "did they", "do", "they"),
    ]
    for stmt, ans, aux, pron in neg_stmts:
        _tag_add(cands, 3, stmt, ans, "positive", aux, pron,
                 f'The statement is negative, so the tag is positive: "{ans}".', rng,
                 modal="can" if aux == "modal" else None)
    # 8 mixed regular advanced tags
    mixed = [
        (f"{_gender_name(6, True)} was absent that day.", "wasn't he", "be", "he", None),
        ("The teachers were busy in the hall.", "weren't they", "be", "they", None),
        (f"{_gender_name(7, False)} should revise the lesson.", "shouldn't she", "modal", "she", "should"),
        (f"{_gender_name(8, True)} would help { _gender_name(9, False)}.", "wouldn't he", "modal", "he", "would"),
        ("You have seen the film.", "haven't you", "have", "you", None),
        (f"{_gender_name(10, False)} did not attend the class yesterday.", "did she", "do", "she", None),
        ("We do not waste water.", "do we", "do", "we", None),
        ("It is raining outside the hall.", "isn't it", "be", "it", None),
    ]
    for stmt, ans, aux, pron, modal in mixed:
        pol = "positive" if " not " in stmt or "n't" in stmt or "cannot" in stmt else "negative"
        _tag_add(cands, 3, stmt, ans, pol, aux, pron,
                 f'The correct question tag is "{ans}".', rng, modal=modal)
    return cands


# ---------------------------------------------------------------- preposition
TIME_ITEMS = [
    ("in", "{x} goes for a walk ___ the morning.", ["at", "on", "by"]),
    ("in", "{x} was born ___ 2020 in {city}.", ["at", "on", "by"]),
    ("in", "{x} will travel ___ June next year.", ["at", "on", "by"]),
    ("in", "{x} studies ___ the evening after dinner.", ["at", "on", "by"]),
    ("on", "{x} will come ___ Monday morning.", ["in", "at", "since"]),
    ("on", "{x} joined the office ___ 5 May.", ["in", "at", "since"]),
    ("on", "The meeting is ___ Friday in {city}.", ["in", "at", "since"]),
    ("on", "{x} will celebrate the result ___ the birthday of a friend.", ["in", "at", "since"]),
    ("at", "{x} reaches the office ___ 9 o'clock.", ["in", "on", "since"]),
    ("at", "{x} sleeps ___ night after dinner.", ["in", "on", "since"]),
    ("at", "The train leaves ___ noon from {city}.", ["in", "on", "since"]),
    ("at", "Please meet {x} ___ midnight at the gate.", ["in", "on", "since"]),
    ("since", "{x} has lived in {city} ___ 2020.", ["for", "in", "at"]),
    ("since", "{x} has been ill ___ Monday.", ["for", "in", "at"]),
    ("since", "It has not rained here ___ January.", ["for", "in", "at"]),
    ("for", "{x} waited ___ two hours at the station.", ["since", "in", "on"]),
    ("for", "{x} stayed in {city} ___ three days.", ["since", "in", "on"]),
    ("for", "{x} practised music ___ five years in {city}.", ["since", "in", "on"]),
    ("by", "{x} must submit the report ___ Friday, without fail.", ["in", "at", "since"]),
    ("by", "{x} must finish the work ___ 5 o'clock today.", ["in", "at", "since"]),
    ("by", "The parcel should reach {city} ___ Monday morning.", ["in", "at", "since"]),
    ("by", "{x} should return the book ___ tomorrow evening.", ["in", "at", "since"]),
    ("in", "{x} works ___ the afternoon in {city}.", ["at", "on", "by"]),
    ("at", "{x} will meet {y} ___ present near the hall.", ["in", "on", "since"]),
]

PLACE_ITEMS = [
    ("in", "{x} kept the keys ___ the box on the table.", ["at", "on", "between"]),
    ("in", "{x} lives ___ {city} with family.", ["at", "on", "between"]),
    ("in", "The cat is ___ the garden behind the hall.", ["at", "on", "between"]),
    ("in", "{x} sat ___ the classroom near the board.", ["at", "on", "between"]),
    ("at", "{x} is waiting ___ the bus stop near {city}.", ["in", "on", "between"]),
    ("at", "{x} is ___ home today.", ["in", "on", "between"]),
    ("at", "Meet {x} ___ the door of the hall.", ["in", "on", "between"]),
    ("at", "{x} studies ___ school in {city}.", ["in", "on", "between"]),
    ("on", "The book is ___ the table in the room.", ["in", "at", "between"]),
    ("on", "{x} wrote the name ___ page five of the diary.", ["in", "at", "between"]),
    ("on", "The picture hangs ___ the wall of the hall.", ["in", "at", "between"]),
    ("on", "{x} lives ___ the first floor of the building.", ["in", "at", "between"]),
    ("between", "{x} sat ___ {y} and {z} at lunch.", ["among", "in", "on"]),
    ("between", "The shop is ___ the bank and the school.", ["among", "in", "on"]),
    ("between", "{x} stood ___ two trees in the garden.", ["among", "in", "on"]),
    ("among", "Distribute the sweets ___ the students in the class.", ["between", "in", "on"]),
    ("among", "{x} is popular ___ the students in {city}.", ["between", "in", "on"]),
    ("among", "She is respected ___ the villagers of the place.", ["between", "in", "on"]),
    ("under", "The cat hid ___ the table during the storm.", ["on", "in", "between"]),
    ("under", "Bags are kept ___ the bed in the room.", ["on", "in", "between"]),
    ("under", "{x} hid ___ the bridge during the rain.", ["on", "in", "between"]),
    ("behind", "The bicycle was parked ___ the school in {city}.", ["in", "on", "between"]),
    ("behind", "{x} stood ___ the door of the hall.", ["in", "on", "between"]),
    ("behind", "The garden is ___ the house near the road.", ["in", "on", "between"]),
    ("beside", "{x} sat ___ {y} in the hall.", ["between", "among", "under"]),
    ("beside", "The small temple is ___ the river in {city}.", ["between", "among", "under"]),
    ("beside", "{x} kept the bag ___ the chair.", ["between", "among", "under"]),
]

COLLOCATION_BANK = [
    ("interested", "in", ["on", "at", "for"], "{x} is very interested ___ music and painting."),
    ("depend", "on", ["in", "at", "from"], "{x} had to depend ___ family support during hard days."),
    ("afraid", "of", ["from", "at", "for"], "{x} is afraid ___ dogs and darkness."),
    ("good", "at", ["on", "for", "to"], "{x} is good ___ mathematics and science."),
    ("proud", "of", ["from", "at", "for"], "{x} is proud ___ the excellent school result."),
    ("accused", "of", ["for", "at", "with"], "{x} was accused ___ stealing the money."),
    ("different", "from", ["at", "for", "with"], "{x} finds this book different ___ that one."),
    ("married", "to", ["with", "from", "at"], "{x} got married ___ a doctor in {city}."),
    ("suffer", "from", ["with", "by", "at"], "{x} suffers ___ fever every winter."),
    ("consists", "of", ["with", "from", "at"], "{x} says the team consists ___ five players."),
    ("fond", "of", ["at", "for", "from"], "{x} is fond ___ sweets and music."),
    ("famous", "for", ["from", "at", "with"], "{city} is famous ___ its old fort."),
    ("listen", "to", ["at", "for", "from"], "{x} listened ___ the teacher in the hall."),
    ("belongs", "to", ["with", "at", "from"], "This book belongs ___ {y}."),
    ("insisted", "on", ["for", "at", "from"], "{x} insisted ___ paying the bill after lunch."),
    ("succeeded", "in", ["at", "for", "from"], "{x} succeeded ___ passing the examination."),
    ("prevented", "from", ["to", "at", "for"], "The guard prevented {y} ___ entering the hall."),
    ("escaped", "from", ["to", "at", "for"], "The prisoner escaped ___ the jail at night."),
    ("keen", "on", ["in", "at", "for"], "{x} is keen ___ cricket and football."),
    ("tired", "of", ["from", "at", "for"], "{x} is tired ___ waiting in the queue."),
    ("capable", "of", ["for", "at", "from"], "{x} is capable ___ doing this work alone."),
    ("guilty", "of", ["for", "at", "with"], "{x} was found guilty ___ theft in the case."),
    ("responsible", "for", ["of", "at", "with"], "{x} is responsible ___ the new project."),
    ("relies", "on", ["at", "from", "with"], "{x} relies ___ family support in hard times."),
    ("congratulated", "on", ["for", "at", "from"], "{x} congratulated {y} ___ success in the test."),
    ("warned", "about", ["for", "at", "from"], "{x} warned {y} ___ the danger on the road."),
    ("complained", "about", ["for", "at", "from"], "{x} complained ___ the noise in the hall."),
    ("laughed", "at", ["for", "from", "with"], "{x} laughed ___ the joke in the class."),
    ("waited", "for", ["at", "from", "on"], "{x} waited ___ the bus near the station."),
    ("searched", "for", ["at", "from", "with"], "{x} searched ___ the lost keys in the room."),
    ("applied", "for", ["at", "from", "with"], "{x} applied ___ a job in {city}."),
    ("apologised", "to", ["for", "at", "from"], "{x} apologised ___ the teacher for the mistake."),
    ("argued", "with", ["at", "from", "on"], "{x} argued ___ {y} in the meeting over the bill."),
    ("devoted", "to", ["for", "at", "from"], "{x} is devoted ___ studies in the library."),
    ("invited", "to", ["for", "at", "from"], "{x} invited {y} ___ the wedding in {city}."),
    ("supplied", "with", ["for", "at", "from"], "{x} supplied the village ___ water in summer."),
]


def _time_items(cands, part, n, start, rng):
    for j in range(n):
        k = start + j
        ans, tmpl, wrong = TIME_ITEMS[k % len(TIME_ITEMS)]
        add_eng(cands, "preposition", part,
                f'Choose the correct preposition of time: "{_fill(tmpl, k * 7 + 3)}"',
                ans, wrong, f'The correct time preposition is "{ans}".',
                "prep_time", {"kind": "prep_time", "answer": ans}, rng=rng)


def _place_items(cands, part, n, start, rng):
    for j in range(n):
        k = start + j
        ans, tmpl, wrong = PLACE_ITEMS[k % len(PLACE_ITEMS)]
        add_eng(cands, "preposition", part,
                f'Choose the correct preposition of place: "{_fill(tmpl, k * 5 + 1)}"',
                ans, wrong, f'The correct place preposition is "{ans}".',
                "prep_place", {"kind": "prep_place", "answer": ans}, rng=rng)


def _collocation_items(cands, part, n, start, rng):
    for j in range(n):
        k = start + j
        head, ans, wrong, tmpl = COLLOCATION_BANK[k % len(COLLOCATION_BANK)]
        add_eng(cands, "preposition", part,
                f'Choose the correct preposition after "{head}": "{_fill(tmpl, k * 11 + 4)}"',
                ans, wrong, f'"{head}" collocates with "{ans}".',
                "prep_collocation", {"kind": "prep_collocation", "head": head, "answer": ans},
                rng=rng)


def preposition_candidates():
    cands = []
    rng = random.Random(3304)
    _time_items(cands, 1, 20, 0, rng)
    _place_items(cands, 2, 20, 0, rng)
    _time_items(cands, 2, 10, 20, rng)
    _collocation_items(cands, 3, 32, 0, rng)
    _time_items(cands, 3, 4, 40, rng)
    _place_items(cands, 3, 4, 20, rng)
    return cands


def grammar3_candidates():
    return (conjunction_candidates() + narration_candidates() +
            question_tag_candidates() + preposition_candidates())
