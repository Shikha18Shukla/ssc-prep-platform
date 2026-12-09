"""SSC English generators (grammar4): para-jumble, cloze, RC, spotting-errors, improvement.

Each unit exposes exactly 20 (part 1) / 30 (part 2) / 40 (part 3) original items.
Items are built from slot banks (persons, activities, places, objects, connectors)
so stems are combinatorially distinct while answers stay logically forced.
"""
from __future__ import annotations

import itertools
import random
import re

from adv_completion_common import NAMES
from eng_completion_common import add_eng

# ---------------------------------------------------------------- shared banks
FEMALE = {
    "Aditi", "Ananya", "Asha", "Bina", "Divya", "Gauri", "Heena", "Ira", "Jaya",
    "Kavita", "Lakshmi", "Meera", "Naina", "Nisha", "Pari", "Pooja", "Priya",
    "Rani", "Rekha", "Ritu", "Sanvi", "Seema", "Simran", "Sneha", "Sunita",
    "Uma", "Veena", "Zara", "Tara", "Mala", "Rhea", "Indu", "Tina",
}
PERSONS = [
    (n, "She" if n in FEMALE else "He", "she" if n in FEMALE else "he",
     "her" if n in FEMALE else "his")
    for n in NAMES
]
CITIES = [
    "Jaipur", "Mysuru", "Kochi", "Pune", "Lucknow", "Darjeeling", "Indore",
    "Patna", "Surat", "Nagpur", "Bhopal", "Guwahati", "Coimbatore", "Vadodara",
    "Rajkot", "Agra", "Varanasi", "Kanpur", "Meerut", "Ranchi", "Raipur",
    "Jodhpur", "Dehradun", "Shimla",
]
MONTHS = [
    "January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December",
]
PLACES = [
    "the school library", "the riverside park", "the community garden",
    "the lakeside studio", "the cultural hall", "the public pool",
    "the morning market", "the school auditorium",
]
ROOMS = ["library hall", "school ground", "community hall", "morning park", "cultural hall"]
OBJECTS = [
    "a borrowed camera", "a steel water bottle", "a colour notebook",
    "a small basket", "a wooden flute", "an old atlas", "a packet of seeds",
    "a warm jacket", "a printed notebook", "a small umbrella",
]
ACT_NOUNS = [
    "photography", "gardening", "painting", "music", "cooking", "chess",
    "cycling", "drama", "swimming", "reading", "yoga", "science",
]
PLURALS = ["students", "players", "members", "guests", "volunteers", "dancers", "workers"]


def _ctx(seed: int) -> dict:
    name, pro_cap, pro, poss = PERSONS[(seed * 7 + 3) % len(PERSONS)]
    n2 = NAMES[(seed * 13 + 11) % len(NAMES)]
    if n2 == name:
        n2 = NAMES[(seed * 13 + 12) % len(NAMES)]
    city = CITIES[(seed * 5 + 2) % len(CITIES)]
    city2 = CITIES[(seed * 11 + 7) % len(CITIES)]
    if city2 == city:
        city2 = CITIES[(seed * 11 + 8) % len(CITIES)]
    return {
        "n": name, "name": name, "n2": n2,
        "Pro": pro_cap, "pro": pro, "poss": poss,
        "Poss": poss.capitalize(),
        "refl": "herself" if pro == "she" else "himself",
        "city": city, "city2": city2,
        "place": PLACES[seed % len(PLACES)],
        "room": ROOMS[(seed * 3) % len(ROOMS)],
        "obj": OBJECTS[(seed * 4 + 1) % len(OBJECTS)],
        "act": ACT_NOUNS[(seed * 6 + 2) % len(ACT_NOUNS)],
        "month": MONTHS[(seed * 3 + 1) % 12],
        "year": str(2004 + (seed * 3) % 20),
        "plural": PLURALS[(seed * 5 + 1) % len(PLURALS)],
    }


def _art(word: str) -> str:
    return ("an " if word[0].lower() in "aeiou" else "a ") + word


def _norm_key(text: str) -> str:
    t = " ".join(str(text).strip().split())
    if not t.endswith("?"):
        t = t.rstrip(":.") + "?"
    return t


def _add(cands, seen, slug, part, built, rng) -> bool:
    key = _norm_key(built["text"])
    if key in seen:
        return False
    row = add_eng(cands, slug, part, built["text"], built["answer"],
                  built["distractors"], built["expl"], built["family"],
                  built["params"], rng=rng)
    if row is None:
        return False
    seen.add(key)
    return True


def _fill(cands, slug, part, count, builder, rng):
    seen = {_norm_key(c["question_text"]) for c in cands}
    start = len(cands)
    att = 0
    while len(cands) - start < count and att < count * 60 + 200:
        built = builder(part, att)
        att += 1
        if built:
            _add(cands, seen, slug, part, built, rng)


def _pick(pool, answer, seed, k=3):
    rest = [x for x in pool if x != answer]
    if not rest:
        return []
    start = seed % len(rest)
    out = []
    j = start
    while len(out) < k:
        out.append(rest[j % len(rest)])
        j += 1
    return out


