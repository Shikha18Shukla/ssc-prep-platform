"""English generators: Adjective, Article, Verbs, Agreement, Tense, Voice, Adverb."""
from __future__ import annotations
import random
from adv_completion_common import NAMES
from eng_completion_common import add_eng

def _cap(s):
    return s[:1].upper() + s[1:] if s else s

def _low(s):
    if s.startswith("The "): return "the " + s[4:]
    if s.startswith("My "): return "my " + s[3:]
    if s.startswith("A "): return "a " + s[2:]
    if s == "They": return "they"
    if s == "We": return "we"
    if s == "She": return "she"
    if s == "He": return "he"
    return s

def _pick(rng, pool, exclude=(), n=3):
    seq = []
    for x in pool:
        if x not in exclude and x not in seq:
            seq.append(x)
    rng.shuffle(seq)
    return seq[:n]

def _third(base):
    if base.endswith(("sh", "ch", "s", "x", "z", "o")): return base + "es"
    if base.endswith("y") and base[-2:-1] not in "aeiou": return base[:-1] + "ies"
    return base + "s"

def _comp_adj(a):
    if a.endswith("y") and a[-2:-1] not in "aeiou": return a[:-1] + "ier"
    if a.endswith("e"): return a + "r"
    return a + "er"

# ---------------- Adjective ----------------
ADJ_TYPE_BANK = {
    "descriptive": [("brave","firefighter"),("ancient","temple"),("heavy","suitcase"),("silent","corridor"),("beautiful","garden"),("honest","clerk"),("tall","building"),("bright","classroom"),("cold","wind"),("long","journey"),("narrow","lane"),("deep","pond")],
    "quantitative": [("many","students"),("few","books"),("several","villages"),("some","apples"),("enough","chairs"),("many","apples"),("few","coins"),("several","players"),("some","letters"),("enough","pens")],
    "demonstrative": [("this","book"),("that","house"),("these","pens"),("those","stars"),("this","notice"),("that","bridge"),("these","keys"),("those","mountains")],
    "possessive": [("my","notebook"),("your","pen"),("his","bicycle"),("her","umbrella"),("our","school"),("their","garden"),("my","bag"),("your","ticket"),("his","watch"),("her","coat")],
    "interrogative": [("which","book"),("what","colour"),("which","train"),("what","day"),("which","road"),("what","language"),("which","station"),("what","time")],
    "distributive": [("each","student"),("every","child"),("either","road"),("neither","answer"),("each","player"),("every","village"),("either","gate"),("neither","book")],
}
def _adj_sent(typ, w, n, f):
    if typ == "descriptive":
        return [f"The {w} {n} attracted attention in the town.", f"Visitors praised the {w} {n} during their tour.", f"She noticed the {w} {n} near the entrance."][f % 3]
    if typ == "quantitative":
        return [f"{_cap(w)} {n} were kept on the long table.", f"She bought {w} {n} from the weekly market.", f"Visitors noticed {w} {n} near the entrance."][f % 3]
    if typ == "demonstrative":
        return [f"Look at {w} {n} near the entrance.", f"{_cap(w)} {n} caught the attention of everyone.", f"Please point to {w} {n} on the chart."][f % 3]
    if typ == "possessive":
        return [f"She pointed to {w} {n} in the picture.", f"{_cap(w)} {n} needs repair soon.", f"Everyone admired {w} {n} during the fair."][f % 3]
    if typ == "interrogative":
        return [f"{_cap(w)} {n} did you choose for the journey?", f"Tell me {w} {n} you prefer for the trip.", f"Ask him {w} {n} he wants for the project."][f % 3]
    return [f"{_cap(w)} {n} was mentioned in the notice.", f"The teacher checked {w} {n} one by one.", f"The list included {w} {n} in the report."][f % 3]

ADJ_FORM = [
    ("tall","taller","tallest","The new tower is ___ than the old tower.","The new tower is the ___ building in the town."),
    ("heavy","heavier","heaviest","This suitcase is ___ than that bag.","This is the ___ suitcase on the rack."),
    ("happy","happier","happiest","Meena looks ___ than she did yesterday.","She is the ___ child in the class."),
    ("big","bigger","biggest","This box is ___ than that carton.","It is the ___ box in the storeroom."),
    ("cold","colder","coldest","Today is ___ than yesterday.","It was the ___ day of the winter."),
    ("bright","brighter","brightest","This room is ___ than the other room.","This is the ___ room in the house."),
    ("easy","easier","easiest","This question is ___ than the previous one.","This was the ___ question in the paper."),
    ("busy","busier","busiest","The market is ___ on Sunday than on a weekday.","This is the ___ market in the city."),
    ("strong","stronger","strongest","This rope is ___ than that rope.","It is the ___ rope in the store."),
    ("young","younger","youngest","He is ___ than his elder brother.","She is the ___ player in the team."),
    ("good","better","best","Her health is ___ than before.","This is the ___ book in the library."),
    ("bad","worse","worst","The weather is ___ than yesterday.","It was the ___ storm of the season."),
    ("far","farther","farthest","Village B is ___ than village A.","That is the ___ village on the route."),
    ("small","smaller","smallest","This room is ___ than the hall.","It is the ___ room in the house."),
    ("long","longer","longest","This road is ___ than that lane.","This is the ___ road in the district."),
    ("wide","wider","widest","This river is ___ than that stream.","This is the ___ river in the region."),
    ("deep","deeper","deepest","This pond is ___ than that pit.","It is the ___ pond in the village."),
    ("hot","hotter","hottest","Today is ___ than yesterday.","It was the ___ day of May."),
    ("rich","richer","richest","The merchant is ___ than his partner.","He is the ___ merchant in the town."),
    ("clean","cleaner","cleanest","This room is ___ than the corridor.","It is the ___ room in the hostel."),
]
ADJ_ORDER = [
    ("lovely, small, old, wooden","chair"),("ugly, big, new, plastic","box"),("beautiful, tiny, antique, silver","pendant"),
    ("pleasant, large, square, red","carpet"),("dreadful, huge, round, black","hat"),("little, old, Indian, leather","bag"),
    ("old, red, wooden","barn"),("new, blue, plastic","bucket"),("small, green, Japanese","fan"),
    ("large, black, leather","suitcase"),("tiny, square, white","tile"),("beautiful, long, red","scarf"),
    ("huge, old, Indian","palace"),("lovely, round, wooden","table"),("ugly, small, metal","toy"),
    ("pleasant, big, American","car"),("small, triangular, yellow","flag"),("big, rectangular, brown","rug"),
]

