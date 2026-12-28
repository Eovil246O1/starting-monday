#!/usr/bin/env python3
"""Starting Monday: all the arithmetic, so that no result is ever estimated by hand.

    python3 plan_engine.py horizon|progress|chart|month|check|fit|place < input.json

Input and output are JSON. Documents go in exactly as they are saved:

    {"documents": {"profile/main": {...}, "goals/run": {...}, "steps/...": {...}}, ...}

Documents can also come from files that the database tools saved, one document per line:

    python3 plan_engine.py progress goals=goals.txt steps=steps.txt < input.json

horizon   {"today", "year": null}     -> {"firstWeek": "2027-01-18", "plannedUntil": "2027-12-31"}
progress  also needs "today"          -> {"goals": {"<goalId>": {completion, ...}}}
chart     also "today", "show"     -> {"shown": ["<goalId>"], "drawing": "<div ...", "text": "..."}
month     also needs "today"          -> {"goals": {...}, "attention": [...], "best": "run"}
check     needs only the documents    -> {"problems": ["goals/run: deadline: ..."]}
fit       also needs "start", "busy"  -> {"months": [...], "goals": [...]}
place     also "start", "end", "busy" -> {"placed": [...], "unplaced": [...]}

"start" is a date, or the present moment (2027-01-06T20:45): nothing is placed before it.

"show" is "overview" for all active goals, or a list of goal IDs. With a list, "gain" can be a text
such as "gained today, {points}": it says how far a goal has moved since its saved "progress".
"done", such as "{count} done so far", adds how many steps of each goal are done.

"busy" is what is in the calendar: [{"start", "end", "allDay": false, "free": false}].

Exit code 0, or 2 with {"error": "<code>", "detail": "<what is wrong>"}.
Python 3.9 or later, standard library only. All times are local, without a time zone.
"""
import copy
import html
import json
import math
import re
import sys
from datetime import date, datetime, timedelta
from fractions import Fraction

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
KINDS = ("work", "free", "vacation")
STYLES = ("plan", "heart", "support")  # support: deeply personal, nothing is planned or counted
GOAL_STATUS = ("active", "paused", "postponed", "finished", "dropped")
STEP_STATE = ("planned", "booked", "done", "partly", "unanswered", "missed", "dropped", "no_room")
TRACK = ("behind", "no_news", "ahead", "on_track", "paused", "postponed", "finished", "dropped")
CONFIDENCE = ("sure", "likely", "doubtful")
ENTRY_TYPE = ("started", "done", "partly", "missed", "moved", "changed", "milestone", "note", "finished")

BEHIND_AFTER_DAYS = 7
AHEAD_BY_DAYS = 14
PLAN_PERCENT = 85       # the rest of the available time stays free as slack
TOO_BIG_PERCENT = 40    # with less than this share of its time left, a goal has no room
CALENDAR_DAYS = 28      # how far ahead the calendar says something about free time
GRID_MINUTES = 15       # steps start on the quarter hour
STEPS_PER_DAY = 1       # the calm pace, unless the profile says otherwise
BREAK_MINUTES = 60      # between two steps on the same day
MONTH_DAYS = 28         # how far the monthly look back reaches
ENOUGH_ANSWERS = 2      # fewer steps with an answer say nothing about a goal
GOOD_SHARE = 0.75       # a goal with less of its steps done needs attention
NEXT_YEAR_FROM = 10     # from October on, this year alone is too short to plan


class EngineError(Exception):
    """Something the caller has to fix first. `code` is stable, `detail` is for reading."""

    def __init__(self, code, detail=""):
        super().__init__("%s: %s" % (code, detail))
        self.code = code
        self.detail = detail


# --- dates -----------------------------------------------------------------