# ---------------------------------------------------------------- para-jumble
# (club, skill noun, gerund phrase, tool, place, place2, detail, result, role)
ACTIVITIES = [
    ("photography club", "photography", "taking morning photographs", "a borrowed camera", "the riverside park", "the old bridge", "a flock of birds over the water", "displayed the best photographs in a small exhibition", "senior photographer"),
    ("gardening club", "gardening", "growing vegetables in neat rows", "a set of small tools", "the community garden", "the mango trees", "dry soil near the young plants", "harvested fresh vegetables for the neighbourhood", "head gardener"),
    ("cooking club", "cooking", "preparing simple healthy meals", "a clean steel vessel", "the training kitchen", "the herb counter", "fresh herbs on the nearby table", "cooked a simple lunch for all the members", "senior cook"),
    ("painting club", "painting", "painting landscapes from nature", "a box of bright colours", "the art room", "the tall trees by the lake", "a bright sunset over the lake", "completed a landscape painting for exhibition", "art teacher"),
    ("music club", "music", "playing the flute", "a bamboo flute", "the school auditorium", "the practice hall", "a soft echo from the empty stage", "performed a short tune before the members", "senior musician"),
    ("coding club", "coding", "writing small computer programs", "an old laptop", "the computer laboratory", "the library desk", "a repeated error in the first program", "completed a simple program for the club notice board", "senior programmer"),
    ("football team", "football", "practising football kicks", "a proper football", "the school ground", "the goalpost", "a muddy patch on the pitch", "helped the team play neatly in a practice match", "football coach"),
    ("drama club", "drama", "rehearsing short scenes", "a printed script", "the school stage", "the rehearsal room", "a forgotten line in the second scene", "acted confidently in the final rehearsal", "drama teacher"),
    ("swimming club", "swimming", "practising different strokes", "a pair of goggles", "the public swimming pool", "the shallow end", "a splash from the next lane", "completed twenty steady laps without stopping", "swimming coach"),
    ("chess club", "chess", "studying chess moves", "a wooden chessboard", "the school library", "the reading table", "a clever move by an older member", "won a friendly game against a senior member", "chess captain"),
    ("cycling club", "cycling", "riding along quiet roads", "a well maintained bicycle", "the lakeside road", "the park gate", "a slow puncture in the rear wheel", "completed a twenty kilometre ride with the group", "cycling captain"),
    ("reading club", "reading", "discussing interesting books", "a pile of storybooks", "the school library", "the reading corner", "a short poem at the end of the book", "presented a favourite story to the whole club", "librarian"),
    ("yoga club", "yoga", "practising morning yoga postures", "a clean yoga mat", "the morning park", "the shaded lawn", "a gentle breeze through the trees", "completed a calm morning routine with the group", "yoga instructor"),
    ("birdwatching club", "birdwatching", "watching birds near the wetlands", "a pair of binoculars", "the city wetlands", "the wooden watchtower", "a snow-white egret near the reeds", "recorded twelve different birds in a small notebook", "senior naturalist"),
    ("science club", "science", "doing simple experiments", "a small telescope", "the school laboratory", "the demonstration table", "a bright planet in the evening sky", "explained a simple experiment to the younger members", "science teacher"),
    ("handicraft club", "handicrafts", "making paper models", "coloured paper and glue", "the community hall", "the display table", "a torn corner on one model", "completed a neat paper model for display", "handicraft teacher"),
]
PRES = [[1, 3, 0, 2], [2, 0, 3, 1], [3, 1, 2, 0], [1, 2, 3, 0], [2, 3, 1, 0], [3, 2, 0, 1]]


def _para_build(part, att):
    seed = att + part * 131
    ctx = _ctx(seed)
    name, pro_cap, pro, _poss = ctx["n"], ctx["Pro"], ctx["pro"], ctx["poss"]
    (club, skill, gerund, tool, place, place2, detail, result, role) = ACTIVITIES[(seed * 5) % len(ACTIVITIES)]
    month = MONTHS[(att * 7 + part * 3) % 12]
    if part == 1:
        conns = ["Then", "Soon", "Afterwards"]
        c1 = conns[seed % 3]
        c2 = conns[(seed + 1) % 3]
        slots = [
            f"{name} joined the {club} at {place} in {month}.",
            f"{c1} {pro} began {gerund} with {tool} under the guidance of {_art(role)}.",
            f"{c2} {pro} noticed {detail} near {place2} and planned the next session more carefully.",
            f"By the end of {month}, {pro} had {result} and spoke proudly about the experience.",
        ]
    elif part == 2:
        pairs = [("Then", "Afterwards"), ("Meanwhile", "Then"), ("Soon", "Afterwards"), ("Then", "Meanwhile")]
        c1, c2 = pairs[seed % len(pairs)]
        slots = [
            f"The {club} met at {place} in {month}, and {name} attended the first session.",
            f"{c1}, {pro} began {gerund} with {tool}.",
            f"{c2}, {pro} noticed {detail} near {place2}.",
            f"As a result, by the end of {month}, {pro} had {result}.",
        ]
    else:
        slots = [
            f"{name} wanted to improve in {skill}, so {pro} joined the {club} at {place} in {month}.",
            f"Because {_art(role)} encouraged regular practice, {pro} began {gerund} with {tool}.",
            f"As a result, {pro} noticed {detail} near {place2} and adjusted the plan for the next session.",
            f"Therefore, by the end of {month}, {pro} had {result} and gained confidence in the activity.",
        ]
    presented = PRES[seed % len(PRES)]
    sentences = {}
    slot_of = {}
    for label, slot_idx in zip("ABCD", presented):
        sentences[label] = slots[slot_idx]
        slot_of[label] = slot_idx
    label_of_slot = {v: k for k, v in slot_of.items()}
    answer = "".join(label_of_slot[s] for s in range(4))
    perms = ["".join(p) for p in itertools.permutations("ABCD") if "".join(p) != answer]
    pref = [p for p in perms if p[0] != answer[0] or p[-1] != answer[-1]]
    start = seed % len(pref)
    distractors = [pref[(start + j) % len(pref)] for j in range(3)]
    presented_text = " ".join(f"({lab}) {sentences[lab]}" for lab in "ABCD")
    text = (f"Rearrange the following sentences to form a coherent paragraph: "
            f"{presented_text} Which order forms a coherent paragraph?")
    expl = (f"The coherent sequence is {answer}: the opener introduces {name} and the {club}, "
            f"the middle sentences follow through pronoun and connector links, "
            f"and the final sentence concludes the account, giving {answer}.")
    params = {"kind": "para_jumble", "order": answer, "sentences": sentences,
              "slots": slot_of, "sentence_slots": dict(slot_of)}
    return {"text": text, "answer": answer, "distractors": distractors,
            "expl": expl, "family": "para_jumble", "params": params}


def para_jumble_candidates():
    cands = []
    rng = random.Random(4401)
    for part, count in ((1, 20), (2, 30), (3, 40)):
        _fill(cands, "para-jumble", part, count, _para_build, rng)
    return cands


# ---------------------------------------------------------------- cloze-test
CLOZE_INTRO = [
    "{n} lives in {city} and enjoys a regular routine with family and friends.",
    "On a quiet morning in {month}, {n} visited {place} with {obj}.",
    "{n} often visits {place} in {city} during weekends and holidays.",
    "Last week, {n} spent a pleasant day at {place} with friends from {city}.",
    "{n} met {n2} at {place} earlier this week.",
    "{n} travels to {place} in {city} whenever time permits.",
]
CLOZE_OUTRO = [
    "The experience was simple, yet it left a pleasant impression on {n}.",
    "Friends often ask {n} about that day, and every detail is still remembered clearly.",
    "Such small moments make ordinary days more interesting and memorable.",
    "By evening, {n} was back home and ready for the next day's work.",
    "The memory of the day remained fresh for {n} for a long time.",
    "It was an ordinary occasion, but {n} described it with genuine interest.",
]

