#!/usr/bin/env python3
"""The private test year: moves the test date and fills in the time that was skipped.

    python3 test_year.py evening|day|week|month|year out=<folder>
        profile=<file> goals=<file> steps=<file> story=<file> < {"busy": []}

The files are what the database tools saved: one {"id", "data", "version"} per line. "busy" is what
is in the calendar besides the steps of the test, as in plan_engine.py. The answer:

    {"now": "2027-02-01T07:00", "todo": [...], "summary": {...}, "chart": {...}, "tracker": "https://...", "waiting": [...],
     "batches": [[{"op", "path", "file_path", "ifVersion"}]]}

Each batch is ready for one call that writes files to the database. The test date is in the last one,
so a jump that was interrupted can simply be repeated from fresh files.

After "evening" and "day" the user says how it went, and nothing is filled in. What a step comes to
depends only on its ID, so the same jump always gives the same time.
Exit code 0, or 2 with {"error": "<code>", "detail": "<what is wrong>"}.
"""
import copy
import json
import os
import random
import sys
from datetime import date, datetime, timedelta

import plan_engine
from plan_engine import EngineError

JUMPS = ("evening", "day", "week", "month", "year")
FILLED = ("week", "month", "year")
GOES_ON = {  # after a jump the test is an ordinary day again, with the skill that this day needs
    "evening": "goals-check-in: the evening, how did today go?", "day": "goals-check-in: the morning of a new day",
    "week": "goals-schedule: top up the next four weeks", "month": 'goal-plan, "The next weeks": the talk at the turn of the month',
    "year": "goals-start: what comes with the new year"}
DONE, PARTLY = 0.75, 0.83  # below the first: done, below the second: partly, the rest: missed
IDLE_AFTER = 35  # so many days without a step mean that the goal was parked, not that its steps are rare
SLOWEST, FASTEST = 0.8, 1.1  # how much of the way to the target a goal makes in its time
COUNTED = 1.5  # a target up to this many times the number of steps counts steps, not euros or kilometres
WHY = ("too busy", "too tired", "forgot")
FILES_PER_BATCH = 50
LIKE = ("title", "instructions", "minutes", "preferredStart", "kind")


def _day(text):
    return date.fromisoformat(text[:10])


def _add(day, days):
    return (_day(day) + timedelta(days=days)).isoformat()


def _chance(text):
    return random.Random(text).random()


# --- the test date -------------------------------------------------------------

def arrival(now, to, morning, evening):
    """The moment at which a jump arrives."""
    day = _day(now)
    if to == "evening":
        if now >= "%sT%s" % (day, evening):
            raise EngineError("evening_over", "it is already evening, jump to the next day")
        return "%sT%s" % (day, evening)
    if to == "day":
        day += timedelta(days=1)
    elif to == "week":
        day += timedelta(days=7 - day.weekday())
    elif to == "month":
        day = (day.replace(day=1) + timedelta(days=32)).replace(day=1)
    elif to == "year":
        day = date(day.year + 1, 1, 1)
    else:
        raise EngineError("unknown_jump", "use one of: " + ", ".join(JUMPS))
    return "%sT%s" % (day, morning)


def jump(documents, to, busy=()):
    """{"now", "changed": {path: document}, "summary", "chart", ...}. What was given stays as it is."""
    profile = documents["profile/main"]
    now = profile.get("testNow")
    if not now:
        raise EngineError("no_test", "this tracker has no test date, so it is not a test")
    plan_engine._moment(now)
    then = arrival(now, to, profile["checkins"]["morning"], profile["checkins"]["evening"])
    skipped = _Skipped(documents, now, then, list(busy))
    if to in FILLED:
        skipped.fill()
    skipped.finish()
    shown = skipped.chart() if to in FILLED else None
    changed = {p: d for p, d in skipped.documents.items() if d != documents.get(p)}
    old = plan_engine._run_check({"documents": documents})["problems"]
    problems = [p for p in plan_engine._run_check({"documents": skipped.documents})["problems"] if p not in old]
    if problems:  # faults that were there before are the coach's, and part of what the test shows
        raise EngineError("bad_documents", "; ".join(problems[:5]))
    summary, link = skipped.summary(), plan_engine._tracker(documents)
    return {"now": then, "todo": _todo(to, summary["reached"], plan_engine._tracker_words(documents)), "summary": summary, "chart": shown,
            "tracker": link, "waiting": plan_engine._waiting(skipped.documents, then[:10]), "changed": changed}