def _date(text):
    if not isinstance(text, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        raise EngineError("bad_date", "%r is not a date like 2027-01-06" % (text,))
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise EngineError("bad_date", "%s does not exist" % text)


def _moment(text):
    if not isinstance(text, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?", text):
        raise EngineError("bad_time", "%r is not a local time like 2027-01-06T18:30, without an offset"
                          % (text,))
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        raise EngineError("bad_time", "%s does not exist" % text)


def _start(text):
    """The first moment that counts, from a moment or a date."""
    return _moment(text) if isinstance(text, str) and "T" in text else _at(_date(text), "00:00")


def _at(day, clock):
    hours, minutes = clock.split(":")  # "24:00" becomes the start of the next day
    return datetime(day.year, day.month, day.day) + timedelta(hours=int(hours), minutes=int(minutes))


def _months(first, last):
    """Every month from one date to another, both included, as '2027-01'."""
    year, month, out = first.year, first.month, []
    while (year, month) <= (last.year, last.month):
        out.append("%04d-%02d" % (year, month))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return out


# --- horizon ---------------------------------------------------------------

def horizon(today, year=None):
    """When a new plan starts and how far it reaches. `year` only if the user named one.

    Goals go on until they are reached, but a plan never looks further than the end of a year."""
    now = _date(today)
    if year is not None and year < now.year:
        raise EngineError("year_over", "%s is over, today is %s" % (year, now))
    until = year or now.year + (now.month >= NEXT_YEAR_FROM)
    monday = _monday_from(now)
    if monday.year > until:  # only a few days are left of the year the user named
        until += 1
    if until > now.year and (year or now.month == 12):
        monday = _monday_from(date(until, 1, 1))
    return {"firstWeek": monday.isoformat(), "plannedUntil": date(until, 12, 31).isoformat()}


def _monday_from(day):
    return day + timedelta(days=-day.weekday() % 7)


# --- progress --------------------------------------------------------------

def progress(goal, steps, today):
    """Level of completion and status of one goal. `steps` are the steps of this goal only."""
    now = _date(today)
    counted = [s for s in steps if s["state"] != "dropped"]
    done = sum(1 for s in counted if s["state"] in ("done", "partly"))
    later = sum(n for month, n in (goal.get("estimatedSteps") or {}).items() if month >= today[:7])
    total = len(counted) + later
    if _personal(goal):
        completion = None
    elif goal["status"] == "finished":
        completion = 100
    elif goal.get("measure"):
        completion = _measured(goal["measure"])
    else:
        completion = done * 100 // total if total else 0
    return {"completion": completion, "stepsDone": done, "stepsTotal": total,
            "track": _track(goal, counted, now, completion)}


# --- chart -----------------------------------------------------------------
GAIN_TEXT = "gained today, {points}"
DONE_TEXT = "{count} done so far"
BAR_BLOCKS = 10  # characters in a bar made of text

# The finished picture comes first. It only moves where nobody has asked for less motion.
CHART_STYLE = """
.sm-chart{box-sizing:border-box;max-width:560px;padding:18px 20px;border-radius:14px;background:#f1f3ff;color:#11142a;font:16px/1.4 Figtree,system-ui,sans-serif;overflow-wrap:anywhere}
.sm-chart .sm-goal+.sm-goal{margin-top:16px}
.sm-chart .sm-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px}
.sm-chart .sm-title{min-width:0;font-weight:600}
.sm-chart .sm-percent{flex:none;overflow-wrap:normal;font-weight:800;font-variant-numeric:tabular-nums}
.sm-chart .sm-bar{display:flex;height:12px;margin-top:8px;border-radius:6px;overflow:hidden;background:#cfd6f7}
.sm-chart .sm-now{flex:none;background:#1c3fdc}
.sm-chart .sm-new{flex:none;background:#00b894}
.sm-chart .sm-soft{margin-top:6px;font-size:15px;color:#50546b}
.sm-chart .sm-soft b{display:inline-block;color:#0c6b35}
@media (prefers-color-scheme: dark){
.sm-chart{background:#181d31;color:#f1f3fb}
.sm-chart .sm-bar{background:#313a5e}
.sm-chart .sm-now{background:#8ba2ff}
.sm-chart .sm-new{background:#6fdc98}
.sm-chart .sm-soft{color:#b3b9cf}
.sm-chart .sm-soft b{color:#6fdc98}
}
@media (prefers-reduced-motion: no-preference){
.sm-chart .sm-now{animation:sm-grow .7s ease-out both}
.sm-chart .sm-new{animation:sm-grow .6s .8s ease-out both}
.sm-chart .sm-gain{animation:sm-fade .3s 1.1s both}
.sm-chart .sm-gain b{animation:sm-pop .7s 1.3s both}
@keyframes sm-grow{from{width:0}}
@keyframes sm-fade{from{opacity:0}}
@keyframes sm-pop{0%{transform:scale(.3)}55%{transform:scale(1.9)}100%{transform:scale(1)}}
}
"""


def chart(goals, steps, today, show, gain=None, done=None):
    """The same progress twice: a finished drawing (HTML), and text for apps that can't show one."""
    overview = show == "overview"
    if overview:
        chosen = sorted((g for g in goals if g["status"] == "active" and g.get("style") != "support"),
                        key=lambda g: (g["importance"] != "top", g["order"]))
    else:
        by_id = {g["goalId"]: g for g in goals}
        unknown = [goal_id for goal_id in show if goal_id not in by_id]
        if unknown:
            raise EngineError("unknown_goal", ", ".join(unknown))
        chosen = [g for g in map(by_id.get, show) if not _personal(g) and g["status"] in ("active", "finished")]
    if not chosen:
        return {"shown": [], "drawing": None, "text": ""}
    if gain and "{points}" not in gain:
        gain = GAIN_TEXT
    if done and "{count}" not in done:
        done = DONE_TEXT
    drawn, written = [], []
    for g in chosen:
        mine = [s for s in steps if s["goalId"] == g["goalId"]]
        title = _one_line(g["title"])
        if _personal(g):
            following = _next_title(mine, today)
            drawn.append(_draw_moment(title, following))
            written.append("**%s**" % title + ("\n" + following if following else ""))
            continue
        fresh = progress(g, mine, today)
        now, before = fresh["completion"], _before(g, fresh)
        points = now - before if gain and not overview and before is not None else 0
        # Most steps don't move the percentage, but every one of them moves this number.
        count = _one_line(done).replace("{count}", str(fresh["stepsDone"])) if done and fresh["stepsDone"] else ""
        drawn.append(_draw_goal(title, now, points, gain, count))
        written.append("**%s**\n%s %d%%" % (title, _text_bar(now), now)
                       + ("\n*%s*" % _one_line(gain).replace("{points}", "+%d" % points) if points > 0 else "")
                       + ("\n✓ %s" % count if count else ""))
    return {"shown": [g["goalId"] for g in chosen],
            "drawing": '<div class="sm-chart"><style>%s</style>%s</div>' % (CHART_STYLE, "".join(drawn)),
            "text": "\n\n".join(written)}


def _before(goal, fresh):
    """Where the bar stood before this report, or None when nothing is saved."""
    saved = goal.get("progress") or {}
    if goal.get("measure") or not fresh["stepsTotal"]:
        return saved.get("completion")
    # The total shrinks when a month with estimated steps is over. That alone is no gain.
    done = saved.get("stepsDone")
    return None if done is None else done * 100 // fresh["stepsTotal"]


def _one_line(text):
    return " ".join(text.split())


def _next_title(steps, today):
    ahead = [s for s in steps if s["state"] == "booked" and s.get("plannedStart") and s["plannedStart"][:10] >= today]
    return _one_line(min(ahead, key=lambda s: s["plannedStart"])["title"]) if ahead else ""


def _text_bar(percent):
    """Only nothing at all is empty, and only the whole way is full."""
    filled = (percent + BAR_BLOCKS // 2) // BAR_BLOCKS
    if 0 < percent < 100:
        filled = max(1, min(BAR_BLOCKS - 1, filled))
    return "▓" * filled + "░" * (BAR_BLOCKS - filled)


def _draw_moment(title, following):
    line = '<div class="sm-soft" dir="auto">%s</div>' % html.escape(following) if following else ""
    return '<div class="sm-goal"><div class="sm-title" dir="auto">%s</div>%s</div>' % (html.escape(title), line)


def _draw_goal(title, now, points, gain, count=""):
    title, new, line = html.escape(title), "", ""
    if points > 0:
        new = '<div class="sm-new" style="width:%d%%"></div>' % points
        words = html.escape(_one_line(gain)).replace("{points}", "<b>+%d</b>" % points)
        line = '<div class="sm-soft sm-gain" dir="auto"><em>%s</em></div>' % words
    if count:
        line += '<div class="sm-soft" dir="auto">✓ %s</div>' % html.escape(count)
    return ('<div class="sm-goal"><div class="sm-head"><div class="sm-title" dir="auto">%s</div>'
            '<div class="sm-percent">%d%%</div></div><div class="sm-bar" role="img" aria-label="%s: %d%%">'
            '<div class="sm-now" style="width:%d%%"></div>%s</div>%s</div>'
            % (title, now, title, now, now - max(points, 0), new, line))


def _personal(goal):
    """Relationships and deeply personal goals: no level of completion, never behind."""
    return goal.get("style", "plan") != "plan"


def _measured(m):
    share = (m["current"] - m["start"]) / (m["target"] - m["start"])
    # Rounded down, so that 100 always means the target was reached.
    return max(0, min(100, math.floor(round(share * 100, 6))))


def _track(goal, steps, now, completion):
    if goal["status"] != "active":
        return goal["status"]
    if _personal(goal):
        return "on_track"
    if _date(goal["deadline"]) < now and completion < 100:
        return "behind"
    milestones = goal.get("milestones") or []
    late = any(not m["doneOn"] and (now - _date(m["due"])).days > BEHIND_AFTER_DAYS
               for m in milestones)
    past = _outcomes(steps, now)
    missed, share = _share(past, "missed", now, 28)
    if late or (missed > 1 and share > 0.25):  # one bad day is not "behind"
        return "behind"
    # Silence stays "no news" when nothing was booked after it, so count back from the last step.
    recent = any((now - day).days < 14 for day, _ in past)
    silent, share = _share(past, "unanswered", now if recent or not past else max(past)[0], 14)
    if silent > 1 and share > 0.5:
        return "no_news"
    reached = [m for m in milestones if m["doneOn"]]
    if reached:
        last = max(reached, key=lambda m: (m["doneOn"], m["due"]))
        if (_date(last["due"]) - _date(last["doneOn"])).days >= AHEAD_BY_DAYS:
            return "ahead"
    return "on_track"


def _outcomes(steps, now):
    """(day, state) of every step that is over. Without an answer it is unanswered, even if nobody asked."""
    out = []
    for s in steps:
        day = _date((s.get("plannedStart") or s["weekOf"])[:10]) + timedelta(days=(s.get("days") or 1) - 1)
        if s["state"] in ("done", "partly", "missed", "unanswered") and day <= now:
            out.append((day, s["state"]))
        elif s["state"] == "booked" and day < now:
            out.append((day, "unanswered"))
    return out


def _share(outcomes, state, last, days):
    """How many of the outcomes in the days up to `last` are in this state, and their share."""
    states = [found for day, found in outcomes if (last - day).days < days]
    n = states.count(state)
    return n, n / len(states) if states else 0


# --- month -----------------------------------------------------------------

def month(goals, steps, today):
    """What happened to every active goal in the four weeks before today, and which one needs attention."""
    now = _date(today)
    first, last = now - timedelta(days=MONTH_DAYS), now - timedelta(days=1)
    found, attention, best = {}, [], []
    for g in goals:
        if g["status"] != "active" or _personal(g):
            continue
        mine = [s for s in steps if s["goalId"] == g["goalId"]]
        facts = found[g["goalId"]] = _month_of(g, mine, first, last)
        done = facts["done"] + facts["partly"]
        answers = done + facts["missed"]
        share = done / answers if answers else 0
        behind = progress(g, mine, today)["track"] == "behind"
        if behind or (answers >= ENOUGH_ANSWERS and share < GOOD_SHARE):
            attention.append((share, g["importance"] != "top", g["order"], g["goalId"]))
        elif answers >= ENOUGH_ANSWERS:
            best.append((-share, -done, g["order"], g["goalId"]))
    return {"from": first.isoformat(), "to": last.isoformat(), "goals": found,
            "attention": [key[-1] for key in sorted(attention)], "best": min(best)[-1] if best else None}


def _month_of(goal, steps, first, last):
    counts = {"done": 0, "partly": 0, "missed": 0, "unanswered": 0, "moved": 0}
    times, days, results = {}, {}, []
    for s in steps:
        # Every step that is over by the last day. One without an answer is unanswered.
        for day, state in _outcomes([s], last + timedelta(days=1)):
            if not first <= day <= last:
                continue
            counts[state] += 1
            counts["moved"] += bool(s.get("moves"))
            if s.get("result"):
                results.append({"on": day.isoformat(), "text": s["result"]})
            start = s.get("plannedStart")
            if state == "unanswered" or not start:
                continue
            _count(days, DAYS[_date(start[:10]).weekday()], state)
            if "T" in start:
                hour = _moment(start).hour
                _count(times, "morning" if hour < 12 else "afternoon" if hour < 17 else "evening", state)
    reached = [{"on": m["doneOn"], "title": m["title"]} for m in goal.get("milestones") or []
               if m["doneOn"] and first <= _date(m["doneOn"]) <= last]
    return dict(counts, times=times, days=days, results=sorted(results, key=lambda r: r["on"]),
                milestones=sorted(reached, key=lambda m: m["on"]))


def _count(table, key, state):
    entry = table.setdefault(key, {"done": 0, "of": 0})
    entry["done"] += state != "missed"
    entry["of"] += 1


# --- time windows ----------------------------------------------------------
# A span is a pair (start, end) of local datetimes.

def _merge(spans):
    out = []
    for start, end in sorted(spans):
        if out and start <= out[-1][1]:
            out[-1] = (out[-1][0], max(end, out[-1][1]))
        elif start < end:
            out.append((start, end))
    return out


def _subtract(spans, blocked):
    """What is left of the spans. `blocked` must be merged."""
    out = []
    for start, end in spans:
        for b_start, b_end in blocked:
            if b_end <= start or b_start >= end:
                continue
            if b_start > start:
                out.append((start, b_start))
            start = max(start, b_end)
        if start < end:
            out.append((start, end))
    return out


def _minutes(spans):
    return sum(int((end - start).total_seconds()) // 60 for start, end in spans)


def _busy_spans(busy):
    spans = []
    for b in busy:
        if b.get("free"):
            continue
        if b.get("allDay", "T" not in b["start"]):
            first = _date(b["start"][:10])
            last = max(_date(b["end"][:10]), first + timedelta(days=1))  # the end day is not included
            spans.append((_at(first, "00:00"), _at(last, "00:00")))
        else:
            spans.append((_moment(b["start"]), _moment(b["end"])))
    return _merge(spans)


def _windows(entries, day):
    """The user's hours on one day, from weekly entries and entries for this date."""
    return _merge([(_at(day, w["start"]), _at(day, w["end"])) for w in entries
                   if w.get("date") == day.isoformat() or w.get("day") == DAYS[day.weekday()]])


def _known(entries, day):
    """Did the user say anything about this week? Hours by date say nothing about other weeks."""
    monday = day - timedelta(days=day.weekday())
    return any(w.get("day") or 0 <= (_date(w["date"]) - monday).days < 7 for w in entries)


# --- fit -------------------------------------------------------------------

def fit(profile, goals, busy, start):
    """Do the goals fit into the available time? Minutes per week, or days for vacations."""
    first = _start(start).date()
    active = sorted((g for g in goals if g["status"] == "active" and g.get("style") != "support"),
                    key=lambda g: (g["importance"] != "top", g["order"], g["goalId"]))
    pools = _Pools(profile, active, busy, first)
    results = [pools.take(g) for g in active]
    return {"months": pools.table(), "goals": results}


class _Pools:
    """Time that is left, by kind and month, while goals take their share one after another."""

    def __init__(self, profile, goals, busy, first):
        self.first = first
        self.months = _months(first, max([_date(g["plannedUntil"]) for g in goals] + [first]))
        self.rows = {}
        kinds = {k for g in goals for k, _ in _needs(g, self.months)}
        if "free" in kinds:
            now, usual = _free_minutes(profile, busy, first)
            near = _months(first, first + timedelta(days=CALENDAR_DAYS - 1))
            for m in self.months:
                self.add_row(m, "free", now if m in near else usual)
        if "work" in kinds:
            if profile.get("workGoalMinutesPerWeek") is None:
                raise EngineError("no_work_minutes", "ask how much work time goals may take each week")
            for m in self.months:
                self.add_row(m, "work", profile["workGoalMinutesPerWeek"])
        self.vacations = []
        if any(g["kind"] == "vacation" for g in goals):
            for v in sorted(profile["vacations"], key=lambda v: v["start"]):
                begin, end = max(_date(v["start"]), first), _date(v["end"])
                if begin <= end:
                    self.vacations.append({"start": begin, "next": begin, "end": end})
                    self.add_row(begin.isoformat()[:7], "vacation", (end - begin).days + 1, 100)

    def add_row(self, month, kind, available, percent=PLAN_PERCENT):
        row = self.rows.setdefault((month, kind), {"month": month, "kind": kind, "available": 0,
                                                   "limit": 0, "needed": 0, "left": 0})
        row["available"] += available
        row["limit"] += available * percent // 100
        row["left"] = row["limit"]

    def table(self):
        order = {k: i for i, k in enumerate(("free", "work", "vacation"))}
        rows = sorted(self.rows.values(), key=lambda r: (r["month"], order[r["kind"]]))
        return [{k: r[k] for k in ("month", "kind", "available", "limit", "needed")} for r in rows]

    def take(self, goal):
        results = [self.take_trip(goal)] if goal["kind"] == "vacation" else []
        for kind, needs in _needs(goal, self.months):
            if not results or results[0]["verdict"] != "no_room":
                results.append(self.take_minutes(goal, kind, needs))
        if not results:
            return _verdict(goal, goal["kind"], "fits", 0, None)
        rank = ("no_room", "too_big", "fits")
        return min(results, key=lambda r: rank.index(r["verdict"]))

    def take_minutes(self, goal, kind, needs):
        rows = {m: self.rows[m, kind] for m in needs}
        for m, need in needs.items():
            rows[m]["needed"] += need
        short = [m for m in needs if needs[m] > rows[m]["left"]]
        if not short:
            for m, need in needs.items():
                rows[m]["left"] -= need
            worst = min(needs, key=lambda m: rows[m]["left"])
            return _verdict(goal, kind, "fits", rows[worst]["left"], worst)
        worst = min(short, key=lambda m: rows[m]["left"] / needs[m])
        room = rows[worst]["left"]
        if room * 100 < needs[worst] * TOO_BIG_PERCENT:
            return _verdict(goal, kind, "no_room", room, worst)
        for m, need in needs.items():
            rows[m]["left"] -= min(need, rows[m]["left"])
        return _verdict(goal, kind, "too_big", room, worst)

    def take_trip(self, goal):
        """A trip goes into one vacation: the first it fits in, otherwise the longest."""
        need, last = goal["vacationDays"], _date(goal["deadline"])
        options = [v for v in self.vacations if v["start"] <= last]
        if not options:
            return _verdict(goal, "vacation", "no_room", 0, None)

        def left(v):
            return max(0, (min(v["end"], last) - v["next"]).days + 1)

        best = next((v for v in options if left(v) >= need), None)
        verdict = "fits" if best else "too_big"
        best = best or max(options, key=left)
        room = left(best)
        if room * 100 < need * TOO_BIG_PERCENT:
            verdict = "no_room"
        month = best["start"].isoformat()[:7]
        self.rows[month, "vacation"]["needed"] += need
        if verdict != "no_room":
            best["next"] += timedelta(days=min(need, room))
        return _verdict(goal, "vacation", verdict, left(best) if verdict == "fits" else room, month)


def _needs(goal, months):
    """[(kind, minutes by month)] of one goal in the months it is active, without empty months."""
    kind = "free" if goal["kind"] == "vacation" else goal["kind"]
    begin, end = goal["startDate"][:7], goal["plannedUntil"][:7]
    needs = {m: goal["minutesPerWeek"].get(m, 0) for m in months if begin <= m <= end}
    needs = {m: n for m, n in needs.items() if n}
    return [(kind, needs)] if needs else []


def _verdict(goal, kind, verdict, room, month):
    return {"goalId": goal["goalId"], "kind": kind, "verdict": verdict, "room": room, "worstMonth": month}


def _free_minutes(profile, busy, first):
    """Free minutes a week over the next four weeks: after the calendar, and without it.

    An average for each day of the week, so that days with unknown hours and vacations change nothing."""
    days = [first + timedelta(days=i) for i in range(CALENDAR_DAYS)]
    days = [d for d in days if _known(profile["freeTime"], d)]
    if not any(_windows(profile["freeTime"], d) for d in days):
        raise EngineError("no_free_time", "ask for the free hours of the four weeks from %s" % first)
    away = [(_date(v["start"]), _date(v["end"])) for v in profile["vacations"]]
    blocked, now, usual = _busy_spans(busy), Fraction(0), Fraction(0)
    for weekday in range(7):
        same = [d for d in days if d.weekday() == weekday]
        home = [d for d in same if not any(begin <= d <= end for begin, end in away)]
        windows = [_windows(profile["freeTime"], d) for d in home or same]
        if windows:
            usual += Fraction(sum(_minutes(w) for w in windows), len(windows))
            now += Fraction(sum(_minutes(_subtract(w, blocked if home else [])) for w in windows), len(windows))
    return int(now), int(usual)


# --- place -----------------------------------------------------------------

def place(profile, goals, steps, busy, start, end):
    """A time for every step in state planned or no_room, in its own week between two dates."""
    by_id = {g["goalId"]: g for g in goals}
    for s in steps:
        if s["goalId"] not in by_id:
            raise EngineError("unknown_goal", "%s belongs to %s, which is not in the input"
                              % (s["stepId"], s["goalId"]))
    waiting = [s for s in steps if s["state"] in ("planned", "no_room")
               and by_id[s["goalId"]]["status"] == "active"]
    first = _start(start)
    diary = _Diary(profile, by_id, steps, busy, first, _date(end))
    result = {"placed": [], "unplaced": []}
    for week in sorted({s["weekOf"] for s in waiting}):
        found, diary = _place_week([s for s in waiting if s["weekOf"] == week], diary, by_id)
        for name in result:
            result[name] += found[name]
    return {"placed": sorted(result["placed"], key=lambda p: (p["start"], p["stepId"])),
            "unplaced": sorted(result["unplaced"], key=lambda u: u["stepId"])}


def _place_week(waiting, diary, goals):
    """Important goals first, then the goal with the longest step. Within a goal the steps keep
    their planned order; longest first only if that finds room for more of them."""
    longest = {}
    for s in waiting:
        longest[s["goalId"]] = max(longest.get(s["goalId"], 0), s["minutes"] or 0)

    def first(s):
        return goals[s["goalId"]]["importance"] != "top", -longest[s["goalId"]]

    def number(s):
        return len(s["stepId"]), s["stepId"]

    taken, before = diary.blocked, copy.deepcopy(diary)
    planned = _fill(sorted(waiting, key=lambda s: first(s) + (s["goalId"],) + number(s)), diary, goals)
    if planned["unplaced"]:
        packed = _fill(sorted(waiting, key=lambda s: first(s)[:1] + (-(s["minutes"] or 0),) + number(s)),
                       before, goals)
        if len(packed["unplaced"]) < len(planned["unplaced"]):
            planned, diary = packed, before
    _in_order(planned["placed"], {s["stepId"]: s for s in waiting}, diary, taken, number)
    return planned, diary


def _in_order(placed, steps, diary, taken, number):
    """Lesson 1 before lesson 2: steps of a goal swap their times where both fit. `taken` is what
    was blocked before this week was filled."""
    timed = [p for p in placed if not p["allDay"]]
    swapped = True
    while swapped:
        swapped = False
        for a in timed:
            for b in timed:
                one, two = steps[a["stepId"]], steps[b["stepId"]]
                if (one["goalId"] != two["goalId"] or one["kind"] != two["kind"]
                        or one["preferredStart"] != two["preferredStart"]
                        or one.get("preferredDays") != two.get("preferredDays")
                        or not (number(one) < number(two) and a["start"] > b["start"])):
                    continue
                others = _merge(taken + [diary.around(p) for p in timed if p is not a and p is not b])
                spans = [diary.span(one, _moment(b["start"]), others), diary.span(two, _moment(a["start"]), others)]
                if all(spans):
                    for p, (begin, end) in zip((a, b), spans):
                        p["start"], p["end"] = (t.isoformat(timespec="minutes") for t in (begin, end))
                    swapped = True
    diary.blocked = _merge(taken + [diary.around(p) for p in timed])


def _fill(waiting, diary, goals):
    placed, unplaced = [], []
    for s in waiting:
        found = diary.find(s, goals[s["goalId"]])
        if isinstance(found, dict):
            placed.append(dict({"stepId": s["stepId"]}, **found))
        elif found:
            unplaced.append({"stepId": s["stepId"], "reason": found})
    return {"placed": placed, "unplaced": unplaced}


def _padded(begin, end, minutes):
    return begin - timedelta(minutes=minutes), end + timedelta(minutes=minutes)


class _Diary:
    """The user's days between two dates, filling up step by step."""

    def __init__(self, profile, goals, steps, busy, first, last):
        self.profile, self.first, self.last = profile, first.date(), last
        self.blocked = _merge(_busy_spans(busy) + [(_at(self.first, "00:00"), first)])  # what is over
        self.per_day = profile.get("stepsPerDay", STEPS_PER_DAY)
        self.pause = profile.get("breakMinutes", BREAK_MINUTES)
        self.on_day = {}  # date -> goals that have a step that day
        self.count = {}   # (date, kind) -> number of steps
        self.vacations = [{"start": _date(v["start"]), "end": _date(v["end"]), "next": _date(v["start"])}
                          for v in sorted(profile["vacations"], key=lambda v: v["start"])]
        self.hours_known = set()
        for s in steps:
            if not s.get("plannedStart") or s["state"] not in ("booked", "done", "partly"):
                continue
            day = _date(s["plannedStart"][:10])
            if "T" not in s["plannedStart"]:
                self.use_vacation(day, s["days"])
                continue
            self.add(day, s)
            if s["state"] == "booked":
                begin = _moment(s["plannedStart"])
                self.block(begin, begin + timedelta(minutes=s["minutes"]))

    def block(self, begin, end):
        """Taken by a step, with the break around it."""
        self.blocked = _merge(self.blocked + [_padded(begin, end, self.pause)])

    def around(self, placed):
        return _padded(_moment(placed["start"]), _moment(placed["end"]), self.pause)

    def add(self, day, step):
        self.on_day.setdefault(day, []).append(step["goalId"])
        self.count[day, step["kind"]] = self.count.get((day, step["kind"]), 0) + 1

    def full(self, day, kind):
        return self.count.get((day, kind), 0) >= self.per_day

    def find(self, step, goal):
        """Where the step goes, or the reason why it has no place. None if its week comes later."""
        monday = _date(step["weekOf"])
        week = [monday + timedelta(days=i) for i in range(7)]
        if week[-1] < self.first:
            return "week_over"
        week = [d for d in week if self.first <= d <= self.last]
        if not week:
            return None
        if step["kind"] == "vacation":
            return self.find_trip(step, week, goal)
        self.need_hours(step["kind"])
        week = [d for d in week if d <= _date(goal["deadline"])]
        if not week:
            return "after_deadline"
        if not _known(self.entries(step["kind"]), monday):
            return "unknown_hours"
        week = [d for d in week if d >= _date(goal["startDate"])]
        open_days = [d for d in week if not self.vacation_on(d)]
        if not any(self.hours(step["kind"], d) for d in open_days):
            away = any(self.hours(step["kind"], d) for d in week)
            return "vacation" if away else "no_room"
        open_days = [d for d in open_days if goal["goalId"] not in self.on_day.get(d, [])]
        options = [(day, self.free_start(step, day)) for day in open_days]
        options = [(day, begin) for day, begin in options if begin]
        if not options:
            return "no_room"
        options = [(day, begin) for day, begin in options if not self.full(day, step["kind"])]
        if not options:
            return "day_limit"
        day, begin = min(options, key=lambda o: self.rank(step, *o))
        end = begin + timedelta(minutes=step["minutes"])
        self.block(begin, end)
        self.add(day, step)
        return {"start": begin.isoformat(timespec="minutes"),
                "end": end.isoformat(timespec="minutes"), "allDay": False}

    def rank(self, step, day, begin):
        """Best first: a preferred day, the preferred time, a day's rest from the same goal, few steps that day, after
        the goal's earlier steps, few steps the day before and after, early in the week."""
        wanted = step.get("preferredDays")
        off_day = bool(wanted) and DAYS[day.weekday()] not in wanted
        off_wish = bool(step.get("preferredStart")) and begin != _at(day, step["preferredStart"])
        beside = sum(step["goalId"] in self.on_day.get(day + timedelta(days=i), []) for i in (-1, 1))
        week = [_date(step["weekOf"]) + timedelta(days=i) for i in range(7)]
        before = any(d > day for d in week if step["goalId"] in self.on_day.get(d, []))
        near = sum(len(self.on_day.get(day + timedelta(days=i), [])) for i in (-1, 1))
        return off_day, off_wish, beside, len(self.on_day.get(day, [])), before, near, day

    def entries(self, kind):
        return self.profile["freeTime" if kind == "free" else "workHours"]

    def hours(self, kind, day):
        off = self.profile["daysOff"]
        if kind == "work" and (DAYS[day.weekday()] in off or day.isoformat() in off):
            return []
        return _windows(self.entries(kind), day)

    def need_hours(self, kind):
        """Not knowing the user's hours must never look like a full week."""
        if kind in self.hours_known:
            return
        days = [self.first + timedelta(days=i) for i in range((self.last - self.first).days + 1)]
        if not any(_known(self.entries(kind), d) for d in days):
            raise EngineError("no_free_time" if kind == "free" else "no_work_hours",
                              "ask for the %s hours from %s to %s" % (kind, self.first, self.last))
        self.hours_known.add(kind)

    def span(self, step, begin, blocked):
        """(begin, end) of the step if it fits there, otherwise None."""
        end = begin + timedelta(minutes=step["minutes"])
        free = _subtract(self.hours(step["kind"], begin.date()), blocked)
        return (begin, end) if any(b <= begin and end <= e for b, e in free) else None

    def free_start(self, step, day):
        length = timedelta(minutes=step["minutes"])
        spans = _subtract(self.hours(step["kind"], day), self.blocked)
        if step.get("preferredStart"):
            wish = _at(day, step["preferredStart"])
            if any(begin <= wish and wish + length <= end for begin, end in spans):
                return wish
        for begin, end in spans:
            over = (begin.hour * 60 + begin.minute) % GRID_MINUTES
            begin += timedelta(minutes=(GRID_MINUTES - over) % GRID_MINUTES)
            if begin + length <= end:
                return begin
        return None

    def vacation_on(self, day):
        return next((v for v in self.vacations if v["start"] <= day <= v["end"]), None)

    def use_vacation(self, day, length):
        vacation = self.vacation_on(day)
        if vacation:
            vacation["next"] = max(vacation["next"], day + timedelta(days=length))

    def find_trip(self, step, week, goal):
        """Whole days in the vacation of this week, after any trip that is already there."""
        reason = "no_room"
        for day in week:
            vacation = self.vacation_on(day)
            if not vacation:
                continue
            begin = max(day, vacation["next"])
            end = begin + timedelta(days=step["days"])
            if end - timedelta(days=1) > vacation["end"]:
                reason = "too_long"
            elif end - timedelta(days=1) > _date(goal["deadline"]):
                return "after_deadline"
            else:
                self.use_vacation(begin, step["days"])
                return {"start": begin.isoformat(), "end": end.isoformat(), "allDay": True}
        return reason


# --- check -----------------------------------------------------------------

def check_document(path, doc):
    """Readable problems of one saved document, empty when it is fine."""
    collection, _, doc_id = path.partition("/")
    checker = {"profile": _check_profile, "goals": _check_goal,
               "steps": _check_step, "story": _check_story, "notes": _check_notes}.get(collection)
    if checker is None or not doc_id:
        return ["%s: path: use profile/main, notes/main, goals/<id>, steps/<id> or story/<id>" % path]
    fields = _Fields(path, doc)
    if fields.is_object:
        checker(fields, doc_id)
    return fields.problems


class _Fields:
    """Collects problems while a document is looked through. Fields it doesn't know are fine."""

    def __init__(self, path, doc, inside=""):
        self.path, self.doc, self.inside, self.problems = path, doc, inside, []
        self.is_object = isinstance(doc, dict)
        if not self.is_object:
            self.problems.append("%s: %sexpected an object" % (path, inside and inside + ": "))

    def problem(self, name, text):
        self.problems.append("%s: %s%s: %s" % (self.path, self.inside and self.inside + ".", name, text))

    def get(self, name, test, expected, null=False):
        """The value if it is right, otherwise None."""
        if name not in self.doc:
            self.problem(name, "missing")
            return None
        value = self.doc[name]
        if value is None and null:
            return None
        if value is None or not test(value):
            self.problem(name, "%s is not %s" % (json.dumps(value, ensure_ascii=False), expected))
            return None
        return value

    def text(self, name, null=False):
        return self.get(name, lambda v: isinstance(v, str), "text", null)

    def choice(self, name, options, null=False):
        return self.get(name, lambda v: v in options, "one of " + ", ".join(options), null)

    def whole(self, name, least=0, null=False):
        return self.get(name, lambda v: type(v) is int and v >= least,
                        "a whole number of %d or more" % least, null)

    def date(self, name, null=False):
        return self.get(name, _is_date, "a date like 2027-01-06", null)

    def month(self, name):
        return self.get(name, _is_month, "a month like 2027-01")

    def clock(self, name, null=False):
        return self.get(name, _is_clock, "a time like 18:30", null)

    def moment(self, name, null=False):
        return self.get(name, lambda v: _is_moment(v) or _is_date(v),
                        "a local time without an offset, like 2027-01-06T18:30", null)

    def items(self, name):
        """One _Fields per object in a list. Their problems are added by `done`."""
        value = self.get(name, lambda v: isinstance(v, list), "a list") or []
        return [_Fields(self.path, v, "%s[%d]" % (self.inside and self.inside + "." + name or name, i))
                for i, v in enumerate(value)]

    def object(self, name, null=False):
        value = self.get(name, lambda v: isinstance(v, dict), "an object", null)
        return None if value is None else _Fields(self.path, value, name)

    def add(self, other):
        self.problems.extend(other.problems)


def _is_date(v):
    try:
        return bool(_date(v))
    except EngineError:
        return False


def _is_month(v):
    return isinstance(v, str) and bool(re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", v))


def _is_clock(v):
    return isinstance(v, str) and bool(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", v))


def _is_moment(v):
    return isinstance(v, str) and v[10:11] == "T" and _is_date(v[:10]) and _is_clock(v[11:])


def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _check_profile(f, doc_id):
    if doc_id != "main":
        f.problem("path", "the only profile is profile/main")
    f.get("schemaVersion", lambda v: v == 1, "1")
    f.whole("pageVersion", null=True)
    for name in ("timeZone", "language"):
        f.text(name)
    if "pageTexts" in f.doc:  # trackers from before page version 5 don't have it
        texts = f.object("pageTexts", null=True)
        if texts:
            for name in texts.doc:
                texts.text(name)
            f.add(texts)
    if "overviewShownOn" in f.doc:  # nor do older trackers have this one
        f.date("overviewShownOn", null=True)
    _check_windows(f, "workHours")
    _check_windows(f, "freeTime")
    f.whole("workGoalMinutesPerWeek", null=True)
    f.get("daysOff", lambda v: isinstance(v, list) and all(d in DAYS or _is_date(d) for d in v),
          'a list of days like "sat" or dates like "2027-05-01"')
    f.whole("stepsPerDay", 1)
    f.whole("breakMinutes")
    for item in f.items("vacations"):
        if item.is_object:
            start, end = item.date("start"), item.date("end")
            if start and end and end < start:
                item.problem("end", "%s is before the start %s" % (end, start))
        f.add(item)
    f.clock("wakeTime", null=True)
    f.clock("sleepTime", null=True)
    checkins = f.object("checkins")
    if checkins:
        checkins.clock("morning")
        checkins.clock("evening")
        f.add(checkins)
    f.choice("sundayChoice", ("send", "quiet"), null=True)
    f.get("usesDuet", lambda v: isinstance(v, bool), "true, false or null", null=True)
    f.choice("branch", ("none", "duet", "app"))
    f.date("pausedUntil", null=True)
    f.text("calendarId", null=True)
    _check_questions(f)
    f.choice("setupStage", ("answers", "agreed", "tracker", "booked", "done"))


def _check_questions(f):
    for item in f.items("openQuestions"):
        if item.is_object:
            item.month("month")
            item.text("text")
            item.date("askedOn", null=True)
            item.text("answer", null=True)
        f.add(item)


def _check_windows(f, name):
    for item in f.items(name):
        if item.is_object:
            if "date" in item.doc:
                item.date("date")
            else:
                item.choice("day", DAYS)
            start = item.clock("start")
            end = item.get("end", lambda v: _is_clock(v) or v == "24:00", "a time like 18:30")
            if start and end and end <= start:
                item.problem("end", "%s is not after the start %s. Hours past midnight are two "
                                    "entries: until 24:00, and from 00:00 the next day" % (end, start))
        f.add(item)


def _check_goal(f, doc_id):
    if not re.fullmatch(r"[a-z0-9-]{1,40}", doc_id):
        f.problem("path", "a goal ID has only a-z, 0-9 and -, at most 40 characters")
    f.text("title")
    f.text("ownWords")
    kind = f.choice("kind", KINDS)
    style = f.choice("style", STYLES)
    personal = style in ("heart", "support")
    measure = f.object("measure", null=True)
    if measure and personal:
        f.problem("measure", "a %s goal is not measured, use null" % style)
    if measure:
        measure.text("unit")
        measure.choice("format", ("number", "duration"))
        start, _, target = [measure.get(n, _is_number, "a number") for n in ("start", "current", "target")]
        if start is not None and start == target:
            measure.problem("target", "%s is the same as the start" % target)
        f.add(measure)
    start, until, deadline = f.date("startDate"), f.date("plannedUntil"), f.date("deadline")
    f.choice("importance", ("top", "normal"))
    f.whole("order")
    f.choice("status", GOAL_STATUS)
    if "switched" in f.doc:  # written by the page when the user flips a goal's switch
        switched = f.object("switched", null=True)
        if switched:
            switched.choice("from", GOAL_STATUS)
            switched.date("on")
            f.add(switched)
    minutes = _check_by_month(f, "minutesPerWeek")
    if style == "support":
        for name in ("minutesPerWeek", "estimatedSteps", "milestones", "outline"):
            if f.doc.get(name):
                f.problem(name, "a support goal has no plan, leave it empty")
        minutes = None
    if start and deadline and deadline < start:
        f.problem("deadline", "%s is before the start %s" % (deadline, start))
    elif start and until and deadline and not start <= until <= deadline:
        f.problem("plannedUntil", "%s is not between the start %s and the deadline %s" % (until, start, deadline))
    elif start and until and minutes is not None and kind in ("work", "free"):
        gaps = [m for m in _months(_date(start), _date(until)) if m not in minutes]
        if gaps:
            f.problem("minutesPerWeek", "no value for " + ", ".join(gaps))
    if f.whole("vacationDays") == 0 and kind == "vacation":
        f.problem("vacationDays", "a vacation goal needs the length of its trip in days")
    _check_by_month(f, "estimatedSteps")
    f.get("assumptions", lambda v: isinstance(v, list) and all(isinstance(a, str) for a in v),
          "a list of texts")
    _check_questions(f)
    for item in f.items("milestones"):
        if item.is_object:
            item.text("id")
            item.text("title")
            item.date("due")
            item.date("doneOn", null=True)
        f.add(item)
    for item in f.items("outline"):
        if item.is_object:
            item.month("month")
            item.text("text")
        f.add(item)
    done = f.object("progress", null=True)
    if done:
        if personal:
            done.get("completion", lambda v: False, "null: a %s goal has no level of completion" % style, null=True)
        else:
            done.whole("completion")
        done.whole("stepsDone")
        done.whole("stepsTotal")
        done.choice("track", TRACK)
        f.add(done)


def _check_by_month(f, name):
    return f.get(name, lambda v: isinstance(v, dict) and all(
        _is_month(m) and type(n) is int and n >= 0 for m, n in v.items()),
        'whole numbers by month, like {"2027-01": 210}')


def _check_step(f, doc_id):
    goal_id = f.text("goalId")
    if goal_id is not None:
        match = re.fullmatch(re.escape(goal_id) + r"-(\d{4}-\d{2}-\d{2})-\d+", doc_id)
        if not (match and _is_date(match.group(1))):
            f.problem("path", "the ID should be %s-<Monday of its first week>-<number>" % goal_id)
    kind = f.choice("kind", KINDS)
    f.text("title")
    f.text("instructions")
    f.whole("minutes", 1, null=kind == "vacation")
    if kind == "vacation":
        f.whole("days", 1)
    else:
        f.get("days", lambda v: False, "null: only a trip in a vacation has days", null=True)
    week = f.date("weekOf")
    if week and _date(week).weekday() != 0:
        f.problem("weekOf", "%s is not a Monday" % week)
    f.clock("preferredStart", null=True)
    if "preferredDays" in f.doc:  # older steps don't have it
        f.get("preferredDays", lambda v: isinstance(v, list) and all(d in DAYS for d in v),
              'a list of days like ["sat", "sun"]', null=True)
    f.moment("plannedStart", null=True)
    f.text("eventId", null=True)
    f.choice("state", STEP_STATE)
    for item in f.items("moves"):
        if item.is_object:
            item.moment("from", null=True)
            item.moment("to", null=True)
            item.date("on")
            item.text("why")
        f.add(item)
    f.text("result", null=True)
    f.whole("realMinutes", null=True)


def _check_story(f, doc_id):
    goal_id, month = f.text("goalId"), f.month("month")
    if goal_id is not None and month and doc_id != "%s-%s" % (goal_id, month):
        f.problem("path", "the ID should be %s-%s" % (goal_id, month))
    for item in f.items("entries"):
        if item.is_object:
            item.moment("at")
            item.choice("type", ENTRY_TYPE)
            item.text("text")
            item.text("why", null=True)
        f.add(item)


def _check_notes(f, doc_id):
    if doc_id != "main":
        f.problem("path", "the only document with notes is notes/main")
    f.get("schemaVersion", lambda v: v == 1, "1")
    f.moment("digestedOn", null=True)
    for item in f.items("notes"):
        if item.is_object:
            item.text("about")
            item.text("text")
            item.choice("confidence", CONFIDENCE)
            item.date("on")
        f.add(item)
    for item in f.items("followUps"):
        if item.is_object:
            item.date("on")
            item.text("about")
            item.text("text")
            item.date("doneOn", null=True)
        f.add(item)


# --- command line ----------------------------------------------------------

def _collect(data, collection, id_name):
    """The saved documents of one collection, each with its own ID added."""
    start = collection + "/"
    return [dict(doc, **{id_name: path[len(start):]})
            for path, doc in sorted(data["documents"].items()) if path.startswith(start)]


def _run_progress(data):
    today, steps = data["today"], _collect(data, "steps", "stepId")
    return {"goals": {g["goalId"]: progress(g, [s for s in steps if s["goalId"] == g["goalId"]], today)
                      for g in _collect(data, "goals", "goalId")}}


def _run_chart(data):
    return chart(_collect(data, "goals", "goalId"), _collect(data, "steps", "stepId"), data["today"],
                 data["show"], data.get("gain"), data.get("done"))


def _run_month(data):
    return month(_collect(data, "goals", "goalId"), _collect(data, "steps", "stepId"), data["today"])


def _run_check(data):
    documents = data["documents"]
    problems = [p for path, doc in documents.items() for p in check_document(path, doc)]
    support = {path[len("goals/"):] for path, doc in documents.items()
               if path.startswith("goals/") and isinstance(doc, dict) and doc.get("style") == "support"}
    problems += ["%s: goalId: a support goal has no steps" % path for path, doc in documents.items()
                 if path.startswith("steps/") and isinstance(doc, dict) and doc.get("goalId") in support]
    problems += _steps_after_the_plan(documents)
    return {"problems": problems}


def _steps_after_the_plan(documents):
    """Steps in a time for which their goal has no plan yet: the year has turned."""
    until = {path[len("goals/"):]: doc.get("plannedUntil") for path, doc in documents.items()
             if path.startswith("goals/") and isinstance(doc, dict)}
    return ["%s: weekOf: its goal is planned until %s, plan the goal further first" % (path, until[doc["goalId"]])
            for path, doc in documents.items()
            if path.startswith("steps/") and isinstance(doc, dict) and doc.get("state") in ("planned", "booked")
            and _is_date(until.get(doc.get("goalId"))) and _is_date(doc.get("weekOf"))
            and doc["weekOf"] > until[doc["goalId"]]]


def _run_horizon(data):
    return horizon(data["today"], data.get("year"))


def _run_fit(data):
    return fit(data["documents"]["profile/main"], _collect(data, "goals", "goalId"),
               data["busy"], data["start"])


def _run_place(data):
    return place(data["documents"]["profile/main"], _collect(data, "goals", "goalId"),
                 _collect(data, "steps", "stepId"), data["busy"], data["start"], data["end"])


COMMANDS = {"horizon": _run_horizon, "progress": _run_progress, "chart": _run_chart, "month": _run_month,
            "check": _run_check, "fit": _run_fit,
            "place": _run_place}


def _read_file(argument):
    """Documents from "goals=<file>", where the file has one {"id", "data"} per line."""
    collection, _, name = argument.partition("=")
    try:
        with open(name, encoding="utf-8-sig") as f:
            rows = [json.loads(line) for line in f if line.strip()]
        return {"%s/%s" % (collection, row["id"]): row["data"] for row in rows}
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise EngineError("bad_file", "%s: use <collection>=<file>, one saved document per line (%s)"
                          % (argument, e))


def main(argv):
    try:
        run = COMMANDS.get(argv[1] if len(argv) > 1 else "")
        if run is None:
            raise EngineError("unknown_command", "use one of: " + ", ".join(COMMANDS))
        try:
            data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        except ValueError as e:
            raise EngineError("bad_json", str(e))
        for argument in argv[2:]:
            found = _read_file(argument)
            if isinstance(data, dict):
                data["documents"] = dict(data.get("documents") or {}, **found)
        try:
            result, code = run(data), 0
        except (KeyError, TypeError, AttributeError, ValueError) as e:
            raise EngineError("bad_input", "%s: %s. Run check on the documents first."
                              % (type(e).__name__, e))
    except EngineError as e:
        result, code = {"error": e.code, "detail": e.detail}, 2
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
