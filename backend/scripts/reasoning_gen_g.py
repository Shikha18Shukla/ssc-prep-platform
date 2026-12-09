"""Reasoning generators G (supplementary): statement-based-questions.

38 NEW original templates following reasoning_gen_e.py conventions EXACTLY.
They are supplementary to gen_e's 36 statement templates (which are reused
only with slot variants there); every template_id and stem below is new.

Conventions (mirroring gen_e):
- Each *_T2 bank holds 6-tuples
  (template_id, verdict, stem, claim1, claim2, explanation).
- EXTRA_TEMPLATES is the tagged aggregate:
  (subtype, template_id, verdict, stem, claim1, claim2, explanation),
  subtype being the gen_e STMT_BANKS key for its bank.
- For conclusion / assumption / argument / inference / course-of-action,
  verdict is one of only1 / only2 / both / neither and the option labels
  are gen_e's STMT_LABELS[subtype] (gen_e has no _stmt_options function;
  _stmt_spec renders labels from STMT_LABELS + STMT_Q, and this module
  mirrors that rendering exactly using the same imported helpers).
- For cause-effect the verdict codes are gen_e's cause_effect /
  effect_cause / independent / common_cause, again keyed in
  STMT_LABELS["cause-effect"], so the four options remain the standard
  cause-effect labels rather than Only I / Only II wordings.
- Slots {name}, {name2}, {town}, {town2}, {n} are filled by gen_e._slots.
- Params per row: {"kind": "statement_based", "subtype": ...,
  "template_id": ..., "verdict": ..., "statement": ..., "claim1": ...,
  "claim2": ..., plus gen_e's "answer" / "variant" / "auditor_rule"}.

Logic is textbook-unambiguous by construction: entailed vs non-entailed
conclusions; necessary vs extreme assumptions; strong (relevant and
significant) vs trivial/irrelevant arguments; data-entailed inferences
only; proportionate vs extreme courses of action; and cause / effect /
reverse / independent / common-cause with the timing or mechanism stated
in the claims themselves.

Note for the auditor: reasoning_audit.py currently keys statement_based
verdicts by the gen_e banks only. These template_ids are disjoint from
gen_e's, so integrating them needs the *_T2 / EXTRA_TEMPLATES verdicts
added to that table (template_id -> verdict); the rows are otherwise in
exactly the gen_e shape.
"""
from __future__ import annotations

import random
from collections import Counter

from reasoning_completion_common import add_reason, pick3
from reasoning_gen_e import STMT_BANKS, STMT_LABELS, STMT_Q, _slots, score_for

DIFFICULTIES = ("EASY", "MEDIUM", "HARD", "ADVANCED")
SLUG = "statement-based-questions"

# ================================================================ conclusion
CONCLUSION_T2 = [
    ("conc2_electrician_safety_only1", "only1",
     "All certified electricians who work in {town} have passed the prescribed safety test. {name} is a certified electrician who works in {town}.",
     "{name} has passed the prescribed safety test.",
     "{name} has at least ten years of experience as an electrician.",
     "Every certified electrician working in {town} has passed the safety test, and {name} is such an electrician, so conclusion I is entailed; no length of experience is stated, so conclusion II does not follow."),
    ("conc2_roster_training_only2", "only2",
     "Every volunteer whose name appears on the approved first-aid roster in {town} has completed first-aid training. {name} has not completed first-aid training.",
     "{name} appears on the approved first-aid roster in {town}.",
     "{name} does not appear on the approved first-aid roster in {town}.",
     "Anyone on the roster has completed first-aid training; since {name} has not completed it, {name} cannot be on the roster, so only conclusion II follows by contraposition."),
    ("conc2_poet_meet_chain_both", "both",
     "All poets who belong to the literary circle in {town} are invited to the poetry meet. All persons invited to the poetry meet receive an entry pass. {name} belongs to the literary circle in {town}.",
     "{name} is invited to the poetry meet.",
     "{name} receives an entry pass for the poetry meet.",
     "{name} belongs to the literary circle, so {name} is invited, and every invitee receives a pass, so both conclusions follow step by step."),
    ("conc2_topper_neither", "neither",
     "{name} is the highest scorer in the class and scored above 90 percent. {name2} is a student in the same class.",
     "{name2} scored above 90 percent.",
     "{name2} scored below 50 percent.",
     "Other students in the class could score anywhere up to the score of {name}, for example between 50 and 90 percent, so neither conclusion I nor conclusion II is guaranteed."),
    ("conc2_cup_handle_both", "both",
     "No steel cup in the canteen in {town} is fitted with a handle. Every handle-fitted cup in the canteen in {town} is kept on the top shelf. Cup {n} in that canteen is fitted with a handle.",
     "Cup {n} is not a steel cup in the canteen in {town}.",
     "Cup {n} is kept on the top shelf in the canteen in {town}.",
     "Cup {n} has a handle, so it cannot be a steel cup in that canteen, and every handle-fitted cup there is kept on the top shelf, so both conclusions follow."),
    ("conc2_hall_registered_only1", "only1",
     "No participant who has not registered is allowed inside the hall in {town}. {name} is allowed inside the hall in {town}.",
     "{name} has registered.",
     "{name} paid the entry fee in cash at the door.",
     "Anyone allowed inside must have registered, and {name} is allowed inside, so conclusion I follows; the manner of paying any fee is not stated, so conclusion II does not follow."),
    ("conc2_prize_either_neither", "neither",
     "The best-essay prize in {town} will be given to either {name} or {name2}.",
     "{name} will certainly receive the best-essay prize in {town}.",
     "{name2} will certainly receive the best-essay prize in {town}.",
     "The statement says one of {name} and {name2} will receive the prize, but it does not say which one, so neither certainty in I nor in II follows."),
    ("conc2_pull_transitive_only2", "only2",
     "{name} pulled harder than {name2} in the rope-pull. {name2} pulled harder than Leela in the rope-pull.",
     "{name2} pulled harder than {name} in the rope-pull.",
     "{name} pulled harder than Leela in the rope-pull.",
     "By transitivity, {name} pulled harder than {name2}, who pulled harder than Leela, so {name} pulled harder than Leela and conclusion II follows; conclusion I reverses the stated order and does not follow."),
]

