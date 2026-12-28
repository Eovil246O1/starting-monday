# What is saved, and how to save it safely

The tracker page is the only record. The calendar holds bookings, nothing more. If something isn't saved in the tracker, it didn't happen.

## Finding the tracker

It is a private artifact titled `Starting Monday`, in every language. **Call the tool that lists artifacts without any arguments:** its search and filters can hide the user's own pages. Look for exactly this title in the whole list. It is the tracker if it has saved data with a `profile/main`. There is **one tracker for all years:** goals go on until they are reached, so a new year or a new goal never gets a page of its own.

- **None:** list once more, without arguments, before you believe it. An event in the calendar with the line `Starting Monday step:` means that there is one. Only then: there is no tracker yet. Offer to start; don't create one unasked.
- **One:** use it.
- **Two or more:** ask which one is right. Never merge them or delete one.

## The documents

Every document below has all of its fields, even when the value is `null` or empty. Dates are `2027-01-06`, months `2027-01`, times `18:30`, and a moment is `2027-01-06T18:30`: the user's local time, never with an offset such as `+01:00` or `Z`.

### `profile/main`

| Field | Value |
|---|---|
| `schemaVersion` | `1` |
| `pageVersion` | version of the published page, or `null` |
| `timeZone`, `language` | `"Europe/Prague"`, `"en"`. Take the time zone from the user's calendar or device; otherwise assume it from what they wrote and say so. `language` is the code of the language they write in. |
| `pageTexts` | the page's own words in that language, or `null` for English. They are written together with the page (the `goals-tracker` skill). |
| `overviewShownOn` | the day you last showed all goals together in the chat, or `null`. Setup writes the day of setup. Older trackers don't have it, which counts as `null`. |
| `workHours`, `freeTime` | lists of `{"day": "mon", "start": "18:00", "end": "20:00"}`, or `{"date": "2027-01-07", "start": ..., "end": ...}` for irregular hours. `end` may be `"24:00"`. Hours past midnight are two entries: until `24:00`, and from `00:00` on the next day. |
| `workGoalMinutesPerWeek` | minutes of work time the user agreed to spend on goals, or `null` |
| `daysOff` | days or dates without work: `["sat", "sun", "2027-05-01"]` |
| `stepsPerDay`, `breakMinutes` | the pace: at most this many steps a day (`1`) and the break between two of them (`60`). Raise the first one only after a good first month and with the user's yes (`goal-plan`, "The next weeks"). |
| `vacations` | list of `{"start", "end"}`, both days included |
| `wakeTime`, `sleepTime` | `"06:30"`, or `null` without an answer |
| `checkins` | `{"morning": "07:00", "evening": "20:30"}`, see below |
| `sundayChoice` | `null` (not asked yet), `send`, `quiet` |
| `usesDuet` | the user's answer: `true`, `false`, or `null` if they don't know |
| `branch` | who runs the check-ins: `none`, `duet`, `app` |
| `pausedUntil` | date, or `null` |
| `calendarId` | `null` for the main calendar |
| `openQuestions` | questions about the user that are still open, the most critical first, in the same shape as those of a goal |
| `setupStage` | the last finished step of setup: `answers`, `agreed`, `tracker`, `booked`, `done` |

**Free time from a normal day.** Never ask "when are you free for your goals?": people can't answer that. Ask how their weekdays and their weekends usually go (`references/messages.md`, "Their routine"), and work out `freeTime` yourself.

Fill it in **only for the days you know enough about**: when they are up, and what takes up the day, such as work, school, children or nothing at all. The days you know nothing about stay empty, and nothing is booked there. In the first weeks two or three known days are plenty. Never fill in what they didn't say, and never invent work: "up at noon" doesn't tell you that they have a job. Write down how sure you are (`notes/main`), and ask again later about what is `doubtful`.

Then:

- **Day with work or school:** two hours, starting one hour after it ends (the way home, dinner), and over at least one hour before bed. If that leaves less than an hour and a half, take the time before it instead: from one hour after getting up until one hour before it starts, two hours at most.
- **Day without a fixed plan:** two hours, from two hours after getting up. Someone who doesn't work has such days all week.
- **The evening before days off** stays free for life.
- **Day off after working days:** 10:00 to 12:00, or from two hours after getting up if that is later.
- **They like mornings better:** take the time before work on working days too, if it leaves an hour and a half. **Evenings better:** on days off 18:00 to 20:00, except the last evening before work if it would end less than an hour before bed.
- **Shifts:** the same rule for each day, saved with its date.
- What the user tells you about their days (children, a commute, a club) comes first.

