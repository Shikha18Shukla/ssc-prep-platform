"""SSC Vocabulary generator (original practice, deterministic).

90 items: Part1 20 / Part2 30 / Part3 40 (sections ssc_english_vocabulary_part_N).
Families: synonym, antonym, one-word, idiom, spelling, confused words, contextual.
All target words/answers are unique across the set. Source string follows the
established English convention and claims no official/PYQ provenance.
"""
from __future__ import annotations

import random

from adv_completion_common import NAMES
from eng_completion_common import add_eng

# (target, sentence using target, answer, distractors)
SYNONYMS = [
    ("abandon", "The crew decided to abandon the sinking ship and board the boats.", "leave", ["retain", "keep", "hold"]),
    ("abundant", "Rainfall was abundant this year, so the fields stayed green.", "plentiful", ["scarce", "meagre", "rare"]),
    ("accumulate", "Dust began to accumulate on the unused shelves.", "gather", ["disperse", "scatter", "waste"]),
    ("adequate", "We have adequate funds for the school trip.", "sufficient", ["insufficient", "scant", "meagre"]),
    ("admire", "Visitors admire the old temple for its fine carvings.", "praise", ["criticise", "ignore", "dislike"]),
    ("alert", "Stay alert while crossing the busy road.", "watchful", ["careless", "unaware", "dull"]),
    ("apologise", "He did not apologise for the delay in delivering the parcel.", "express regret", ["justify", "deny", "defend"]),
    ("astonish", "The magician's trick astonished the children.", "amaze", ["bore", "calm", "tire"]),
    ("brief", "Give a brief account of the incident in two lines.", "short", ["long", "lengthy", "detailed"]),
    ("brave", "The brave soldier rescued the child from the river.", "courageous", ["cowardly", "timid", "fearful"]),
    ("cancel", "The school cancelled the picnic because of heavy rain.", "call off", ["conduct", "arrange", "confirm"]),
    ("conceal", "He tried to conceal his anger with a polite smile.", "hide", ["reveal", "show", "expose"]),
    ("deceive", "Do not deceive your friends with false promises.", "mislead", ["guide", "inform", "support"]),
    ("demolish", "Workers will demolish the unsafe building next week.", "pull down", ["build", "repair", "renovate"]),
    ("eager", "She is eager to learn swimming this summer.", "keen", ["reluctant", "unwilling", "indifferent"]),
    ("essential", "Clean drinking water is essential for all living beings.", "necessary", ["optional", "extra", "trivial"]),
    ("fade", "The colours of the curtain began to fade in strong sunlight.", "become pale", ["brighten", "deepen", "strengthen"]),
    ("frank", "Please give me a frank opinion about my essay.", "candid", ["evasive", "deceptive", "secretive"]),
    ("generous", "The generous donor paid for the new library books.", "giving", ["stingy", "miserly", "selfish"]),
    ("hinder", "Heavy rain may hinder the rescue work in the village.", "obstruct", ["help", "assist", "speed"]),
]

# (target, sentence using target, answer, distractors that are synonyms of target)
ANTONYMS = [
    ("ancient", "The ancient fort still stands on the hill.", "modern", ["old", "antique", "aged"]),
    ("begin", "Classes begin at nine every morning.", "end", ["start", "commence", "open"]),
    ("transparent", "The glass window is transparent, so we can see through it.", "opaque", ["clear", "lucid", "delicate"]),
    ("permanent", "He found a permanent job in the bank after years of temporary work.", "temporary", ["lasting", "enduring", "fixed"]),
    ("victory", "Our team won a clear victory in the final match.", "defeat", ["success", "triumph", "conquest"]),
    ("accept", "The bank will accept your application for the loan.", "reject", ["receive", "agree to", "take"]),
    ("attract", "A magnet can attract iron filings towards itself.", "repel", ["draw", "allure", "tempt"]),
    ("expand", "The company plans to expand its factory next year.", "shrink", ["enlarge", "extend", "widen"]),
    ("import", "India will import crude oil from other countries.", "export", ["bring in", "purchase", "introduce"]),
    ("include", "The ticket price will include food and travel.", "exclude", ["contain", "comprise", "involve"]),
    ("initial", "The initial steps of the project were completed in January.", "final", ["first", "opening", "early"]),
    ("scarce", "Water is scarce in the desert during summer.", "abundant", ["rare", "meagre", "insufficient"]),
    ("shallow", "Children should not swim in the shallow end of the pool.", "deep", ["superficial", "slight", "surface"]),
    ("visible", "The stars are visible on a clear night.", "hidden", ["noticeable", "apparent", "clear"]),
    ("absent", "Ravi was absent from school today due to fever.", "present", ["missing", "away", "gone"]),
]