def _todo(to, reached, tracker):
    """What comes now, in its order: the news like on a real day, then the skill that goes on."""
    out = ["Save all `batches`, in their order"]
    if reached:
        out.append('MESSAGE to the user, for each goal in `reached` alone: the skill goals-check-in, "A goal is reached"')
    if to in FILLED:
        out.append("MESSAGE to the user, before the next tool, at most 40 words: the new date, two or three short lines of news from `summary`, "
                   "the chart, their tracker as a link (%s), then one short question about a goal" % tracker)
    return out + ["Go on exactly as on a real day, there is no other ending: open the skill " + GOES_ON[to]]


class _Skipped:
    """Everything saved, while the time between two moments passes."""

    def __init__(self, documents, now, then, busy):
        self.documents, self.now, self.then, self.busy = copy.deepcopy(documents), now, then, busy
        self.profile = self.documents["profile/main"]
        self.goals = {p[len("goals/"):]: d for p, d in self.documents.items() if p.startswith("goals/")}
        self.before = {name: (g["measure"] or {}).get("current") for name, g in self.goals.items()}
        running = {k: g for k, g in self.goals.items() if g["status"] == "active"}
        self.active = {k: g for k, g in running.items() if plan_engine._planned(g)}
        self.habits = {k: g for k, g in running.items() if g["style"] == "habit"}
        self.habit_days = {k: len(g["habit"]["days"]) for k, g in self.habits.items()}

    def steps(self, goal=None):
        """{stepId: document}, in the order of the IDs."""
        return {p[len("steps/"):]: d for p, d in sorted(self.documents.items())
                if p.startswith("steps/") and goal in (None, d["goalId"])}

    # --- steps

    def fill(self):
        patterns = {k: self.pattern(k) for k in self.active}
        last = {k: max((s["weekOf"] for s in self.steps(k).values()), default="") for k in self.active}
        monday = _add(self.now, -_day(self.now).weekday())
        this_week = monday
        while monday < self.then[:10]:
            new = []
            for name, g in self.active.items():
                if monday > max(last[name], this_week) and self.has_steps(g, monday):
                    new += [self.new_step(name, monday, like) for like in patterns[name]]
            self.place_week(monday, new)
            monday = _add(monday, 7)
        for step_id, s in self.steps().items():
            if s["state"] == "booked" and s["plannedStart"] and self.over(s):
                s["state"] = self.answer(step_id)
        for name, g in self.active.items():
            self.advance(name, g)
        for name, g in self.habits.items():
            done = {day for day in self.days() if g["startDate"] <= day <= g["deadline"] and _chance("%s:%s" % (name, day)) < DONE}
            g["habit"]["days"] = sorted(set(g["habit"]["days"]) | done)
        self.tell()

    def days(self):
        """The skipped days, from today to the one before the arrival."""
        return [_add(self.now, i) for i in range((_day(self.then) - _day(self.now)).days)]

    def pattern(self, name):
        """The steps of the goal's last written week: what a usual week looks like."""
        mine = [s for s in self.steps(name).values() if s["kind"] != "vacation" and s["state"] != "dropped"]
        week = [s for s in mine if s["weekOf"] == max(s["weekOf"] for s in mine)] if mine else [
            {"title": self.goals[name]["title"][:60], "instructions": "A small step.", "minutes": 20,
             "preferredStart": None, "kind": "work" if self.goals[name]["kind"] == "work" else "free"}]
        return [{k: s[k] for k in LIKE} for s in week]

    def has_steps(self, g, monday):
        paused = self.profile.get("pausedUntil") or ""
        return (monday <= g["plannedUntil"] and _add(monday, 6) >= g["startDate"] and monday >= paused
                and g["minutesPerWeek"].get(monday[:7]) != 0)

    def new_step(self, name, monday, like):
        number = 1
        while "steps/%s-%s-%d" % (name, monday, number) in self.documents:
            number += 1
        step_id = "%s-%s-%d" % (name, monday, number)
        self.documents["steps/" + step_id] = dict(
            like, goalId=name, days=None, weekOf=monday, plannedStart=None, eventId=None, state="planned",
            moves=[], result=None, realMinutes=None)
        return step_id

    def place_week(self, monday, new):
        """Finds times for the week's open steps, and answers those that are over."""
        sunday, found = _add(monday, 6), {"placed": [], "unplaced": []}
        near = {k: dict(s, stepId=k) for k, s in self.steps().items() if _add(monday, -7) <= s["weekOf"] <= sunday
                and (s["state"] not in ("planned", "no_room") or s["weekOf"] == monday)}
        while near:
            try:
                found = plan_engine.place(self.profile, [dict(g, goalId=k) for k, g in self.goals.items()],
                                          list(near.values()), self.busy, max(self.now, monday + "T00:00"), sunday)
                break
            except EngineError as e:  # no hours for one kind of step: the other kinds can still be placed
                kind = {"no_free_time": "free", "no_work_hours": "work"}.get(e.code)
                if not kind:
                    raise
                near = {k: s for k, s in near.items() if s["kind"] != kind}
        for p in found["placed"]:
            s = self.documents["steps/" + p["stepId"]]
            if self.over(dict(s, plannedStart=p["start"])):
                s.update(plannedStart=p["start"], state=self.answer(p["stepId"]))
        placed = {p["stepId"] for p in found["placed"]}
        full = {u["stepId"] for u in found["unplaced"] if u["reason"] in ("no_room", "day_limit")}
        for step_id in new:
            if step_id in full:
                self.documents["steps/" + step_id]["state"] = "no_room"
            elif step_id not in placed:  # away, after the deadline, or hours nobody knows
                del self.documents["steps/" + step_id]
        for step_id in new:
            s = self.documents.get("steps/" + step_id)
            estimates = s and self.goals[s["goalId"]]["estimatedSteps"]
            if estimates and estimates.get(monday[:7]):
                estimates[monday[:7]] -= 1

    def over(self, s):
        """Whether the step lies in the skipped time, a trip with all of its days."""
        end = _add(s["plannedStart"], (s["days"] or 1) - 1) + s["plannedStart"][10:]
        return self.now[:len(end)] <= end < self.then[:len(end)]

    def answer(self, step_id):
        r = _chance("step:" + step_id)
        return "done" if r < DONE else "partly" if r < PARTLY else "missed"

    # --- goals

    def idle(self, name, g):
        """The days on which the goal stood still because it was parked, or None if it never moved at all."""
        happened = [s for s in self.steps(name).values() if s["plannedStart"] and s["state"] in ("done", "partly", "missed", "unanswered")
                    and g["startDate"] <= s["plannedStart"][:10] < self.then[:10]]
        if not any(s["state"] in ("done", "partly") for s in happened):
            return None
        days = [_day(g["startDate"])] + sorted(_day(s["plannedStart"]) for s in happened) + [_day(self.then)]
        return sum(gap - 7 for gap in ((b - a).days for a, b in zip(days, days[1:])) if gap > IDLE_AFTER)

    def advance(self, name, g):
        """The result and the milestones come as far as the time in which the goal really ran, at its own pace."""
        idle = self.idle(name, g)
        if g["style"] != "plan" or idle is None:
            return
        pace = SLOWEST + (FASTEST - SLOWEST) * _chance("pace:" + name)
        start, today = _day(g["startDate"]), _day(self.then)
        share = pace * ((today - start).days - idle) / max(1, (_day(g["deadline"]) - start).days)
        m = g["measure"]
        if m and share > 0:
            way = m["target"] - m["start"]
            whole = all(isinstance(m[k], int) for k in ("start", "current", "target"))
            reached = m["start"] + (int(way * min(1, share)) if whole else round(way * min(1, share), 2))
            mine = list(self.steps(name).values())
            if whole and 0 < way <= COUNTED * plan_engine.progress(g, mine, self.then[:10])["stepsTotal"]:
                # Walks, boxes, calls: no step brings more than one.
                reached = min(reached, m["current"] + sum(
                    s["state"] in ("done", "partly") and bool(s["plannedStart"]) and self.over(s) for s in mine))
            m["current"] = (max if way > 0 else min)(m["current"], reached)
        late = max(0, round((1 - pace) * 100))
        for stone in g["milestones"]:
            day = max(_add(stone["due"], late + idle), self.now[:10])
            if not stone["doneOn"] and day < self.then[:10]:
                stone["doneOn"] = day

    def tell(self):
        """A story entry for every answer and milestone of the skipped time, each only once."""
        for step_id, s in self.steps().items():
            if s["state"] in ("done", "partly", "missed") and s["plannedStart"] and self.over(s):
                why = WHY[int(_chance("why:" + step_id) * len(WHY))] if s["state"] == "missed" else None
                self.entry(s["goalId"], s["plannedStart"], s["state"], s["title"], why)
        for name, stone in self.stones():
            self.entry(name, stone["doneOn"], "milestone", stone["title"], None)

    def stones(self):
        return [(name, m) for name, g in self.active.items() for m in g["milestones"]
                if m["doneOn"] and self.now[:10] <= m["doneOn"] < self.then[:10]]

    def entry(self, goal, at, kind, text, why):
        story = self.documents.setdefault("story/%s-%s" % (goal, at[:7]), {"goalId": goal, "month": at[:7], "entries": []})
        if not any((e["at"], e["type"]) == (at, kind) and (kind != "milestone" or e["text"] == text)
                   for e in story["entries"]):
            story["entries"] = sorted(story["entries"] + [{"at": at, "type": kind, "text": text, "why": why}],
                                      key=lambda e: e["at"])

    # --- the end

    def finish(self):
        self.profile["testNow"] = self.then
        progress = plan_engine._run_progress({"today": self.then[:10], "documents": self.documents})["goals"]
        for name, g in self.goals.items():
            g["progress"] = progress[name]

    def chart(self):
        """All goals together, as after a week in real life, or None if nothing has begun."""
        shown = plan_engine._run_chart({"today": self.then[:10], "documents": self.documents, "show": "overview"})
        if not shown["shown"]:
            return None
        self.profile["overviewShownOn"] = self.then[:10]
        return {k: shown[k] for k in ("shown", "drawing", "text")}

    def summary(self):
        goals = {}
        for name, g in self.active.items():
            states = [s["state"] for s in self.steps(name).values() if s["plannedStart"] and self.over(s)]
            current = (g["measure"] or {}).get("current")
            goals[name] = dict({k: states.count(k) for k in ("done", "partly", "missed")},
                               result=[self.before[name], current] if current != self.before[name] else None,
                               milestones=[m["title"] for owner, m in self.stones() if owner == name],
                               track=g["progress"]["track"], completion=g["progress"]["completion"])
        waiting = [k for k, s in self.steps().items() if s["state"] == "booked" and (s["plannedStart"] or "9") < self.then]
        return {"from": self.now, "goals": goals, "notAnswered": waiting,
                "habits": {k: {"days": len(g["habit"]["days"]) - self.habit_days[k], "of": len(self.days())} for k, g in self.habits.items()},
                "reached": [k for k, g in self.active.items() if g["measure"] and g["progress"]["completion"] == 100]}