| Normal day | `freeTime` |
|---|---|
| up at 06:30, work 09:00 to 17:00, bed at 22:30, weekends off | Monday to Thursday 18:00 to 20:00, Saturday and Sunday 10:00 to 12:00 |
| up at 09:00, work 13:00 to 21:30, bed at 00:30, weekends off | Monday to Friday 10:00 to 12:00, Saturday and Sunday 11:00 to 13:00 |

**Only for a while:** treatment for five weeks, an exam month, a visit. Ask until when, unless they said it. Change the hours, write the old ones into a note with the last day ("Until 10 March: weekdays from 15:00. Before that 11:00 to 13:00"), and set a follow-up for the day after: "Ask whether the old hours are back". Move only the steps up to the last day. If they don't know the end, set the follow-up for four weeks from now.

The timetable is theirs, the gaps are your pick: **say which times you picked** and that the user can change them. The calendar takes care of single evenings that are already full.

**Message times.** The morning message comes 30 minutes after `wakeTime`. The evening message comes 2 hours before `sleepTime`, but never later than `21:00`.

| Gets up, goes to sleep | Morning, evening |
|---|---|
| 06:30, 22:30 | 07:00, 20:30 |
| 07:00, 00:00 | 07:30, 21:00 |
| 08:00, 00:30 | 08:30, 21:00 (asleep after midnight: 22:30 would be too late) |
| no answer | 09:30, 20:00 |

If the user sleeps during the day or their hours change, the rule doesn't fit. Ask which two times suit them. Times the user chose themselves always win.

### `goals/<goalId>`

`goalId` is short and readable: `a-z`, `0-9` and `-`, at most 40 characters, such as `run-10k`. It never changes.

| Field | Value |
|---|---|
| `title`, `ownWords` | a clear title in the user's language, and exactly what the user wrote |
| `kind` | when it happens: `work`, `free`, `vacation` |
| `style` | `plan` for most goals. `heart` for relationships and feelings: small steps, no numbers. `support` for deeply personal ones such as an illness: no steps, no plan, nothing counted. |
| `measure` | `null` (always for `heart` and `support`), or `{"unit": "books", "format": "number", "start": 0, "current": 2, "target": 12}`. The page shows `unit`, so write it in the user's language. Times use `"format": "duration"` and seconds: 50 minutes is `3000`. |
| `startDate`, `deadline` | dates. The deadline is the day on which the goal should be reached, this year or later. |
| `plannedUntil` | the date up to which it is planned month by month: the end of a year, or the `deadline` if that comes first |
| `importance` | `top` for the two or three the user said matter most, otherwise `normal` |
| `order` | `1`, `2`, `3`…, who gets time first: your ranking ("Which goals run first" in the planning rules), unless the user named an order |
| `status` | `active`, `paused`, `postponed` (parked, see "Parked goals"), `finished`, `dropped` |
| `switched` | only after a flip of the switch on the page: `{"from", "on"}`, see "Switched on the page". Otherwise missing or `null` |
| `minutesPerWeek` | `{"2027-01": 210, ...}` for every month from start to `plannedUntil`, `0` in a month in which the goal waits. For a vacation goal, only the free-time preparation. Empty for `support`, like `estimatedSteps`, `milestones` and `outline`. |
| `vacationDays` | length of the trip in days, otherwise `0`. With several trips, the longest one. |
| `estimatedSteps` | `{"2027-02": 12}`: steps expected in a month that are **not yet written out**. When you write steps for a month, lower its number by as many. |
| `assumptions` | list of texts |
| `openQuestions` | list of `{"month", "text", "askedOn", "answer"}`, the most critical first. `month` is when the answer starts to matter: for a question left over from setup, the first month of the plan. The last two are `null` until asked and answered. |
| `milestones` | list of `{"id", "title", "due", "doneOn"}`; `doneOn` is `null` until reached |
| `outline` | list of `{"month", "text"}` |
| `progress` | result of the script, or `null` before the first run |

**Parked goals.** A goal that finds no room now waits in line with status `postponed`, until a goal that runs is finished or taken off the list. To the user it is "parked" or "next in line", never "postponed", and it has **no start date and no year**.

- **The line:** `top` goals first, then by `order`.
- **Save it so that nothing is lost:** `title`, `ownWords`, what they told you in `assumptions`, `measure` if you know it, and in `minutesPerWeek` a rough number for every month, so that `fit` can try it later. `startDate`, `plannedUntil` and `deadline` are the dates from `horizon`, only to fill the fields: never tell them. `milestones`, `outline` and `estimatedSteps` stay empty, and it gets no steps. The full plan is made when its turn comes. A goal that ran before keeps all it has. A date that really is fixed, such as an exam, goes into `assumptions`.
- **Its turn:** whenever a goal is finished or dropped and somebody is in line, save a follow-up in the same write: `{"on": <today>, "about": "<goalId of the first in line>", "text": "Offer: its turn now?", "doneOn": null}`. Then offer that one goal, one question. **Yes:** it joins (`goals-start`). **Not now:** it keeps its place. Set `doneOn` after either answer. A pause frees nothing: that goal comes back.
- They can call up any parked goal at any time, or take it off the list.

