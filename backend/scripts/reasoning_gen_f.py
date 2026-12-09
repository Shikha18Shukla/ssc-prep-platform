"""Reasoning completion generator F: clock-recorded, non-verbal-reasoning.

Exactly NEW_QUOTAS for both chapters (67 each: E9 M29 H19 A10).
Original SSC-style items. Every row carries `_params` with a `kind` plus
enough structured data for an independent auditor to recompute the answer
without trusting `correct_option`.

Clock `_params` schemas (fractions are always "num/den" strings, parseable
with fractions.Fraction; times from 12:00 are in minutes unless stated):

  clock_angle:         {kind, hour (1-12), minute (int), mode:
                        'smaller'|'reflex', answer}
                       smaller = min(|30H-5.5M| mod 360, 360-that);
                       reflex = 360 - smaller.
  clock_angle_traced:  {kind, hand:'hour'|'minute', total_minutes:int}
                       hour hand moves 1/2 deg/min, minute hand 6 deg/min.
  clock_event_time:    {kind, event:'coincide'|'opposite'|'right_angle',
                        hour_start:int 0-11 (0=12), occurrence:int,
                        minute:"p/q" minutes past hour_start,
                        minutes_from_12:"p/q", answer}
                       Solve (11/2)t = offset (mod 360) for t in
                       (60*hour_start, 60*hour_start+60); take occurrence-th.
                       offsets: coincide 0 deg, opposite 180 deg,
                       right_angle 90 deg mod 180 deg.
  clock_event_count:   {kind, event, hour_start, convention:'open_interval',
                        solutions:["p/q", ...] minutes from 12}
                       strict (60H, 60H+60) interval.
  clock_count_12h:     {kind, event, start_hour:int 0-11,
                        interval_minutes:[lo, lo+720], start_included:bool,
                        end_included:False, solutions:[...]}
                       12-hour interval starting at start_hour:00.
  clock_mirror:        {kind, direction, actual_minutes:int,
                        mirror_minutes:int}  (seconds variant uses
                       actual_seconds / mirror_seconds)
                       mirror = (-actual) mod 720 (mod 43200 for seconds),
                       i.e. 11:60 - actual (11:59:60 - actual).
  clock_gain_loss:     {kind, subtype:'divergence'|'true_time'|'rate'|
                        'days_needed', gain_per_day:"p/q",
                        days:int, sign:+1 gains / -1 loses,
                        divergence_minutes:"p/q"[, shown_minutes,
                        true_minutes], answer}

Non-verbal `_params` schema (all six kinds):
  {kind:'nvr_<kind>', state:{...full deterministic state spec...},
   correct_index:int, correct_option:'A'..'D', answer:'Figure X ...',
   image_url}
  state always contains the option states in their final rendered order
  under 'options' (rotation/reflection/embed/pattern), 'positions'
  (dots, relative to figure centre) or 'option_counts' (counting), plus
  every rule parameter (shape, angles, step, flips, target segments,
  region shapes, levels/divisions, grid cells) and the correct state.
  The auditor recomputes the correct state from the rule parameters and
  checks that exactly the state at correct_index matches it.

Image contract (same as build_non_verbal_reasoning_artifacts.py): the SVG
contains the question figure AND the four options labelled A-D;
row['options'] is {"A": "Figure A (shown in diagram)", ...} and
row['correct_option'] letters match the labels rendered in the image.
build() writes each SVG to
frontend/public/question-assets/non-verbal-reasoning/rea-nvr-NNN.svg .
"""
from __future__ import annotations

import json
import math
import random
import xml.etree.ElementTree as ET
from copy import deepcopy
from fractions import Fraction
from pathlib import Path

from reasoning_completion_common import NEW_QUOTAS, add_reason, pick3
from build_non_verbal_reasoning_artifacts import glyph

SLUGS = ("clock-recorded", "non-verbal-reasoning")
ASSETS = (Path(__file__).resolve().parents[1].parent / "frontend" / "public"
          / "question-assets" / "non-verbal-reasoning")
_TOK = "CorrectFigureInDiagram"
_TOK_D = ["DistractorFigureOne", "DistractorFigureTwo", "DistractorFigureThree"]


def _score(diff, i):
    return {"EASY": (0, 1), "MEDIUM": (2, 3), "HARD": (4, 5),
            "ADVANCED": (6, 7)}[diff][i % 2]


def _clean_pool(pool, ans, ok=None):
    out = []
    for v in pool:
        if v == ans or v in out:
            continue
        if ok is not None and not ok(v):
            continue
        out.append(v)
    return out


# ===================================================================== clock
def _fs(fr):
    fr = Fraction(fr)
    return f"{fr.numerator}/{fr.denominator}"


def _fmt_num(fr):
    fr = Fraction(fr)
    if fr.denominator == 1:
        return str(fr.numerator)
    if fr.denominator == 2:
        return f"{float(fr):.1f}"
    return f"{fr.numerator}/{fr.denominator}"


def _fmt_mixed(fr):
    fr = Fraction(fr)
    whole = int(fr)
    rem = fr - whole
    if rem == 0:
        return str(whole)
    if whole == 0:
        return f"{rem.numerator}/{rem.denominator}"
    return f"{whole} {rem.numerator}/{rem.denominator}"


def _h12(h0):
    return 12 if h0 % 12 == 0 else h0 % 12


def _fmt_past(h0, minute_fr):
    minute_fr = Fraction(minute_fr)
    unit = "minute" if minute_fr == 1 else "minutes"
    return f"{_fmt_mixed(minute_fr)} {unit} past {_h12(h0)}"


def _fmt_hm(total_min):
    total_min = int(total_min) % 720
    return f"{_h12(total_min // 60)}:{total_min % 60:02d}"


def _fmt_hms(total_sec):
    total_sec = int(total_sec) % 43200
    return (f"{_h12(total_sec // 3600)}:{(total_sec % 3600) // 60:02d}:"
            f"{total_sec % 60:02d}")