# (definition, answer, distractors)
ONEWORD = [
    ("a place where birds are kept", "aviary", ["apiary", "aquarium", "stable"]),
    ("a place where bees are kept", "apiary", ["aviary", "aquarium", "kennel"]),
    ("a written account of one's own life", "autobiography", ["biography", "bibliography", "manuscript"]),
    ("a person who does not believe in God", "atheist", ["theist", "pilgrim", "devotee"]),
    ("fear of closed spaces", "claustrophobia", ["acrophobia", "hydrophobia", "insomnia"]),
    ("a person who speaks many languages", "polyglot", ["interpreter", "narrator", "orator"]),
    ("a group of lions", "pride", ["herd", "flock", "pack"]),
    ("the action of speaking to oneself alone on stage", "soliloquy", ["dialogue", "aside", "prologue"]),
    ("a disease that spreads quickly among many people in an area", "epidemic", ["endemic", "chronic", "acute"]),
    ("government by officials", "bureaucracy", ["democracy", "monarchy", "aristocracy"]),
    ("a list of books used in research on a subject", "bibliography", ["biography", "directory", "glossary"]),
    ("able to use both hands equally well", "ambidextrous", ["ambivalent", "ambiguous", "amphibious"]),
    ("a speech delivered without preparation", "extempore", ["oration", "lecture", "recitation"]),
    ("a person who travels on foot", "pedestrian", ["passenger", "cyclist", "motorist"]),
    ("a garden where plants are grown and studied", "botanical garden", ["orchard", "vineyard", "kitchen garden"]),
]

# (phrase, sentence, meaning, distractors)
IDIOMS = [
    ("break the ice", "He told a funny story to break the ice at the party.", "make people relax and start talking", ["end the party", "introduce a guest", "serve drinks"]),
    ("bite the bullet", "She decided to bite the bullet and face the difficult interview.", "endure something difficult bravely", ["avoid the problem", "speak very loudly", "eat very quickly"]),
    ("once in a blue moon", "We eat out only once in a blue moon.", "very rarely", ["very often", "regularly every week", "almost daily"]),
    ("spill the beans", "Who spilled the beans about the surprise test tomorrow?", "reveal a secret", ["drop the food", "cook the beans", "waste money"]),
    ("under the weather", "He stayed at home today because he was under the weather.", "feeling ill", ["standing outdoors", "feeling angry", "travelling far"]),
    ("hit the books", "The examinations are near, so it is time to hit the books.", "begin studying seriously", ["buy new books", "read novels", "visit the library"]),
    ("a piece of cake", "The spelling test was a piece of cake for her.", "something very easy", ["a sweet dish", "a small slice", "a delicious cake"]),
    ("cost an arm and a leg", "A new car costs an arm and a leg in this city.", "be very expensive", ["be very cheap", "hurt oneself", "take a long journey"]),
    ("through thick and thin", "Friends stay together through thick and thin.", "in good times and bad times", ["only sometimes", "in secret", "all alone"]),
    ("a blessing in disguise", "Losing that job was a blessing in disguise because he found a better one.", "something good that first seemed bad", ["a gift at a temple", "a hidden present", "surprising good news"]),
    ("burn the midnight oil", "During the examinations, she would burn the midnight oil.", "work or study late into the night", ["waste fuel", "sleep very early", "light a lamp"]),
    ("rain or shine", "He goes for a walk every morning, rain or shine.", "in all circumstances, whatever happens", ["only when it is sunny", "only during rain", "only sometimes"]),
]

