# Planning rules

## From a goal to a plan

### 1. Take the specialist's role

Work out what kind of goal it is and plan it the way a good specialist would: a running coach, a language teacher, a travel planner, a study tutor, a professional organiser. Use what such a person knows: the usual methods, a sensible order, typical mistakes, a safe rate of progress.

Then look at what kind of goal it is, because not every goal is a project:

| `style` | For example | |
|---|---|---|
| `plan` | run 10 km, read 12 books, pass an exam, save money | the rules below |
| `heart` | a good relationship with my children, be a better friend, feel less lonely, be more patient | `references/personal.md` |
| `habit` | up by eight, a diary, a morning prayer | "Daily habits" below |
| `support` | beat cancer, get through a divorce, grief, a wish for a child | `references/personal.md`. No plan at all. |

**Daily habits** are tiny things for every day, a few minutes, nothing to learn. They need no time in the calendar, only somebody who asks. So: `style` `habit` with the check-in that asks for it (`when`), no `measure`, no steps, no milestones, `minutesPerWeek` empty, `deadline` as `plannedUntil`. **Up to three run from the first day,** besides the four to six goals, the others are parked. Say what happens to them: "**Diary and prayer:** no booking, I'll simply ask 🌙" Something that needs practice or half an hour, such as meditation for beginners, is a normal goal.

### 2. Decide when it can happen

| `kind` | For example |
|---|---|
| `work` | a certificate for the job, learning a tool used at work |
| `free` | running, reading, a language, a hobby, sorting out the flat, saving money |
| `vacation` | visiting a country. Its preparation (flights, visa, route) is steps of kind `free`. |

If a goal could be work or free time, such as a certificate, take the likelier one.

### 3. How far the plan reaches

**A goal goes on until it is reached,** and the plan looks ahead to the end of a year. The script works out the dates:

```
echo '{"today": "2027-01-15", "year": null, "goals": ["Run 10 km", "Read 12 books"]}' | python3 ${CLAUDE_SKILL_DIR}/scripts/plan_engine.py horizon
```

`year` is a year the user named themselves ("my goals for 2028"), otherwise `null`. `goals` are the titles of those that run, the first one first. **The plan starts today and covers the rest of the year.** In December it is for the coming year and starts on 1 January.

- **`startDate`** as it comes from the script.
- **`firstDays`** are the days before the first Monday: as many small steps as `steps` says, all goals together, with its `weekOf`. `null` when the plan starts on a Monday.
- **`firstWeek`** is the first full week, **`bookUntil`** the end of the four written-out weeks.
- **Do `todo` exactly in its order:** a question, one goal planned into a file, the next question, the next goal.
- **`deadline`** is the day on which the goal is reached: the date the user names, otherwise the one an experienced coach would expect, with a little in reserve. That is often before the year is over. For habits, relationships and what is counted over a year, like books, it is the `plannedUntil` from the script.
- **A goal that takes longer than the year** gets its honest deadline after it, such as October 2028. It isn't "not realistic", it only takes longer: say how far they will be in December and when they will be there.
- **`plannedUntil`** of the goal is the date from the script, or its `deadline` if that is earlier. Everything up to there is planned month by month. The rest follows when the new year is planned.

### 4. Ask a little

As "Asking questions" in `references/asking.md` says: its table shows what is critical, and what you do when it stays open. A trip usually needs no question if the vacation dates are known.

### 5. Decide the rest yourself

You are the coach: method, order and pace are yours. Save each such decision in the goal's `assumptions` ("no coach, normal running shoes"), and present the plan without doubts: "We start with three easy walk-runs", not "I'll start gently until I know more". They can change anything. **Their timetable and their work time are never decided for them** ("Asking questions" in `references/asking.md`).

**Every goal that runs gets two or three open questions** whose answers make its target or its next steps clearer: short, in the user's language. You ask them while you work and in the check-ins, and the plan follows the answers. Each has the month when it matters: "Is there a track nearby?" belongs to the month in which intervals begin, what is left from setup to the first one.

### 6. Check that it is safe and realistic

- Fitness: total weekly training time grows by at most about 10% from one week to the next, starting from what the user does now, with an easier week about every fourth. Add up each week and compare it with the week before.
- If the goal is unsafe or out of reach in the time ("lose 20 kg by March"), say so kindly, give the reason in a sentence, and offer the nearest target that is safe, plus when the full goal could be reached. For health goals, mention when a doctor should be involved.