def adjective_candidates():
    cands = []; rng = random.Random(2301); counters = {k: 0 for k in ADJ_TYPE_BANK}
    def emit_type(part, typ):
        idx = counters[typ]; counters[typ] += 1
        w, n = ADJ_TYPE_BANK[typ][idx % len(ADJ_TYPE_BANK[typ])]
        sent = _adj_sent(typ, w, n, idx)
        if part == 1: q = f'Which type of adjective is "{w}" in this sentence: "{sent}"?'
        elif part == 2: q = f'In the sentence "{sent}", the word "{w}" is used as what type of adjective?'
        else: q = f'Classify the adjective "{w}" used in this advanced sentence: "{sent}" What is its type?'
        wrong = _pick(rng, list(ADJ_TYPE_BANK), exclude=[typ])
        add_eng(cands, "adjective", part, q, typ, wrong, f'"{w}" in "{sent}" is a {typ} adjective; the answer is {typ}.', "adj_type", {"kind":"adj_type","word":w,"answer":typ,"sent":sent}, rng=rng)
    # P1: 10 type + 10 comparative degree
    for typ in ["descriptive","quantitative","descriptive","possessive","demonstrative","distributive","descriptive","quantitative","possessive","interrogative"]:
        emit_type(1, typ)
    for i in range(10):
        base, comp, sup = ADJ_FORM[i][:3]
        add_eng(cands, "adjective", 1, f"What is the comparative degree of the adjective '{base}'?", comp, [sup, base, "more " + base], f"The comparative form of '{base}' is {comp}.", "adj_degree", {"kind":"degree","word":base,"degree":"comparative","answer":comp}, rng=rng)
    # P2: 8 type + 12 degree (superlative word form) + 10 form_choice
    for typ in ["descriptive","demonstrative","distributive","quantitative","interrogative","possessive","descriptive","demonstrative"]:
        emit_type(2, typ)
    for i in range(12):
        base, comp, sup = (ADJ_FORM[10 + i] if i < 10 else ADJ_FORM[i - 10])[:3]
        deg, ans = ("superlative", sup) if i % 2 == 0 else ("comparative", comp)
        other = comp if deg == "superlative" else sup
        add_eng(cands, "adjective", 2, f"Choose the {deg} degree of the adjective '{base}'.", ans, [other, base, "most " + base if deg == "superlative" else "more " + base], f"The {deg} form of '{base}' is {ans}.", "adj_degree2", {"kind":"degree","word":base,"degree":deg,"answer":ans}, rng=rng)
    for i in range(5):
        base, comp, sup, cs, ss = ADJ_FORM[i]
        add_eng(cands, "adjective", 2, f'Fill the blank with the correct form: "{cs}"', comp, [sup, base, "more " + base], f"The than-comparison needs the comparative {comp}.", "adj_form_choice", {"kind":"adj_form_choice","sent":cs,"word":base,"degree":"comparative","answer":comp}, rng=rng)
        add_eng(cands, "adjective", 2, f'Fill the blank with the correct form: "{ss}"', sup, [comp, base, "most " + base], f"The superlative context needs {sup}.", "adj_form_choice", {"kind":"adj_form_choice","sent":ss,"word":base,"degree":"superlative","answer":sup}, rng=rng)
    # P3: 6 type + 10 degree irregular/mixed + 10 form_choice + 14 order
    for typ in ["distributive","interrogative","quantitative","descriptive","possessive","demonstrative"]:
        emit_type(3, typ)
    hints = ["the greatest height","greater weight in a comparison","the greatest happiness","greater size in a comparison","the lowest temperature","greater brightness in a comparison","the least difficulty","greater activity in a comparison","the greatest strength","a smaller age in a comparison"]
    for i in range(10):
        base, comp, sup = ADJ_FORM[i][:3]
        deg = "superlative" if i % 2 == 0 else "comparative"
        ans = sup if deg == "superlative" else comp; other = comp if deg == "superlative" else sup
        add_eng(cands, "adjective", 3, f"Choose the correct {deg} form of '{base}' for the idea of {hints[i]}.", ans, [other, base, "most " + base if deg == "superlative" else "more " + base], f"For '{base}', the {deg} form expressing {hints[i]} is {ans}.", "adj_degree3", {"kind":"degree","word":base,"degree":deg,"answer":ans}, rng=rng)
    for i in range(5, 10):
        base, comp, sup, cs, ss = ADJ_FORM[i]
        add_eng(cands, "adjective", 3, f'Advanced adjective choice: "{cs}" Fill the blank correctly.', comp, [sup, base, "more " + base], f"Between two things with than, use comparative {comp}.", "adj_form_choice3", {"kind":"adj_form_choice","sent":cs,"word":base,"degree":"comparative","answer":comp}, rng=rng)
        add_eng(cands, "adjective", 3, f'Advanced adjective choice: "{ss}" Fill the blank correctly.', sup, [comp, base, "most " + base], f"Among all, the superlative {sup} is required.", "adj_form_choice3", {"kind":"adj_form_choice","sent":ss,"word":base,"degree":"superlative","answer":sup}, rng=rng)
    for i in range(14):
        seq, noun = ADJ_ORDER[i]; parts = seq.split(", ")
        wrongs = []
        swapped = parts[:]; swapped[0], swapped[1] = swapped[1], swapped[0]; wrongs.append(", ".join(swapped))
        swapped2 = parts[:]
        if len(parts) > 3: swapped2[2], swapped2[3] = swapped2[3], swapped2[2]
        else: swapped2[1], swapped2[2] = swapped2[2], swapped2[1]
        wrongs.append(", ".join(swapped2)); wrongs.append(", ".join(parts[::-1]))
        if part_ok := len(set(wrongs)) == 3 and seq not in wrongs:
            add_eng(cands, "adjective", 3, f'Choose the correctly ordered adjectives: "She described a ___ {noun} she had seen during her travels."', seq, wrongs, f"Correct order is opinion-size-age-shape-colour-origin-material: {seq}.", "adj_order", {"kind":"adj_order","answer":seq,"seq":parts,"noun":noun}, rng=rng)
    return cands

# ---------------- Article ----------------
ARTICLE_SOUND = [
    ("hour","The train stopped for ___ hour.", "an"),("university","She studies at ___ university in Jaipur.","a"),
    ("honest man","Everyone trusts ___ honest man in the village.","an"),("European tourist","He met ___ European tourist at the fort.","a"),
    ("heir","He became ___ heir to the property after his father died.","an"),("one-eyed man","They helped ___ one-eyed man cross the road.","a"),
    ("honour","It was ___ honour to meet the President.","an"),("uniform","The guard wore ___ uniform on duty.","a"),
    ("umbrella","She carried ___ umbrella during the rain.","an"),("one-rupee coin","He gave me ___ one-rupee coin.","a"),
    ("apple","Eat ___ apple every morning.","an"),("union leader","She became ___ union leader last year.","a"),
    ("elephant","They saw ___ elephant near the river.","an"),("useful book","This is ___ useful book for beginners.","a"),
    ("engineer","My cousin is ___ engineer at a firm.","an"),("utensil","A knife is ___ utensil used in a kitchen.","a"),
    ("artist","She is ___ artist known for bold colours.","an"),("unicorn","Children read about ___ unicorn in the story.","a"),
    ("officer","The prisoner spoke to ___ officer politely.","an"),("one-way street","Turn into ___ one-way street near the station.","a"),
    ("honourable judge","The lawyer addressed ___ honourable judge respectfully.","an"),("unit","This chart shows ___ unit used in measurement.","a"),
    ("heir apparent","A prince is ___ heir apparent to the throne.","an"),("usual custom","It is ___ usual custom in the village.","a"),
    ("orange","She ate ___ orange after lunch.","an"),("ewe","The farmer bought ___ ewe at the fair.","a"),
    ("island","They reached ___ island by boat.","an"),("one-time offer","The shop announced ___ one-time offer today.","a"),
]
FIRST_MENTION = [("bought","book","bookshop","a"),("found","key","park","a"),("saw","umbrella","station","an"),("bought","apple","market","an"),("found","notebook","classroom","a"),("noticed","bird","garden","a"),("bought","camera","shop","a"),("saw","elephant","zoo","an"),("bought","pen","stationery shop","a"),("found","coin","street","a"),("noticed","flower","garden","a"),("bought","bicycle","market","a")]
SPECIFIC_PAIRS = [("door","room"),("window","classroom"),("gate","school"),("book","library"),("chair","hall"),("lamp","office"),("key","room"),("file","office")]
UNIQUE_SENTS = [("sun","___ sun rises in the east."),("moon","We saw ___ moon behind the clouds last night."),("earth","___ earth moves around the sun."),("sky","Stars fill ___ sky at night."),("sea","Ships sail on ___ sea."),("Prime Minister","Citizens listened to ___ Prime Minister on the radio."),("North Pole","Explorers reached ___ North Pole after a long journey."),("ocean","Whales live in ___ ocean.")]
SUPERLATIVE_PAIRS = [("tallest building","city"),("longest river","country"),("best school","district"),("oldest temple","town"),("biggest market","state"),("fastest train","country"),("brightest star","sky"),("happiest day","year")]
GEN_PLURAL = ["books","students","trees","letters","lessons","questions","villages","birds"]
GEN_MASS = ["water","information","furniture","music","honesty","advice","traffic","knowledge"]
INSTRUMENTS = ["piano","guitar","violin","flute","tabla","harmonium","drum","sitar"]
TRANSPORTS = ["bus","train","car","bicycle","metro","taxi"]
TIME_FIXED = [("The guard stays awake at ___ night in winter.","night","none","at night"),("We meet at ___ noon near the gate.","noon","none","at noon"),("Birds sing in ___ morning in spring.","morning","the","in the morning"),("She reads novels in ___ evening after dinner.","evening","the","in the evening"),("Workers rest in ___ afternoon on Sunday.","afternoon","the","in the afternoon"),("Stars shine at ___ night over the hills.","night","none","at night")]