# ================================================================ assumption
ASSUMPTION_T2 = [
    ("assump2_doubt_class_only1", "only1",
     "The coaching centre in {town} will start a weekend doubt-clearing class for Class 10 students.",
     "Some Class 10 students have doubts that they need help to clear.",
     "Every Class 10 student in {town} will attend the weekend class.",
     "Starting a doubt-clearing class presupposes that some students have doubts needing help (I); it does not presuppose that every student will attend (II)."),
    ("assump2_solar_lamps_only2", "only2",
     "The panchayat in {town} will install solar street lamps along the dark stretch of the main road.",
     "Solar street lamps need no maintenance at all for twenty years.",
     "Sunlight is available during the day to charge the solar lamps.",
     "Installing solar lamps presupposes that they can be charged by daytime sunlight (II); freedom from all maintenance for twenty years (I) is not presupposed."),
    ("assump2_museum_gallery_both", "both",
     "The museum in {town} will open a gallery of local handicrafts for visitors next month.",
     "There are local handicrafts that can be displayed in the gallery.",
     "The museum can arrange the space needed to run the gallery.",
     "Opening the gallery presupposes both that displayable local handicrafts exist (I) and that the museum can arrange the space to run it (II)."),
    ("assump2_fan_poster_neither", "neither",
     "A poster in {town} advises residents to switch off unused fans to save electricity.",
     "No resident of {town} ever switches off an unused fan.",
     "Switching off unused fans will by itself end every power shortage in {town}.",
     "Neither extreme is presupposed: the poster can be displayed without assuming that nobody ever switches off a fan, or that this single step ends every shortage."),
    ("assump2_bus_pass_only1", "only1",
     "The school in {town} will issue free bus passes to students who live more than 5 km from the school.",
     "Some students in {town} need bus transport because they live more than 5 km from the school.",
     "Every student in {town} lives more than 5 km from the school.",
     "Issuing passes to students living beyond 5 km presupposes that some such students need transport (I); that every student lives that far (II) is not presupposed."),
    ("assump2_sunday_vaccination_only2", "only2",
     "The clinic in {town} will keep its vaccination counter open on Sunday morning.",
     "No staff member can ever be scheduled for work on a Sunday.",
     "Some clinic staff can be scheduled for work on Sunday morning.",
     "Keeping the counter open on Sunday presupposes that some staff can be scheduled then (II); the sweeping claim in I is the opposite of what the decision presupposes."),
]

