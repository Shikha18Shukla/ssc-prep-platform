"""English generators: Descriptive, Parts of Speech, Basics of Grammar, Noun, Pronoun."""
from __future__ import annotations
import random
from adv_completion_common import NAMES
from eng_completion_common import add_eng, pick3

MALE = ["Aarav", "Arjun", "Rahul", "Ravi", "Karan", "Kabir", "Farhan", "Nikhil", "Rohan", "Imran"]
FEMALE = ["Aditi", "Ananya", "Asha", "Divya", "Gauri", "Meera", "Priya", "Rani", "Seema", "Sneha"]
PLACES = ["school library", "district office", "railway station", "local market", "sports ground",
          "village square", "college hall", "post office", "community centre", "morning park"]


def _nm(i, off=0):
    return NAMES[(off + i * 7 + 3) % len(NAMES)]


def _fill(tpl, name, i):
    return (tpl.replace("{fm}", FEMALE[(i * 2) % len(FEMALE)])
               .replace("{mm}", MALE[(i * 3 + 1) % len(MALE)])
               .replace("{m}", NAMES[(i * 11 + 5) % len(NAMES)])
               .replace("{n}", name)
               .replace("{p}", PLACES[(i * 5 + 1) % len(PLACES)]))


# ---------------- Descriptive ----------------
FACTS_D = [
    ("A precis should generally be about how much of the original passage?", "One-third", ["One-half", "Two-thirds", "Equal to the original"], "A precis compresses a passage to about One-third of its length."),
    ("In the traditional British formal-letter format, the sender's address is usually written in which corner?", "Top right corner", ["Bottom left corner", "Centre of the page", "Below the signature"], "Traditional British format puts the sender's address in the Top right corner."),
    ("In the traditional British formal-letter format, the date is written just below which part?", "Below the sender's address", ["Below the signature", "Below the subject line", "Below the body"], "The date comes Below the sender's address in traditional format."),
    ("What is the main purpose of the subject line in a formal letter?", "States the topic briefly", ["Greets the recipient", "Repeats the date", "Closes the letter"], "The subject line States the topic briefly."),
    ("Which salutation is suitable for an official letter to an unknown officer?", "Sir/Madam", ["Dearest friend", "Hello buddy", "Respected brother"], "An unknown officer is addressed Sir/Madam."),
    ("Which subscription closes a formal letter to an unknown officer?", "Yours faithfully", ["Yours lovingly", "Cheers", "See you soon"], "Such a formal letter closes with Yours faithfully."),
    ("Which punctuation mark follows the subscription in a formal letter?", "A comma", ["A full stop", "A question mark", "A colon"], "The subscription is followed by A comma."),
    ("Which part of an essay introduces the topic briefly?", "The introduction", ["The conclusion", "The bibliography", "The footnote"], "The introduction presents the topic briefly."),
    ("Which part of an essay mainly summarises the main points?", "The conclusion", ["The introduction", "The footnote", "The title page"], "The conclusion wraps up the essay, so the answer is The conclusion."),
    ("In a newspaper report, what usually follows the heading first?", "Summary opening paragraph", ["Personal opinion paragraph", "Reference list only", "Poem about the event"], "A report opens with a Summary opening paragraph."),
    ("Which tense is generally used for reporting a completed event in a news report?", "Past tense", ["Future tense", "No tense", "Imperative mood"], "Completed events are reported in Past tense."),
    ("Which tone is most suitable for a newspaper report?", "Objective and factual", ["Humorous and personal", "Emotional and exaggerated", "Angry and critical"], "A report should be Objective and factual."),
    ("What does paragraph unity mainly mean?", "One main idea", ["Very long sentences", "Repeated title", "A different topic in each sentence"], "Unity means one controlling idea, i.e. One main idea per paragraph."),
    ("Cohesion in descriptive writing mainly refers to what?", "Linked sentences", ["Capital letters only", "Short sentences only", "Repeated titles"], "Cohesion is the grammatical linking of sentences, i.e. Linked sentences."),
    ("In precis writing, the examples of the original passage are generally what?", "Omitted", ["Copied exactly", "Expanded fully", "Added by the writer"], "Supporting examples are Omitted in a precis."),
    ("In a precis, the main ideas are best expressed in what?", "Own words", ["Original wording exactly", "Difficult idioms only", "Quoted sentences only"], "A precis restates ideas in the writer's Own words."),
    ("What is generally done with the title of the original passage in a precis?", "Retain original title", ["Invent a new title", "Write title at the end", "Omit title completely"], "The precis should Retain original title as its heading."),
    ("In modified block style, most lines of a business letter are how aligned?", "Left-aligned", ["Centred throughout", "Right-aligned throughout", "Address at bottom only"], "Modified block style keeps most lines Left-aligned."),
    ("In Indian formal-letter format, the subject line is placed where?", "Before the salutation", ["After the signature", "Inside final paragraph", "Below the subscription"], "The subject line comes Before the salutation."),
    ("In traditional British style, a formal letter to a recipient addressed by name usually closes with which subscription?", "Yours sincerely", ["Yours lovingly", "Yours obediently", "Cheers"], "A named recipient is closed with Yours sincerely."),
    ("Personal opinions in a precis are generally what?", "Excluded", ["Included prominently", "Written in first person", "Added at the end"], "Personal views are Excluded from a precis."),
    ("Each body paragraph of an essay mainly develops what?", "One supporting point", ["Several unrelated topics", "Full conclusion", "Title only"], "A body paragraph develops One supporting point."),
]
PRECIS_TOPICS = ["road safety", "clean water", "school gardens", "public libraries", "saving electricity",
                 "healthy habits", "monsoon care", "heritage sites", "waste segregation", "reading habits"]