def article_candidates():
    cands = []; rng = random.Random(2302)
    subj_cycle = ["She","He","Meena","Ravi","The teacher","My sister","The farmer","A child"]
    counters = {}
    def next_idx(cls):
        v = counters.get(cls, 0); counters[cls] = v + 1; return v
    def emit_sound(part, idx):
        w, sent, ans = ARTICLE_SOUND[idx]
        q = f'Choose the correct indefinite article: "{sent}" (word: {w})' if part == 1 else f'Fill the blank with the correct indefinite article: "{sent}"'
        add_eng(cands, "article", part, q, ans, _pick(rng, ["a","an","the","none"], exclude=[ans]), f'Before "{w}", the indefinite article is {ans} because of its opening sound.', "art_sound", {"kind":"article_sound","word":w,"answer":ans,"sent":sent}, rng=rng)
    def emit_context(part, cls):
        idx = next_idx(cls); ans = "the"; noun = ""; context = cls; sent = ""
        if cls == "first_mention":
            verb, noun, place, ans = FIRST_MENTION[idx % len(FIRST_MENTION)]
            subj = subj_cycle[(idx * 3) % len(subj_cycle)]
            sent = f"{subj} {verb} ___ {noun} in the {place} yesterday."
        elif cls == "specific":
            noun, loc = SPECIFIC_PAIRS[idx % len(SPECIFIC_PAIRS)]
            if idx % 2 == 0: sent = f"There is a {noun} in the {loc}. Please use ___ {noun} carefully."
            else: sent = f"A {noun} was kept in the {loc}. {subj_cycle[(idx*2)%len(subj_cycle)]} looked at ___ {noun} just now."
            ans = "the"
        elif cls == "unique":
            noun, sent = UNIQUE_SENTS[idx % len(UNIQUE_SENTS)]; ans = "the"
        elif cls == "superlative":
            phrase, place = SUPERLATIVE_PAIRS[idx % len(SUPERLATIVE_PAIRS)]; noun = phrase
            sent = f"This is ___ {phrase} in the {place}." if idx % 2 == 0 else f"Guides call this ___ {phrase} in the {place}."
            ans = "the"
        elif cls == "general_plural":
            noun = GEN_PLURAL[idx % len(GEN_PLURAL)]; ans = "none"
            suffix = ["in daily life","in everyday situations","for learning","in society"][idx % 4]
            sent = f"In general, ___ {noun} are useful {suffix}."
        elif cls == "general_mass":
            noun = GEN_MASS[idx % len(GEN_MASS)]; ans = "none"
            sent = f"In this lesson, ___ {noun} is discussed in detail." if idx % 2 == 0 else f"For healthy living, ___ {noun} is important." if noun in ("water","music","honesty") else f"In this lesson, ___ {noun} is explained with examples."
        elif cls == "instrument":
            noun = INSTRUMENTS[idx % len(INSTRUMENTS)]; ans = "the"
            subj = subj_cycle[(idx * 5) % len(subj_cycle)]
            sent = f"{subj} plays ___ {noun} very well." if idx % 2 == 0 else f"{subj} learnt ___ {noun} at the music school."
        elif cls == "transport":
            noun = TRANSPORTS[idx % len(TRANSPORTS)]; ans = "none"; context = f"by {noun}"
            subj = subj_cycle[(idx * 3) % len(subj_cycle)]
            sent = f"{subj} travels to the office by ___ {noun} every day." if idx % 2 == 0 else f"Goods are sent by ___ {noun} to distant cities."
        elif cls == "time_fixed":
            sent, noun, ans, context = TIME_FIXED[idx % len(TIME_FIXED)]
        q = f'Fill the blank with the correct article: "{sent}"'
        params = {"kind":"article_context","answer":ans,"noun":noun,"cls":cls,"context":sent}
        expl = f'For "{noun}" in the {cls} context, the correct choice is {ans}.'
        add_eng(cands, "article", part, q, ans, _pick(rng, ["a","an","the","none"], exclude=[ans]), expl, "art_context", params, rng=rng)
    for i in range(12): emit_sound(1, i)
    for _ in range(4): emit_context(1, "first_mention")
    for _ in range(4): emit_context(1, "unique")
    for i in range(12, 20): emit_sound(2, i)
    for cls, n in [("specific",4),("superlative",3),("general_plural",4),("general_mass",3),("instrument",3),("transport",3),("time_fixed",2)]:
        for _ in range(n): emit_context(2, cls)
    for i in range(20, 28): emit_sound(3, i)
    for cls, n in [("first_mention",4),("specific",4),("unique",4),("superlative",4),("general_plural",4),("general_mass",4),("instrument",3),("transport",2),("time_fixed",3)]:
        for _ in range(n): emit_context(3, cls)
    return cands

# ---------------- Verb bank (shared basics/tense) ----------------
VERB_BANK = [
    ("go","went","gone","going","goes","to school"),("write","wrote","written","writing","writes","a letter"),("read","read","read","reading","reads","a novel"),
    ("eat","ate","eaten","eating","eats","lunch"),("drink","drank","drunk","drinking","drinks","water"),("speak","spoke","spoken","speaking","speaks","English"),
    ("teach","taught","taught","teaching","teaches","maths"),("buy","bought","bought","buying","buys","groceries"),("bring","brought","brought","bringing","brings","a notebook"),
    ("think","thought","thought","thinking","thinks","about the question"),("take","took","taken","taking","takes","a photo"),("come","came","come","coming","comes","home"),
    ("run","ran","run","running","runs","a race"),("sing","sang","sung","singing","sings","a song"),("swim","swam","swum","swimming","swims","in the pool"),
    ("begin","began","begun","beginning","begins","a lesson"),("break","broke","broken","breaking","breaks","a cup"),("choose","chose","chosen","choosing","chooses","a gift"),
    ("drive","drove","driven","driving","drives","a car"),("grow","grew","grown","growing","grows","vegetables"),("know","knew","known","knowing","knows","the answer"),
    ("throw","threw","thrown","throwing","throws","a ball"),("wear","wore","worn","wearing","wears","a uniform"),("understand","understood","understood","understanding","understands","the lesson"),
    ("give","gave","given","giving","gives","a present"),("see","saw","seen","seeing","sees","a film"),("do","did","done","doing","does","homework"),
    ("make","made","made","making","makes","a chart"),("watch","watched","watched","watching","watches","a match"),("play","played","played","playing","plays","football"),
    ("study","studied","studied","studying","studies","lessons"),("carry","carried","carried","carrying","carries","a bag"),("stop","stopped","stopped","stopping","stops","a bus"),
    ("sleep","slept","slept","sleeping","sleeps","in a tent"),("die","died","died","dying","dies","in the story"),("work","worked","worked","working","works","in office"),
    ("wait","waited","waited","waiting","waits","for the bus"),("cook","cooked","cooked","cooking","cooks","dinner"),("walk","walked","walked","walking","walks","in the park"),
    ("paint","painted","painted","painting","paints","a wall"),("build","built","built","building","builds","a model"),
]
VERB_BY_BASE = {v[0]: v for v in VERB_BANK}
def _form_pool(v):
    base, past, part, ing, third, obj = v
    return [base, past, part, ing, third, base + "ed"]

# ---------------- Verb basics ----------------
TRANSITIVE_SENTS = ["She wrote a detailed letter to her friend.","The mason built a stone wall around the garden.","Children kicked the ball into the goal.","The teacher explained the lesson clearly.","The farmer harvested the wheat crop.","Ravi repaired the bicycle chain.","Meena painted a bright postcard.","The cook served hot soup to guests.","Arjun solved the puzzle quickly.","The guard locked the main gate.","Priya watered the plants in the balcony.","Kiran carried the heavy suitcase upstairs.","The nurse checked the patient chart.","Students submitted their assignments on time.","He mended the torn jacket carefully.","She gathered fallen leaves in a basket."]
INTRANSITIVE_SENTS = ["The baby slept peacefully in the cradle.","Birds fly south in winter.","She laughed loudly at the joke.","The train arrived late at night.","Grandfather smiled gently at everyone.","Leaves fall slowly in autumn.","The old man died peacefully at home.","Children played happily in the yard.","Water boiled rapidly in the pan.","The horse ran swiftly across the field.","He waited patiently near the gate.","She sat quietly beside the window.","The lamp flickered weakly in wind.","Students yawned during the long lecture.","The balloon rose high into the sky.","Mother stayed at home all day."]