# ================================================================ argument
ARGUMENT_T2 = [
    ("arg2_loudspeaker_only1", "only1",
     "Should loudspeakers be barred after 10 p.m. near the housing areas in {town}?",
     "Yes, because loud music at night disturbs the sleep of residents, students and patients.",
     "No, because loudspeakers can be painted in bright colours.",
     "Argument I is relevant and significant because it concerns sleep disturbance at night; argument II cites only the colour of loudspeakers, which is irrelevant."),
    ("arg2_water_points_only2", "only2",
     "Should the factory in {town} provide drinking-water points on the shop floor?",
     "No, because the workers on the shop floor wear cotton uniforms.",
     "Yes, because going without drinking water during long shifts can cause illness and loss of concentration.",
     "Argument II addresses a real health risk during long shifts and is strong; argument I cites uniform material, which has no bearing on drinking water."),
    ("arg2_station_road_both", "both",
     "Should the narrow road leading to the railway station in {town} be widened?",
     "Yes, because the narrow road causes frequent jams for passengers carrying luggage to the station.",
     "No, because widening the road would need costly land acquisition and would displace shops along it.",
     "Both arguments bear directly on the decision: I cites recurring jams for station passengers and II cites acquisition cost and shop displacement, so both are strong."),
    ("arg2_park_name_neither", "neither",
     "Should the name of the public park in {town} be changed?",
     "Yes, because a new name for the park can make the monsoon rain heavier.",
     "No, because the present name of the park makes the trees in it grow taller.",
     "Neither argument is relevant: a park's name affects neither rainfall nor the height of its trees, so neither argument is strong."),
    ("arg2_library_register_only1", "only1",
     "Should the library in {town} maintain a register of books issued to its members?",
     "Yes, because such a register helps the library track issued books and reduce their loss.",
     "No, because the pages of such a register would not be decorated.",
     "Argument I is directly relevant to tracking and preventing loss of books; argument II appeals only to decoration of pages and is trivial."),
    ("arg2_waiting_shed_only2", "only2",
     "Should a waiting shed be built for bus passengers at the market corner in {town}?",
     "No, because the roof of such a shed would be painted in a single colour.",
     "Yes, because passengers now wait in the open at a congested corner, exposed to passing traffic and sun.",
     "Argument II identifies a real safety and comfort problem at the congested corner and is strong; argument I concerns only the colour of a shed roof and is irrelevant."),
]

# ================================================================ inference
INFERENCE_T2 = [
    ("infer2_pass_both_subjects_only1", "only1",
     "Of 40 students in {town} who took the test, 25 passed in mathematics, 15 passed in English, and 10 passed in both subjects.",
     "30 students passed in at least one of the two subjects.",
     "Every student who passed in mathematics also passed in English.",
     "Passed in at least one subject: 25 + 15 - 10 = 30, so I follows; 15 students passed in mathematics only, so II does not follow."),
    ("infer2_notebook_sales_only2", "only2",
     "A stationery store in {town} sold 120 notebooks in March and 90 notebooks in April.",
     "Notebook sales in May will certainly be higher than sales in March.",
     "Sales of notebooks in March were 30 more than sales in April.",
     "120 - 90 = 30, so the March figure was 30 more than the April figure and II follows; nothing is reported about May, so I does not follow."),
    ("infer2_library_issue_both", "both",
     "In the library in {town}, 75 books were issued on Tuesday and 45 books were returned on Tuesday.",
     "30 more books were issued than returned on Tuesday.",
     "The number of books issued on Tuesday was greater than the number of books returned on Tuesday.",
     "75 - 45 = 30, so I follows, and 75 is greater than 45, so II also follows directly from the reported figures."),
    ("infer2_fair_footfall_neither", "neither",
     "Footfall at the annual fair in {town} was higher this year than last year.",
     "Every visitor to the fair this year bought a ticket.",
     "Footfall at the fair will certainly be even higher next year.",
     "Higher footfall than last year says nothing about ticket buying by every visitor and nothing certain about next year, so neither inference is warranted."),
    ("infer2_poll_morning_only1", "only1",
     "In a poll of 200 students in {town}, 120 students said they prefer morning classes.",
     "60% of the students polled said they prefer morning classes.",
     "60% of all the residents of {town} will prefer morning classes.",
     "120 out of 200 students polled is 60%, so I follows for the students polled; the poll says nothing about all residents of {town}, so II does not follow."),
    ("infer2_applicant_rejections_only2", "only2",
     "Among 50 applicants in {town}, 20 were rejected for incomplete forms and 10 were rejected for late submission, and no applicant was rejected for both reasons.",
     "40 applicants were rejected.",
     "20 applicants were rejected for neither of the two reasons.",
     "Rejections total 20 + 10 = 30 because no applicant was rejected for both reasons, leaving 50 - 30 = 20 rejected for neither reason, so only II follows and the figure of 40 in I is wrong."),
]