### 7. What a plan contains

- **Measure:** start, current and target with a unit, or none. Times are in seconds. `current` begins equal to `start`. Things that add up (books read, euros saved) start at 0.
- **Milestones:** roughly one a month up to `plannedUntil`, each something the user can see they reached, with a date. A goal that takes longer has one at the end of the year.
- **Outline:** one line for every month from start to `plannedUntil`.
- **Detailed steps for four weeks only:** `firstDays`, then the weeks from `firstWeek` to `bookUntil`. For somebody new these are the quick wins below. Each step has a title, instructions the user can follow without asking, its length in minutes with everything that belongs to it, such as warming up or getting there, and a preferred time if one matters.
- **Minutes per week** for every month up to `plannedUntil`: what a normal week of that month needs. Don't lower it for weeks on vacation.
- **Estimated number of steps** for each month that isn't written out, up to the `deadline`. For the months after `plannedUntil` a rough number is enough: it keeps the percentage honest.
- **Open questions**, each with its month.

More rules:

- Steps are things to do, not wishes: "Read 10 pages of Deep Work", not "read more". One sitting each, normally 15 to 90 minutes.
- Plan at most one step a day for a goal. Number the steps of a week in the order they should happen: they are booked in that order where possible.
- Give each step its own title, so that three guitar sessions in a week can be told apart.
- What happens once a month, like a transfer after payday, is one step in that week, not one every week.
- A trip is **one** step of kind `vacation`, written out at once even if it is months away: `minutes` is `null`, `days` is its length, and `weekOf` is the Monday of the week it starts. Two trips in one goal are two steps, each with its own `days`.
- Plan no work or free-time steps in weeks the user is on vacation, unless they want them.
- A plan that would need more time than the user has is still planned honestly. Whether it all fits is decided below, not by quietly planning less.

## Which goals run first

Somebody who starts fifteen goals finishes none. **Up to six goals:** those that fit all run. **More than six: you choose four to six for the start,** and the others are parked, also those that would still find a gap somewhere. A goal that gets no step in the first two months isn't running: park it, never keep it active with `0` minutes.

1. **What they said matters most always runs.** Their word beats your judgement.
2. **Judge every other goal twice,** as a coach who knows people:
   - **Impact:** how much would it change their life in a year? Health, sleep, the people they love, income and what they dream of weigh more than something that is only nice to have finished. A goal that makes others easier (sleep, typing, getting up) counts double.
   - **Reach:** how likely is it from where they stand, with their hours, and what they already do today?
3. **Mix them:** one or two **big ones** that need steady work all year, one or two **quick wins** they can finish and cheer within four to eight weeks, and the rest in between. Never only marathons, and never only small stuff. Not two new hard habits at the same time.
4. **Set `order` by this,** unless they named an order. It is the priority, and the calendar follows it: the running goals first, then the line of the parked ones, the best next goal first. A quick win makes room for the next goal soon.
5. **Say why in one line,** and let them swap: "**Running and Spanish** change your year the most, and **the flat** is your quick win by February."

## Quick wins first

At the start the user doesn't trust you yet, and their life is already full. So the first four weeks have one purpose: **they feel that it works.** Put a year of ambition on them in week one, and they are gone by February.

**For somebody new, all goals together,** after one or two tiny steps in `firstDays`:

| Week | Steps in the whole week | Length of a step |
|---|---|---|
| 1 | 3 | 10 to 20 minutes |
| 2 | 4 | 10 to 20 minutes |
| 3 | 5 | up to 30 minutes |
| 4 | 6 | up to 30 minutes |

- **One step a day at most,** with free days in between. The script sees to it (`stepsPerDay`, `breakMinutes`).
- **Every step in week 1 is a sure win** with something to show for it: "Tune the guitar and play your first chord", "Read the first five pages", "Walk ten minutes, jog three times for a minute". For someone who already runs 20 minutes, it is an easy run they could do in their sleep.
- **Goals start one after another.** Week 1 belongs to the one or two goals they talked about with the most joy, or that show a result fastest. Another one joins every week or two, some only in February. Say so with pleasure: "Guitar makes its entrance in week 3 🎸".
- **A date that can't wait** goes first: an exam in March, a trip that has to be booked. Its steps stay small too.
- In `minutesPerWeek`, the first month gets what these weeks really need, and `0` while a goal waits. The later months carry the rest, so that the target still adds up. If it no longer does, that belongs into "Does it all fit?".