def verb_basics_candidates():
    cands = []; rng = random.Random(2303)
    counters = {}
    def emit_form(part, form, base=None):
        idx = counters.get(form, 0); counters[form] = idx + 1
        if base: v = VERB_BY_BASE[base]
        else:
            offset = {"past":0,"participle":10,"ing":0}[form]
            if form == "ing":
                bases = ["run","swim","begin","write","make","see","go","stop","study","carry","read","take"]
                v = VERB_BY_BASE[bases[idx % len(bases)]]
            else: v = VERB_BANK[(offset + idx) % len(VERB_BANK)]
        base_w, past, part_w, ing, third, obj = v
        ans = {"past":past,"participle":part_w,"ing":ing}[form]
        label = {"past":"past tense","participle":"past participle","ing":"-ing"}[form]
        wrong = _pick(rng, _form_pool(v), exclude=[ans])
        while len(set(wrong)) < 3: wrong.append(_pick(rng, _form_pool(v) + [base_w + "s", part_w + "s"], exclude=[ans] + wrong, n=1)[0])
        q = f"What is the {label} form of the verb '{base_w}'?"
        add_eng(cands, "verb-basics", part, q, ans, wrong[:3], f"The {label} form of '{base_w}' is {ans}.", "verb_form", {"kind":"verb_form","word":base_w,"form":form,"answer":ans}, rng=rng)
    def emit_blank(part, tense):
        idx = counters.get("blank_" + tense, 0); counters["blank_" + tense] = idx + 1
        sg_subj = ["She","He","Meena","Ravi","The teacher","My sister","The farmer","A nurse"]
        pl_subj = ["They","We","The students","My friends","The workers","The children"]
        plural = (idx % 2 == 1); subj = (pl_subj if plural else sg_subj)[(idx * 2) % (len(pl_subj) if plural else len(sg_subj))]
        v = VERB_BANK[(idx * 3) % 31]  # avoid stative tail verbs, first 31 are blank-safe
        base_w, past, part_w, ing, third, obj = v
        if tense == "simple_present":
            ans = base_w if plural else third
            sent = f"{subj} ___ {obj} every day." if idx % 2 == 0 else f"Generally, {_low(subj)} ___ {obj} in the morning."
            cue = "simple_present"
        else:
            ans = past; cue = "simple_past"
            sent = f"{subj} ___ {obj} yesterday." if idx % 3 else f"Last week, {_low(subj)} ___ {obj} twice."
        wrong = _pick(rng, _form_pool(v), exclude=[ans])
        while len(set(wrong)) < 3: wrong.append(_pick(rng, _form_pool(v) + [base_w + "s"], exclude=[ans] + wrong, n=1)[0])
        add_eng(cands, "verb-basics", part, f'Fill the blank with the correct verb form: "{sent}"', ans, wrong[:3], f"The time cue in \"{sent}\" needs the form {ans}.", "verb_blank", {"kind":"verb_blank","tense_cue":cue,"verb":base_w,"answer":ans,"subject_number":"plural" if plural else "singular","sent":sent}, rng=rng)
    def emit_trans(part, transitive):
        idx = counters.get("trans" if transitive else "intrans", 0); counters["trans" if transitive else "intrans"] = idx + 1
        sent = (TRANSITIVE_SENTS if transitive else INTRANSITIVE_SENTS)[idx % 16]
        ans = "transitive" if transitive else "intransitive"
        other = "intransitive" if transitive else "transitive"
        wrong = [other, "both transitive and intransitive", "neither transitive nor intransitive"]
        add_eng(cands, "verb-basics", part, f'With respect to transitivity, the verb in "{sent}" is:', ans, wrong, f'The verb in "{sent}" takes {"an object" if transitive else "no object"}, so it is {ans}.', "verb_transitive", {"kind":"transitive","sent":sent,"answer":ans}, rng=rng)
    for _ in range(10): emit_form(1, "past")
    for _ in range(6): emit_blank(1, "simple_present")
    for _ in range(4): emit_blank(1, "simple_past")
    for _ in range(10): emit_form(2, "participle")
    for _ in range(6): emit_blank(2, "simple_present")
    for _ in range(6): emit_blank(2, "simple_past")
    for _ in range(4): emit_trans(2, True)
    for _ in range(4): emit_trans(2, False)
    for _ in range(12): emit_form(3, "ing")
    for _ in range(6): emit_blank(3, "simple_present")
    for _ in range(6): emit_blank(3, "simple_past")
    for _ in range(8): emit_trans(3, True)
    for _ in range(8): emit_trans(3, False)
    return cands

# ---------------- Verb advance ----------------
PHRASAL = [
    ("look after","take care of","The children look after their grandmother daily."),("look for","search for","He went out to look for his lost keys."),
    ("look into","investigate","The police will look into the complaint."),("put off","postpone","They decided to put off the match due to rain."),
    ("carry out","implement","Workers carried out the plan carefully."),("bring up","raise children","She brought up three children in the village."),
    ("give up","stop doing something","He gave up smoking last year."),("come across","find unexpectedly","I came across an old coin in the drawer."),
    ("deal with","handle","She knows how to deal with difficult customers."),("get over","recover from","He took a week to get over the fever."),
    ("make up","invent a story","Children made up a story about a dragon."),("turn down","reject","They turned down his application."),
    ("turn up","appear","She turned up at the station late."),("break down","stop functioning","The car broke down on the highway."),
    ("set off","start a journey","We set off at dawn for the hills."),("run out of","have no more of","The shop has run out of sugar."),
    ("take part in","participate in","Students take part in the debate competition."),("come up with","think of an idea","She came up with a new plan."),
    ("bring about","cause","New rules brought about welcome changes."),("call off","cancel","The manager called off the meeting."),
    ("figure out","solve or understand","He could not figure out the puzzle."),("get along with","be friendly with","Mina gets along with her neighbours."),
    ("hold on","wait","Please hold on while I check the file."),("put up with","tolerate","He cannot put up with the noise."),
]
SUBJ_PREDS = ["rich","here today","in charge","younger","more careful","able to help us"]
INV_PART_VERBS = [("leave","left","left","the house"),("finish","finished","finished","lunch"),("reach","reached","reached","the station"),("close","closed","closed","the gate"),("lock","locked","locked","the door"),("complete","completed","completed","the form")]
INV_HAND = [
    ("___ have I seen such a crowd at the station.","Never",["Usually","Often","Always"],{"trigger":"Never"}),
    ("___ does she visit this village, perhaps once a year.","Rarely",["Usually","Often","Always"],{"trigger":"Rarely"}),
    ("Under no circumstances ___ you open this sealed packet.","should",["do","did","are"],{"trigger":"Under no circumstances"}),
    ("Only then ___ we understand the mistake.","did",["does","have","are"],{"trigger":"Only then"}),
    ("Not only ___ he help us yesterday, he also stayed late.","did",["does","has","do"],{"trigger":"Not only"}),
    ("Never ___ he imagine such success in his childhood.","did",["does","has","is"],{"trigger":"Never"}),
    ("___ have we witnessed such honesty in an office.","Never",["Usually","Often","Always"],{"trigger":"Never"}),
]
EMPHATIC = ["I ___ warn you about the storm yesterday.","She ___ call the office three times yesterday.","He ___ finish his homework before dinner yesterday.","We ___ visit our sick teacher yesterday.","They ___ send the message before the train left.","I ___ tell you the truth yesterday.","Our team ___ win the match yesterday.","She ___ practise the piano for two hours yesterday.","Ram ___ help his neighbour during the flood last year.","Students ___ complete the charts before the bell yesterday.","I ___ remind you about the keys yesterday morning.","He ___ apologise for the mistake yesterday.","We ___ lock the gate before leaving yesterday.","She ___ bring medicines for her grandmother yesterday."]
MODAL_VERBS = [("go","went","gone","to the station"),("write","wrote","written","all the applications"),("eat","ate","eaten","lunch"),("buy","bought","bought","tickets"),("take","took","taken","the earlier train"),("teach","taught","taught","the lesson"),("make","made","made","a chart"),("see","saw","seen","the doctor"),("give","gave","given","a short speech"),("send","sent","sent","the message"),("finish","finished","finished","the work"),("complete","completed","completed","the form"),("speak","spoke","spoken","on the stage"),("drink","drank","drunk","water")]