# ================================================================ course of action
COURSE_T2 = [
    ("course2_ticket_counter_only1", "only1",
     "Commuters in {town} miss their morning buses because the ticket counter opens late.",
     "Open the ticket counter early and add a second counter during the morning rush.",
     "Make bus travel free for everyone in {town} for all time.",
     "Action I removes the stated cause during the morning rush and is proportionate; action II is a permanent sweeping fare abolition that the late counter does not warrant."),
    ("course2_stagnant_water_only2", "only2",
     "Stagnant rainwater collects near the school gate in {town} and becomes a breeding place for mosquitoes.",
     "Close the school in {town} permanently.",
     "Clear the blocked drain near the school gate and remove the stagnant water regularly.",
     "Action II removes the stagnant water at its source and is proportionate; action I permanently closes the school over a drain-clearing problem and is disproportionate."),
    ("course2_underpass_flood_both", "both",
     "During heavy rain, the underpass in {town} fills with water and vehicles stall inside it.",
     "Put up warning barriers and divert traffic away from the underpass while it is flooded.",
     "Keep pumps and rescue staff ready during heavy rain to clear the underpass and help stranded vehicles.",
     "Both actions respond appropriately to a flooded underpass: diverting traffic from danger and keeping pumps and rescue staff ready."),
    ("course2_fused_bulb_neither", "neither",
     "One bulb in the corridor of an office in {town} has fused.",
     "Close every office in {town} until every bulb in every building has been checked.",
     "Stop using electricity in all buildings in {town} permanently.",
     "A single fused bulb warrants neither closing every office for a universal check nor permanently stopping all electricity use; both actions are disproportionate."),
    ("course2_shop_waste_only1", "only1",
     "Shopkeepers in {town} are dumping waste into the open drain, and the drain overflows during rain.",
     "Place covered bins near the shops, clear the drain regularly, and fine those who dump waste into it.",
     "Shut down all the shops in {town} permanently.",
     "Action I targets the dumping with bins, regular clearing and fines and is proportionate; action II permanently shuts every shop and is an extreme response."),
    ("course2_clinic_chairs_only2", "only2",
     "Elderly patients at the clinic in {town} have to wait standing in the corridor because there are too few chairs.",
     "Refuse entry to elderly patients at the clinic altogether.",
     "Add more chairs in the waiting area and run a token system that gives elderly patients priority for seats.",
     "Action II provides seats and orderly waiting for elderly patients and is proportionate; action I excludes the very patients who need care and is disproportionate."),
]

# ================================================================ cause-effect
# Verdicts here are gen_e's cause-effect codes (see module docstring),
# mapped to options by STMT_LABELS["cause-effect"].
CAUSE_T2 = [
    ("ce2_dam_release", "cause_effect",
     "Consider these two events in {town}.",
     "At dawn, the floodgates of the reservoir near {town} were opened suddenly.",
     "By noon, riverside fields downstream were submerged under fast-flowing water.",
     "The sudden dawn release of reservoir water precedes and explains the submersion of downstream riverside fields by noon, so I is the cause and II is the effect."),
    ("ce2_dim_light_eye_strain", "effect_cause",
     "Consider these two events in {town}.",
     "Several students in {town} reported severe eye strain after studying through the afternoon.",
     "During that afternoon, the reading room in {town} was lit only by dim, flickering bulbs.",
     "The dim, flickering light through the afternoon explains the students' eye strain afterwards, so II is the cause and I is the effect."),
    ("ce2_cyclone_damage_common", "common_cause",
     "Consider these two events in {town} on the night of a severe cyclone.",
     "Trees along the main road were uprooted and fell across the lanes.",
     "The roofs of several tin sheds were blown off.",
     "Both the uprooted trees and the blown-off shed roofs occurred on the cyclone night and both are effects of the cyclone's strong winds, a common cause."),
    ("ce2_museum_flour_independent", "independent",
     "Consider these two events in the same month.",
     "The museum in {town} changed its weekly closing day.",
     "The price of wheat flour rose in the market in {town2}.",
     "No causal link or common cause connects a museum closing day with the price of wheat flour, so the two events are independent."),
    ("ce2_factory_waste_fish", "cause_effect",
     "Consider these two events near {town}.",
     "Through March, a factory discharged untreated waste into the stream near {town}.",
     "By the end of March, fish in that stream died in large numbers.",
     "Untreated waste discharged through March precedes and explains the large number of fish deaths by the end of March, so I is the cause and II is the effect."),
    ("ce2_oven_temperature_burnt", "effect_cause",
     "Consider these two events at a bakery in {town}.",
     "On Tuesday morning, the loaves baked at the bakery were burnt on the outside.",
     "On Tuesday morning, the baker had set the oven temperature far above its usual setting.",
     "An oven temperature far above the usual setting explains loaves burnt on the outside that morning, so II is the cause and I is the effect."),
]