ARTICLES = [
    ("____ sun rises in the east and sets in the west over {city}.", "The", ["A", "An", "One"], "'the' is used for a unique natural object"),
    ("{n} met ___ honest officer at the district office in {city} yesterday.", "an", ["a", "the", "one"], "'an' is used before a vowel sound in 'honest'"),
    ("{n} bought ___ umbrella before the rain began in {city}.", "an", ["a", "the", "one"], "'an' is used before a vowel sound"),
    ("___ Ganga is regarded as a sacred river in many parts of the country.", "The", ["A", "An", "One"], "'the' is used before the name of a sacred river"),
    ("{n} works as ___ engineer in {city}.", "an", ["a", "the", "one"], "'an' is used before a vowel sound"),
    ("{n} plays ___ piano very well at school functions in {city}.", "the", ["a", "an", "one"], "'the' is the standard article used with a musical instrument"),
    ("{n} saw ___ one-rupee coin near the bus stand in {city}.", "a", ["an", "the", "one"], "'a' is used before the consonant sound in 'one'"),
    ("{n} took ___ hour-long journey from {city} to the hills.", "An", ["A", "The", "One"], "'an' is used because 'hour' begins with a vowel sound"),
    ("{n} read ___ interesting story in {place}.", "an", ["a", "the", "one"], "'an' is used before a vowel sound"),
    ("{n} visited ___ Taj Mahal during the holidays.", "The", ["A", "An", "One"], "'the' is used before this famous monument"),
    ("{n} wants to become ___ doctor at a hospital in {city}.", "a", ["an", "the", "one"], "'a' is used before a consonant sound"),
    ("{n} is ___ university student in {city}.", "a", ["an", "the", "one"], "'a' is used because 'university' begins with a consonant sound"),
    ("{n} ate ___ apple before leaving home in {city}.", "an", ["a", "the", "one"], "'an' is used before a vowel sound"),
]
PREPS = [
    ("{n} is very interested ___ {act} and practises it regularly.", "in", ["at", "on", "for"], "'interested in' is the correct collocation"),
    ("{n} is good ___ {act} and helps beginners in {city}.", "at", ["in", "on", "with"], "'good at' is the correct collocation"),
    ("{n} arrived ___ {city} at dawn and was welcomed by {n2}.", "in", ["at", "on", "by"], "'in' is used for arrival in a city"),
    ("{n2} was born ___ {city} and still lives there with family.", "in", ["at", "on", "to"], "'in' is used for the place of birth"),
    ("{n} sat ___ two close friends at lunch in {city}.", "between", ["among", "beside", "behind"], "'between' is used for two persons"),
    ("{n} depends ___ {obj} for daily work in {city}.", "on", ["at", "with", "for"], "'depend on' is the correct collocation"),
    ("{n} suffered ___ fever last week and rested at home.", "from", ["with", "by", "at"], "'suffer from' is the correct collocation"),
    ("{n} travels to work ___ bus every day in {city}.", "by", ["with", "in", "on"], "'by bus' is the correct expression for the mode of travel"),
    ("{n} reaches the office ___ seven o'clock every day.", "at", ["in", "on", "by"], "'at' is used for a specific clock time"),
    ("{n} is afraid ___ dogs near {place}.", "of", ["from", "with", "about"], "'afraid of' is the correct collocation"),
    ("The sweets were divided ___ the two children in {city}.", "between", ["among", "behind", "against"], "'between' is used when two persons are involved"),
    ("{n} is proud ___ the medal received in {city}.", "of", ["for", "at", "with"], "'proud of' is the correct collocation"),
]
VERBS = [
    ("{n} ___ to {place} every morning for a walk.", "goes", ["go", "went", "going"], "a daily routine takes the present simple 'goes'"),
    ("{n} ___ the homework yesterday and submitted it on time.", "completed", ["completes", "complete", "completing"], "'yesterday' needs the past simple 'completed'"),
    ("{n} has ___ three letters this morning.", "written", ["wrote", "writes", "write"], "'has' must be followed by the past participle 'written'"),
    ("{n} did not ___ the meeting yesterday.", "attend", ["attended", "attends", "attending"], "'did not' is followed by the base verb 'attend'"),
    ("Water ___ at one hundred degrees Celsius.", "boils", ["boil", "boiled", "boiling"], "a general truth takes the present simple 'boils'"),
    ("The boys ___ football every Sunday at {place}.", "play", ["plays", "played", "playing"], "a plural subject with a routine takes 'play'"),
    ("{n} ___ the keys yesterday and searched everywhere.", "lost", ["lose", "loses", "losing"], "'yesterday' needs the past simple 'lost'"),
    ("If it rains tomorrow, we ___ at home.", "will stay", ["stay", "stayed", "stays"], "a future result after 'if' takes 'will stay'"),
    ("{n} has ___ English since {year} in {city}.", "taught", ["teaches", "taught", "teach"], "'has' with 'since' needs the past participle 'taught'"),
    ("The sun ___ in the east every day.", "rises", ["rise", "rose", "rising"], "a daily general truth takes 'rises'"),
    ("I wish I ___ a bird so that I could fly.", "were", ["was", "are", "be"], "the subjunctive after 'wish' takes 'were'"),
    ("Neither the teacher nor the students ___ present yesterday.", "were", ["was", "are", "be"], "the nearer subject 'students' is plural and 'yesterday' needs the past tense, so 'were' is required"),
    ("{n} usually ___ to the office by bus in {city}.", "goes", ["go", "went", "going"], "'usually' needs the present simple 'goes'"),
    ("Look! The players ___ the match today.", "are playing", ["play", "plays", "played"], "'Look!' points to an action happening now, needing 'are playing'"),
    ("{n} ___ a novel when {n2} called last night.", "was reading", ["read", "reads", "reading"], "an action interrupted in the past takes 'was reading'"),
    ("By next week, we ___ the project in {city}.", "will finish", ["finish", "finished", "finishes"], "a future deadline takes 'will finish'"),
]
CONJS = [
    ("The match was cancelled ___ rain had flooded the ground.", "because", ["although", "so", "unless"], "the flood gives the reason, needing 'because'"),
    ("___ it rained heavily, the match continued without a break.", "Although", ["Because", "So", "Unless"], "a contrast between rain and continuation needs 'Although'"),
    ("{n} studied regularly, ___ the lessons became easier.", "so", ["because", "although", "unless"], "a result follows regular study, needing 'so'"),
    ("___ you hurry, you will miss the bus.", "Unless", ["Although", "Because", "While"], "a warning about a condition needs 'Unless'"),
    ("{n} read a story ___ {n2} cooked dinner.", "while", ["because", "although", "unless"], "two actions going on together need 'while'"),
    ("Call me ___ you reach the station in {city}.", "when", ["although", "because", "unless"], "the call is tied to the time of reaching, needing 'when'"),
    ("Work hard, ___ you will succeed in the examination.", "and", ["but", "although", "yet"], "a straight addition of result needs 'and'"),
    ("{n} remained cheerful ___ the journey was long and tiring.", "although", ["because", "so", "unless"], "cheerfulness despite a tiring journey needs 'although'"),
    ("{n} carried an umbrella ___ it was raining in {city}.", "because", ["although", "unless", "while"], "rain is the reason for carrying the umbrella, needing 'because'"),
    ("You may choose tea ___ coffee, but choose only one.", "or", ["and", "but", "yet"], "a choice between two drinks needs 'or'"),
    ("{n} neither smiled ___ spoke during the meeting.", "nor", ["and", "but", "or"], "after 'neither' the correlative is 'nor'"),
    ("Wait here ___ I return from {place}.", "until", ["because", "although", "so"], "waiting up to the moment of return needs 'until'"),
    ("Save money ___ you may need it later.", "because", ["although", "unless", "while"], "a future need gives the reason, needing 'because'"),
    ("The train arrived late, ___ the passengers missed their connection.", "so", ["because", "although", "unless"], "missing the connection is a result, needing 'so'"),
]
ADVERBS = [
    ("{n} sang the folk song ___ in a gentle voice at the function.", "sweetly", ["harshly", "loudly", "angrily"], "a gentle voice matches singing 'sweetly'"),
    ("{n} saw the train leaving and ran ___ to catch it.", "quickly", ["slowly", "lazily", "calmly"], "running to catch a train needs 'quickly'"),
    ("{n} copied the notes ___ so the teacher praised the handwriting.", "neatly", ["carelessly", "messily", "illegibly"], "praised handwriting must have been written 'neatly'"),
    ("{n} greeted the officer ___ with folded hands in {city}.", "politely", ["rudely", "angrily", "sharply"], "folded hands show respectful speech, needing 'politely'"),
    ("{n} checked each answer ___ before submitting the paper.", "carefully", ["carelessly", "hurriedly", "roughly"], "checking every answer needs 'carefully'"),
    ("{n} worked ___ all day and completed the project on time.", "hard", ["hardly", "lazily", "rarely"], "working all day to finish needs 'hard', not 'hardly'"),
    ("{n} arrived ___ before everyone else at {place}.", "early", ["late", "rarely", "never"], "arriving before everyone else means 'early'"),
    ("{n} kept the voice low and read ___ in {place}.", "silently", ["loudly", "aloud", "noisily"], "a low voice in a library needs 'silently'"),
    ("{n} danced ___ and the audience admired the grace.", "gracefully", ["clumsily", "awkwardly", "heavily"], "admired grace needs 'gracefully'"),
    ("{n} drove ___ through the fog on the way to {city}.", "safely", ["recklessly", "rashly", "fast"], "driving through fog needs 'safely'"),
    ("{n} smiled ___ when greeting the guests at {place}.", "warmly", ["coldly", "angrily", "blankly"], "a welcoming greeting needs 'warmly'"),
    ("{n} completed the homework ___ without waiting for a reminder.", "promptly", ["belatedly", "lazily", "rarely"], "finishing without a reminder is doing it 'promptly'"),
]
PRONOUNS = [
    ("The students finished their work because ___ had revised their notes.", "they", ["them", "themselves", "their"], "the subject of the clause must be the subject pronoun 'they'"),
    ("The teacher praised the players and gave ___ warm encouragement.", "them", ["they", "themselves", "their"], "the object of 'gave' must be 'them'"),
    ("The children lost ___ books during the picnic in {city}.", "their", ["they", "them", "themselves"], "a possessive is needed before 'books': 'their'"),
    ("The machine stopped suddenly because ___ had overheated.", "it", ["they", "them", "its"], "the subject referring to the machine is 'it'"),
    ("The girls amused ___ with outdoor games at {place}.", "themselves", ["himself", "herself", "itself"], "the plural reflexive for 'girls' is 'themselves'"),
    ("We enjoyed ___ greatly at the picnic near {place}.", "ourselves", ["us", "our", "themselves"], "the reflexive object of 'enjoyed' for 'we' is 'ourselves'"),
    ("The player ___ bat was broken could not continue the match.", "whose", ["who", "whom", "which"], "possession by a person needs 'whose'"),
    ("The girl ___ won the race is a cousin of {n}.", "who", ["whom", "which", "whose"], "the subject of 'won' must be 'who'"),
    ("{n} said, 'This notebook is ___.'", "mine", ["my", "me", "I"], "a possessive pronoun standing alone is 'mine'"),
    ("The principal said to the students, 'I will meet ___ after the assembly.'", "you", ["they", "them", "himself"], "direct address to the students needs 'you'"),
    ("{n} kept the umbrella on the table and closed ___ carefully.", "it", ["they", "them", "its"], "the object referring to the umbrella is 'it'"),
    ("The volunteers blamed ___ for the delay in {city}.", "themselves", ["himself", "herself", "itself"], "the plural reflexive is 'themselves'"),
    ("___ are ready to present our project in {city}.", "We", ["Us", "Our", "Them"], "the subject of 'are ready' with our project is 'We'"),
    ("The workers completed the task by ___ without outside help.", "themselves", ["himself", "herself", "itself"], "the plural reflexive is 'themselves'"),
]
CLOZE_BY_PART = {
    1: [("article", ARTICLES), ("preposition", PREPS)],
    2: [("verb_form", VERBS), ("conjunction", CONJS)],
    3: [("adverb", ADVERBS), ("pronoun", PRONOUNS)],
}