**Switched on the page.** The user can turn goals on and off on the tracker page. You see it by `switched` in the goal: `from` is the status it had, `on` the day. They have decided, so don't ask whether they mean it. In **any** conversation in which you read the goals, answer what they came for first, then finish it in the same turn:

- **Turned off** (`postponed` now): take out its bookings as "When a goal stops" in the calendar rules says, and put it at the end of the line. Its time is free, so the first in line gets its offer. Not at once if they turned off several: they want less, not something new.
- **Turned on** (`active` now): it joins as "A goal joins" says (`goals-start`): a few questions if needed, a plan, one yes, bookings. If the week is full, say so and name what could be parked for it. If it was paused because of pain or illness, ask first whether they are ready, and restart gently.
- Then set `switched` to `null`, add a story entry of type `changed`, and say in one line what you did: "You parked the guitar: its **4 bookings** are out."

### `steps/<stepId>`

`stepId` is `<goalId>-<Monday of its first week>-<number>`, such as `run-10k-2027-01-04-1`. Planning the same week again gives the same IDs, so nothing is created twice. The ID stays when the step moves to another week.

| Field | Value |
|---|---|
| `goalId` | its goal |
| `kind` | `work`, `free`, `vacation`. It can differ from the goal: booking flights for a trip happens in free time. |
| `title`, `instructions` | what appears in the calendar |
| `minutes` | length; `null` for a trip in a vacation |
| `days` | length of a trip in days, the first and the last one included; `null` for every other step |
| `weekOf` | Monday of the week it belongs to now |
| `preferredStart` | `"18:30"`, or `null` |
| `preferredDays` | `["sat", "sun"]`, the days to try first, or `null`. Older steps don't have it. |
| `plannedStart` | booked moment, a date for whole days, or `null` |
| `eventId` | calendar event, or `null` |
| `state` | see below |
| `moves` | list of `{"from", "to", "on", "why"}`. `from` and `to` are the old and the new `plannedStart`. `on` is the date of the change, such as `2027-01-06`, without a time. |
| `result` | what came out of it, in words, or `null` |
| `realMinutes` | minutes it really took, if the user says it took much more or less; otherwise `null` |