def _fmt_duration(fr_min):
    fr = Fraction(fr_min)
    if fr < 60:
        unit = "minute" if fr == 1 else "minutes"
        return f"{_fmt_num(fr)} {unit}"
    hours = int(fr // 60)
    rem = fr - 60 * hours
    htxt = f"{hours} hour" if hours == 1 else f"{hours} hours"
    if rem == 0:
        return htxt
    unit = "minute" if rem == 1 else "minutes"
    return f"{htxt} {_fmt_num(rem)} {unit}"


def _fmt_deg(fr):
    return f"{_fmt_num(Fraction(fr))} degrees"


def _angle_small(hour12, minute):
    diff = abs(Fraction(30 * (hour12 % 12)) - Fraction(11, 2) * Fraction(minute)) % 360
    return min(diff, 360 - diff)


def _event_solutions(event, lo, hi, lo_incl, hi_incl):
    """Times t (minutes from 12:00) with (11/2)t == offset (mod 360)."""
    out = []
    if event == "coincide":
        cands = [Fraction(720 * k, 11) for k in range(0, 40)]
    elif event == "opposite":
        cands = [Fraction(360 + 720 * k, 11) for k in range(0, 40)]
    else:  # right_angle
        cands = [Fraction(180 + 360 * k, 11) for k in range(0, 40)]
    for t in cands:
        if (t > lo or (lo_incl and t == lo)) and (t < hi or (hi_incl and t == hi)):
            out.append(t)
    return out


_EVENT_PHRASE = {
    "coincide": "exactly coincide (lie on top of each other)",
    "opposite": "exactly opposite each other",
    "right_angle": "form a right angle with each other",
}


def _clock_angle(rng, diff, mode):
    for _ in range(60):
        hour = rng.randint(1, 12)
        minute = rng.randrange(0, 60)
        small = _angle_small(hour, minute)
        if mode == "smaller":
            ans_fr, ans = small, _fmt_deg(small)
            pool_fr = [360 - small, _angle_small(hour, (minute + 30) % 60),
                       min(abs(Fraction(30 * (hour % 12) - 6 * minute)) % 360,
                           360 - (abs(Fraction(30 * (hour % 12) - 6 * minute)) % 360)),
                       small + Fraction(11, 2), small - Fraction(11, 2),
                       small + 11, small - 11, Fraction(90), Fraction(180),
                       small + 30, small - 15]
            q = f"What is the smaller angle between the hands of a clock at {hour}:{minute:02d}?"
            expl = (f"The hour hand moves 30 degrees per hour and 0.5 degrees per minute, "
                    f"so at {hour}:{minute:02d} the separation is |30x{hour % 12} - 5.5x{minute}| "
                    f"reduced to at most 180 degrees, giving {ans}.")
        else:
            if small in (0, 180):
                continue
            ans_fr, ans = 360 - small, _fmt_deg(360 - small)
            pool_fr = [small, 360 - small - 11, 360 - small + 11,
                       360 - small - Fraction(11, 2), 360 - small + Fraction(11, 2),
                       Fraction(270), Fraction(180), small + 90]
            q = (f"What is the larger reflex angle between the hands of a clock "
                 f"at {hour}:{minute:02d}?")
            expl = (f"The smaller angle at {hour}:{minute:02d} is {_fmt_deg(small)}; "
                    f"the reflex angle is 360 - { _fmt_num(small)} = {ans}.")
        pool = _clean_pool([_fmt_deg(x) for x in pool_fr], ans,
                           ok=lambda s: True)
        # keep only plausible sizes for the asked mode
        vals = []
        for x in pool_fr:
            s = _fmt_deg(x)
            if s == ans or s in vals:
                continue
            if mode == "smaller" and not (0 < x <= 180):
                continue
            if mode == "reflex" and not (180 < x < 360):
                continue
            vals.append(s)
        if len(vals) < 3:
            continue
        d = pick3(rng, vals[:])
        params = {"kind": "clock_angle", "hour": hour, "minute": minute,
                  "mode": mode, "answer": ans}
        return q, ans, d, expl, f"clock_angle_{mode}", params
    return None


def _clock_traced(rng, diff):
    for _ in range(60):
        hand = "hour" if diff == "EASY" or rng.random() < 0.55 else "minute"
        rate = Fraction(1, 2) if hand == "hour" else Fraction(6)
        total = (rng.randrange(30, 720) if hand == "hour"
                 else rng.choice([10, 15, 20, 25, 30, 40, 45, 50, 55]))
        ans_fr = rate * total
        if ans_fr == 0:
            continue
        ans = _fmt_deg(ans_fr)
        dur = _fmt_duration(Fraction(total)) if total >= 60 else f"{total} minutes"
        q = f"How many degrees does the {hand} hand of a clock move in {dur}?"
        expl = (f"The {hand} hand moves {_fmt_num(rate)} degree(s) per minute, so in "
                f"{total} minutes it moves {ans}.")
        other = (Fraction(6) if hand == "hour" else Fraction(1, 2)) * total
        pool = _clean_pool([_fmt_deg(x) for x in
                            [other, ans_fr + 30, ans_fr - 30, ans_fr + 15,
                             ans_fr - 15, ans_fr + 60, ans_fr / 2, ans_fr * 2]],
                           ans, ok=lambda s: not s.startswith("-"))
        if len(pool) < 3:
            continue
        params = {"kind": "clock_angle_traced", "hand": hand,
                  "total_minutes": total, "answer": ans}
        return q, ans, pick3(rng, pool[:]), expl, "clock_angle_traced", params
    return None


def _clock_event_time(rng, diff):
    for _ in range(80):
        if diff == "EASY":
            event = "coincide"
        else:
            event = rng.choice(["coincide", "opposite", "right_angle"])
        h0 = rng.randint(0, 11)
        sols = _event_solutions(event, 60 * h0, 60 * h0 + 60, False, False)
        if not sols:
            continue
        occ = 0
        if len(sols) > 1 and rng.random() < 0.45:
            occ = 1
        t = sols[occ]
        minute = t - 60 * h0
        ans = _fmt_past(h0, minute)
        when = "first" if occ == 0 else "second"
        q = (f"Between {_h12(h0)} o'clock and {_h12(h0 + 1)} o'clock, at the {when} time "
             f"the hands of a clock { _EVENT_PHRASE[event]}, at what time does this happen?")
        expl = (f"From {_h12(h0)} o'clock the minute hand gains 5.5 degrees per minute on the "
                f"hour hand; solving for the {when} {_EVENT_PHRASE[event].split(' (')[0]} "
                f"gives {ans}.")
        offs = [Fraction(60, 11), -Fraction(60, 11), Fraction(5), -Fraction(5),
                Fraction(1), -Fraction(1), Fraction(10), -Fraction(10),
                Fraction(120, 11), -Fraction(120, 11), Fraction(30, 11)]
        pool = []
        for extra in sols:
            s = _fmt_past(h0, extra - 60 * h0)
            if s != ans and s not in pool:
                pool.append(s)
        for o in offs:
            m2 = minute + o
            if 0 <= m2 < 60:
                s = _fmt_past(h0, m2)
                if s != ans and s not in pool:
                    pool.append(s)
        if len(pool) < 3:
            continue
        params = {"kind": "clock_event_time", "event": event, "hour_start": h0,
                  "occurrence": occ, "minute": _fs(minute),
                  "minutes_from_12": _fs(t), "answer": ans}
        return q, ans, pick3(rng, pool[:]), expl, f"clock_event_time_{event}", params
    return None


def _clock_event_count(rng, diff):
    for _ in range(60):
        event = rng.choice(["coincide", "opposite", "right_angle", "right_angle"])
        h0 = rng.randint(0, 11)
        sols = _event_solutions(event, 60 * h0, 60 * h0 + 60, False, False)
        ans = str(len(sols))
        q = (f"Strictly between {_h12(h0)}:00 and {_h12(h0 + 1)}:00, how many times "
             f"do the hands of a clock {_EVENT_PHRASE[event]}?")
        expl = (f"The minute hand gains 5.5 degrees per minute on the hour hand; in that "
                f"hour it makes {_fmt_num(Fraction(len(sols)))} fully qualifying pass(es), "
                f"giving {ans}.")
        pool = _clean_pool([str(len(sols) + d) for d in (1, -1, 2, -2, 3)],
                           ans, ok=lambda s: int(s) >= 0)
        if len(pool) < 3:
            continue
        params = {"kind": "clock_event_count", "event": event, "hour_start": h0,
                  "convention": "open_interval",
                  "solutions": [_fs(t) for t in sols], "answer": ans}
        return q, ans, pick3(rng, pool[:]), expl, "clock_event_count_hour", params
    return None


def _clock_count_12h(rng, diff):
    for _ in range(60):
        event = rng.choice(["coincide", "opposite", "right_angle", "right_angle"])
        start_incl = rng.random() < 0.65
        start_hour = rng.randint(0, 11)
        lo, hi = 60 * start_hour, 60 * start_hour + 720
        sols = _event_solutions(event, lo, hi, start_incl, False)
        ans = str(len(sols))
        conv = (f"counting {_h12(start_hour)}:00 at the start but not the same "
                f"time at the end"
                if start_incl else
                f"not counting {_h12(start_hour)}:00 or the same time at the end")
        q = (f"In the 12 hours starting at {_h12(start_hour)}:00, {conv}, how many "
             f"times do the hands of a clock {_EVENT_PHRASE[event]}?")
        expl = (f"The hands repeat the {_EVENT_PHRASE[event].split(' (')[0]} event "
                f"every 720/11 minutes (half that for right angles); in 12 hours with "
                f"the stated convention this occurs {ans}.")
        pool = _clean_pool([str(len(sols) + d) for d in (1, -1, 2, -2, 11, 12)],
                           ans, ok=lambda s: int(s) >= 0)
        if len(pool) < 3:
            continue
        params = {"kind": "clock_count_12h", "event": event,
                  "start_hour": start_hour, "interval_minutes": [lo, hi],
                  "start_included": start_incl, "end_included": False,
                  "solutions": [_fs(t) for t in sols], "answer": ans}
        return q, ans, pick3(rng, pool[:]), expl, "clock_count_12h", params
    return None


def _clock_mirror(rng, diff, seconds=False, reverse=False):
    for _ in range(80):
        if seconds:
            total = rng.randrange(60, 43200 - 60)
            if total % 60 == 0:
                continue
            mirror = (-total) % 43200
            given = mirror if reverse else total
            ans_total = total if reverse else mirror
            ans = _fmt_hms(ans_total)
            given_txt = _fmt_hms(given)
            pool = _clean_pool([_fmt_hms(ans_total + o) for o in
                                (-3600, -60, -1, 1, 60, 3600, -600, 600)]
                               + [_fmt_hms(given)], ans)
            q = ("A clock has no numerals. Its mirror image shows " if reverse else
                 "The actual time is ") + f"{given_txt}" + (
                     ". What is the actual time?" if reverse else
                     ". What time will the mirror image show?")
            params = {"kind": "clock_mirror", "direction":
                      "mirror_to_actual" if reverse else "actual_to_mirror",
                      "actual_seconds": total, "mirror_seconds": mirror,
                      "answer": ans}
            expl = (f"Mirror time = 11:59:60 minus the given time (i.e. 43200 seconds "
                    f"minus it, modulo 12 hours), which gives {ans}.")
        else:
            hour = rng.randint(1, 12)
            minute = rng.randrange(0, 60)
            total = (hour % 12) * 60 + minute
            if total == 0:
                continue
            mirror = (-total) % 720
            given = mirror if reverse else total
            ans_total = total if reverse else mirror
            ans = _fmt_hm(ans_total)
            given_txt = _fmt_hm(given)
            pool = _clean_pool([_fmt_hm(ans_total + o) for o in
                                (-60, -30, -10, -1, 1, 10, 30, 60, 120, -120)]
                               + [_fmt_hm(given)], ans)
            q = ("The mirror image of a clock shows " if reverse else
                 "The actual time shown by a clock is ") + f"{given_txt}" + (
                     ". What is the actual time on the clock?" if reverse else
                     ". What time will its mirror image show?")
            params = {"kind": "clock_mirror", "direction":
                      "mirror_to_actual" if reverse else "actual_to_mirror",
                      "actual_minutes": total, "mirror_minutes": mirror,
                      "answer": ans}
            expl = (f"Mirror time = 11:60 minus the given time (720 minutes minus it, "
                    f"modulo 12 hours), which gives {ans}.")
        if len(pool) < 3:
            continue
        return q, ans, pick3(rng, pool[:]), expl, "clock_mirror", params
    return None


def _gain_choice(rng, diff):
    if diff == "EASY":
        return Fraction(rng.randint(2, 5))
    return rng.choice([Fraction(3, 2), Fraction(2), Fraction(5, 2), Fraction(3),
                       Fraction(7, 2), Fraction(4), Fraction(5)])


def _clock_gain(rng, diff, subtype):
    for _ in range(80):
        g = _gain_choice(rng, diff)
        sign = rng.choice([1, 1, -1])
        verb = "gains" if sign > 0 else "loses"
        ahead = "ahead of the correct time" if sign > 0 else "behind the correct time"
        if subtype == "divergence":
            days = rng.randint(3, 7) if diff == "EASY" else rng.randint(4, 30)
            div = g * days
            ans = _fmt_duration(div)
            q = (f"A watch {verb} {_fmt_num(g)} minute(s) in a day and is set correct "
                 f"at the start. After {days} days, by how much will it be {ahead}?")
            expl = (f"In {days} days the watch {verb} {_fmt_num(g)} x {days} = "
                    f"{_fmt_num(div)} minutes, i.e. {ans}.")
            pool = _clean_pool([_fmt_duration(x) for x in
                                [div + g, div - g, div + 2 * g, div - 2 * g,
                                 div + 10, div - 10, div + 1, div - 1]], ans,
                               ok=lambda s: not s.startswith("-") and not s.startswith("0 "))
            params = {"kind": "clock_gain_loss", "subtype": subtype,
                      "gain_per_day": _fs(g), "days": days, "sign": sign,
                      "divergence_minutes": _fs(div), "answer": ans}
        elif subtype == "true_time":
            if g.denominator != 1:
                days = rng.choice([4, 6, 8, 10, 12, 14])
            else:
                days = rng.randint(3, 10)
            div = g * days
            if div.denominator != 1 or div >= 180:
                continue
            true_total = rng.randrange(60, 660)
            shown = true_total + int(div) if sign > 0 else true_total - int(div)
            if not (0 <= shown < 720):
                continue
            ans = _fmt_hm(true_total)
            q = (f"A watch {verb} {_fmt_num(g)} minute(s) in a day. It was set correct "
                 f"{days} days ago and now shows {_fmt_hm(shown)}. What is the "
                 f"correct time now?")
            expl = (f"In {days} days the watch has {'gained' if sign > 0 else 'lost'} "
                    f"{_fmt_num(div)} minutes, so the correct time is the shown time "
                    f"{'minus' if sign > 0 else 'plus'} that much, giving {ans}.")
            cand = [shown, true_total + int(div) + 10, true_total - int(div) - 10,
                    true_total + (int(g) if g.denominator == 1 else 1),
                    true_total - (int(g) if g.denominator == 1 else 1),
                    true_total + 60, true_total - 60]
            pool = _clean_pool([_fmt_hm(x) for x in cand if 0 <= x < 720], ans)
            params = {"kind": "clock_gain_loss", "subtype": subtype,
                      "gain_per_day": _fs(g), "days": days, "sign": sign,
                      "divergence_minutes": _fs(div), "shown_minutes": shown,
                      "true_minutes": true_total, "answer": ans}
        elif subtype == "rate":
            days = rng.choice([2, 3, 4, 5, 6, 7, 8, 10, 12, 14])
            div = g * days
            ans = _fmt_duration(g)
            q = (f"A watch {verb} {_fmt_duration(div)} in {days} days. How much "
                 f"does it gain or lose in one day?")
            expl = (f"Dividing {_fmt_duration(div)} equally over {days} days gives "
                    f"{ans} per day.")
            pool = _clean_pool([_fmt_duration(x) for x in
                                [g + Fraction(1, 2), g - Fraction(1, 2), g + 1,
                                 g - 1, g + 2, g * 2]], ans,
                               ok=lambda s: not s.startswith("-"))
            params = {"kind": "clock_gain_loss", "subtype": subtype,
                      "gain_per_day": _fs(g), "days": days, "sign": sign,
                      "divergence_minutes": _fs(div), "answer": ans}
        else:  # days_needed
            days = rng.randint(3, 30)
            div = g * days
            ans = f"{days} days"
            q = (f"A watch {verb} {_fmt_num(g)} minute(s) in a day. After how many "
                 f"days will it be {_fmt_duration(div)} {ahead}?")
            expl = (f"It needs {_fmt_num(div)} / {_fmt_num(g)} = {days} days to be "
                    f"{_fmt_duration(div)} {ahead}, giving {ans}.")
            pool = _clean_pool([f"{days + d} days" for d in (1, -1, 2, -2, 3, -3)],
                               ans, ok=lambda s: int(s.split()[0]) > 0)
            params = {"kind": "clock_gain_loss", "subtype": subtype,
                      "gain_per_day": _fs(g), "days": days, "sign": sign,
                      "divergence_minutes": _fs(div), "answer": ans}
        if len(pool) < 3:
            continue
        return q, ans, pick3(rng, pool[:]), expl, f"clock_gain_{subtype}", params
    return None


_CLOCK_PLANS = {
    "EASY": (["angle_small"] * 3 + ["mirror"] * 2 + ["angle_traced", "count_12h",
                "event_time", "gain_divergence"]),
    "MEDIUM": (["angle_small"] * 5 + ["angle_reflex"] * 2 + ["angle_traced"] * 2
               + ["event_time"] * 5 + ["event_count"] * 3 + ["mirror"] * 3
               + ["mirror_rev"] + ["gain_divergence"] * 3 + ["gain_true"] * 2
               + ["count_12h"] * 3),
    "HARD": (["angle_small"] * 2 + ["angle_reflex"] * 2 + ["angle_traced"]
             + ["event_time"] * 3 + ["event_count"] * 2 + ["mirror"] * 2
             + ["mirror_rev"] + ["gain_true"] * 2 + ["gain_rate", "gain_days"]
             + ["count_12h"] * 2),
    "ADVANCED": (["angle_reflex", "event_time", "event_time", "event_count",
                  "event_count", "mirror_seconds", "gain_rate", "gain_days",
                  "count_12h", "angle_small"]),
}


def _gen_clock(rng, pattern, diff):
    if pattern == "angle_small":
        return _clock_angle(rng, diff, "smaller")
    if pattern == "angle_reflex":
        return _clock_angle(rng, diff, "reflex")
    if pattern == "angle_traced":
        return _clock_traced(rng, diff)
    if pattern == "event_time":
        return _clock_event_time(rng, diff)
    if pattern == "event_count":
        return _clock_event_count(rng, diff)
    if pattern == "count_12h":
        return _clock_count_12h(rng, diff)
    if pattern == "mirror":
        return _clock_mirror(rng, diff)
    if pattern == "mirror_rev":
        return _clock_mirror(rng, diff, reverse=True)
    if pattern == "mirror_seconds":
        return _clock_mirror(rng, diff, seconds=True,
                             reverse=rng.random() < 0.5)
    if pattern == "gain_true":
        return _clock_gain(rng, diff, "true_time")
    if pattern == "gain_rate":
        return _clock_gain(rng, diff, "rate")
    if pattern == "gain_days":
        return _clock_gain(rng, diff, "days_needed")
    return _clock_gain(rng, diff, "divergence")


# ============================================================== non-verbal
_SHAPES = ["triangle", "diamond", "pentagon", "arrow", "L"]
_SHAPE_TXT = {"triangle": "triangle", "diamond": "diamond", "pentagon": "pentagon",
              "arrow": "arrow", "L": "L-shaped"}


def _nstate(shape, angle, mark="dot", fill="white"):
    return {"shape": shape, "angle": int(angle) % 360, "mark": mark,
            "fill": fill, "flip_x": False, "flip_y": False, "count": 0}


def _state_key(st):
    return json.dumps(st, sort_keys=True)


def _vary(st, **kw):
    out = deepcopy(st)
    out.update(kw)
    if "angle" in out:
        out["angle"] = int(out["angle"]) % 360
    return out


def _render_sig(st):
    # Rendered glyph signature: catches states that look identical even
    # though their parameters differ (e.g. a diamond rotated by 90 degrees
    # with a central dot, or a line mark rotated by 180 degrees).
    return glyph(st, 0, 0, 30)


def _distract_states(rng, correct, pool):
    seen = {_state_key(correct)}
    seen_render = {_render_sig(correct)}
    uniq = []
    for st in pool:
        k, rs = _state_key(st), _render_sig(st)
        if k not in seen and rs not in seen_render:
            seen.add(k)
            seen_render.add(rs)
            uniq.append(st)
    if len(uniq) < 3:
        return None
    return pick3(rng, uniq[:])


_HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 500" role="img">'
         '<rect width="920" height="500" rx="18" fill="#fff"/>'
         '<style>text{font-family:Arial,sans-serif;fill:#172554}'
         '.head{font-size:22px;font-weight:bold}.lab{font-size:18px;font-weight:bold}'
         '</style>')