LETTER_CTX = [
    ("formal letter to an unknown officer", "Sir/Madam", "Yours faithfully"),
    ("application to a principal whose name is unknown", "Sir/Madam", "Yours faithfully"),
    ("personal letter to a close friend", "Dear friend", "Yours lovingly"),
    ("letter to a respected teacher", "Respected Sir/Madam", "Yours obediently"),
    ("complaint letter to an unknown manager", "Sir/Madam", "Yours faithfully"),
    ("letter to a younger brother", "Dear Brother", "Yours lovingly"),
]
CONN = {
    "addition": ("Moreover", ["However", "For example", "Therefore"], [
        ("The library extended its reading hours during examinations.", "It also opened a cafe corner for students."),
        ("The village built a new library last year.", "Volunteers also stocked its shelves with story books."),
        ("The report lists three causes of the delay.", "It recommends two practical remedies as well.")]),
    "contrast": ("However", ["Moreover", "For example", "Meanwhile"], [
        ("The road was slippery after the rain.", "The drivers still reached the depot on time."),
        ("The hall was quite small.", "It welcomed several hundred guests comfortably."),
        ("The lamps were old and dim.", "The hall nevertheless looked bright during the fair.")]),
    "example": ("For example", ["However", "Moreover", "Therefore"], [
        ("Regular exercise improves health.", "Cycling to the office is a simple daily workout."),
        ("Public libraries serve many kinds of readers.", "Students borrow notes beside daily newspapers."),
        ("Small savings add up over a year.", "Saving a coin daily builds a useful fund in months.")]),
    "result": ("Therefore", ["However", "For example", "Meanwhile"], [
        ("The dam gates were opened early after heavy rain.", "Downstream villages received a timely warning."),
        ("The crop failed for lack of rain.", "Farmers sought work in nearby towns."),
        ("The ferry stopped running in thick fog.", "Passengers waited at the ghat until noon.")]),
    "time": ("Meanwhile", ["However", "For example", "Therefore"], [
        ("Meera planted saplings in the courtyard.", "Her brother repaired the fence beside the road."),
        ("Clerks counted the votes inside the hall.", "Observers watched the process quietly from the balcony."),
        ("The band warmed up behind the stage.", "Ushers arranged chairs for the guests in front.")]),
    "cause": ("Because", ["However", "Moreover", "For example"], [
        ("The match was postponed.", "The stadium was flooded during the night."),
        ("The school declared a holiday.", "Heavy snowfall blocked the hill roads."),
        ("The ferry service was suspended.", "Storm waves made the crossing unsafe.")]),
}
UNITY_TOPICS = [
    ("riding a bicycle", "The stadium sold tickets for the Sunday match at high prices."),
    ("reading books", "A new cafe near the station plays loud music all evening."),
    ("planting trees", "The market sells umbrellas near its entrance gate."),
    ("practising yoga", "The bus depot opens its booking counter at sunrise."),
    ("learning music", "The tailor shop shifted to a narrower lane last week."),
    ("saving electricity", "The river rose sharply after overnight rain."),
    ("using public buses", "The bakery sells cakes in many flavours and shapes."),
    ("drinking clean water", "The stadium lights failed during the evening match."),
    ("walking daily", "The jeweller polished chains in his workshop window."),
]
ON_T = ["Regular practice of {t} brings lasting benefits to everyday life.",
        "Many people find that {t} improves health and discipline.",
        "A small daily habit of {t} can make a visible difference.",
        "Experts often recommend {t} for a balanced routine.",
        "Families who enjoy {t} usually notice steady progress."]
COH_ON_T = ["The {t} was inspected last week, and it impressed every visitor.",
            "Residents praised the {t} because it serves the neighbourhood every day.",
            "The {t} has improved greatly since its repair last year."]
COH_TOPICS = [
    ("new library", "Painters chose blue curtains for the stadium offices."),
    ("community clinic", "Meteorologists predicted snowfall in distant hills."),
    ("school garden", "A brass band practised songs in the city hall."),
    ("village tank", "A film crew shot an advertisement in a city mall."),
]