def verb_advance_candidates():
    cands = []; rng = random.Random(2304); counters = {}
    def nidx(k):
        v = counters.get(k, 0); counters[k] = v + 1; return v
    def emit_phrasal(part):
        idx = nidx("phrasal"); phrase, meaning, sent = PHRASAL[idx % len(PHRASAL)]
        wrong = _pick(rng, [m for _, m, _ in PHRASAL], exclude=[meaning])
        add_eng(cands, "verb-advance", part, f'In the sentence "{sent}", what does the phrasal verb "{phrase}" mean?', meaning, wrong, f'In context, "{phrase}" means {meaning}.', "phrasal", {"kind":"phrasal","phrase":phrase,"answer":meaning,"sent":sent}, rng=rng)
    subj_specs = [(s, p) for s in ["I","he","she","the manager","the teacher"] for p in SUBJ_PREDS]
    random.Random(99).shuffle(subj_specs)
    def emit_subj(part):
        i = nidx("subj"); s, p = subj_specs[i % len(subj_specs)]
        frame = i % 3
        if frame == 0: sent = f"If {s} ___ {p}, things would be different."
        elif frame == 1: sent = f"I wish {s} ___ {p}."
        else: sent = f"If {s} ___ {p}, the result would change."
        add_eng(cands, "verb-advance", part, f'Choose the formal subjunctive form for an unreal condition: "{sent}"', "were", ["was","is","are"], f'For an unreal subjunctive condition, use were: "{sent.replace("___","were")}"', "subjunctive", {"kind":"subjunctive","answer":"were","subject":s,"predicate":p,"sent":sent}, rng=rng)
    def emit_emph(part):
        i = nidx("emph"); sent = EMPHATIC[i % len(EMPHATIC)]
        add_eng(cands, "verb-advance", part, f'Choose the emphatic auxiliary: "{sent}"', "did", ["does","do","done"], f'Past emphasis in "{sent}" uses did.', "emphatic", {"kind":"emphatic","answer":"did","sent":sent}, rng=rng)
    def emit_modal(part):
        i = nidx("modal"); base, past, part_w, obj = MODAL_VERBS[(i * 3) % len(MODAL_VERBS)]
        modal = ["should","must","could","should"][i % 4]
        pass_subj = NAMES[(i * 11) % len(NAMES)]
        ans = f"{modal} have {part_w}"
        sent = f"{pass_subj} missed the chance yesterday. Choose the correct perfect form with {modal}: {pass_subj} ___ {obj}."
        wrong = [f"{modal} {base}", f"{modal} have {base}", f"{modal} has {part_w}"]
        add_eng(cands, "verb-advance", part, sent, ans, wrong, f'With {modal}, the past perfect meaning needs {ans}.', "modal_perfect", {"kind":"modal_perfect","sent":sent,"answer":ans,"modal":modal,"verb":base}, rng=rng)
    def emit_inversion_part(part):
        i = nidx("inv_part")
        trig, conj = [("Hardly","when"),("No sooner","than"),("Scarcely","when")][i % 3]
        base, past, part_w, obj = INV_PART_VERBS[(i * 2) % len(INV_PART_VERBS)]
        subj = ["she","he","we","they","I"][(i * 2) % 5]
        sent = f"{trig} had {subj} {part_w} {obj} {conj} the phone rang."
        qsent = f"{'___'} had {subj} {part_w} {obj} {conj} the phone rang."
        wrong = _pick(rng, ["Usually","Often","Always"], exclude=[])
        add_eng(cands, "verb-advance", part, f'Choose the correct inversion opening: "{qsent}"', trig, wrong, f'The correlative opening needed here is {trig}: "{sent}"', "inversion", {"kind":"inversion","answer":trig,"trigger":trig,"verb":base,"sent":qsent}, rng=rng)
    def emit_inversion_hand(part):
        i = nidx("inv_hand"); sent, ans, wrong, extra = INV_HAND[i % len(INV_HAND)]
        params = {"kind":"inversion","answer":ans,"sent":sent}; params.update(extra)
        add_eng(cands, "verb-advance", part, f'Choose the correct word to complete the inverted sentence: "{sent}"', ans, wrong, f'The inverted opening/completion needed is {ans}.', "inversion_hand", params, rng=rng)
    for _ in range(10): emit_phrasal(1)
    for _ in range(5): emit_subj(1)
    for _ in range(5): emit_emph(1)
    for _ in range(8): emit_phrasal(2)
    for _ in range(8): emit_modal(2)
    for _ in range(4): emit_inversion_part(2)
    for _ in range(3): emit_inversion_hand(2)
    for _ in range(4): emit_subj(2)
    for _ in range(3): emit_emph(2)
    for _ in range(6): emit_phrasal(3)
    for _ in range(10): emit_modal(3)
    for _ in range(8): emit_inversion_part(3)
    for _ in range(4): emit_inversion_hand(3)
    for _ in range(6): emit_subj(3)
    for _ in range(6): emit_emph(3)
    return cands

# ---------------- Subject-verb agreement ----------------
SVA_SG_OF = [("box","chocolates"),("bag","marbles"),("bunch","keys"),("bouquet","roses"),("packet","biscuits"),("basket","apples"),("bundle","sticks"),("shelf","books"),("row","chairs"),("list","names")]
SVA_PL_OF = [("boxes","chocolate"),("bottles","milk"),("bags","rice"),("jars","jam"),("loaves","bread"),("sacks","flour"),("baskets","fruit"),("bundles","grass"),("packets","tea"),("cans","food")]
EITHER_PAIRS = [("teacher","students"),("doctor","nurses"),("farmer","workers"),("singer","musicians"),("driver","passengers"),("author","readers"),("coach","players"),("guard","prisoners")]
COLLECTIVE_SENTS = [("committee","The committee ___ submitted its report to the director.","has"),("team","The team ___ celebrated its victory together.","has"),("audience","The audience ___ silent during the speech.","was"),("family","The family ___ preparing for its journey.","is"),("government","The government ___ announced its new policy.","has"),("class","The class ___ completed its project.","has")]
def _be_wrong(ans): return [x for x in ["is","are","was","were"] if x != ans]
def _has_wrong(ans): return [x for x in ["has","have","had","having"] if x != ans][:3]