_LETTERS = "ABCD"


def _box(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#f8fafc" '
            f'stroke="#94a3b8" stroke-width="2"/>')


def _lab(x, y, s):
    return f'<text x="{x}" y="{y}" text-anchor="middle" class="lab">{s}</text>'


def _svg_rotation(spec):
    c = [_HEAD, '<text x="32" y="42" class="head">Find the next orientation</text>']
    xs = [120, 320, 520]
    for i, st in enumerate(spec["sequence"]):
        c.append(glyph(st, xs[i], 175, 36) + _lab(xs[i], 245, i + 1))
    c.append('<text x="38" y="320" class="head">Choose the next figure</text>')
    for i, st in enumerate(spec["options"]):
        x = 150 + i * 210
        c.append(_box(x - 70, 345, 140, 115) + glyph(st, x, 398, 30)
                 + _lab(x, 448, _LETTERS[i]))
    return "".join(c) + "</svg>"


def _svg_reflection(spec):
    c = [_HEAD, '<text x="28" y="38" class="head">Choose the specified reflection</text>',
         _lab(150, 105, "Original"), glyph(spec["original"], 150, 215, 55),
         '<line x1="295" y1="105" x2="295" y2="320" stroke="#64748b" '
         'stroke-dasharray="8 6"/>', _lab(295, 350, spec["axis_label"])]
    for i, st in enumerate(spec["options"]):
        x = 415 + i * 135
        c.append(_box(x - 55, 140, 110, 190) + glyph(st, x, 220, 42)
                 + _lab(x, 300, _LETTERS[i]))
    return "".join(c) + "</svg>"