def descriptive_candidates():
    cands = []
    rng = random.Random(2202)

    def add_precis(words, part, off, i):
        name = _nm(i, off)
        topic = PRECIS_TOPICS[(i + off) % len(PRECIS_TOPICS)]
        ans = str(words // 3)
        add_eng(cands, "descriptive", part,
                f"{name} prepares a precis of a {words}-word passage on {topic}. About how many words should the precis have?",
                ans, [str(words // 2), str(words * 2 // 3), str(words)],
                f"A precis is about one-third of {words} words, so it should have about {ans} words.",
                "desc_precis_len", {"kind": "precis_len", "orig": words}, rng=rng)

    def add_conn(logic, pair_idx, part, off, i):
        ans, wrong, pairs = CONN[logic]
        s1, s2 = pairs[pair_idx % len(pairs)]
        name = _nm(i, off)
        if logic == "cause":
            stem = (f"{name} wants the second sentence to give the reason for the first: \"{s1}\" \"{s2}\" "
                    f"Which connector introduces that reason?")
        else:
            display = "time sequence" if logic == "time" else logic
            stem = (f"{name} joins two sentences to show {display}: \"{s1}\" \"{s2}\" "
                    f"Which connector best shows {display}?")
        add_eng(cands, "descriptive", part, stem, ans, wrong,
                f"To show {logic}, the suitable connector is {ans}.",
                "desc_connector_logic", {"kind": "connector_logic", "logic": logic, "answer": ans}, rng=rng)

    # Part 1: precis lengths + basic letter facts (20)
    for i, w in enumerate([90, 120, 150, 180, 210, 240, 300, 360, 420, 450]):
        add_precis(w, 1, 11, i)
    for i, (q, a, wrong, e) in enumerate(FACTS_D[:10]):
        name = _nm(i, 31)
        add_eng(cands, "descriptive", 1, f"{name} revises descriptive writing at the {PLACES[i % len(PLACES)]}: {q}",
                a, wrong, e, "desc_fact", {"kind": "fact", "answer": a}, rng=rng)

    # Part 2: letter maps, connectors, unity, facts (30)
    sal_pool = ["Sir/Madam", "Dear friend", "Respected Sir/Madam", "Dear Brother", "Hello there", "Dearest friend"]
    sub_pool = ["Yours faithfully", "Yours lovingly", "Yours obediently", "Yours sincerely", "Cheers", "With love"]
    lp = ["school office", "district office", "college office", "hostel room", "home desk"]
    for i, (ctx, sal, sub) in enumerate(LETTER_CTX):
        for j, (field, ans, pool) in enumerate((("salutation", sal, sal_pool), ("subscription", sub, sub_pool))):
            name = _nm(i * 2 + j, 71)
            wrong = pick3(rng, [x for x in pool if x != ans])
            add_eng(cands, "descriptive", 2,
                    f"{name} drafts a {ctx} in the {lp[(i + j) % len(lp)]}. Which {field} is most suitable?",
                    ans, wrong, f"For a {ctx}, the suitable {field} is {ans}.",
                    "desc_letter_map", {"kind": "letter_map", "context": ctx, "answer": ans, "field": field}, rng=rng)
    for i, (logic, pidx) in enumerate([("addition", 0), ("addition", 1), ("contrast", 0), ("contrast", 1),
                                       ("example", 0), ("result", 0), ("time", 0), ("cause", 0)]):
        add_conn(logic, pidx, 2, 97, i)
    for i, (topic, off_sent) in enumerate(UNITY_TOPICS[:5]):
        name = _nm(i, 131)
        on = [ON_T[(i + t) % len(ON_T)].replace("{t}", topic) for t in range(3)]
        add_eng(cands, "descriptive", 2,
                f"{name} writes a paragraph on {topic} at the {PLACES[(i + 2) % len(PLACES)]}. Which sentence does not belong with the others?",
                off_sent, on, f"The sentence \"{off_sent}\" is off-topic, so it breaks unity on {topic}.",
                "desc_unity_offtopic", {"kind": "unity_offtopic", "topic": topic, "off": off_sent, "on": on}, rng=rng)
    for i, (q, a, wrong, e) in enumerate(FACTS_D[10:15]):
        name = _nm(i, 151)
        add_eng(cands, "descriptive", 2, f"In a descriptive exercise at the {PLACES[(i + 4) % len(PLACES)]}, {name} asks: {q}",
                a, wrong, e, "desc_fact", {"kind": "fact", "answer": a}, rng=rng)

    # Part 3: hard precis, advanced facts, connectors, unity/coherence, named-recipient subscriptions (40)
    for i, w in enumerate([480, 510, 540, 600, 660, 720, 780, 840, 900, 990]):
        add_precis(w, 3, 171, i)
    p3_facts = FACTS_D[15:] + FACTS_D[:5]
    scenarios = ["letter", "essay", "report", "precis"]
    for i, (q, a, wrong, e) in enumerate(p3_facts):
        name = _nm(i, 191)
        add_eng(cands, "descriptive", 3,
                f"{name} faces an advanced {scenarios[i % len(scenarios)]} task at the {PLACES[(i + 1) % len(PLACES)]}: {q}",
                a, wrong, e, "desc_fact", {"kind": "fact", "answer": a}, rng=rng)
    for i, (logic, pidx) in enumerate([("addition", 2), ("contrast", 2), ("example", 1), ("result", 1),
                                       ("time", 1), ("cause", 1)]):
        add_conn(logic, pidx, 3, 211, i + 20)
    for i, (topic, off_sent) in enumerate(UNITY_TOPICS[5:9]):
        name = _nm(i, 231)
        on = [ON_T[(i + 4 + t) % len(ON_T)].replace("{t}", topic) for t in range(3)]
        add_eng(cands, "descriptive", 3,
                f"Advanced paragraph for {name} on {topic}: which sentence breaks unity with the others?",
                off_sent, on, f"The sentence \"{off_sent}\" does not develop {topic}, so unity breaks.",
                "desc_unity_offtopic", {"kind": "unity_offtopic", "topic": topic, "off": off_sent, "on": on}, rng=rng)
    for i, (topic, off_pair) in enumerate(COH_TOPICS):
        name = _nm(i, 251)
        on = [t.replace("{t}", topic) for t in COH_ON_T]
        add_eng(cands, "descriptive", 3,
                f"{name} checks coherence in a paragraph about the {topic}. Which sentence breaks coherence with the others?",
                off_pair, on, f"The sentence \"{off_pair}\" breaks coherence because it does not refer to the {topic} at all.",
                "desc_unity_coherence", {"kind": "unity_offtopic", "topic": topic, "off": off_pair, "on": on}, rng=rng)
    p3_letter = [("formal letter to a known recipient addressed by name", "Yours sincerely"),
                 ("formal letter to a named officer", "Yours sincerely"),
                 ("formal letter to an unknown officer", "Yours faithfully"),
                 ("application to an unknown officer", "Yours faithfully")]
    for i, (ctx, ans) in enumerate(p3_letter):
        name = _nm(i, 271)
        wrong = pick3(rng, [x for x in sub_pool if x != ans])
        add_eng(cands, "descriptive", 3,
                f"Advanced letter practice: {name} drafts a {ctx} in the {lp[i % len(lp)]}. Which subscription is most suitable?",
                ans, wrong, f"For a {ctx}, the suitable subscription is {ans}.",
                "desc_letter_map", {"kind": "letter_map", "context": ctx, "answer": ans, "field": "subscription"}, rng=rng)
    return cands


# ---------------- Parts of Speech ----------------
POS_ORDER = ["noun", "pronoun", "verb", "adjective", "adverb", "preposition", "conjunction", "interjection"]
POS_WORDS = {
    "noun": ["honesty", "courage", "library", "teacher", "childhood", "festival", "knowledge", "village", "mountain", "river"],
    "pronoun": ["she", "they", "it", "we", "he", "you", "them", "us", "him", "her"],
    "verb": ["write", "sing", "listen", "explain", "arrive", "describe", "whisper", "remember", "celebrate", "protect"],
    "adjective": ["brave", "ancient", "honest", "heavy", "silent", "peaceful", "bright", "narrow", "careful", "rapid"],
    "adverb": ["quickly", "loudly", "carefully", "always", "never", "yesterday", "softly", "clearly", "now", "here"],
    "preposition": ["under", "between", "during", "through", "beside", "across", "behind", "within", "against", "along"],
    "conjunction": ["because", "although", "unless", "while", "and", "but", "or", "if"],
    "interjection": ["Wow", "Alas", "Hurrah", "Bravo", "Oh", "Hey", "Ouch"],
}
POS_BASIC = {
    "noun": [("honesty", "The teacher praised her {w} during the inspection at school."),
             ("courage", "His {w} helped him face the flood near the river."),
             ("library", "{n} borrowed two novels from the {w} after classes."),
             ("childhood", "{n} spent the early years of {w} in a small village."),
             ("justice", "The judge is admired for her sense of {w} in court."),
             ("festival", "The whole village gathered for the {w} beside the lake.")],
    "pronoun": [("she", "The nurse recorded every reading because {w} is careful."),
                ("they", "The students left early because {w} had finished the test."),
                ("it", "The machine stopped because {w} had overheated."),
                ("we", "Tomorrow {w} will attend the meeting in the morning."),
                ("he", "Arjun practised daily because {w} wanted to improve."),
                ("him", "Rahul scored twice, and the coach praised {w} after the match.")],
    "verb": [("run", "Children {w} in the park every morning."),
             ("write", "Please {w} your name clearly on the form."),
             ("sing", "Birds {w} at dawn in the garden."),
             ("build", "Workers {w} bridges across wide rivers."),
             ("listen", "We must {w} carefully to the instructions."),
             ("explain", "Please {w} the diagram once more, sir.")],
    "adjective": [("brave", "The {w} guard rescued the child quickly."),
                  ("ancient", "They visited an {w} temple near the river."),
                  ("honest", "An {w} clerk always admits a mistake."),
                  ("heavy", "He lifted the {w} box with both hands."),
                  ("silent", "The {w} corridor echoed with soft footsteps."),
                  ("peaceful", "The {w} village welcomed visitors in summer.")],
    "adverb": [("quickly", "She answered the question {w} and correctly."),
               ("always", "He {w} reaches the office before nine."),
               ("loudly", "The crowd cheered {w} at the stadium."),
               ("carefully", "Please handle the fragile bottles {w}."),
               ("now", "We should start the journey {w}."),
               ("very", "The task was {w} difficult for beginners.")],
    "preposition": [("under", "The cat hid {w} the table during the storm."),
                    ("between", "She sat {w} her two sisters at lunch."),
                    ("during", "He fell asleep {w} the long journey."),
                    ("through", "Water flowed {w} the narrow pipe."),
                    ("beside", "Park your vehicle {w} the red gate."),
                    ("across", "The bridge stretches {w} the wide river.")],
    "conjunction": [("because", "She stayed home {w} she was unwell."),
                    ("although", "The match continued {w} it rained heavily."),
                    ("so", "He studied hard, {w} he passed easily."),
                    ("unless", "You cannot enter {w} you show your pass."),
                    ("while", "She read a novel {w} her brother cooked."),
                    ("and", "Tea {w} coffee are served before lunch.")],
    "interjection": [("Wow", "{w}! What a magnificent rainbow we saw!"),
                     ("Alas", "{w}! The old house has finally collapsed."),
                     ("Hurrah", "{w}! Our team has won the final match."),
                     ("Bravo", "{w}! That performance was truly brilliant."),
                     ("Oh", "{w}! I forgot my keys at home again."),
                     ("Hey", "{w}! Please wait beside the gate.")],
}
POS_COMPLEX = {
    "noun": [("dedication", "The award recognised the {w} of the nurse who had served remote villages for years."),
             ("museum", "Despite repeated delays, visitors praised the {w} near the harbour.")],
    "pronoun": [("they", "Although the volunteers were exhausted, {w} continued packing relief kits until midnight."),
                ("it", "The instrument failed because {w} had a cracked wire inside its case.")],
    "verb": [("lock", "The guards must {w} every gate before the inspection begins at dawn."),
             ("verify", "{n} helped the clerk {w} each address on the list.")],
    "adjective": [("ancient", "The {w} manuscript, discovered behind a locked cabinet, attracted scholars from many universities."),
                  ("devoted", "Despite heavy rain, the {w} volunteers reached every flooded lane.")],
    "adverb": [("slowly", "Because the road was slippery, the driver moved {w} through the narrow pass."),
               ("clearly", "The instructions were explained {w} so that every beginner could follow them.")],
    "preposition": [("under", "The keys were discovered {w} the drawer beneath a pile of old files."),
                    ("through", "The canal runs {w} the orchard and ends beside the pumping station.")],
    "conjunction": [("because", "The fair was postponed {w} the ground was waterlogged after two days of rain."),
                    ("Although", "{w} the hall was nearly full, latecomers found seats along the back wall.")],
    "interjection": [("Wow", "{w}! We have finally crossed the flooded bridge safely."),
                     ("Oh", "{w}! The missing passport was inside your bag all along!")],
}


def _interleave_pos(groups):
    flat = []
    for j in range(max(len(v) for v in groups.values())):
        for pos in POS_ORDER:
            if j < len(groups[pos]):
                flat.append((pos,) + groups[pos][j])
    return flat


def parts_of_speech_candidates():
    cands = []
    rng = random.Random(2203)
    idx = [0]

    def emit_sentence(pos, word, tpl, part, off):
        i = idx[0]
        idx[0] += 1
        name = _nm(i, off)
        sent = _fill(tpl, name, i).replace("{w}", word)
        if sent and sent[0].islower():
            sent = sent[0].upper() + sent[1:]
        others = pick3(rng, [p for p in POS_ORDER if p != pos])
        add_eng(cands, "parts-of-speech", part,
                f"{name} reads the sentence: \"{sent}\" What part of speech is the word \"{word}\" in this sentence?",
                pos, others, f"In this sentence, the word \"{word}\" functions as {'an' if pos[0] in 'aeiou' else 'a'} {pos}.",
                "pos_sentence", {"kind": "pos_sentence", "word": word, "answer": pos, "sentence": sent}, rng=rng)

    basic_flat = _interleave_pos(POS_BASIC)
    for pos, word, tpl in basic_flat[:20]:
        emit_sentence(pos, word, tpl, 1, 11)
    for pos, word, tpl in basic_flat[20:35]:
        emit_sentence(pos, word, tpl, 2, 41)

    counters = {p: 0 for p in POS_ORDER}
    for i in range(15):
        pos = POS_ORDER[i % 8]
        k = counters[pos]
        counters[pos] += 1
        word = POS_WORDS[pos][k % len(POS_WORDS[pos])]
        other_pos = [p for p in POS_ORDER if p != pos]
        wrong = [POS_WORDS[other_pos[(i + t) % len(other_pos)]][(k + t) % len(POS_WORDS[other_pos[(i + t) % len(other_pos)]])]
                 for t in range(3)]
        name = _nm(i, 71)
        art = "n" if pos[0] in "aeiou" else ""
        add_eng(cands, "parts-of-speech", 2,
                f"{name} at the {PLACES[i % len(PLACES)]} is asked: which word is a{art} {pos}?",
                word, wrong, f"The word \"{word}\" is a{art} {pos}.",
                "pos_word", {"kind": "pos_word", "word": word, "answer": pos}, rng=rng)

    used = set()
    for i in range(25):
        pos = POS_ORDER[i % 8]
        odd_pos = [p for p in POS_ORDER if p != pos][i % 7]
        odd = POS_WORDS[odd_pos][(i + i // 8) % len(POS_WORDS[odd_pos])]
        start = (i * 3) % len(POS_WORDS[pos])
        while True:
            same = [POS_WORDS[pos][(start + t) % len(POS_WORDS[pos])] for t in range(3)]
            key = (pos, tuple(sorted(same)), odd)
            if key not in used:
                break
            start = (start + 1) % len(POS_WORDS[pos])
        used.add(key)
        name = _nm(i, 97)
        words = same + [odd]
        add_eng(cands, "parts-of-speech", 3,
                f"{name} lists four words from the {PLACES[(i + 3) % len(PLACES)]}: {', '.join(words)}. Which word does not belong with the other three by part of speech?",
                odd, same,
                f"\"{odd}\" belongs to {odd_pos}, while \"{same[0]}\", \"{same[1]}\" and \"{same[2]}\" belong to {pos}.",
                "pos_odd", {"kind": "pos_odd", "same": same, "odd": odd, "odd_pos": odd_pos, "same_pos": pos}, rng=rng)

    for pos, word, tpl in _interleave_pos(POS_COMPLEX)[:15]:
        emit_sentence(pos, word, tpl, 3, 131)
    return cands


# ---------------- Basics of Grammar ----------------
COMPLETE_T = [
    "{n} opened the window quietly at dawn.", "Birds are singing sweetly near the river bank.",
    "The children are playing in the park near the gate.", "Our school team won the final match yesterday.",
    "{n} reads a newspaper at the desk every morning.", "The nurse checked every patient carefully in the ward.",
    "Rainwater filled the empty tank during the night.", "The farmers harvested wheat before the monsoon clouds gathered.",
    "A cool breeze moved the curtains in the hall.", "The old bus stopped beside the school gate.",
    "{n} and {m} planted saplings along the road.", "Everyone applauded when the chief guest arrived.",
    "The tailor stitched a blue jacket for the guard.", "{m} carried two buckets from the well.",
    "Monsoon winds bent the young trees near the lake.", "The clerk filed the applications before lunch.",
    "Sparrows built a nest under the school roof.", "The potter shaped wet clay into round bowls.",
    "{n} waters the marigolds whenever the sun is harsh.", "The ferry crossed the river in thick fog.",
    "Two sisters shared an umbrella on the way home.", "The workshop repaired the damaged pumps in a week.",
]
FRAGMENT_T = [
    "Because the rain stopped suddenly.", "Running through the crowded market.", "After the long and tiring journey.",
    "The tall guard and his younger son.", "When the bell rang loudly.", "Near the old station during winter.",
    "To finish the report before noon.", "Although the road was blocked completely.", "Singing sweetly beside the river bank.",
    "The book on the crowded shelf.", "Before the meeting begins tomorrow.", "With great care and patience.",
    "{n} and a younger brother.", "Written in blue ink on the form.", "During the inspection at the district office.",
    "Hot samosas selling fast at the stall.", "Under the broad leaves beside the pond.",
]
SUBJECT_BASIC = [
    ("The old man", "The old man walks slowly in the morning park.", ["walks", "slowly", "morning"]),
    ("The black dog", "The black dog barked loudly at the stranger.", ["barked", "loudly", "stranger"]),
    ("Our cricket team", "Our cricket team won the final match yesterday.", ["won", "final match", "yesterday"]),
    ("The tall officer", "The tall officer addressed the gathering confidently.", ["addressed", "gathering", "confidently"]),
    ("My younger sister", "My younger sister practices the piano every evening.", ["practices", "piano", "every evening"]),
    ("The young nurse", "The young nurse checked every patient carefully.", ["checked", "patient", "carefully"]),
    ("A loaded truck", "A loaded truck stopped near the school gate.", ["stopped", "school gate", "near"]),
    ("The committee members", "The committee members approved the annual budget.", ["approved", "annual budget", "budget"]),
    ("Two village women", "Two village women carried water from the well.", ["carried", "water", "from the well"]),
    ("The experienced driver", "The experienced driver guided the bus through fog.", ["guided", "bus", "through fog"]),
    ("A retired teacher", "A retired teacher wrote a letter to the editor.", ["wrote", "letter", "to the editor"]),
    ("The small children", "The small children planted saplings near the pond.", ["planted", "saplings", "near the pond"]),
]
SUBJECT_HARD = [
    ("the volunteers", "After the campaign ended, the volunteers planted fifty saplings along the road.", ["campaign", "ended", "fifty saplings"]),
    ("the nurses", "After the rain stopped, the nurses resumed their rounds in the ward.", ["rain", "stopped", "their rounds"]),
    ("the ambulance", "Despite heavy traffic, the ambulance reached the hospital in time.", ["heavy traffic", "hospital", "in time"]),
    ("the officers", "During the inspection, the officers examined every register carefully.", ["inspection", "every register", "carefully"]),
    ("The students who won the scholarship", "The students who won the scholarship received their certificates on Friday.", ["scholarship", "received", "certificates"]),
    ("Meera and her brother", "Meera and her brother repaired the damaged fence near the field.", ["damaged fence", "field", "repaired"]),
    ("The books written in Hindi", "The books written in Hindi were kept on the top shelf.", ["written", "top shelf", "were kept"]),
    ("the farmer who owns the orchard", "In summer, the farmer who owns the orchard sells mangoes at the market.", ["summer", "mangoes", "market"]),
    ("One of the senior teachers", "One of the senior teachers supervised the examination hall.", ["senior", "supervised", "examination hall"]),
    ("Each of the twelve boys", "Each of the twelve boys carried a bottle to the camp.", ["carried", "bottle", "to the camp"]),
    ("the band from the neighbouring school", "In the evening, the band from the neighbouring school played in the park.", ["evening", "park", "played"]),
    ("The letter from the principal", "The letter from the principal arrived before the meeting began.", ["arrived", "meeting", "before"]),
    ("the children in the front row", "When the bell rang, the children in the front row stood up quietly.", ["bell", "rang", "quietly"]),
    ("The report submitted by the district office", "The report submitted by the district office was discussed for two hours.", ["submitted", "discussed", "two hours"]),
    ("the old cloth merchant", "Near the railway crossing, the old cloth merchant opened his shop at dawn.", ["railway crossing", "shop", "dawn"]),
    ("two young wrestlers", "After the bout ended, two young wrestlers received medals from the sarpanch.", ["bout", "medals", "sarpanch"]),
    ("The committee formed last year", "The committee formed last year approved the new budget.", ["last year", "approved", "new budget"]),
]
COUNT_BASIC = ["apples", "books", "pens", "chairs", "tickets"]
UNCOUNT_BASIC = ["water", "information", "furniture", "advice", "luggage"]
INTRO_PUNCT = [
    ("After the rain stopped", "{n} went to the park near the river", " near the "),
    ("Before the meeting began", "{n} arranged chairs in the hall", " in the "),
    ("When the bell rang", "{n} opened the register at the desk", " at the "),
    ("During the inspection", "{n} checked every file in the office", " in the "),
]
CITIES = ["Jaipur", "Patna", "Lucknow", "Indore", "Nagpur", "Mysore"]
PROFS = ["doctor", "teacher", "engineer", "clerk", "nurse", "poet"]
QUOTED_P = ["I have finished the report.", "We will start at noon tomorrow.",
            "The train has left the station.", "Please keep the file ready for inspection."]


def basics_candidates():
    cands = []
    rng = random.Random(2204)
    idx = [0]

    def nxt():
        i = idx[0]
        idx[0] += 1
        return i

    def emit_complete(ti, part):
        i = nxt()
        name = _nm(i, 11)
        sent = _fill(COMPLETE_T[ti % len(COMPLETE_T)], name, i)
        wrong = [_fill(FRAGMENT_T[(ti + 1 + t) % len(FRAGMENT_T)], name, i) for t in range(3)]
        add_eng(cands, "basics-of-grammar", part,
                f"{name} at the {PLACES[i % len(PLACES)]} checks sentence structure. Which option is a complete sentence?",
                sent, wrong, f"A complete sentence needs a subject and a finite verb: \"{sent}\"",
                "basics_complete_sentence", {"kind": "complete_sentence", "answer": sent}, rng=rng)

    def emit_fragment(ti, part):
        i = nxt()
        name = _nm(i, 31)
        sent = _fill(FRAGMENT_T[ti % len(FRAGMENT_T)], name, i)
        wrong = [_fill(COMPLETE_T[(ti + 2 + t) % len(COMPLETE_T)], name, i) for t in range(3)]
        level = "Advanced check: " if part == 3 else ""
        add_eng(cands, "basics-of-grammar", part,
                f"{level}{name} at the {PLACES[(i + 3) % len(PLACES)]} checks sentence structure. Which option is a fragment, not a complete sentence?",
                sent, wrong, f"The fragment \"{sent}\" has no complete subject and finite verb.",
                "basics_fragment_sentence", {"kind": "fragment_sentence", "answer": sent}, rng=rng)

    def emit_subject(entry, part):
        i = nxt()
        name = _nm(i, 51)
        ans, sent_tpl, wrong = entry
        sent = _fill(sent_tpl, name, i)
        add_eng(cands, "basics-of-grammar", part,
                f"{name} identifies the subject in this sentence: \"{sent}\" What is the subject?",
                ans, wrong, f"The subject of the sentence is \"{ans}\".",
                "basics_subject_of", {"kind": "subject_of", "sent": sent, "answer": ans}, rng=rng)

    for ti in range(10):
        emit_complete(ti, 1)
    for entry in SUBJECT_BASIC[:10]:
        emit_subject(entry, 1)

    for ti in range(10):
        emit_fragment(ti, 2)
    tails = ["on the table", "in the basket", "near the gate", "on the desk", "in the hall"]
    for i in range(10):
        name = _nm(nxt(), 71)
        if i % 2 == 0:
            noun, countable, ans = COUNT_BASIC[(i // 2) % len(COUNT_BASIC)], True, "many"
            frame = f"There are ___ {noun} {tails[i % len(tails)]}."
            wrong = ["much", "every", "each"]
        else:
            noun, countable, ans = UNCOUNT_BASIC[(i // 2) % len(UNCOUNT_BASIC)], False, "much"
            frame = f"There is ___ {noun} {tails[i % len(tails)]}."
            wrong = ["many", "every", "each"]
        add_eng(cands, "basics-of-grammar", 2,
                f"{name} fills the blank: \"{frame}\" Which quantifier fits the blank?",
                ans, wrong,
                f"\"{noun}\" is {'countable' if countable else 'uncountable'}, so the quantifier is {ans}.",
                "basics_quantifier", {"kind": "quantifier", "noun": noun, "countable": countable, "answer": ans}, rng=rng)
    for ti in range(10, 15):
        emit_complete(ti, 2)
    for entry in SUBJECT_BASIC[10:] + SUBJECT_HARD[:3]:
        emit_subject(entry, 2)

    for i, (clause, main, marker) in enumerate(INTRO_PUNCT):
        j = nxt()
        name = _nm(j, 91)
        main_f = _fill(main, name, j)
        before, after = main_f.split(marker, 1)
        corr = f"{clause}, {main_f}."
        wrong = [f"{clause} {main_f}.", f"{clause}; {main_f}.", f"{clause}, {before},{marker}{after}."]
        add_eng(cands, "basics-of-grammar", 3,
                f"{name} at the {PLACES[j % len(PLACES)]} chooses the correctly punctuated sentence. Which sentence is correctly punctuated?",
                corr, wrong, f"Correct punctuation needs a comma after the introductory clause: \"{corr}\"",
                "basics_punctuation", {"kind": "fact", "answer": corr}, rng=rng)
    for i in range(4):
        j = nxt()
        name = _nm(j, 111)
        sname = FEMALE[(j * 2) % len(FEMALE)] if i % 2 == 0 else MALE[(j * 3) % len(MALE)]
        city, prof = CITIES[i % len(CITIES)], PROFS[(i + 2) % len(PROFS)]
        art = "an" if prof[0].lower() in "aeiou" else "a"
        corr = f"{sname}, who lives in {city}, is {art} {prof}."
        wrong = [f"{sname} who lives in {city}, is {art} {prof}.", f"{sname}, who lives in {city} is {art} {prof}.",
                 f"{sname} who lives in {city} is {art} {prof}."]
        add_eng(cands, "basics-of-grammar", 3,
                f"{name} at the {PLACES[(j + 2) % len(PLACES)]} chooses the correctly punctuated sentence. Which sentence is correctly punctuated?",
                corr, wrong, f"Correct punctuation uses commas around the non-restrictive clause: \"{corr}\"",
                "basics_punctuation", {"kind": "fact", "answer": corr}, rng=rng)
    for i, quoted in enumerate(QUOTED_P):
        j = nxt()
        name = _nm(j, 131)
        sname = NAMES[(j * 5 + 2) % len(NAMES)]
        corr = f'{sname} said, "{quoted}"'
        wrong = [f'{sname} said "{quoted}"',
                 f'{sname} said, "{quoted[0].lower() + quoted[1:]}"',
                 f'{sname} said, "{quoted}".']
        add_eng(cands, "basics-of-grammar", 3,
                f"{name} at the {PLACES[(j + 4) % len(PLACES)]} chooses the correctly punctuated sentence. Which sentence is correctly punctuated?",
                corr, wrong, f"Correct punctuation uses a comma before the quotation and a capital letter inside it: \"{corr}\"",
                "basics_punctuation", {"kind": "fact", "answer": corr}, rng=rng)
    for entry in SUBJECT_HARD[3:17]:
        emit_subject(entry, 3)
    for ti in range(15, 22):
        emit_complete(ti, 3)
    for ti in range(10, 17):
        emit_fragment(ti, 3)
    return cands


# ---------------- Noun ----------------
NOUN_KIND_BANK = {
    "proper": ["Delhi", "India", "Ganga", "Shakespeare", "Mount Everest", "Jaipur", "Himalayas", "Taj Mahal"],
    "common": ["teacher", "river", "village", "doctor", "mountain", "school", "garden", "book"],
    "collective": ["army", "team", "committee", "flock", "audience", "crowd", "jury", "fleet"],
    "material": ["iron", "gold", "wood", "cotton", "milk", "copper", "silver", "steel"],
    "abstract": ["honesty", "courage", "kindness", "freedom", "childhood", "justice", "knowledge", "patience"],
}
PLURAL_VOWEL = ["child", "man", "woman", "tooth", "foot", "mouse", "goose", "ox", "deer", "sheep", "louse"]
PLURAL_IRREG = [("child", "children"), ("man", "men"), ("woman", "women"), ("tooth", "teeth"), ("foot", "feet"),
                ("mouse", "mice"), ("goose", "geese"), ("ox", "oxen"), ("deer", "deer"), ("sheep", "sheep"),
                ("louse", "lice"), ("leaf", "leaves"), ("knife", "knives"), ("life", "lives"), ("wife", "wives"),
                ("wolf", "wolves"), ("calf", "calves")]
PLURAL_Y = [("city", "cities"), ("baby", "babies"), ("story", "stories"), ("party", "parties")]
PLURAL_SIB = [("box", "boxes"), ("watch", "watches"), ("bus", "buses"), ("church", "churches")]
PLURAL_REG = [("book", "books"), ("pen", "pens"), ("chair", "chairs"), ("boy", "boys"), ("key", "keys")]
POSS_SING = ["Rahul", "teacher", "dog", "Rani", "book", "school", "nurse", "farmer", "garden", "bag"]
POSS_PLURAL_S = ["students", "boys", "teachers", "books", "girls", "farmers", "workers", "players", "doctors", "villages"]
POSS_IRREG = [("children", "children's"), ("men", "men's"), ("women", "women's"), ("people", "people's")]
COUNT_NOUNS = ["books", "pens", "chairs", "apples", "oranges", "tickets", "students", "boxes"]
UNCOUNT_NOUNS = ["water", "information", "furniture", "advice", "traffic", "luggage", "homework", "money"]


def noun_candidates():
    cands = []
    rng = random.Random(2205)

    for ci, (kind, words) in enumerate(NOUN_KIND_BANK.items()):
        for j, w in enumerate(words[:4]):
            name = _nm(ci * 4 + j, 11)
            wrong = pick3(rng, [k for k in NOUN_KIND_BANK if k != kind])
            add_eng(cands, "noun", 1,
                    f"{name} classifies a noun from a word list at the {PLACES[(ci + j) % len(PLACES)]}: the word \"{w}\" is which kind of noun?",
                    kind, wrong, f"The word \"{w}\" belongs to the {kind} kind of noun.",
                    "noun_kind", {"kind": "noun_kind", "word": w, "answer": kind}, rng=rng)

    plural_sel = PLURAL_IRREG + PLURAL_Y + PLURAL_SIB + PLURAL_REG
    for i, (sg, pl) in enumerate(plural_sel):
        cand_wrong = []
        for w in (sg + "s", sg + "es", pl + "s", sg + "ies"):
            if w != pl and w not in cand_wrong:
                cand_wrong.append(w)
        name = _nm(i, 41)
        add_eng(cands, "noun", 2,
                f"{name} forms the plural for a word list about the {PLACES[i % len(PLACES)]}. What is the plural of \"{sg}\"?",
                pl, cand_wrong[:3], f"The plural of \"{sg}\" is \"{pl}\".",
                "noun_plural", {"kind": "plural", "word": sg, "answer": pl}, rng=rng)

    for i, w in enumerate(POSS_SING):
        name = _nm(i, 71)
        ans = w + "'s"
        wrong = [w + "s", w + "'", w + "s'"]
        add_eng(cands, "noun", 3,
                f"{name} forms the possessive for a label at the {PLACES[i % len(PLACES)]}. What is the possessive form of \"{w}\"?",
                ans, wrong, f"The possessive of \"{w}\" is \"{ans}\".",
                "noun_possessive", {"kind": "possessive", "word": w, "answer": ans}, rng=rng)
    for i, w in enumerate(POSS_PLURAL_S):
        name = _nm(i + 20, 91)
        ans = w + "'"
        wrong = [w[:-1] + "'s", w + "'s", w]
        add_eng(cands, "noun", 3,
                f"{name} forms the possessive for a group label at the {PLACES[(i + 2) % len(PLACES)]}. What is the possessive form of \"{w}\"?",
                ans, wrong, f"The plural \"{w}\" ends in s, so its possessive is \"{ans}\".",
                "noun_possessive", {"kind": "possessive", "word": w, "answer": ans}, rng=rng)
    for i, (w, ans) in enumerate(POSS_IRREG):
        name = _nm(i + 40, 111)
        wrong = [w + "s", w + "'", w[:-1] + "s'"] if w != "people" else ["peoples", "people'", "persons'"]
        if w == "children":
            wrong = ["childrens", "children'", "childs'"]
        elif w == "men":
            wrong = ["mens", "men'", "mans'"]
        elif w == "women":
            wrong = ["womens", "women'", "womans'"]
        add_eng(cands, "noun", 3,
                f"{name} forms the possessive of an irregular plural at the {PLACES[(i + 4) % len(PLACES)]}. What is the possessive form of \"{w}\"?",
                ans, wrong, f"The irregular plural \"{w}\" takes \"{ans}\" as its possessive.",
                "noun_possessive", {"kind": "possessive", "word": w, "answer": ans}, rng=rng)

    for i in range(16):
        name = _nm(i, 131)
        if i % 2 == 0:
            noun, countable, ans = COUNT_NOUNS[(i // 2) % len(COUNT_NOUNS)], True, "many"
            frame = f"How ___ {noun} are there in the {PLACES[i % len(PLACES)]}?"
            wrong = ["much", "every", "each"]
        else:
            noun, countable, ans = UNCOUNT_NOUNS[(i // 2) % len(UNCOUNT_NOUNS)], False, "much"
            frame = f"How ___ {noun} is there in the {PLACES[i % len(PLACES)]}?"
            wrong = ["many", "every", "each"]
        add_eng(cands, "noun", 3, f"{name} fills the blank: \"{frame}\" Which quantifier fits?",
                ans, wrong, f"\"{noun}\" is {'countable' if countable else 'uncountable'}, so the quantifier is {ans}.",
                "noun_quantifier_noun", {"kind": "quantifier_noun", "noun": noun, "countable": countable, "answer": ans}, rng=rng)
    return cands


# ---------------- Pronoun ----------------
PRON_POOL = ["I", "me", "my", "we", "us", "our", "you", "your", "he", "him", "his", "she", "her", "they", "them", "their", "it", "its"]
CASE_BASIC = [
    (1, "sg", "subject", "I", "{n} said, \"___ will carry my bag to the office.\""),
    (1, "sg", "object", "me", "\"Please help ___, sir,\" {n} said to the clerk."),
    (1, "sg", "possessive", "my", "{n} said, \"This is ___ notebook on the desk.\""),
    (1, "pl", "subject", "we", "\"___ are ready to present our report,\" {n} said."),
    (1, "pl", "object", "us", "\"The coach trained ___ for the final,\" {n} said."),
    (1, "pl", "possessive", "our", "\"___ team won the quiz,\" {n} announced."),
    (2, "sg", "subject", "you", "\"___ should sign the form,\" the clerk told {n}."),
    (2, "sg", "object", "you", "\"Please give the file to ___,\" {n} told {m}."),
    (2, "sg", "possessive", "your", "\"Is this ___ pen on the desk?\" {n} asked."),
    (2, "pl", "subject", "you", "\"___ must submit your forms today,\" the teacher told the class."),
    (2, "pl", "object", "you", "\"I will select ___ for the camp,\" the coach told the players."),
    (2, "pl", "possessive", "your", "\"Keep ___ bags near the gate,\" the teacher told the children."),
    (3, "pl", "subject", "they", "The students left early because ___ had finished the test."),
    (3, "pl", "object", "them", "The volunteers waited outside, so the coordinator called ___ inside."),
    (3, "pl", "possessive", "their", "The farmers sold ___ wheat at the market."),
    (3, "sg", "subject", "he", "{mm} practised daily because ___ wanted to improve."),
    (3, "sg", "object", "him", "{mm} scored twice, and the coach praised ___ after the match."),
    (3, "sg", "possessive", "his", "{mm} lost ___ umbrella in the rain."),
    (3, "sg", "subject", "she", "{fm} finished early because ___ is careful."),
    (3, "sg", "object", "her", "{fm} completed the form, and the clerk handed it to ___."),
    (3, "sg", "possessive", "her", "{fm} kept ___ keys in her bag."),
    (3, "sg", "subject", "it", "The machine stopped because ___ had overheated."),
]
CASE_TRICKY = [
    (1, "sg", "object", "me", "{n} said, \"The prize was shared between Ravi and ___.\""),
    (1, "sg", "subject", "I", "{n} said, \"Ravi and ___ went to the office.\""),
    (1, "sg", "object", "me", "{n} said, \"Let Ravi and ___ leave early.\""),
    (1, "sg", "subject", "I", "{n} said, \"It is ___ who must sign the register.\""),
    (1, "sg", "object", "me", "{n} said, \"The teacher praised Ravi and ___ for the charts.\""),
    (1, "sg", "object", "me", "{n} said, \"Between you and ___, the hall was crowded.\""),
    (2, "sg", "subject", "you", "\"Ravi and ___ should submit the forms,\" the teacher said."),
    (2, "sg", "object", "you", "\"Between ___ and me, the work is heavy,\" {n} said."),
    (1, "sg", "possessive", "my", "{n} said, \"The report is ___ responsibility.\""),
    (2, "sg", "possessive", "your", "\"The report is ___ responsibility,\" the officer told {n}."),
    (1, "pl", "object", "us", "{n}, the captain, said, \"The medal was awarded jointly to Ravi and ___.\""),
    (2, "pl", "object", "you", "\"I congratulate ___ all on the result,\" the principal told the students."),
]
REFLEXIVE_ALL = [
    ("myself", "{n} said, \"I will handle the matter ___.\""),
    ("yourself", "The teacher advised {n}, \"Believe in ___ during the examination.\""),
    ("himself", "{mm} hurt ___ while climbing the ladder."),
    ("herself", "{fm} completed the task by ___."),
    ("itself", "The machine shut ___ off when it overheated."),
    ("ourselves", "The players said, \"We must train ___ before the final.\""),
    ("yourselves", "\"Prepare ___ for the inspection,\" the teacher told the class."),
    ("themselves", "The children amused ___ with games in the park."),
    ("myself", "{n} said, \"I taught ___ the route to the station.\""),
    ("yourself", "\"Please seat ___ near the window,\" the host told {n}."),
    ("himself", "{mm} blamed ___ for the typing error."),
    ("herself", "{fm} amused ___ with a story book."),
    ("itself", "The cat cleaned ___ in the sunlight."),
    ("ourselves", "\"We prepared ___ for inspection,\" the cadets said."),
    ("yourselves", "{n} said to the volunteers, \"Please arrange ___ in two rows.\""),
    ("themselves", "The guests helped ___ to food in the dining hall."),
    ("myself", "\"I completed the form ___,\" {n} said."),
    ("yourself", "{n} was told, \"Do not tire ___ before the journey.\""),
    ("himself", "The guard locked ___ in the cabin by mistake."),
    ("herself", "{fm} introduced ___ to the new students."),
    ("ourselves", "{n}, the captain, said, \"We taught ___ to swim last summer.\""),
    ("themselves", "The workers finished the repair by ___."),
]
RELATIVE_ALL = [
    ("person", "who", "The man ___ called you is my uncle."),
    ("person", "who", "The nurse ___ treated the child is on leave today."),
    ("person", "who", "Students ___ help visitors are standing near the gate."),
    ("person", "who", "The guard ___ opened the gate arrives at six."),
    ("thing", "which", "The book ___ is on the desk is mine."),
    ("thing", "which", "The house ___ stands at the corner is old."),
    ("thing", "which", "The chair on ___ she sat was broken."),
    ("thing", "which", "The bicycle ___ he bought yesterday is blue."),
    ("person_object", "whom", "The officer to ___ you spoke is honest."),
    ("person_object", "whom", "The teacher with ___ she consulted is retired."),
    ("person_object", "whom", "The poet about ___ the critic wrote is famous."),
    ("person_object", "whom", "The manager from ___ they sought help has resigned."),
    ("possessive", "whose", "The student ___ notebook was lost apologised to the teacher."),
    ("possessive", "whose", "{fm} is the player ___ glove was stolen."),
    ("possessive", "whose", "The farmer ___ field was flooded sought help from the panchayat."),
    ("possessive", "whose", "The house ___ roof leaks needs urgent repair."),
]
DEMO_ALL = [
    ("this", "Please read ___ book in my hand carefully."),
    ("this", "I like ___ photograph in my hand taken at school last year."),
    ("this", "Keep ___ letter safely; it arrived today."),
    ("this", "Please taste ___ sweet prepared in our kitchen."),
    ("that", "Please look at ___ house over there across the lane."),
    ("that", "I remember ___ evening during the flood very well."),
    ("that", "Pass me ___ file from the far shelf, please."),
    ("that", "Who lives in ___ large house across the lake?"),
    ("these", "Please arrange ___ books on the near table now."),
    ("these", "I bought ___ pencils from the shop beside us."),
    ("these", "Look at ___ stamps in my album."),
    ("those", "Look at ___ stars over there above the hill."),
    ("those", "Please shift ___ boxes kept in the far corner."),
    ("those", "Who owns ___ fields across the river?"),
]
INDEF_ALL = [
    ("Everyone", "___ in the hall is waiting for a certificate.", ["Everyones", "Everyone's", "Themselves"]),
    ("Somebody", "___ called the office twice but left no name.", ["Somebodies", "Somebody's", "Himself"]),
    ("Nobody", "___ answered the phone because the office was closed.", ["Nobodies", "Nobody's", "Themselves"]),
    ("Anybody", "Has ___ seen my blue file on the desk?", ["Anybodies", "Anybody's", "Herself"]),
    ("Everybody", "___ must sign the register before leaving the hall.", ["Everybodies", "Everybody's", "Themselves"]),
    ("Someone", "___ has left a black umbrella here.", ["Someones", "Someone's", "Himself"]),
]
REFLEXIVE_FORMS = ["myself", "yourself", "himself", "herself", "itself", "ourselves", "yourselves", "themselves"]


def pronoun_candidates():
    cands = []
    rng = random.Random(2206)
    idx = [0]

    def emit_case(entry, part, off, family="pronoun_case"):
        person, number, case, ans, tpl = entry
        i = idx[0]
        idx[0] += 1
        name = _nm(i, off)
        sent = _fill(tpl, name, i)
        wrong = pick3(rng, [p for p in PRON_POOL if p != ans])
        add_eng(cands, "pronoun", part,
                f"{name} fills the pronoun blank: '{sent}' Which pronoun fits the blank?",
                ans, wrong, f"The correct pronoun for this blank is \"{ans}\".",
                family, {"kind": "pronoun_case", "person": person, "number": number, "case": case, "answer": ans}, rng=rng)

    def emit_reflexive(entry, part, off):
        ans, tpl = entry
        i = idx[0]
        idx[0] += 1
        name = _nm(i, off)
        sent = _fill(tpl, name, i)
        wrong = pick3(rng, [x for x in REFLEXIVE_FORMS if x != ans])
        add_eng(cands, "pronoun", part,
                f"{name} chooses the reflexive pronoun: '{sent}' Which reflexive pronoun fits the blank?",
                ans, wrong, f"The subject and the blank refer to the same person or thing, so the reflexive pronoun is \"{ans}\".",
                "pron_reflexive", {"kind": "reflexive", "answer": ans, "sent": sent}, rng=rng)

    for entry in CASE_BASIC[:20]:
        emit_case(entry, 1, 11)
    for entry in CASE_TRICKY:
        emit_case(entry, 2, 41)
    for entry in REFLEXIVE_ALL[:18]:
        emit_reflexive(entry, 2, 71)

    rel_expl = {
        "person": "A person in the subject role takes the relative pronoun \"{a}\".",
        "thing": "A thing takes the relative pronoun \"{a}\" here.",
        "person_object": "A person after a preposition in the object role takes \"{a}\".",
        "possessive": "Possession takes the relative pronoun \"{a}\".",
    }
    for i, (ant, ans, sent) in enumerate(RELATIVE_ALL):
        name = _nm(i, 101)
        sent_f = _fill(sent, name, i)
        wrong = [x for x in ["who", "which", "whom", "whose"] if x != ans]
        add_eng(cands, "pronoun", 3,
                f"{name} fills the relative-pronoun blank: \"{sent_f}\" Which relative pronoun fits the blank?",
                ans, wrong, rel_expl[ant].format(a=ans),
                "pron_relative_pronoun", {"kind": "relative_pronoun", "antecedent": ant, "answer": ans}, rng=rng)
    for i, (ans, sent) in enumerate(DEMO_ALL):
        name = _nm(i, 131)
        sent_f = _fill(sent, name, i)
        wrong = [x for x in ["this", "that", "these", "those"] if x != ans]
        nearfar = "near" if ans in ("this", "these") else "far"
        sgpl = "singular" if ans in ("this", "that") else "plural"
        add_eng(cands, "pronoun", 3,
                f"{name} fills the demonstrative blank: \"{sent_f}\" Which demonstrative pronoun fits the blank?",
                ans, wrong, f"\"{ans}\" is the {nearfar} {sgpl} demonstrative required by the sentence.",
                "pron_demonstrative", {"kind": "demonstrative", "answer": ans, "sent": sent_f}, rng=rng)
    for i, (ans, sent, wrong) in enumerate(INDEF_ALL):
        name = _nm(i, 161)
        add_eng(cands, "pronoun", 3,
                f"{name} chooses an indefinite pronoun: \"{sent}\" Which indefinite pronoun fits the blank?",
                ans, wrong, f"The indefinite singular subject is \"{ans}\".",
                "pron_indefinite", {"kind": "pronoun_case", "person": 3, "number": "sg", "case": "subject", "answer": ans}, rng=rng)
    for entry in REFLEXIVE_ALL[18:]:
        emit_reflexive(entry, 3, 181)
    return cands


def grammar1_candidates():
    return (descriptive_candidates() + parts_of_speech_candidates() + basics_candidates()
            + noun_candidates() + pronoun_candidates())