def sva_candidates():
    cands = []; rng = random.Random(2305); counters = {}
    def nidx(k):
        v = counters.get(k, 0); counters[k] = v + 1; return v
    def emit_sva(part, number, mode, setting=""):
        i = nidx("sva_" + number); head, pp = (SVA_SG_OF[i % 10], SVA_PL_OF[i % 10])[number == "plural"]
        head_phrase = f"The {head} of {pp}"
        if mode == "present_be":
            loc = setting if setting else "on the table"; ans = "is" if number == "singular" else "are"; sent = f"{head_phrase} ___ {loc} now."; wrong = _be_wrong(ans)
        elif mode == "past_be":
            loc = setting if setting else "on the table"; ans = "was" if number == "singular" else "were"; sent = f"{head_phrase} ___ {loc} yesterday."; wrong = _be_wrong(ans)
        else:
            tail = setting if setting else "before the guests"; ans = "has" if number == "singular" else "have"; sent = f"{head_phrase} ___ arrived {tail}."; wrong = _has_wrong(ans)
        add_eng(cands, "subject-and-verb-agreement", part, f'Fill the blank following the head noun: "{sent}"', ans, wrong, f'The head noun "{head}" is {number}, so the verb is {ans}.', "sva", {"kind":"sva","head":head,"head_number":number,"verb_answer":ans,"pp_noun":pp,"sent":sent}, rng=rng)
    def emit_special(part, cls):
        i = nidx("sp_" + cls); ans = ""; sent = ""; head = ""; prox_noun = ""; prox_num = "singular"; wrong = []
        if cls == "each":
            noun = ["student","teacher","player","worker","child","farmer","singer","writer"][i % 8]; head = noun; prox_noun = noun
            if i % 2 == 0: sent = f"Each {noun} ___ present today."; ans = "is"; wrong = _be_wrong(ans)
            else: sent = f"Each {noun} ___ completed the assigned task."; ans = "has"; wrong = _has_wrong(ans)
        elif cls == "everyone":
            head = "everyone"; prox_noun = "everyone"
            be_tails = ["happy with the result today","present in the hall today","ready for the meeting today"]
            has_tails = ["completed the form before noon","submitted the application on time","finished the register today"]
            if i % 2 == 0: sent = f"Everyone ___ {be_tails[(i // 2) % 3]}."; ans = "is"; wrong = _be_wrong(ans)
            else: sent = f"Everyone ___ {has_tails[(i // 2) % 3]}."; ans = "has"; wrong = _has_wrong(ans)
        elif cls == "nobody":
            head = "nobody"; prox_noun = "nobody"
            be_tails = ["in the hall today","outside the office today","present in the classroom today"]
            has_tails = ["called the office yet","submitted the application yet","answered the letter yet"]
            if i % 2 == 0: sent = f"Nobody ___ {be_tails[(i // 2) % 3]}."; ans = "is"; wrong = _be_wrong(ans)
            else: sent = f"Nobody ___ {has_tails[(i // 2) % 3]}."; ans = "has"; wrong = _has_wrong(ans)
        elif cls == "news":
            head = "news"; prox_noun = "news"
            if i % 2 == 0: sent = "The news ___ very important today."; ans = "is"; wrong = _be_wrong(ans)
            else: sent = "The news ___ surprised everyone in town."; ans = "has"; wrong = _has_wrong(ans)
        elif cls == "many_a":
            noun = ["student","soldier","teacher","player","farmer","worker"][i % 6]; head = noun; prox_noun = noun
            if i % 2 == 0: sent = f"Many a {noun} ___ failed to pass the test."; ans = "has"; wrong = _has_wrong(ans)
            else: sent = f"Many a {noun} ___ present in the morning assembly."; ans = "is"; wrong = _be_wrong(ans)
        elif cls == "one_of":
            noun = ["students","teachers","books","players","workers","villages"][i % 6]; head = "one"; prox_noun = noun; prox_num = "plural"
            if i % 2 == 0: sent = f"One of the {noun} ___ absent today."; ans = "is"; wrong = _be_wrong(ans)
            else: sent = f"One of the {noun} ___ submitted the form."; ans = "has"; wrong = _has_wrong(ans)
        elif cls == "collective":
            head, sent, ans = COLLECTIVE_SENTS[i % len(COLLECTIVE_SENTS)]; prox_noun = head
            prox_num = "singular"; wrong = _be_wrong(ans) if ans in ("is","are","was","were") else _has_wrong(ans)
        elif cls in ("either_or","neither_nor"):
            sg, pl = EITHER_PAIRS[(i + (3 if cls == "neither_nor" else 0)) % len(EITHER_PAIRS)]
            # proximity noun is second noun
            if i % 2 == 0: first, second = sg, pl; prox_noun = pl; prox_num = "plural"; ans = "are"
            else: first, second = pl, sg; prox_noun = sg; prox_num = "singular"; ans = "is"
            head = second
            tails = ["present today","absent today","ready now","waiting outside"]
            tail = tails[i % 4]
            if cls == "either_or": sent = f"Either the {first} or the {second} ___ {tail}."
            else: sent = f"Neither the {first} nor the {second} ___ {tail}."
            wrong = _be_wrong(ans)
        else: return
        subj_class = cls
        add_eng(cands, "subject-and-verb-agreement", part, f'Choose the verb that agrees with the subject rule: "{sent}"', ans, wrong, f'For {subj_class} with proximity/head "{prox_noun}", the agreeing verb is {ans}.', "sva_special", {"kind":"sva_special","subject_class":subj_class,"answer":ans,"head":head,"proximity_noun":prox_noun,"proximity_number":prox_num,"verb_answer":ans,"sent":sent}, rng=rng)
    for _ in range(10): emit_sva(1, "singular", "present_be")
    for _ in range(10): emit_sva(1, "plural", "present_be")
    for _ in range(4): emit_sva(2, "singular", "past_be")
    for _ in range(4): emit_sva(2, "plural", "past_be")
    for _ in range(4): emit_sva(2, "singular", "has")
    for _ in range(3): emit_sva(2, "plural", "has")
    for cls, n in [("each",3),("everyone",3),("nobody",3),("many_a",2),("news",2),("one_of",2)]:
        for _ in range(n): emit_special(2, cls)
    for _ in range(8): emit_special(3, "either_or")
    for _ in range(8): emit_special(3, "neither_nor")
    for _ in range(6): emit_special(3, "collective")
    for _ in range(3): emit_special(3, "one_of")
    locs = ["on the shelf in the storeroom","beside the window at home","in the corner of the hall","near the entrance gate","on the desk in the office"]
    tails = ["before sunset","before the meeting","after a long journey","before the shops closed","at dawn"]
    for i in range(15):
        number = "singular" if i % 2 == 0 else "plural"
        mode = ["past_be","has","present_be"][i % 3]
        emit_sva(3, number, mode, (tails if mode == "has" else locs)[i % 5])
    return cands

# ---------------- Tense ----------------
TENSES_ALL = ["simple_present","present_continuous","present_perfect","present_perfect_continuous","simple_past","past_continuous","past_perfect","past_perfect_continuous","simple_future","future_continuous","future_perfect","future_perfect_continuous"]
PC_BASES = ["read","write","teach","study","work","sing","cook","wait","walk","drive","paint","build","speak","swim"]
CONT_BASES = ["go","write","read","eat","drink","speak","teach","buy","bring","take","come","run","sing","swim","begin","drive","grow","throw","wear","give","see","make","watch","play","study","carry","cook","walk","paint","build","work","wait"]

def _tense_vp(v, tense, plural):
    base, past, part, ing, third, obj = v
    if tense == "simple_present": return base if plural else third
    if tense == "present_continuous": return ("are " if plural else "is ") + ing
    if tense == "present_perfect": return ("have " if plural else "has ") + part
    if tense == "present_perfect_continuous": return ("have been " if plural else "has been ") + ing
    if tense == "simple_past": return past
    if tense == "past_continuous": return ("were " if plural else "was ") + ing
    if tense == "past_perfect": return "had " + part
    if tense == "past_perfect_continuous": return "had been " + ing
    if tense == "simple_future": return "will " + base
    if tense == "future_continuous": return "will be " + ing
    if tense == "future_perfect": return "will have " + part
    return "will have been " + ing

def _tense_sent(tense, subj, obj, variant):
    s = subj; ls = _low(subj)
    if tense == "simple_present": return f"{s} ___ {obj} every day." if variant == 0 else f"Generally, {ls} ___ {obj} in the morning."
    if tense == "present_continuous": return f"Look! {s} ___ {obj} now." if variant == 0 else f"{s} ___ {obj} at the moment."
    if tense == "present_perfect": return f"{s} ___ {obj} already."
    if tense == "present_perfect_continuous": return f"{s} ___ since morning without a break." if variant == 0 else f"{s} ___ for two hours and still working."
    if tense == "simple_past": return f"{s} ___ {obj} yesterday." if variant == 0 else f"{s} ___ {obj} two days ago."
    if tense == "past_continuous": return f"{s} ___ {obj} when the phone rang." if variant == 0 else f"At this time yesterday, {ls} ___ {obj}."
    if tense == "past_perfect": return f"{s} ___ {obj} before the guests arrived." if variant == 0 else f"{s} ___ {obj} before the train left."
    if tense == "past_perfect_continuous":
        if variant == 1: return f"{s} ___ for an hour before the guests arrived."
        if variant == 2: return f"{s} ___ since dawn before stopping for a rest."
        return f"{s} ___ for two hours before the bell rang."
    if tense == "simple_future": return f"{s} ___ {obj} tomorrow morning." if variant == 0 else f"{s} ___ {obj} next week."
    if tense == "future_continuous": return f"At this time tomorrow, {ls} ___ {obj}."
    if tense == "future_perfect": return f"By next week, {ls} ___ {obj}." if variant == 0 else f"By 2030, {ls} ___ {obj}."
    return f"By next year, {ls} ___ for five years." if variant == 0 else f"By 2030, {ls} ___ for ten years."