def _seg_line(seg, ox, oy, scale):
    x1, y1, x2, y2 = seg
    return (f'<line x1="{ox + x1 * scale:.1f}" y1="{oy + y1 * scale:.1f}" '
            f'x2="{ox + x2 * scale:.1f}" y2="{oy + y2 * scale:.1f}" '
            f'stroke="#172554" stroke-width="3"/>')


def _svg_embed(spec):
    c = [_HEAD,
         '<text x="25" y="38" class="head">Which option contains the target figure '
         'without rotation?</text>']
    c.append('<rect x="40" y="90" width="180" height="180" fill="white" '
             'stroke="#64748b" stroke-width="2"/>')
    for seg in spec["target_segments"]:
        c.append(_seg_line(seg, 55, 105, 1.5))
    c.append(_lab(130, 300, "Target"))
    for i, segs in enumerate(spec["options"]):
        x = 290 + (i % 2) * 300
        y = 70 + (i // 2) * 200
        c.append(f'<rect x="{x}" y="{y}" width="260" height="180" rx="8" '
                 f'fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
        for seg in segs:
            c.append(_seg_line(seg, x + 55, y + 15, 1.5))
        c.append(_lab(x + 130, y + 205, _LETTERS[i]))
    return "".join(c) + "</svg>"


def _mode_shapes(mode):
    if mode == 0:
        return {"circle": [0, 0, 65], "square": [-30, -30, 30, 30]}
    if mode == 1:
        return {"circle": [0, 0, 65], "triangle": [[-52, 35], [52, 35], [0, -55]]}
    if mode == 2:
        return {"circles": [[-32, 0, 55], [32, 0, 55]]}
    return {"circle": [0, 0, 70], "square": [-58, -38, -8, 12],
            "triangle": [[5, 48], [62, 8], [18, -52]]}


def _draw_mode_shapes(c, mode, shapes, x, cy):
    if mode == 2:
        for cx, cyy, r in shapes["circles"]:
            c.append(f'<circle cx="{x + cx}" cy="{cy + cyy}" r="{r}" fill="none" '
                     f'stroke="#172554" stroke-width="3"/>')
        return
    cx, cyy, r = shapes["circle"]
    c.append(f'<circle cx="{x + cx}" cy="{cy + cyy}" r="{r}" fill="none" '
             f'stroke="#172554" stroke-width="3"/>')
    if "square" in shapes:
        x1, y1, x2, y2 = shapes["square"]
        c.append(f'<rect x="{x + x1}" y="{cy + y1}" width="{x2 - x1}" height="{y2 - y1}" '
                 f'fill="none" stroke="#2563eb" stroke-width="3"/>')
    if "triangle" in shapes:
        pts = " ".join(f"{x + px},{cy + py}" for px, py in shapes["triangle"])
        c.append(f'<polygon points="{pts}" fill="none" stroke="#2563eb" stroke-width="3"/>')


def _svg_dots(spec):
    region = {0: "Inside circle, outside square", 1: "Inside circle, outside triangle",
              2: "Inside the overlap of two circles",
              3: "Inside circle, outside square and triangle"}[spec["mode"]]
    c = [_HEAD,
         '<text x="28" y="38" class="head">Choose the option placing the dot in the '
         'requested region</text>', f'<text x="28" y="72" class="lab">{region}</text>']
    for i, pos in enumerate(spec["positions"]):
        x = 125 + i * 215
        c.append(_box(x - 80, 120, 160, 210))
        _draw_mode_shapes(c, spec["mode"], spec["shapes"], x, 220)
        c.append(f'<circle cx="{x + pos[0]}" cy="{220 + pos[1]}" r="7" fill="#dc2626"/>'
                 + _lab(x, 305, _LETTERS[i]))
    return "".join(c) + "</svg>"


def _svg_count(spec):
    c = [_HEAD,
         '<text x="28" y="38" class="head">Count every triangle, including larger '
         'composites</text>']
    if spec["subtype"] == "levels":
        n = spec["levels"]
        left, top, width, height = 180, 90, 360, 300
        c.append(f'<polygon points="{left},{top + height} {left + width},{top + height} '
                 f'{left + width / 2},{top}" fill="white" stroke="#172554" stroke-width="4"/>')
        for k in range(1, n + 1):
            y = top + height * k / (n + 1)
            half = width * (1 - k / (n + 1)) / 2
            c.append(f'<line x1="{left + half}" y1="{y:.1f}" x2="{left + width - half}" '
                     f'y2="{y:.1f}" stroke="#2563eb" stroke-width="3"/>')
    else:
        d = spec["divisions"]
        apex = (360, 95)
        base_y = 390
        x1, x2 = 170, 550
        c.append(f'<polygon points="{x1},{base_y} {x2},{base_y} {apex[0]},{apex[1]}" '
                 f'fill="white" stroke="#172554" stroke-width="4"/>')
        for k in range(1, d):
            bx = x1 + (x2 - x1) * k / d
            c.append(f'<line x1="{apex[0]}" y1="{apex[1]}" x2="{bx:.1f}" y2="{base_y}" '
                     f'stroke="#2563eb" stroke-width="3"/>')
    c.append('<text x="28" y="470" class="head">How many triangles are formed?</text>')
    for i, v in enumerate(spec["option_counts"]):
        x = 525 + i * 95
        c.append(f'<rect x="{x - 38}" y="220" width="76" height="75" rx="8" '
                 f'fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>'
                 f'<text x="{x}" y="265" text-anchor="middle" class="head">{v}</text>'
                 + _lab(x, 320, _LETTERS[i]))
    return "".join(c) + "</svg>"


def _svg_pattern(spec):
    c = [_HEAD,
         '<text x="28" y="38" class="head">Complete the missing quarter of the '
         'square pattern</text>']
    cells = spec["cells"]
    centres = {"top_left": (165, 155), "top_right": (325, 155),
               "bottom_left": (165, 315), "bottom_right": (325, 315)}
    for name, (x, y) in centres.items():
        c.append(f'<rect x="{x - 70}" y="{y - 70}" width="140" height="140" '
                 f'fill="white" stroke="#64748b" stroke-width="2"/>')
        st = cells[name]
        if st is None:
            c.append(f'<text x="{x}" y="{y + 12}" text-anchor="middle" '
                     f'class="head">?</text>')
        else:
            c.append(glyph(st, x, y, 36))
    c.append('<text x="470" y="110" class="head">Options</text>')
    for i, st in enumerate(spec["options"]):
        x = 510 + i * 105
        c.append(_box(x - 45, 150, 90, 130) + glyph(st, x, 205, 26)
                 + _lab(x, 260, _LETTERS[i]))
    return "".join(c) + "</svg>"


_SVG_RENDER = {"nvr_rotation_series": _svg_rotation,
               "nvr_reflection": _svg_reflection,
               "nvr_embedded": _svg_embed,
               "nvr_dots": _svg_dots,
               "nvr_count_triangles": _svg_count,
               "nvr_pattern_completion": _svg_pattern}


def _gen_rotation(rng, diff):
    for _ in range(60):
        shape = rng.choice(_SHAPES if diff != "EASY" else ["triangle", "arrow", "L"])
        step = rng.choice({"EASY": [45, 90, 180],
                           "MEDIUM": [45, 90, 135, 180],
                           "HARD": [90, 135, 180, 270],
                           "ADVANCED": [135, 225, 270, 45]}[diff])
        start = rng.choice([0, 15, 30, 45, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330])
        mark, fill = rng.choice(["dot", "line"]), rng.choice(["white", "#172554"])
        if diff == "EASY":
            subtype = "step"
        elif diff == "MEDIUM":
            subtype = rng.choice(["step", "step", "alternate_mark"])
        else:
            subtype = rng.choice(["step", "alternate_mark", "alternate_fill"])
        other_mark = "line" if mark == "dot" else "dot"
        other_fill = "#172554" if fill == "white" else "white"

        def state_at(k, mk=None, fl=None):
            return _nstate(shape, start + k * step,
                           mark if mk is None else mk, fill if fl is None else fl)

        if subtype == "step":
            seq = [state_at(k) for k in range(3)]
            correct = state_at(3)
            rule_txt = (f"it turns {step} degrees clockwise at each step, keeping the "
                        f"same {mark} mark and shading")
        elif subtype == "alternate_mark":
            marks = [mark, other_mark, mark]
            seq = [state_at(k, mk=marks[k]) for k in range(3)]
            correct = state_at(3, mk=other_mark)
            rule_txt = (f"it turns {step} degrees clockwise at each step and its central "
                        f"mark alternates {mark}/{other_mark}")
        else:
            fills = [fill, other_fill, fill]
            seq = [state_at(k, fl=fills[k]) for k in range(3)]
            correct = state_at(3, fl=other_fill)
            rule_txt = (f"it turns {step} degrees clockwise at each step and its shading "
                        f"alternates filled/unfilled")
        pool = [_vary(correct, angle=correct["angle"] + 45),
                _vary(correct, angle=correct["angle"] + 90),
                _vary(correct, angle=correct["angle"] - step),
                _vary(correct, angle=correct["angle"] + step),
                _vary(correct, mark=other_mark if correct["mark"] == mark else mark),
                _vary(correct, fill=other_fill if correct["fill"] == fill else fill),
                _vary(correct, shape=rng.choice([s for s in _SHAPES if s != shape])),
                seq[-1]]
        distr = _distract_states(rng, correct, pool)
        if not distr:
            continue
        spec = {"subtype": subtype, "shape": shape, "start_angle": start % 360,
                "step": step, "mark": mark, "fill": fill, "sequence": seq,
                "options": [correct] + distr, "correct_state": correct}
        text = (f"In the diagram, an asymmetric {_SHAPE_TXT[shape]} figure starts at "
                f"{start} degrees and {rule_txt}. Which figure comes next?")
        expl = (f"Applying the stated turn and attribute change once more from figure 3 "
                f"gives {_TOK}.")
        return text, expl, "nvr_rotation_series", spec
    return None


def _gen_reflection(rng, diff):
    for _ in range(60):
        shape = rng.choice(["L", "arrow"])
        original = _nstate(shape, rng.choice([10, 25, 40, 55, 70, 100, 130, 160, 200, 250, 310]),
                           rng.choice(["dot", "line"]),
                           rng.choice(["white", "#172554"]))
        subtype = ("mirror_vertical" if diff == "EASY" or rng.random() < 0.5
                   else "water_horizontal")
        flip = {"flip_x": subtype == "mirror_vertical",
                "flip_y": subtype == "water_horizontal"}
        correct = _vary(original, **flip)
        other_flip = {"flip_x": not flip["flip_x"], "flip_y": not flip["flip_y"]}
        # NOTE: no angle+180 variant of the correct flip: flip_x rotated by
        # 180 degrees renders identically to flip_y (and vice versa), which
        # is already the opposite-flip distractor.
        pool = [deepcopy(original), _vary(original, **other_flip),
                _vary(correct, angle=correct["angle"] + 90),
                _vary(correct, mark="line" if correct["mark"] == "dot" else "dot"),
                _vary(correct, fill="#172554" if correct["fill"] == "white" else "white")]
        distr = _distract_states(rng, correct, pool)
        if not distr:
            continue
        axis_label = "vertical mirror" if subtype == "mirror_vertical" else "water (horizontal)"
        kind_txt = "mirror image" if subtype == "mirror_vertical" else "water image"
        spec = {"subtype": subtype, "original": original, "axis":
                "vertical" if subtype == "mirror_vertical" else "horizontal",
                "axis_label": axis_label, "options": [correct] + distr,
                "correct_state": correct}
        text = (f"In the diagram, which option is the {kind_txt} of the original "
                f"{_SHAPE_TXT[shape]} figure shown at an orientation of "
                f"{original['angle']} degrees with a {original['mark']} mark, keeping "
                f"its shading and central mark unchanged?")
        expl = (f"Reflecting across the {'vertical' if subtype == 'mirror_vertical' else 'horizontal'} "
                f"dashed line reverses the figure left-to-right "
                f"{'(top-to-bottom)' if subtype == 'water_horizontal' else ''} while shading "
                f"and mark stay the same; that figure is {_TOK}.")
        return text, expl, "nvr_reflection", spec
    return None


def _seg(a, b):
    p, q = sorted([list(a), list(b)])
    return [p[0], p[1], q[0], q[1]]


def _segset(segs):
    return {tuple(sorted([(s[0], s[1]), (s[2], s[3])])) for s in segs}


_P = {"TL": (0, 0), "TR": (100, 0), "BR": (100, 100), "BL": (0, 100),
      "C": (50, 50), "TM": (50, 0), "BM": (50, 100), "LM": (0, 50), "RM": (100, 50)}
_SQ = [_seg(_P["TL"], _P["TR"]), _seg(_P["TR"], _P["BR"]),
       _seg(_P["BR"], _P["BL"]), _seg(_P["BL"], _P["TL"])]
_DIAG_RISE = _seg(_P["BL"], _P["TR"])
_DIAG_FALL = _seg(_P["TL"], _P["BR"])
_MID_V = _seg(_P["TM"], _P["BM"])
_MID_H = _seg(_P["LM"], _P["RM"])


def _gen_embed(rng, diff):
    for _ in range(60):
        subtype = rng.choice(["square_diag_rising", "square_diag_falling",
                              "square_both_diagonals", "triangle_half"])
        if subtype == "square_diag_rising":
            target = _SQ + [_DIAG_RISE]
            extra = [_MID_V]
            distr_pool = [_SQ + [_DIAG_FALL], _SQ + [_MID_V], _SQ[:-1] + [_DIAG_RISE],
                          _SQ + [_seg(_P["LM"], _P["TR"])]]
        elif subtype == "square_diag_falling":
            target = _SQ + [_DIAG_FALL]
            extra = [_MID_H]
            distr_pool = [_SQ + [_DIAG_RISE], _SQ + [_MID_H], _SQ[1:] + [_DIAG_FALL],
                          _SQ + [_seg(_P["TL"], _P["RM"])]]
        elif subtype == "square_both_diagonals":
            target = _SQ + [_DIAG_RISE, _DIAG_FALL]
            extra = [_MID_V]
            distr_pool = [_SQ + [_DIAG_RISE], _SQ + [_DIAG_FALL],
                          _SQ + [_MID_V, _MID_H], _SQ[:-1] + [_DIAG_RISE, _DIAG_FALL]]
        else:
            target = [_seg(_P["TL"], _P["BL"]), _seg(_P["BL"], _P["BR"]), _DIAG_RISE]
            extra = [_seg(_P["TL"], _P["TR"])]
            distr_pool = [_SQ + [_DIAG_FALL], _SQ + [_MID_V],
                          [_DIAG_RISE, _seg(_P["TL"], _P["BL"])],
                          [_seg(_P["TL"], _P["TR"]), _seg(_P["TR"], _P["BR"]), _DIAG_FALL]]
        target_set = _segset(target)
        correct = target + [s for s in extra if tuple(sorted([(s[0], s[1]), (s[2], s[3])])) not in target_set]
        # exactly one option (the correct one) may be a superset of the target
        distr = []
        rng.shuffle(distr_pool)
        for cand in distr_pool:
            if target_set <= _segset(cand):
                continue
            key = json.dumps(sorted(_segset(cand)))
            if key in {json.dumps(sorted(_segset(d))) for d in distr}:
                continue
            distr.append(cand)
            if len(distr) == 3:
                break
        if len(distr) < 3 or target_set <= _segset(distr[0]):
            continue
        spec = {"subtype": subtype, "target_segments": target,
                "options": [correct] + distr, "correct_state": correct}
        _desc = {"square_diag_rising": "a square with the diagonal rising from "
                 "bottom-left to top-right",
                 "square_diag_falling": "a square with the diagonal falling from "
                 "top-left to bottom-right",
                 "square_both_diagonals": "a square with both diagonals",
                 "triangle_half": "the triangle formed by the left side, the "
                 "bottom side and the rising diagonal of a square"}[subtype]
        _tmpl = rng.choice([
            f"In the same orientation, which option in the diagram contains {_desc}, "
            f"as shown in the target figure on the left?",
            f"Which figure, in the diagram, embeds {_desc} without rotation, matching "
            f"the target on the left?",
            f"Find the option containing, in the same orientation, {_desc} (the "
            f"target figure on the left).",
        ])
        text = _tmpl
        expl = (f"Only {_TOK} contains every segment of the target figure; each other "
                f"option omits, moves or reverses at least one required segment.")
        return text, expl, "nvr_embedded", spec
    return None


def _pt_seg_dist(px, py, seg):
    x1, y1, x2, y2 = seg
    dx, dy = x2 - x1, y2 - y1
    if dx == dy == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _mode_boundaries(mode, shapes):
    segs, circles = [], []
    if mode == 2:
        for cx, cy, r in shapes["circles"]:
            circles.append((cx, cy, r))
        return segs, circles
    cx, cy, r = shapes["circle"]
    circles.append((cx, cy, r))
    if "square" in shapes:
        x1, y1, x2, y2 = shapes["square"]
        corners = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        segs += [[corners[i][0], corners[i][1], corners[(i + 1) % 4][0],
                  corners[(i + 1) % 4][1]] for i in range(4)]
    if "triangle" in shapes:
        tri = shapes["triangle"]
        segs += [[tri[i][0], tri[i][1], tri[(i + 1) % 3][0], tri[(i + 1) % 3][1]]
                 for i in range(3)]
    return segs, circles


def _in_circle(px, py, c):
    return (px - c[0]) ** 2 + (py - c[1]) ** 2 < c[2] ** 2


def _in_rect(px, py, r):
    return r[0] < px < r[2] and r[1] < py < r[3]


def _in_tri(px, py, tri):
    def sign(ax, ay, bx, by, cx, cy):
        return (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)
    d1 = sign(px, py, *tri[0], *tri[1])
    d2 = sign(px, py, *tri[1], *tri[2])
    d3 = sign(px, py, *tri[2], *tri[0])
    return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))