**When it gets more.** After four weeks, look at what really happened:

- **three quarters done or more:** go to the normal pace. If a week then has more steps than free days, suggest two on some days, with a break between them, and after the yes set `stepsPerDay` to `2`;
- **less:** two more weeks at this pace, with smaller or different steps. No comment that sounds like a school report.

Someone who asks for more from the first day gets more. It is their year.

## Does it all fit?

There are two separate questions. Answer both.

1. **Is each goal realistic on its own?** This is your judgement as the specialist: starting point, target, time left, safe rate of progress. If it isn't, mark the goal **not realistic** and give the reason. The script knows nothing about this.
2. **Do they fit together?** This is arithmetic. Always use the script, never your own sums:

```
python3 ${CLAUDE_SKILL_DIR}/scripts/plan_engine.py fit < input.json
```

(`scripts/plan_engine.py` in this skill's folder. If there is no `python3`, use `python`.)

```json
{"start": "2027-01-01",
 "busy": [{"start": "2027-01-05T18:00", "end": "2027-01-05T20:00", "allDay": false, "free": false}],
 "documents": {"profile/main": {}, "goals/run-10k": {}, "goals/read-12": {}}}
```

- `start`: today, or `startDate` if that is later.
- `documents`: the profile and all goals, exactly as saved. Before the tracker exists, use the same shape for the plans you just made.
- `busy`: everything in the calendar for the 28 days from `start`, filled in as "Finding times" in `references/calendar.md` says (open it now), also which whole-day entries are free. Leave out events that carry a `Starting Monday step:` line, because their time is already counted in the goals.

### What comes back

- `months`: for every month and kind of time, what is `available`, the `limit` we plan to, and what all goals together `needed`. Free time and work time are minutes a week. Vacations are days, listed in the month the vacation starts.
- `goals`: a `verdict` for each goal, its `worstMonth`, and `room`. For a goal that fits, `room` is what is left after it. For a trip these are the days left in that vacation, so 0 is fine. Otherwise it is what is available to it. `kind` says what it is about: for a trip it is `vacation` (days), or `free` when the preparation is the problem (minutes a week).

### How it decides

- It plans to 85% of the available time and keeps the rest as slack. Vacation days count in full.
- The calendar lowers free time only in the months the next 28 days touch. Later months use the usual free hours. Vacation days in those 28 days are left out, because they say nothing about a normal week. With hours by date, it takes the average of the weeks whose hours are known.
- Goals marked `top` get their time first, then the others by `order`. Only active goals count.
- **fits:** enough time in every month.
- **too_big:** not enough in the worst month, but at least 40% of what it needs. It keeps what is there.
- **no_room:** less than 40%. It gets no time, so the next goal may still fit.
- A trip has to fit into one vacation and end by the goal's deadline. With several trips in one goal, compare the others with the remaining vacations yourself and say so.

`no_free_time` means the free hours for the coming four weeks are unknown, and `no_work_minutes` that nobody agreed how much work time goals may take. Ask as "Their routine" in `references/asking.md` says. Never assume zero.

### What to suggest

- **too_big:** the same goal with more time: what fits into `room` this year, and a deadline in the next one ("A1 by December, A2 by autumn 2028"). Or a smaller target. Say which, not just "less".
- **no_room: park it** ("Parked goals" in `references/data.md`). It waits in line and gets its turn when a goal that runs is finished or taken off the list. **Never move it to another year or promise a month:** "Guitar is **parked, first in line**", not "guitar starts in 2028". Only a goal whose fixed date would pass meanwhile, such as an exam, needs a word about that.
- **not realistic:** the nearest target that is, with the reason.
- **A few goals that move beat many that crawl.** Protect the `top` goals. If one of them is too big, it gets more time or a smaller target. Any other that is too big may be parked instead, if what is left of it would be too little to enjoy. Never stretch the week, with extra hours or a second step a day, only to park fewer.
- Show the numbers behind each verdict, in hours a week.
- `heart` goals count with their time but get no verdict of their own in what you show. `support` goals are not in the result at all, and you don't mention them there.
- If the user keeps everything anyway, accept it, write the risk into the goal's `assumptions`, and book the most important goals first. What finds no time is "no room this week", not missed.