def tense_candidates():
    cands = []; rng = random.Random(2306); counters = {}
    sg_subj = ["She","He","Meena","Ravi","The teacher","My sister","The farmer","A nurse"]
    pl_subj = ["They","We","The students","My friends","The workers","The children","The teachers"]
    pc_verbs = [VERB_BY_BASE[b] for b in PC_BASES]
    cont_verbs = [VERB_BY_BASE[b] for b in CONT_BASES]
    def emit(part, tense):
        idx = counters.get(tense, 0); counters[tense] = idx + 1
        plural = (idx % 3 == 2)
        subj = (pl_subj if plural else sg_subj)[(idx * 2) % (len(pl_subj) if plural else len(sg_subj))]
        if tense in ("present_perfect_continuous","past_perfect_continuous","future_perfect_continuous"):
            v = pc_verbs[(idx * 3) % len(pc_verbs)]
        elif tense in ("present_continuous","past_continuous","future_continuous"):
            v = cont_verbs[(idx * 4) % len(cont_verbs)]
        else:
            v = VERB_BANK[(idx * 5) % 31]
        ans = _tense_vp(v, tense, plural)
        sent = _tense_sent(tense, subj, v[5], idx % 3)
        others = [t for t in TENSES_ALL if t != tense]
        wrong = []
        for k in range(len(others) * 2):
            t2 = others[(idx + k * 4) % len(others)]; vp = _tense_vp(v, t2, plural)
            if vp != ans and vp not in wrong: wrong.append(vp)
            if len(wrong) == 3: break
        while len(wrong) < 3: wrong.append(_pick(rng, _form_pool(v), exclude=[ans] + wrong, n=1)[0])
        frame = ["Fill the blank with the correct tense form: ", "Choose the correct tense form to complete the sentence: ", "Advanced tense choice: "][part - 1]
        add_eng(cands, "tense", part, f'{frame}"{sent}"', ans, wrong[:3], f'For the cue in "{sent}", the correct tense form is {ans}.', "tense_blank", {"kind":"tense_blank","verb":v[0],"tense":tense,"answer":ans,"subject_number":"plural" if plural else "singular","sent":sent}, rng=rng)
    for tense, n in [("simple_present",5),("simple_past",5),("present_continuous",5),("simple_future",5)]:
        for _ in range(n): emit(1, tense)
    for tense, n in [("present_perfect",6),("present_perfect_continuous",6),("past_continuous",6),("past_perfect",6),("simple_past",3),("present_continuous",3)]:
        for _ in range(n): emit(2, tense)
    for tense, n in [("future_perfect",8),("future_perfect_continuous",8),("present_perfect_continuous",6),("past_perfect_continuous",6),("past_perfect",4),("future_continuous",4),("simple_future",4)]:
        for _ in range(n): emit(3, tense)
    return cands

# ---------------- Voice ----------------
VOICE_VERBS = [
    ("write","wrote","written","writing","writes","a letter","letters"),("eat","ate","eaten","eating","eats","lunch","meals"),("build","built","built","building","builds","a bridge","bridges"),
    ("teach","taught","taught","teaching","teaches","a lesson","lessons"),("buy","bought","bought","buying","buys","a ticket","tickets"),("give","gave","given","giving","gives","a gift","gifts"),
    ("take","took","taken","taking","takes","a photo","photographs"),("make","made","made","making","makes","a chart","charts"),("paint","painted","painted","painting","paints","a wall","walls"),
    ("draw","drew","drawn","drawing","draws","a map","maps"),("choose","chose","chosen","choosing","chooses","a story","stories"),("break","broke","broken","breaking","breaks","a cup","cups"),
    ("drive","drove","driven","driving","drives","a car","cars"),("throw","threw","thrown","throwing","throws","a ball","balls"),("wear","wore","worn","wearing","wears","a uniform","uniforms"),
    ("forget","forgot","forgotten","forgetting","forgets","a name","names"),("hide","hid","hidden","hiding","hides","a key","keys"),("send","sent","sent","sending","sends","a parcel","parcels"),
    ("keep","kept","kept","keeping","keeps","a diary","diaries"),("leave","left","left","leaving","leaves","a message","messages"),("cook","cooked","cooked","cooking","cooks","dinner","meals"),
    ("wash","washed","washed","washing","washes","a car","cars"),("clean","cleaned","cleaned","cleaning","cleans","a room","rooms"),("open","opened","opened","opening","opens","a shop","shops"),
    ("close","closed","closed","closing","closes","a gate","gates"),("read","read","read","reading","reads","a book","books"),("sing","sang","sung","singing","sings","a song","songs"),
]
VOICE_TENSES = ["simple_present","simple_past","present_continuous","past_continuous","present_perfect","past_perfect","modal"]
def _passive_vp(v, tense, plural, modal="can"):
    base, past, part, ing, third, osg, opl = v
    if tense == "simple_present": return ("are " if plural else "is ") + part
    if tense == "simple_past": return ("were " if plural else "was ") + part
    if tense == "present_continuous": return ("are being " if plural else "is being ") + part
    if tense == "past_continuous": return ("were being " if plural else "was being ") + part
    if tense == "present_perfect": return ("have been " if plural else "has been ") + part
    if tense == "past_perfect": return "had been " + part
    return f"{modal} be {part}"
def _active_vp(v, tense, modal="can"):
    base, past, part, ing, third, osg, opl = v
    return {"simple_present":third,"simple_past":past,"present_continuous":"is " + ing,"past_continuous":"was " + ing,"present_perfect":"has " + part,"past_perfect":"had " + part,"modal":f"{modal} {base}"}[tense]

def voice_candidates():
    cands = []; rng = random.Random(2307); counters = {}
    agents = NAMES[:12] + ["the teacher","the farmer","the nurse","the mason"]
    modals = ["can","must","should","will","may"]
    def emit(part, tense):
        idx = counters.get(tense, 0); counters[tense] = idx + 1
        j = idx + VOICE_TENSES.index(tense) * 6
        v = VOICE_VERBS[(j * 5) % len(VOICE_VERBS)]
        agent = agents[(j * 3) % len(agents)]
        plural = (j % 4 == 3)
        modal = modals[j % len(modals)] if tense == "modal" else "can"
        obj = v[6] if plural else v[5]
        active = _active_vp(v, tense, modal)
        ans = _passive_vp(v, tense, plural, modal)
        active_sent = f"{_cap(agent)} {active} {obj}."
        passive_sent = f"{_cap(obj)} ___ by {agent}."
        pool = []
        for t in VOICE_TENSES:
            pool.append(_passive_vp(v, t, plural, modal))
            if t != "modal": pool.append(_passive_vp(v, t, not plural, modal))
        pool.append(active)
        wrong = _pick(rng, pool, exclude=[ans])
        while len(set(wrong)) < 3: wrong.append(_pick(rng, pool + [v[2], v[3]], exclude=[ans] + wrong, n=1)[0])
        q = f'Active sentence: "{active_sent}" Choose the correct passive form: "{passive_sent}"'
        params = {"kind":"passive","tense":tense,"active_verb_base":v[0],"answer":ans,"passive_subject_number":"plural" if plural else "singular","active_sent":active_sent}
        if tense == "modal": params["modal"] = modal
        add_eng(cands, "voice", part, q, ans, wrong[:3], f'The active "{active_sent}" becomes passive with {ans}.', "passive", params, rng=rng)
    for tense, n in [("simple_present",10),("simple_past",10)]:
        for _ in range(n): emit(1, tense)
    for tense, n in [("present_continuous",10),("past_continuous",10),("present_perfect",10)]:
        for _ in range(n): emit(2, tense)
    for tense, n in [("past_perfect",10),("modal",20),("present_perfect",10)]:
        for _ in range(n): emit(3, tense)
    return cands