def _in_region(mode, shapes, px, py):
    if mode == 0:
        return _in_circle(px, py, shapes["circle"]) and not _in_rect(px, py, shapes["square"])
    if mode == 1:
        return _in_circle(px, py, shapes["circle"]) and not _in_tri(px, py, shapes["triangle"])
    if mode == 2:
        return all(_in_circle(px, py, c) for c in shapes["circles"])
    return (_in_circle(px, py, shapes["circle"]) and not _in_rect(px, py, shapes["square"])
            and not _in_tri(px, py, shapes["triangle"]))


_REGION_TXT = {0: "inside the circle but outside the square",
               1: "inside the circle but outside the triangle",
               2: "inside the overlap of both circles",
               3: "inside the circle but outside both the square and the triangle"}


def _gen_dots(rng, diff):
    for _ in range(60):
        mode = rng.choice([0, 1, 2] if diff == "EASY" else [0, 1, 2, 3]
                          if diff == "MEDIUM" else [1, 2, 3, 3, 0])
        shapes = _mode_shapes(mode)
        segs, circles = _mode_boundaries(mode, shapes)
        inside, outside = [], []
        for px in range(-80, 85, 5):
            for py in range(-75, 80, 5):
                if any(abs(math.hypot(px - cx, py - cy) - r) < 9 for cx, cy, r in circles):
                    continue
                if any(_pt_seg_dist(px, py, s) < 9 for s in segs):
                    continue
                (inside if _in_region(mode, shapes, px, py) else outside).append([px, py])
        if len(inside) < 3 or len(outside) < 3:
            continue
        if diff in ("HARD", "ADVANCED"):
            inside.sort(key=lambda p: min(_pt_seg_dist(p[0], p[1], s) for s in segs)
                        if segs else 0)
            correct_pos = rng.choice(inside[:max(1, len(inside) // 3)])
        else:
            correct_pos = rng.choice(inside)
        distr = []
        pool = outside[:]
        rng.shuffle(pool)
        for p in pool:
            if p not in distr and p != correct_pos:
                distr.append(p)
            if len(distr) == 3:
                break
        if len(distr) < 3:
            continue
        spec = {"mode": mode, "shapes": shapes,
                "region": _REGION_TXT[mode],
                "positions": [correct_pos] + distr,
                "correct_position": correct_pos}
        text = rng.choice([
            f"In which figure in the diagram is the red dot placed {_REGION_TXT[mode]}?",
            f"Which diagram has its red dot placed {_REGION_TXT[mode]}?",
            f"Choose the figure whose red dot lies {_REGION_TXT[mode]}.",
        ])
        expl = (f"In {_TOK} the dot lies {_REGION_TXT[mode]}; in every other figure "
                f"it is outside the required region.")
        return text, expl, "nvr_dots", spec
    return None


def _gen_count(rng, diff):
    for _ in range(60):
        subtype = "levels" if diff == "EASY" or rng.random() < 0.5 else "fan"
        if subtype == "levels":
            n = rng.randint(2, 3) if diff == "EASY" else rng.randint(3, 5) \
                if diff == "MEDIUM" else rng.randint(4, 7)
            ans = n + 1
            spec = {"subtype": subtype, "levels": n, "divisions": None,
                    "answer_count": ans}
            rule = (f"each of the {n} internal lines parallel to the base, together "
                    f"with the base itself, forms one triangle with the apex, giving "
                    f"{ans} triangles")
        else:
            d = rng.randint(2, 3) if diff == "EASY" else rng.randint(3, 5) \
                if diff == "MEDIUM" else rng.randint(4, 6)
            ans = d * (d + 1) // 2
            spec = {"subtype": subtype, "levels": None, "divisions": d,
                    "answer_count": ans}
            rule = (f"the apex rays divide the base into {d} parts, and any two of "
                    f"the {d + 1} rays with the base between them form a triangle: "
                    f"{d}({d}+1)/2 = {ans} triangles")
        counts = _clean_pool([ans, ans + 1, ans + 2, ans - 1, ans + 3], ans,
                             ok=lambda v: v >= 1)
        if len(counts) < 3:
            continue
        spec["option_counts"] = [ans] + pick3(rng, counts[:])
        if subtype == "levels":
            _fig = f"a triangle divided by {n} line(s) parallel to its base"
        else:
            _fig = f"a triangle whose base is divided into {d} parts by lines from its apex"
        text = rng.choice([
            f"Count every triangle in the diagram ({_fig}), including triangles made "
            f"up of smaller triangles. How many triangles are there?",
            f"In the figure showing {_fig}, how many triangles are formed in total, "
            f"counting larger triangles made up of smaller ones?",
        ])
        expl = f"In the diagram, {rule}; that figure is {_TOK}."
        return text, expl, "nvr_count_triangles", spec
    return None


def _gen_pattern(rng, diff):
    for _ in range(60):
        shape = rng.choice(["L", "arrow", "triangle", "pentagon"])
        step = rng.choice([45, 90, 135, 180])
        start = rng.choice([0, 30, 45, 60, 90, 150, 210, 270])
        subtype = ("rotation_grid" if diff in ("EASY", "MEDIUM") or rng.random() < 0.5
                   else "rotation_mark_shading_grid")
        if subtype == "rotation_grid":
            mark = rng.choice(["dot", "line"])
            fill = rng.choice(["white", "#172554"])
            cells = {"top_left": _nstate(shape, start, mark, fill),
                     "top_right": _nstate(shape, start + step, mark, fill),
                     "bottom_left": _nstate(shape, start + step, mark, fill),
                     "bottom_right": None}
            correct = _nstate(shape, start + 2 * step, mark, fill)
            rule = (f"the angle increases by {step} degrees across each row and down "
                    f"each column, with shape, mark and shading unchanged")
        else:
            cells = {"top_left": _nstate(shape, start, "dot", "white"),
                     "top_right": _nstate(shape, start + step, "line", "white"),
                     "bottom_left": _nstate(shape, start + step, "dot", "#172554"),
                     "bottom_right": None}
            correct = _nstate(shape, start + 2 * step, "line", "#172554")
            rule = (f"the angle increases by {step} degrees across each row and down "
                    f"each column, the mark changes dot to line across each row, and "
                    f"the shading becomes filled in the bottom row")
        pool = [_vary(correct, angle=correct["angle"] + 45),
                _vary(correct, angle=correct["angle"] - step),
                _vary(correct, angle=correct["angle"] + step),
                _vary(correct, mark="line" if correct["mark"] == "dot" else "dot"),
                _vary(correct, fill="#172554" if correct["fill"] == "white" else "white"),
                _vary(correct, shape=rng.choice([s for s in _SHAPES if s != shape]))]
        distr = _distract_states(rng, correct, pool)
        if not distr:
            continue
        spec = {"subtype": subtype, "shape": shape, "start_angle": start % 360,
                "step": step, "cells": cells, "options": [correct] + distr,
                "correct_state": correct}
        text = (f"The diagram shows a square pattern of {_SHAPE_TXT[shape]} quarters "
                f"starting at {start} degrees, with its bottom-right quarter missing. "
                f"Which option completes the pattern by continuing the row and "
                f"column changes (a {step}-degree increase at each step) in the "
                f"other quarters?")
        expl = f"In the pattern, {rule}; the missing quarter is {_TOK}."
        return text, expl, "nvr_pattern_completion", spec
    return None


_NVR_GEN = {"rotation": _gen_rotation, "reflection": _gen_reflection,
            "embed": _gen_embed, "dots": _gen_dots, "count": _gen_count,
            "pattern": _gen_pattern}
_NVR_FIELD = {"nvr_count_triangles": "option_counts", "nvr_dots": "positions"}


def _emit_nvr(cands, rng, diff, made_idx, text, expl, family, spec):
    slug = "non-verbal-reasoning"
    field = _NVR_FIELD.get(family, "options")
    items = spec[field]
    if len(items) != 4 or len({json.dumps(x, sort_keys=True) for x in items}) != 4:
        return False
    correct_item = deepcopy(items[0])
    before = len(cands)
    row = add_reason(cands, slug, diff, text, _TOK, _TOK_D, expl, family,
                     params={"kind": family, "state": deepcopy(spec)},
                     rng=rng, score=_score(diff, made_idx))
    if row is None or len(cands) == before:
        return False
    idx = "ABCD".index(row["correct_option"])
    rest = [deepcopy(x) for x in items[1:]]
    rng.shuffle(rest)
    final_items = []
    it = iter(rest)
    for pos in range(4):
        final_items.append(deepcopy(correct_item) if pos == idx else next(it))
    final_spec = deepcopy(spec)
    final_spec[field] = final_items
    final_spec["correct_index"] = idx
    final_spec["correct_option"] = row["correct_option"]
    if field == "options":
        final_spec.setdefault("correct_state", correct_item)
    n = sum(1 for c in cands if c["chapter_slug"] == slug)
    filename = f"rea-nvr-{n:03d}.svg"
    url = f"/question-assets/non-verbal-reasoning/{filename}"
    answer_text = f"Figure {row['correct_option']} (shown in diagram)"
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / filename).write_text(_SVG_RENDER[family](final_spec), encoding="utf-8")
    row["options"] = {k: f"Figure {k} (shown in diagram)" for k in "ABCD"}
    row["explanation"] = row["explanation"].replace(_TOK, answer_text)
    assert _TOK not in row["explanation"] and answer_text in row["explanation"]
    row["image_url"] = url
    row["_params"] = {"kind": family, "state": final_spec,
                      "correct_index": idx,
                      "correct_option": row["correct_option"],
                      "answer": answer_text, "image_url": url}
    return True


_NVR_PLANS = {
    "EASY": (["rotation"] * 2 + ["reflection"] * 2 + ["embed"] + ["dots"] * 2
             + ["count", "pattern"]),
    "MEDIUM": (["rotation"] * 4 + ["reflection"] * 5 + ["embed"] * 5
               + ["dots"] * 5 + ["count"] * 5 + ["pattern"] * 5),
    "HARD": (["rotation"] * 4 + ["reflection"] * 3 + ["embed"] * 3
             + ["dots"] * 3 + ["count"] * 3 + ["pattern"] * 3),
    "ADVANCED": (["rotation"] * 2 + ["reflection"] + ["embed"] * 2
                 + ["dots"] * 2 + ["count"] * 2 + ["pattern"]),
}


# --------------------------------------------------------------------- build
def build():
    cands = []
    # clock-recorded
    seen = set()
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        plan = _CLOCK_PLANS[diff]
        assert len(plan) == NEW_QUOTAS["clock-recorded"][diff], (diff, len(plan))
        rng = random.Random(20261209 + 7001)
        for made, pattern in enumerate(plan):
            for _attempt in range(200):
                out = _gen_clock(rng, pattern, diff)
                if not out:
                    continue
                text, ans, distr, expl, family, params = out
                norm = " ".join(text.strip().split())
                sig = norm + "|" + ans
                if norm in seen or sig in seen:
                    continue
                before = len(cands)
                row = add_reason(cands, "clock-recorded", diff, text, ans, distr,
                                 expl, family, params=params, rng=rng,
                                 score=_score(diff, made))
                if row is None or len(cands) == before:
                    continue
                seen.add(norm)
                seen.add(sig)
                break
            else:
                raise RuntimeError(f"stuck clock {diff} {pattern} #{made}")
    # non-verbal-reasoning
    seen_nvr = set()
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        plan = _NVR_PLANS[diff]
        assert len(plan) == NEW_QUOTAS["non-verbal-reasoning"][diff], (diff, len(plan))
        rng = random.Random(20261209 + 7002)
        for made, kind in enumerate(plan):
            for _attempt in range(300):
                out = _NVR_GEN[kind](rng, diff)
                if not out:
                    continue
                text, expl, family, spec = out
                norm = " ".join(text.strip().split())
                sig = norm + "|" + json.dumps(spec, sort_keys=True)
                if sig in seen_nvr or norm in seen_nvr:
                    continue
                if _emit_nvr(cands, rng, diff, made, text, expl, family, spec):
                    seen_nvr.add(sig)
                    seen_nvr.add(norm)
                    break
            else:
                raise RuntimeError(f"stuck nvr {diff} {kind} #{made}")
    return cands


clock_candidates = build  # alias; build() regenerates deterministically
non_verbal_reasoning_candidates = build
candidates = build
generate_candidates = build


def _main():
    cands = build()
    from collections import Counter
    texts = [c["question_text"] for c in cands]
    assert len(texts) == len(set(texts)), "duplicate texts"
    for c in cands:
        opts = list(c["options"].values())
        assert len(set(opts)) == 4, c
        ans = c["options"][c["correct_option"]]
        assert ans in c["explanation"], c
        assert c["_params"].get("kind"), c
        lo, hi = {"EASY": (0, 1), "MEDIUM": (2, 3), "HARD": (4, 5),
                  "ADVANCED": (6, 99)}[c["difficulty"]]
        assert lo <= c["_score"] <= hi, c
        if c["chapter_slug"] == "non-verbal-reasoning":
            assert c["options"] == {k: f"Figure {k} (shown in diagram)" for k in "ABCD"}, c
            assert c["_params"]["answer"] == ans, c
            assert c["_params"]["correct_index"] == "ABCD".index(c["correct_option"]), c
            path = ASSETS / Path(c["image_url"]).name
            assert path.is_file(), path
            svg = path.read_text(encoding="utf-8")
            ET.fromstring(svg)
            for letter in "ABCD":
                assert f">{letter}</text>" in svg, (path, letter)
    for slug in SLUGS:
        got = Counter(c["difficulty"] for c in cands if c["chapter_slug"] == slug)
        for d, want in NEW_QUOTAS[slug].items():
            assert got[d] == want, (slug, d, got[d], want)
        fams = Counter(c["_family"] for c in cands if c["chapter_slug"] == slug)
        print(slug, dict(got), "total", sum(got.values()))
        for fam, n in sorted(fams.items()):
            print(f"  {fam}: {n}")
    nvr = [c for c in cands if c["chapter_slug"] == "non-verbal-reasoning"]
    print("NVR images:", len(nvr),
          nvr[0]["image_url"], "->", nvr[-1]["image_url"])
    print("TOTAL", len(cands))


if __name__ == "__main__":
    _main()