# (correct spelling, misspellings, clue for a unique stem)
SPELLING = [
    ("embarrass", ["embarass", "embarras", "embbarass"], "to cause someone to feel awkward or ashamed"),
    ("occurrence", ["occurence", "ocurrence", "occurrance"], "an incident or event that happens"),
    ("questionnaire", ["questionaire", "questionnair", "qustionnaire"], "a set of written questions used to collect information"),
    ("maintenance", ["maintainance", "maintenence", "maintanance"], "the work of keeping something in good repair"),
    ("pronunciation", ["pronounciation", "pronuncitation", "pronunciaton"], "the way a word is spoken"),
    ("millennium", ["milennium", "millenium", "milenium"], "a period of one thousand years"),
    ("accommodate", ["accomodate", "acommodate", "accommadate"], "to provide enough space for someone or something"),
    ("surveillance", ["surveilance", "surveillence", "surveiliance"], "close watching of a person or place, especially by police"),
]

# (sentence with ___, answer, distractors, pair, sense)
CONFUSED = [
    ("The medicine will ___ your recovery and help you get well soon.", "affect", ["effect", "adapt", "delay"], "affect|effect", "verb_influence"),
    ("The school ___ announced the holiday for tomorrow.", "principal", ["principle", "participate", "present"], "principal|principle", "head_person"),
    ("Everyone ___ the captain attended the practice session yesterday.", "except", ["accept", "expect", "attend"], "accept|except", "excluding"),
    ("My elder sister will ___ me to save money every month.", "advise", ["advice", "announce", "remember"], "advice|advise", "verb_give_guidance"),
    ("Do not ___ your keys again while travelling.", "lose", ["loose", "loss", "lease"], "loose|lose", "verb_misplace"),
    ("Buy pens, paper and files from the ___ shop near the school.", "stationery", ["stationary", "machinery", "furniture"], "stationary|stationery", "writing_materials_shop"),
    ("We had gulab jamun as ___ after dinner.", "dessert", ["desert", "main course", "starter"], "desert|dessert", "sweet_final_course"),
    ("An ___ scientist will address the students tomorrow.", "eminent", ["imminent", "evident", "immediate"], "eminent|imminent", "distinguished_person"),
    ("The bell will ___ the announcement of the results.", "precede", ["proceed", "follow", "succeed"], "precede|proceed", "come_before"),
    ("Please keep ___ in the library while others are studying.", "quiet", ["quite", "quick", "freely"], "quiet|quite", "silent"),
    ("Can I ___ your pen for a minute to note down the address?", "borrow", ["lend", "return", "donate"], "borrow|lend", "ask_to_use"),
    ("There were ___ students in the class today than yesterday.", "fewer", ["less", "little", "minimum"], "fewer|less", "countable_comparison"),
]

# (sentence with ___, answer, distractors, cue)
CONTEXTUAL = [
    ("Please give a ___ answer in just two lines.", "concise", ["lengthy", "detailed", "vague"], "two_lines"),
    ("The road was ___ after the heavy rain, so driving was slow.", "slippery", ["smooth", "dry", "wide"], "heavy_rain_slow"),
    ("She spoke in a ___ voice so that the baby would not wake up.", "soft", ["loud", "harsh", "angry"], "baby_asleep"),
    ("The farmer kept the grain in a ___ place, away from dampness and rats.", "dry", ["wet", "open", "damp"], "dampness"),
    ("He was ___ to admit his mistake because he felt ashamed before the class.", "reluctant", ["eager", "ready", "willing"], "ashamed"),
    ("After a long discussion, the committee reached a ___ decision.", "unanimous", ["doubtful", "sudden", "partial"], "long_discussion_agree"),
    ("The room became ___ after everyone had left the hall.", "silent", ["noisy", "crowded", "bright"], "everyone_left"),
    ("A ___ diet of vegetables, fruit and grain keeps the body healthy.", "balanced", ["fatty", "irregular", "sweet"], "healthy_diet"),
]


def _name(rng, i):
    return NAMES[(i * 7 + 3) % len(NAMES)]