T2_BANKS = {
    "conclusion": CONCLUSION_T2, "assumption": ASSUMPTION_T2, "argument": ARGUMENT_T2,
    "inference": INFERENCE_T2, "course-of-action": COURSE_T2, "cause-effect": CAUSE_T2,
}

EXTRA_TEMPLATES = (
    [("conclusion", *t) for t in CONCLUSION_T2]
    + [("assumption", *t) for t in ASSUMPTION_T2]
    + [("argument", *t) for t in ARGUMENT_T2]
    + [("inference", *t) for t in INFERENCE_T2]
    + [("course-of-action", *t) for t in COURSE_T2]
    + [("cause-effect", *t) for t in CAUSE_T2]
)


def _extra_spec(subtype, template, variant, rng):
    """Mirror of gen_e._stmt_spec, using gen_e._slots / STMT_LABELS / STMT_Q."""
    tid, verdict, stem, c1, c2, expl = template
    s = _slots(variant)
    stem, c1, c2, expl = (x.format(**s) for x in (stem, c1, c2, expl))
    labels = STMT_LABELS[subtype]
    ans = labels[verdict]
    dist = pick3(rng, [v for k, v in labels.items() if k != verdict], exclude=(ans,))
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


def statement_candidates_extra():
    """One row per EXTRA template (38), built via reasoning_completion_common.add_reason.

    Difficulties cycle EASY/MEDIUM/HARD/ADVANCED (assembly assigns final
    quotas/sections); the slot variant is the template index, so names,
    towns and {n} vary deterministically from row to row via gen_e._slots.
    """
    cands, seen = [], set()
    rng = random.Random(3507)
    for idx, entry in enumerate(EXTRA_TEMPLATES):
        subtype, template = entry[0], tuple(entry[1:])
        diff = DIFFICULTIES[idx % len(DIFFICULTIES)]
        spec = _extra_spec(subtype, template, idx, rng)
        text, ans, dist, expl, fam, params = spec
        norm = " ".join(text.split())
        if norm in seen:
            continue
        before = len(cands)
        add_reason(cands, SLUG, diff, text, ans, list(dist[:3]), expl, fam,
                   params, rng=rng, score=score_for(diff, idx))
        if len(cands) == before:
            continue
        seen.add(norm)
    assert len(cands) == len(EXTRA_TEMPLATES) == 38, len(cands)
    return cands


if __name__ == "__main__":
    assert [len(b) for b in (CONCLUSION_T2, ASSUMPTION_T2, ARGUMENT_T2,
                             INFERENCE_T2, COURSE_T2, CAUSE_T2)] == [8, 6, 6, 6, 6, 6]
    assert len(EXTRA_TEMPLATES) == 38
    gen_e_tids = {t[0] for bank in STMT_BANKS.values() for t in bank}
    extra_tids = [t[1] for t in EXTRA_TEMPLATES]
    assert len(set(extra_tids)) == 38 and not (set(extra_tids) & gen_e_tids)

    # Fixed slot variant v=0: each of the 38 templates rendered once.
    rng0 = random.Random(0)
    texts_v0 = []
    for entry in EXTRA_TEMPLATES:
        text, *_rest = _extra_spec(entry[0], tuple(entry[1:]), 0, rng0)
        texts_v0.append(" ".join(text.split()))
    assert len(set(texts_v0)) == 38, "v=0 rendered texts are not all unique"

    rows = statement_candidates_extra()
    assert len(rows) == 38
    assert len({r["question_text"] for r in rows}) == 38
    for r in rows:
        opts = list(r["options"].values())
        assert r["chapter_slug"] == SLUG and len(opts) == 4 and len(set(opts)) == 4
        assert r["options"][r["correct_option"]] in r["explanation"]
        p = r["_params"]
        assert p["kind"] == "statement_based" and p["template_id"] in set(extra_tids)
        assert STMT_LABELS[p["subtype"]][p["verdict"]] == p["answer"]
    print(f"templates=38 banks=8/6/6/6/6/6 v0_unique={len(set(texts_v0))} "
          f"rows={len(rows)} unique_row_texts={len({r['question_text'] for r in rows})}")
    print("difficulties:", dict(Counter(r["difficulty"] for r in rows)))
    print("subtypes:", dict(Counter(r["_params"]["subtype"] for r in rows)))
    print("all checks passed: 38 new templates, v=0 texts unique, "
          "rows unique, 4 distinct options, explanation contains answer")