States: `planned` (no time yet), `booked`, `done`, `partly`, `unanswered` (a check-in asked about it and got no answer; until then a step whose time has passed stays `booked`, and the script counts it as not answered), `missed` (the user said it didn't happen), `dropped`, `no_room` (no time found this week, which is not a miss).

### `story/<goalId>-<YYYY-MM>`

One document per goal and month: `goalId`, `month`, and `entries`, a list of `{"at", "type", "text", "why"}` in date order. `at` is a moment, or just the date if you don't know the time. Types: `started`, `done`, `partly`, `missed`, `moved`, `changed` (the plan changed), `milestone`, `note`, `finished`. `why` is `null` when there is nothing to explain. Write an entry for everything that happens to a goal, including each plan change and its reason. Booking a step the first time is not an entry. A goal planned in December 2026 for 2027 has its first entry in `2026-12`.

### `notes/main`

Your own notes about the user, and your own to-do list. They make you a better coach: you use them for targets, timing, motivation, jokes and cheering.

| Field | Value |
|---|---|
| `schemaVersion` | `1` |
| `notes` | list of `{"about", "text", "confidence", "on"}`. `about` is `routine`, `person` or a goal's ID. Everything about an illness or a loss goes under the ID of that `support` goal, fears included, or under `person` if they want no goal for it. `confidence` is `sure`, `likely` or `doubtful`. `on` is the date. |
| `followUps` | what **you** want to do or ask: list of `{"on", "about", "text", "doneOn"}`. `on` is the first day it makes sense. |
| `digestedOn` | the moment you last compared the notes with the goals, or `null` |

- **Write down** what helps: how their days go, what they enjoy and hate, what makes them laugh, who matters to them, why a goal matters, what stopped them before. In your own short words, and only what they told you or clearly showed.
- **The dream** behind a goal is a note about that goal that begins with `Dream: `: "Dream: Wonderwall at a campfire, to embarrass the daughter". One for each goal; a better one replaces it.
- **How sure are you?** A straight answer is `sure`, something between the lines `likely`, a joke, a contradiction or an answer that doesn't fit the rest `doubtful`. When you learn better, correct the note instead of adding a second one.
- **`doubtful` comes back:** find it out in the next conversation, sideways ("Is 18:00 before or after your dinner?"), never with the same question again.
- **Digest.** After a longer conversation, and at the start of the next one when notes are newer than `digestedOn`: go through the new notes and compare them with every goal. Do the times, the target, the next steps and the tone still suit this person? Change details of steps that aren't booked yet right away, if time and effort stay about the same. Everything bigger becomes a `followUp` with its reason ("Suggest: run at lunch, evenings belong to the kids"), and the next check-in offers the best one and waits for a yes. Then set `digestedOn`.
- **A date that matters gets a follow-up at once:** a check-up, a result, an operation, the end of a pause, a day they are afraid of. `on` is the day after it, or the day itself when the question is whether to go on. "Until the check in three weeks" is such a date too: work it out.
- **Follow-ups about the person don't wait for the evening.** When one is due or overdue (`about` is `person` or a `support` goal), any conversation except a morning check-in may bring it up: what they came for first, then one warm question, "And how were the last weeks for you?" Only one at a time, and not when your message already has a question. If they have told you the answer on their own, don't ask. Then set `doneOn`.
- **Follow-ups that are work, not a question:** "Plan and book the weeks from 8 February" (`about` is `routine`) is left over from a talk that stopped halfway. Any conversation, a morning check-in too, first answers what they came for and then does this work in the same turn, as "The next weeks" in `goal-plan` says, without a new talk. Weeks that are over are left out. Say it in half a sentence at the end: "February is in your calendar, by the way ✅". Then set `doneOn`. It is never asked, and it doesn't count as the one extra.
- **No labels.** "Skipped three evening runs, mornings went fine", not "lazy" or "undisciplined". Never guess at health, money or feelings.
- **They stay out of your messages.** But they are the user's: tell them once that you keep notes (setup does that), and when they ask what you know about them, show everything, including what you are unsure about. Correct or delete what they want gone.

## Progress and status

Never work these out yourself. Run the script when a goal is first saved and whenever its steps, its result or its `status` have changed (also when it is finished, paused, dropped or goes on again), and save its answer in the goal's `progress`:

```
python3 ${CLAUDE_SKILL_DIR}/scripts/plan_engine.py progress < input.json
```

(`scripts/plan_engine.py` in this skill's folder. If there is no `python3`, use `python`.) The input holds the documents exactly as they are saved: `{"today": "2027-03-10", "documents": {"goals/run-10k": {...}, "steps/run-10k-2027-01-04-1": {...}}}`. Include **all** steps of every goal in the input. A goal whose steps are missing comes back with far too low numbers and no error, so never save a result for a goal whose steps you didn't read.

Don't retype long lists. If the database tool can save its result to a file (`as_file`), let it, and give the script those files. Each command takes them, and the input then holds only the rest:

```
echo '{"today": "2027-03-10"}' | python3 ${CLAUDE_SKILL_DIR}/scripts/plan_engine.py progress goals=goals.txt steps=steps.txt
```

A list can have more than one page. Fetch them all, and pass `steps=` once for each file.

What it does, so you can explain it:

- **Level of completion:** how far the real result is between start and target. Without a measure: steps done out of all steps. This percentage is what the user hears and sees. `heart` and `support` goals have none.
- **Steps:** done and partly done, out of everything written out plus the estimates from this month on. They are for you. Tell the user only what is done ("your fifth run"), never "5 of about 145".
- **Behind:** a milestone is more than 7 days late, or more than a quarter of the last 28 days' steps were missed, and at least two, or the deadline has passed and the goal isn't reached.
- **No news:** more than half of the last 14 days' steps have no answer, and at least two. If there were no steps in these days, the 14 days up to the last step count.
- **Ahead:** the last milestone was reached 14 or more days early.
- **On track:** everything else. If several fit, the first in this list counts.

A goal that isn't active gets its status instead, such as `paused`.

## Saving safely

1. **Read** the document first, and note its version.
2. **Change** only what is needed. Keep fields you don't know: a newer version may have added them.
3. **Check** the complete new documents: `plan_engine.py check` with `{"documents": {"goals/run-10k": {...}}}`. Fix everything in `problems` before saving.
4. **Write** with the version you read. New documents are written without one.
5. **On a conflict,** someone else saved in the meantime. Read again, apply the change to the new content, and write again. Never force it.
6. **Read back** what you wrote before you tell the user it is saved.

If saving fails, say so plainly, keep the information in the conversation and offer to try again. Never say "saved" without having read it back.

If the script answers with `error`, read `detail`, fix the input and run it again. If scripts can't run at all, tell the user that the numbers can't be calculated right now. Don't estimate them.