# ---------------- Adverb ----------------
ADV_TYPE_BANK = {
    "manner": [("quickly","She finished the sums quickly."),("slowly","The old man walked slowly across the bridge."),("carefully","He handled the glass carefully."),("bravely","The firefighter worked bravely during the flood."),("silently","Students entered the hall silently."),("loudly","The crowd cheered loudly at the winning shot."),("neatly","She wrote the answers neatly in her notebook."),("gently","The mother spoke gently to the frightened child.")],
    "place": [("here","Keep your bags here near the gate."),("there","They left the books there on the shelf."),("inside","Rain forced the children inside."),("outside","The workers waited outside the factory."),("upstairs","The director's office is upstairs."),("downstairs","The canteen is downstairs near the stairs."),("everywhere","Flood water spread everywhere in the lane."),("abroad","He works abroad in Canada now.")],
    "time": [("yesterday","The match ended yesterday evening."),("tomorrow","We shall leave tomorrow at dawn."),("today","The assembly will be held today."),("tonight","The film starts tonight at nine."),("now","Please switch off the lights now."),("soon","The train will arrive soon."),("then","We then moved to the garden."),("early","She arrived early for the examination.")],
    "frequency": [("always","He always carries an umbrella."),("never","She never tells a lie."),("usually","Buses usually arrive on time."),("often","They often visit the museum on Sundays."),("sometimes","Sometimes the road gets flooded in July."),("rarely","He rarely drinks tea."),("seldom","Seldom does she complain about work."),("frequently","Workers frequently use the stairs.")],
    "degree": [("very","The box is very heavy."),("extremely","The exercise is extremely difficult."),("quite","The room is quite large."),("rather","The road is rather narrow."),("almost","The jar is almost empty."),("too","The bag is too heavy to lift."),("so","He was so tired that he slept early."),("really","The film was really interesting.")],
}
ADV_FORM_BANK = [
    ("quick","quickly","quickness","She answered the question ___."),("slow","slowly","slowness","He drove the car ___ along the narrow lane."),("careful","carefully","carefulness","The nurse handled the medicine tray ___."),
    ("brave","bravely","bravery","Soldiers fought ___ during the attack."),("silent","silently","silence","Children tiptoed ___ past the bedroom door."),("loud","loudly","loudness","Workers shouted ___ to be heard above the noise."),
    ("neat","neatly","neatness","She copied the notes ___ in the register."),("gentle","gently","gentleness","The mother rocked the baby ___."),("eager","eagerly","eagerness","Students rushed ___ to see the science exhibition."),
    ("happy","happily","happiness","Children sang ___ around the campfire."),("beautiful","beautifully","beauty","The dancer performed ___ in the hall."),("rapid","rapidly","rapidity","The river flowed ___ after heavy rain."),
    ("nervous","nervously","nervousness","The speaker spoke ___ before the crowd."),("calm","calmly","calmness","The pilot landed the plane ___ during the storm."),("serious","seriously","seriousness","The doctor listened ___ to the complaint."),
    ("angry","angrily","anger","He walked ___ out of the office."),("polite","politely","politeness","The clerk greeted the visitors ___."),("proud","proudly","pride","The team marched ___ after winning the trophy."),
    ("quick","quickly","quickness","Ravi packed his bag ___ before leaving."),("slow","slowly","slowness","The tortoise moved ___ across the garden path."),("careful","carefully","carefulness","She wrapped the fragile vase ___ in paper."),
    ("neat","neatly","neatness","The worker stacked the files ___ on the shelf."),("silent","silently","silence","The night guard walked ___ through the dark corridor."),("loud","loudly","loudness","The sirens wailed ___ near the hospital."),
    ("gentle","gently","gentleness","Rain fell ___ on the tin roof."),("happy","happily","happiness","The grandmother smiled ___ at the newborn baby."),("eager","eagerly","eagerness","Fans waited ___ for the match to begin."),
    ("nervous","nervously","nervousness","The deer stood ___ near the stream."),("calm","calmly","calmness","The judge heard the case ___ despite the noise."),("beautiful","beautifully","beauty","The singer rendered the bhajan ___ at dawn."),
]
ADV_DEGREE_BANK = [
    ("quickly","more quickly","most quickly","quick","She ran ___ than her younger sister.","She ran ___ of all the athletes in the race."),
    ("slowly","more slowly","most slowly","slow","He walked ___ than his grandfather.","He walked ___ of all the visitors in the corridor."),
    ("carefully","more carefully","most carefully","careful","She carried the tray ___ than the new worker.","She carried the tray ___ of all the nurses in the ward."),
    ("bravely","more bravely","most bravely","brave","The firefighter worked ___ than the new recruit during the flood.","The firefighter worked ___ of all the firefighters in the rescue."),
    ("loudly","more loudly","most loudly","loud","The crowd cheered ___ than the visiting fans.","The crowd cheered ___ of all the crowds in the stadium."),
    ("neatly","more neatly","most neatly","neat","She wrote the report ___ than her assistant.","She wrote the report ___ of all the clerks in the office."),
    ("gently","more gently","most gently","gentle","The mother touched the injured bird ___ than the volunteer.","The mother touched the injured bird ___ of all the volunteers."),
    ("eagerly","more eagerly","most eagerly","eager","Students rushed ___ than the visitors to the exhibition.","Students rushed ___ of all the groups to the exhibition."),
    ("politely","more politely","most politely","polite","The clerk greeted the guests ___ than the new assistant.","The clerk greeted the guests ___ of all the staff in the office."),
    ("fast","faster","fastest","fast","He ran ___ than his friend in the sprint.","He ran ___ of all the sprinters in the district."),
]

def adverb_candidates():
    cands = []; rng = random.Random(2308); counters = {k: 0 for k in ADV_TYPE_BANK}
    def emit_type(part, typ):
        idx = counters[typ]; counters[typ] += 1
        w, sent = ADV_TYPE_BANK[typ][idx % len(ADV_TYPE_BANK[typ])]
        if part == 1: q = f'The word "{w}" in "{sent}" is an adverb of which type?'
        elif part == 2: q = f'In this sentence, "{sent}" the adverb "{w}" shows what?'
        else: q = f'Advanced classification: in "{sent}", "{w}" is an adverb of which kind?'
        wrong = _pick(rng, list(ADV_TYPE_BANK), exclude=[typ])
        add_eng(cands, "adverb", part, q, typ, wrong, f'"{w}" in "{sent}" is an adverb of {typ}.', "adv_type", {"kind":"adv_type","word":w,"answer":typ,"sent":sent}, rng=rng)
    def emit_form(part, idx):
        adj, adv, noun, sent = ADV_FORM_BANK[idx]
        comp_wrong = ("more " + adj) if adj in ("beautiful","silent","serious","nervous","careful","eager","gentle","rapid","polite","angry") else _comp_adj(adj)
        add_eng(cands, "adverb", part, f'Fill the blank with the correct adverb form: "{sent}"', adv, [adj, comp_wrong, noun], f'After an action verb, the adverb form {adv} is needed, not the adjective {adj}.', "adv_form", {"kind":"adv_form","sent":sent,"answer":adv,"adjective":adj}, rng=rng)
    def emit_degree(part, idx, degree):
        w, comp, sup, adj, cs, ss = ADV_DEGREE_BANK[idx]
        if degree == "comparative":
            ans = comp; sent = cs; wrong = [sup, w, adj] if w != "fast" else [sup, w, "more fast"]
        else:
            ans = sup; sent = ss; wrong = [comp, w, "most " + adj] if w != "fast" else [comp, w, "more fast"]
        wrong = [x for x in dict.fromkeys(wrong) if x != ans][:3]
        add_eng(cands, "adverb", part, f'Fill the blank with the correct degree of the adverb: "{sent}"', ans, wrong, f'The sentence comparison needs the {degree} form {ans}.', "adv_degree", {"kind":"adv_degree","answer":ans,"word":w,"degree":degree,"sent":sent}, rng=rng)
    types = list(ADV_TYPE_BANK)
    for typ in types:
        for _ in range(4): emit_type(1, typ)
    for typ in types:
        for _ in range(2): emit_type(2, typ)
    for i in range(20): emit_form(2, i)
    for typ in types:
        for _ in range(2): emit_type(3, typ)
    for i in range(20, 30): emit_form(3, i)
    for i in range(10): emit_degree(3, i, "comparative")
    for i in range(10): emit_degree(3, i, "superlative")
    return cands

def grammar2_candidates():
    return (adjective_candidates() + article_candidates() + verb_basics_candidates() + verb_advance_candidates()
            + sva_candidates() + tense_candidates() + voice_candidates() + adverb_candidates())