def _cloze_build(part, att):
    seed = att + part * 101
    blank_type, factories = CLOZE_BY_PART[part][att % 2]
    template, answer, distractors, reason = factories[(seed // 2) % len(factories)]
    ctx = _ctx(seed)
    target = template.format(**ctx).replace("___", "_____")
    i1 = CLOZE_INTRO[seed % len(CLOZE_INTRO)]
    i2 = CLOZE_INTRO[(seed + 2) % len(CLOZE_INTRO)]
    o1 = CLOZE_OUTRO[(seed + 1) % len(CLOZE_OUTRO)]
    o2 = CLOZE_OUTRO[(seed + 3) % len(CLOZE_OUTRO)]
    sentences = [i1.format(**ctx), i2.format(**ctx), target, o1.format(**ctx), o2.format(**ctx)]
    passage = " ".join(sentences)
    text = f"Passage: {passage} Choose the most suitable word for the blank?"
    expl = f"The blank requires '{answer}' because {reason}."
    params = {"kind": "cloze_blank", "answer": answer, "blank_type": blank_type,
              "passage": passage}
    return {"text": text, "answer": answer, "distractors": list(distractors),
            "expl": expl, "family": f"cloze_{blank_type}", "params": params}


def cloze_test_candidates():
    cands = []
    rng = random.Random(4402)
    for part, count in ((1, 20), (2, 30), (3, 40)):
        _fill(cands, "cloze-test", part, count, _cloze_build, rng)
    return cands


# ---------------------------------------------------------------- reading comprehension
OCCUPATIONS = [
    "botanist", "schoolteacher", "photographer", "engineer", "librarian", "cook",
    "painter", "musician", "gardener", "scientist", "coach", "writer",
]
PROJECTS = [
    ("reading project", 180, "books"),
    ("gardening project", 240, "saplings"),
    ("photography project", 110, "photographs"),
    ("music project", 35, "students"),
    ("art project", 70, "paintings"),
    ("awareness project", 450, "leaflets"),
    ("sports project", 45, "players"),
    ("science project", 90, "models"),
]
AWARDS = [
    "a national community award", "an excellent service medal",
    "a state innovation award", "a community leadership award",
    "a district achievement award",
]
REASONS = [
    "to improve daily life in the town",
    "to help young people learn useful skills",
    "to make the neighbourhood cleaner and greener",
    "to provide useful services to local families",
    "to encourage people to protect their surroundings",
    "to create opportunities for young learners",
]


def _rc_passage(seed):
    ctx = _ctx(seed)
    name, pro_cap, pro = ctx["n"], ctx["Pro"], ctx["pro"]
    occ = OCCUPATIONS[(seed * 3 + 1) % len(OCCUPATIONS)]
    identity = _art(occ)
    birth = CITIES[(seed * 5) % len(CITIES)]
    work = CITIES[(seed * 7 + 3) % len(CITIES)]
    if work == birth:
        work = CITIES[(seed * 7 + 4) % len(CITIES)]
    project, num_base, unit = PROJECTS[(seed * 2) % len(PROJECTS)]
    proj = _art(project)
    num = num_base + (seed % 6) * 10
    award = AWARDS[(seed * 4) % len(AWARDS)]
    reason = REASONS[(seed * 3) % len(REASONS)]
    y_move = 1998 + (seed * 7) % 18
    y_start = y_move + 2
    y_award = y_start + 5 + (seed % 4)
    t = seed % 3
    if t == 0:
        place_answer = work
        sents = [
            f"{name} was born in {birth} and grew up in a close-knit family.",
            f"Later, {pro} became {identity} and moved to {work} in {y_move}.",
            f"In {y_start}, in {work}, {pro} started {proj} with {num} {unit} for local people.",
            f"{pro_cap} worked steadily every morning and kept careful records of the progress.",
            f"{pro_cap} began the work {reason}.",
            f"In {y_award}, {pro} received {award} for the growing project.",
        ]
    elif t == 1:
        place_answer = birth
        sents = [
            f"In {y_start}, {name}, {identity} in {work}, began {proj} in {birth} with {num} {unit}.",
            f"The project was designed {reason}.",
            f"{pro_cap} worked steadily every morning and kept careful records of the progress.",
            "Local families joined gradually, and the project expanded across the neighbourhood.",
            f"In {y_award}, {name} received {award} for this service to the community.",
            f"{pro_cap} continues to guide new volunteers in {birth} even today.",
        ]
    else:
        place_answer = work
        sents = [
            f"As a child in {birth}, {name} was curious about the needs of local people.",
            f"After completing training, {pro} became {identity} and settled in {work} in {y_move}.",
            f"In {y_start}, {pro} started {proj} in {work} with {num} {unit}.",
            f"{pro_cap} worked steadily every morning and maintained careful progress records.",
            f"The work began {reason} and gradually benefited more families.",
            f"In {y_award}, {pro} received {award} from the district administration.",
        ]
    return {
        "passage": " ".join(sents), "name": name, "identity": identity,
        "place": place_answer, "birth": birth, "work": work, "project": project,
        "num": num, "unit": unit, "award": award, "reason": reason,
        "y_award": y_award,
    }


def _rc_build(part, att):
    seed = att + part * 211
    d = _rc_passage(seed)
    passage, name = d["passage"], d["name"]
    facts = {
        "place": d["place"], "identity": d["identity"], "time": str(d["y_award"]),
        "number": f"{d['num']} {d['unit']}", "reason": d["reason"],
    }
    # inference items in part 3
    if part == 3 and att % 2 == 0:
        mode = (att // 2) % 4
        if mode == 0:
            q = f"According to the passage, what can be inferred about the purpose of the {d['project']}?"
            ans = f"{name} aimed {d['reason']}"
            wrong = [f"{name} wanted to stop serving local people",
                     f"{name} planned to close the project immediately",
                     f"{name} was interested only in personal fame"]
        elif mode == 1:
            q = f"According to the passage, what can be inferred about {name}'s method of work?"
            ans = f"{name} worked regularly and kept careful records"
            wrong = [f"{name} worked irregularly and avoided all records",
                     f"{name} depended completely on luck",
                     f"{name} stopped working after the first week"]
        elif mode == 2:
            q = "According to the passage, what most likely happened to the project over time?"
            ans = "The project gradually grew and benefited more people"
            wrong = ["The project closed within a week",
                     "The project remained limited to a single day",
                     "No local people ever joined the project"]
        else:
            q = f"According to the passage, what does the account suggest about {name}'s commitment?"
            ans = f"{name} remained committed to the work for several years"
            wrong = [f"{name} left the work after a few days",
                     f"{name} showed no interest in the project",
                     f"{name} handed over the work at once"]
        expl = f"The passage supports the inference that {ans}."
        params = {"kind": "rc_inference", "answer": ans, "passage": passage, "facts": facts}
        return {"text": f"Passage: {passage} {q}", "answer": ans, "distractors": wrong,
                "expl": expl, "family": "rc_inference", "params": params}
    # fact items
    if part == 1:
        ft = ["place", "identity", "time", "number"][att % 4]
    elif part == 2:
        ft = ["reason", "place", "reason", "number", "reason", "time"][att % 6]
    else:
        ft = ["reason", "place", "number", "identity", "time"][att % 5]
    if ft == "place":
        ans = d["place"]
        q = f"According to the passage, where did {name} start the {d['project']}?"
        wrong = _pick(CITIES, ans, seed)
    elif ft == "identity":
        ans = d["identity"]
        q = f"According to the passage, what was {name}'s occupation?"
        occ_pool = [_art(o) for o in OCCUPATIONS]
        wrong = _pick(occ_pool, ans, seed)
    elif ft == "time":
        ans = str(d["y_award"])
        q = f"According to the passage, in which year did {name} receive the award?"
        wrong = [str(d["y_award"] - 4), str(d["y_award"] + 3), str(d["y_award"] + 6)]
    elif ft == "number":
        ans = f"{d['num']} {d['unit']}"
        q = f"According to the passage, with how many {d['unit']} did {name} start the {d['project']}?"
        wrong = [f"{d['num'] + 15} {d['unit']}", f"{d['num'] - 20} {d['unit']}", f"{d['num'] + 40} {d['unit']}"]
    else:  # reason
        ans = d["reason"]
        q = f"According to the passage, why did {name} begin the {d['project']}?"
        wrong = _pick(REASONS, ans, seed)
    expl = f"According to the passage, the correct answer is {ans}."
    params = {"kind": "rc_fact", "answer": ans, "fact_type": ft,
              "passage": passage, "facts": facts}
    return {"text": f"Passage: {passage} {q}", "answer": ans, "distractors": wrong,
            "expl": expl, "family": f"rc_fact_{ft}", "params": params}


def reading_comprehension_candidates():
    cands = []
    rng = random.Random(4403)
    for part, count in ((1, 20), (2, 30), (3, 40)):
        _fill(cands, "reading-comprehension", part, count, _rc_build, rng)
    return cands


# ---------------------------------------------------------------- spotting errors
SPOT_SVA = [
    ("The {plural} in the senior class are preparing their projects in the {room} today.", "is", "are"),
    ("The list of selected candidates is available on the notice board in the office.", "are", "is"),
    ("One of the books on the top shelf is missing from {place}.", "are", "is"),
    ("A group of {plural} is practising a new routine in the {room} this morning.", "are", "is"),
    ("Each of the {plural} in the team plays football at the school ground every evening.", "play", "plays"),
    ("The manager, along with the {plural}, is present in the {room} today.", "are", "is"),
    ("Neither the teacher nor the students are absent from the classroom today.", "is", "are"),
    ("Ten kilometres is a long distance between the two towns near {city}.", "are", "is"),
    ("My friend and {n2} are waiting near {place}.", "is", "are"),
    ("The committee members are unanimous about the plan for {city}.", "is", "are"),
]
SPOT_ART = [
    ("{n} is an honest officer in the district office of {city}.", "a", "an"),
    ("{n} bought an umbrella before the rain began in {city}.", "a", "an"),
    ("The sun rises in the east and sets in the west over {city}.", "A", "The"),
    ("{n} plays the piano at the school function in {city} every year.", "a", "the"),
    ("{n} saw a one-rupee coin near the bus stand in {city}.", "an", "a"),
    ("{n} wants to become a doctor at the hospital in {city}.", "an", "a"),
    ("{n} took an hour-long journey from {city} to the hills.", "a", "an"),
    ("{n} read an interesting story in {place}.", "a", "an"),
    ("{n} is a university student in {city}.", "an", "a"),
    ("{n} ate an apple before leaving home in {city}.", "a", "an"),
    ("{n} visited the Taj Mahal during the holidays in {city}.", "A", "the"),
    ("{n} carried an old camera to {place}.", "a", "an"),
]
SPOT_PREP = [
    ("{n} is interested in {act} and visits {place} regularly.", "at", "in"),
    ("{n} is good at {act} and helps beginners in {city}.", "in", "at"),
    ("{n} arrived in {city} on Monday morning and met {n2}.", "at", "in"),
    ("{n2} was born in {city} and still lives there with family.", "at", "in"),
    ("{n} depends on {obj} for daily work in {city}.", "with", "on"),
    ("{n} travelled to {city} by bus yesterday.", "with", "by"),
    ("{n} reaches the office at seven o'clock every day in {city}.", "in", "at"),
    ("{n} sat between two close friends at lunch in {city}.", "among", "between"),
    ("{n} is afraid of dogs near {place}.", "from", "of"),
    ("{n} has suffered from fever since Monday in {city}.", "with", "from"),
    ("The sweets were divided between the two children in {city}.", "among", "between"),
    ("{n} is proud of the award received in {city}.", "for", "of"),
]
SPOT_TENSE = [
    ("{n} completed the assignment yesterday and submitted it on time.", "complete", "completed"),
    ("{n} has written three letters this morning.", "wrote", "written"),
    ("{n} did not go to {place} yesterday.", "went", "go"),
    ("{n} usually goes to {place} for a morning walk.", "went", "goes"),
    ("By tomorrow, {n} will have finished the project in {city}.", "finish", "finished"),
    ("When {pro} was young in {city}, {pro} played cricket at {place} every evening.", "play", "played"),
    ("{n} had left {place} before {n2} arrived yesterday.", "leave", "left"),
    ("Look! The {plural} are playing a match in the {room} today.", "play", "playing"),
    ("{n} swam twenty laps at the public pool yesterday.", "swim", "swam"),
    ("{n} has taught English since {year} in {city}.", "teach", "taught"),
    ("{n} lost the keys yesterday and searched everywhere.", "lose", "lost"),
    ("{n} learnt that water boils at one hundred degrees Celsius.", "boil", "boils"),
]
SPOT_ADV = [
    ("{n} sang the folk song sweetly at the function in {city}.", "sweet", "sweetly"),
    ("{n} answered the questions carefully during the test in {city}.", "careful", "carefully"),
    ("The {plural} played happily in the {room} after the match.", "happy", "happily"),
    ("{n} wrote neatly in the notebook at {place}.", "neat", "neatly"),
    ("{n} spoke politely to the officer in {city}.", "polite", "politely"),
    ("The soup tastes delicious at the restaurant in {city}.", "deliciously", "delicious"),
    ("{n} felt proud of the award received in {city}.", "proudly", "proud"),
    ("{n} looked admiringly at the painting in {place}.", "admiring", "admiringly"),
    ("{n} worked hard on the project in {city}.", "hardly", "hard"),
    ("{n} completed the homework quickly before dinner in {city}.", "quick", "quickly"),
    ("{n} decorated the room beautifully for guests in {city}.", "beautiful", "beautifully"),
    ("{n} read the notice silently in {place}.", "silent", "silently"),
]
SPOT_BY_PART = {
    1: [("sva", SPOT_SVA), ("article", SPOT_ART)],
    2: [("preposition", SPOT_PREP), ("tense", SPOT_TENSE)],
    3: [("adv_adj", SPOT_ADV), ("tense", SPOT_TENSE)],
}


def _replace_token(sentence, right, wrong):
    toks = sentence.split()
    for i, tok in enumerate(toks):
        m = re.match(r"^([^A-Za-z]*)(.*?)([^A-Za-z]*)$", tok)
        if m and m.group(2) == right:
            toks[i] = m.group(1) + wrong + m.group(3)
            return " ".join(toks), i
    return None, -1


def _split_parts(err_sentence, err_idx, seed):
    toks = err_sentence.split()
    n = len(toks)
    by_part = {0: [], 1: [], 2: [], 3: []}
    for a in range(1, n - 2):
        for b in range(a + 1, n - 1):
            for c in range(b + 1, n):
                bounds = [0, a, b, c, n]
                for p in range(4):
                    if bounds[p] <= err_idx < bounds[p + 1]:
                        by_part[p].append((a, b, c))
                        break
    feasible = [p for p in range(4) if by_part[p]]
    if not feasible:
        return None, None
    part = feasible[seed % len(feasible)]
    combos = by_part[part]
    roomy = [x for x in combos if x[0] >= 2 and x[1] - x[0] >= 2 and x[2] - x[1] >= 2 and n - x[2] >= 2]
    if roomy:
        combos = roomy
    a, b, c = combos[(seed // 3) % len(combos)]
    parts = [" ".join(toks[0:a]), " ".join(toks[a:b]), " ".join(toks[b:c]), " ".join(toks[c:n])]
    return parts, part


def _spot_build(part, att):
    seed = att + part * 307
    error_type, factories = SPOT_BY_PART[part][att % 2]
    template, wrong, right = factories[(seed // 2) % len(factories)]
    ctx = _ctx(seed)
    correct_sentence = template.format(**ctx)
    err_sentence, err_idx = _replace_token(correct_sentence, right, wrong)
    if err_sentence is None:
        return None
    parts, part_idx = _split_parts(err_sentence, err_idx, seed)
    if parts is None:
        return None
    letter = "ABCD"[part_idx]
    answer = f"Part {letter}"
    distractors = [f"Part {x}" for x in "ABCD" if x != letter]
    stem_parts = " ".join(f"({lab}) {txt}" for lab, txt in zip("ABCD", parts))
    text = f"{stem_parts} Spot the part containing an error?"
    expl = f"The error is in {answer}: '{wrong}' should be '{right}' in the corrected sentence."
    params = {"kind": "spot_error", "error_part": letter, "error_type": error_type,
              "correct_sentence": correct_sentence, "parts": parts,
              "wrong_word": wrong, "right_word": right}
    return {"text": text, "answer": answer, "distractors": distractors,
            "expl": expl, "family": f"spot_{error_type}", "params": params}


def spotting_errors_candidates():
    cands = []
    rng = random.Random(4404)
    for part, count in ((1, 20), (2, 30), (3, 40)):
        _fill(cands, "spotting-errors", part, count, _spot_build, rng)
    return cands


# ---------------------------------------------------------------- sentence improvement
# (category, sentence with wrong segment, segment, correct replacement, wrong replacements, reason)
IMPROVE_P1 = [
    ("sva", "Look! {n} and {n2} is going to {place} now.", "is", "are", ["was", "were", "be"], "a compound subject takes 'are' for an action happening now"),
    ("article", "{n} bought a umbrella before the rain began in {city}.", "a", "an", ["a", "the", "one"], "'an' is used before a vowel sound"),
    ("sva", "The {plural} in the senior class is preparing projects in the {room} now.", "is", "are", ["was", "were", "be"], "a plural subject takes 'are'"),
    ("article", "{n} is a honest officer in the district office of {city}.", "a", "an", ["a", "the", "one"], "'an' is used before the vowel sound in 'honest'"),
    ("sva", "The manager in {city} have just arrived at the {room}.", "have", "has", ["have", "had", "having"], "a singular subject with 'just' takes 'has'"),
    ("article", "{n} plays a piano very well at school functions in {city}.", "a", "the", ["a", "an", "one"], "'the' is used with a musical instrument"),
    ("sva", "Each player in the team have scored a goal at the school ground.", "have", "has", ["have", "had", "having"], "'each' takes a singular verb 'has'"),
    ("article", "{n} saw an one-rupee coin near the bus stand in {city}.", "an", "a", ["an", "the", "one"], "'a' is used before the consonant sound in 'one'"),
    ("sva", "The list of selected candidates are available on the notice board today.", "are", "is", ["are", "was", "were"], "the subject 'list' is singular, taking 'is'"),
    ("article", "{n} is an university student in {city}.", "an", "a", ["an", "the", "one"], "'a' is used before the consonant sound in 'university'"),
]
IMPROVE_P2 = [
    ("tense", "{n} complete the assignment yesterday and submitted it on time.", "complete", "completed", ["complete", "completes", "completing"], "'yesterday' needs the past simple"),
    ("preposition", "{n} is interested at {act} and practises it regularly.", "at", "in", ["at", "on", "for"], "'interested in' is the correct collocation"),
    ("tense", "{n} has wrote three letters this morning.", "wrote", "written", ["wrote", "writes", "write"], "'has' must be followed by 'written'"),
    ("preposition", "{n} is good in {act} and helps beginners in {city}.", "in", "at", ["in", "on", "with"], "'good at' is the correct collocation"),
    ("tense", "{n} did not went to {place} yesterday.", "went", "go", ["went", "goes", "gone"], "'did not' is followed by the base verb 'go'"),
    ("preposition", "{n} arrived at {city} on Monday morning and met {n2}.", "at", "in", ["at", "on", "by"], "'in' is used for arrival in a city"),
    ("tense", "{n} usually went to {place} for a morning walk.", "went", "goes", ["went", "go", "gone"], "'usually' needs the present simple 'goes'"),
    ("preposition", "{n} depends with {obj} for daily work in {city}.", "with", "on", ["with", "at", "for"], "'depend on' is the correct collocation"),
    ("tense", "By tomorrow, {n} will have finish the project.", "finish", "finished", ["finish", "finishes", "finishing"], "'will have' must be followed by 'finished'"),
    ("preposition", "{n2} was born at {city} and still lives there.", "at", "in", ["at", "on", "to"], "'in' is used for the place of birth"),
    ("tense", "The {plural} are play a match in the {room} now.", "play", "playing", ["play", "plays", "played"], "an action happening now needs 'are playing'"),
    ("preposition", "{n} travelled to {city} with bus yesterday.", "with", "by", ["with", "in", "on"], "'by bus' expresses the mode of travel"),
    ("tense", "{n} had leave {place} before {n2} arrived.", "leave", "left", ["leave", "leaves", "leaving"], "'had' must be followed by the past participle 'left'"),
    ("preposition", "{n} reaches the office in seven o'clock every day.", "in", "at", ["in", "on", "by"], "'at' is used for a specific clock time"),
    ("tense", "{n} loses the keys yesterday.", "loses", "lost", ["loses", "lose", "losing"], "'yesterday' needs the past simple 'lost'"),
    ("preposition", "{n} is afraid from dogs near {place}.", "from", "of", ["from", "with", "about"], "'afraid of' is the correct collocation"),
]
IMPROVE_P3 = [
    ("collocation", "{n} did a serious mistake yesterday in {city}.", "did", "made", ["did", "doing", "do"], "one 'makes a mistake', not 'does a mistake'"),
    ("word_choice", "{n} said {n2} that the hall was full.", "said", "told", ["said", "say", "says"], "'tell' is used with a person as its object"),
    ("preposition", "Divide the sweets among the two children at home.", "among", "between", ["among", "within", "behind"], "'between' is used for two persons"),
    ("word_choice", "The box is very heavy to lift alone in {city}.", "very", "too", ["very", "so", "much"], "'too heavy to lift' expresses excess"),
    ("preposition", "{n} has lived in {city} from {year}.", "from", "since", ["from", "for", "by"], "'since' is used with a point of time and the present perfect"),
    ("word_choice", "Because many drivers are absent, there are less buses than usual today.", "less", "fewer", ["less", "much", "little"], "'fewer' is used with countable 'buses'"),
    ("word_choice", "{n} gave {n2} a useful advise yesterday.", "advise", "advice", ["advise", "advices", "advising"], "the noun after 'a useful' is 'advice'"),
    ("word_choice", "The rain may effect the match at {place} today.", "effect", "affect", ["effect", "affects", "effective"], "the verb needed after 'may' is 'affect'"),
    ("word_choice", "{n} borrowed {n2} a pen yesterday.", "borrowed", "lent", ["borrowed", "borrow", "borrows"], "to give the use of a pen to someone is to 'lend' it"),
    ("word_choice", "The sun raises in the east every morning.", "raises", "rises", ["raises", "raise", "raised"], "the sun 'rises', it does not raise something"),
    ("word_choice", "{n} worked hardly and completed the project on time.", "hardly", "hard", ["hardly", "lately", "rarely"], "working with effort is working 'hard', not 'hardly'"),
    ("word_choice", "This is an economic car because it uses very little fuel.", "economic", "economical", ["economic", "economically", "economy"], "a car that saves fuel is 'economical'"),
    ("word_choice", "The village is three miles further from {city} than the school.", "further", "farther", ["further", "farthest", "furthest"], "'farther' measures physical distance"),
    ("word_choice", "{n} heard to the teacher carefully during the lesson.", "heard", "listened to", ["heard", "listen", "listens"], "paying attention to a speaker is 'listening to' them"),
    ("word_choice", "{n} met the principle of the school in {city} yesterday.", "principle", "principal", ["principle", "principles", "principally"], "the head of a school is the 'principal'"),
    ("word_choice", "{n} had a clear conscious after returning the lost wallet.", "conscious", "conscience", ["conscious", "consciously", "consciousness"], "the inner sense of right is 'conscience'"),
    ("word_choice", "The train arrived lately at the station in {city}.", "lately", "late", ["lately", "later", "late"], "arrival after the scheduled time is 'late', not 'lately'"),
    ("collocation", "{n} made a homework yesterday and submitted it today.", "made", "did", ["made", "make", "makes"], "one 'does homework', not 'makes homework'"),
]
IMPROVE_BY_PART = {1: IMPROVE_P1, 2: IMPROVE_P2, 3: IMPROVE_P3}


def _improve_build(part, att):
    seed = att + part * 401
    category, template, segment, correct, wrongs, reason = IMPROVE_BY_PART[part][seed % len(IMPROVE_BY_PART[part])]
    ctx = _ctx(seed)
    sentence = template.format(**ctx)
    pattern = r"\b" + re.escape(segment) + r"\b"
    display = re.sub(pattern, segment.upper(), sentence, count=1)
    corrected = re.sub(pattern, correct, sentence, count=1)
    text = (f'Improve the underlined part: "{display}" '
            f"Which is the best replacement for the underlined part?")
    expl = f"The best replacement is '{correct}' because {reason}. Corrected sentence: {corrected}"
    params = {"kind": "improve", "segment": segment, "answer": correct,
              "replacement": correct, "corrected": corrected}
    return {"text": text, "answer": correct, "distractors": list(wrongs),
            "expl": expl, "family": f"improve_{category}", "params": params}


def sentence_improvement_candidates():
    cands = []
    rng = random.Random(4405)
    for part, count in ((1, 20), (2, 30), (3, 40)):
        _fill(cands, "sentence-improvement", part, count, _improve_build, rng)
    return cands


# ---------------------------------------------------------------- aggregate
def grammar4_candidates():
    return (para_jumble_candidates() + cloze_test_candidates()
            + reading_comprehension_candidates() + spotting_errors_candidates()
            + sentence_improvement_candidates())