def vocab_candidates():
    cands = []
    rng = random.Random(7701)
    counter = [0]

    def emit(part, text, ans, wrongs, expl, family, params):
        counter[0] += 1
        return add_eng(cands, "vocabulary", part, text, ans, wrongs, expl, family, params, rng=rng)

    # --- Synonyms: S1 6, S2 7, S3 7 ---
    for part, items in ((1, SYNONYMS[0:6]), (2, SYNONYMS[6:13]), (3, SYNONYMS[13:20])):
        for target, sent, ans, wrongs in items:
            emit(part,
                 f'Choose the word closest in meaning to "{target}" as used in the sentence: "{sent}"?',
                 ans, wrongs,
                 f'In the sentence, "{target}" means {ans}; the other options do not carry that meaning. Answer: {ans}.',
                 "vocab_synonym", {"kind": "vocab_synonym", "target": target, "answer": ans, "sent": sent})
    # --- Antonyms: S1 5, S2 5, S3 5 ---
    for part, items in ((1, ANTONYMS[0:5]), (2, ANTONYMS[5:10]), (3, ANTONYMS[10:15])):
        for target, sent, ans, wrongs in items:
            emit(part,
                 f'Choose the word opposite in meaning to "{target}" as used in the sentence: "{sent}"?',
                 ans, wrongs,
                 f'In the sentence, the opposite of "{target}" is {ans}; the other options are close to the meaning of "{target}". Answer: {ans}.',
                 "vocab_antonym", {"kind": "vocab_antonym", "target": target, "answer": ans, "sent": sent})
    # --- One-word: S1 3, S2 5, S3 7 ---
    for part, items in ((1, ONEWORD[0:3]), (2, ONEWORD[3:8]), (3, ONEWORD[8:15])):
        for definition, ans, wrongs in items:
            emit(part,
                 f'Choose the one word for the following: "{definition}"?',
                 ans, wrongs,
                 f'The word for "{definition}" is {ans}. Answer: {ans}.',
                 "vocab_oneword", {"kind": "vocab_oneword", "definition": definition, "answer": ans})
    # --- Idioms: S1 2, S2 4, S3 6 ---
    for part, items in ((1, IDIOMS[0:2]), (2, IDIOMS[2:6]), (3, IDIOMS[6:12])):
        for phrase, sent, ans, wrongs in items:
            emit(part,
                 f'What does the idiom "{phrase}" mean as used in the sentence: "{sent}"?',
                 ans, wrongs,
                 f'As used in the sentence, "{phrase}" means {ans}. Answer: {ans}.',
                 "vocab_idiom", {"kind": "vocab_idiom", "phrase": phrase, "answer": ans, "sent": sent})
    # --- Spelling: S1 2, S2 3, S3 3 ---
    for part, items in ((1, SPELLING[0:2]), (2, SPELLING[2:5]), (3, SPELLING[5:8])):
        for correct, wrongs, clue in items:
            emit(part,
                 f'Choose the correctly spelled word for the meaning "{clue}".',
                 correct, wrongs,
                 f'The correctly spelled word is {correct}. Answer: {correct}.',
                 "vocab_spelling", {"kind": "vocab_spelling", "correct": correct, "answer": correct})
    # --- Confused words: S1 1, S2 4, S3 7 ---
    for part, items in ((1, CONFUSED[0:1]), (2, CONFUSED[1:5]), (3, CONFUSED[5:12])):
        for sent, ans, wrongs, pair, sense in items:
            emit(part,
                 f'Choose the correct word to fill in the blank: "{sent}"?',
                 ans, wrongs,
                 f'The correct word here is {ans}, because the sentence needs that meaning and part of speech. Answer: {ans}.',
                 "vocab_confused", {"kind": "vocab_confused", "pair": pair, "sense": sense, "answer": ans, "sent": sent})
    # --- Contextual: S1 1, S2 2, S3 5 ---
    for part, items in ((1, CONTEXTUAL[0:1]), (2, CONTEXTUAL[1:3]), (3, CONTEXTUAL[3:8])):
        for sent, ans, wrongs, cue in items:
            emit(part,
                 f'Choose the most appropriate word to fill in the blank: "{sent}"?',
                 ans, wrongs,
                 f'The most appropriate word is {ans} because it fits the meaning of the sentence. Answer: {ans}.',
                 "vocab_context", {"kind": "vocab_context", "cue": cue, "answer": ans, "sent": sent})
    return cands