# --- command line ----------------------------------------------------------------

def in_order(changed):
    """The paths in the order in which they are saved: the test date last."""
    order = ("steps", "story", "goals", "profile")
    return sorted(changed, key=lambda p: (order.index(p.split("/")[0]), p))


def _versions(arguments):
    versions = {}
    for argument in arguments:
        collection, _, name = argument.partition("=")
        with open(name, encoding="utf-8-sig") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line)
                    if not isinstance(row.get("version"), int):
                        raise EngineError("no_version", "%s/%s: read it again with its version" % (collection, row["id"]))
                    versions["%s/%s" % (collection, row["id"])] = row["version"]
    return versions


def _write(changed, versions, out):
    os.makedirs(out, exist_ok=True)
    writes = []
    for path in in_order(changed):
        name = os.path.abspath(os.path.join(out, path.replace("/", "__") + ".json"))
        with open(name, "w", encoding="utf-8", newline="\n") as f:
            json.dump(changed[path], f, ensure_ascii=False)
        writes.append(dict({"op": "set", "path": path, "file_path": name},
                           **({"ifVersion": versions[path]} if path in versions else {})))
    return [writes[i:i + FILES_PER_BATCH] for i in range(0, len(writes), FILES_PER_BATCH)]


def main(argv):
    try:
        out = [a[len("out="):] for a in argv[2:] if a.startswith("out=")]
        files = [a for a in argv[2:] if not a.startswith("out=")]
        if len(argv) < 2 or not out or not out[0]:
            raise EngineError("bad_input", "use: test_year.py <jump> out=<folder> profile=<file> goals=<file> ...")
        try:
            data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig") or "{}")
            documents = {}
            for argument in files:
                documents.update(plan_engine._read_file(argument))
            versions = _versions(files)
            result = jump(documents, argv[1], data.get("busy") or [])
            batches = _write(result.pop("changed"), versions, out[0])
        except (KeyError, TypeError, AttributeError, ValueError, OSError) as e:
            raise EngineError("bad_input", "%s: %s" % (type(e).__name__, e))
        result, code = dict(result, batches=batches), 0
    except EngineError as e:
        result, code = {"error": e.code, "detail": e.detail}, 2
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
