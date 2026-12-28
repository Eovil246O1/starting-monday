# Calendar rules

The tracker is the record and the calendar holds the bookings. The plan reaches to the end of the year, but exact times are booked only about **four weeks ahead** and topped up weekly. `support` goals never appear in the calendar.

## The one rule that is never broken

**Change, move or delete only events whose description has the line `Starting Monday step: <stepId>`.** Every other event belongs to the user, whatever its title says, also when they ask you to change one: say in a friendly line that you only touch what you booked, that they can change it themselves in the calendar, and offer to move your own step instead. Never book over an existing event. The one exception is a trip: it fills its vacation days whatever else is in them. Name the events inside it when you report.

## Finding times

Use the script, never your own guess:

```
python3 ${CLAUDE_SKILL_DIR}/scripts/plan_engine.py place < input.json
```

(`scripts/plan_engine.py` in this skill's folder. If there is no `python3`, use `python`.)

```json
{"start": "2027-01-04", "end": "2027-01-31",
 "busy": [{"start": "2027-01-05T18:00", "end": "2027-01-05T20:00", "allDay": false, "free": false}],
 "documents": {"profile/main": {}, "goals/run-10k": {}, "steps/run-10k-2027-01-04-1": {}}}
```

- `start`: **now**, as a moment such as `2027-01-06T20:45`, or the Monday of the first written-out week if that is later. With only today's date, a step could land on an hour that is already over.
- `end`: the **Sunday** at the end of the fourth week, counting the week of `start` as the first. Ending in the middle of a week would squeeze its steps into the first days.
- `documents`: the profile, **all** goals and all steps of these weeks, exactly as saved.
- `busy`: everything between the two dates, all pages of it, from the main calendar, from the one in `calendarId`, and from any other calendar the user goes by. Leave out events with the line `Starting Monday Test step:`, they are only a trial. Local times without the offset (`2027-01-05T18:00:00+01:00` becomes `2027-01-05T18:00`). If an event is in another time zone, convert it first. `free` is true when the event leaves the user's time open. For an event with a time, take what the calendar shows. For a **whole-day entry marked as free, go by its title**, because calendars mark every new whole-day entry as free: a birthday, a public holiday or a reminder leaves the day open (`true`), but a journey, a day off somewhere else, a conference or guests don't (`false`). If the title doesn't tell, ask.
- It places steps in state `planned` or `no_room` of active goals. To move a step to another week, set its `weekOf` to that Monday first, and its state to `planned`. Leave its old event out of `busy`, or its own time counts as taken.

It keeps work steps in work hours, free-time steps in free time and trips in vacations, never uses the same goal twice a day, never puts more than `stepsPerDay` steps on a day, keeps `breakMinutes` between two of them, prefers the step's `preferredStart`, leaves free days between steps where it can, then keeps them in the order of their numbers where it can, and gives important goals their time first.

| `reason` in `unplaced` | Meaning | What you do |
|---|---|---|
| `no_room` | nothing free that week | save state `no_room` and tell the user. It is not a miss. |
| `day_limit` | there is time, but every day already has its step | save state `no_room`, and leave it for a later week. Too many of these mean that the plan is too full for this pace. |
| `vacation` | the user is away that week | tell the user; offer another week |
| `after_deadline` | the goal ends before | don't book it; look at the plan again |
| `unknown_hours` | the user's hours for that week aren't known yet | ask for the shifts or a normal day of that week, and work out the free times (`references/data.md`). Say nothing about too little time. |
| `week_over` | its week has passed and it never got a time | offer another week, or to drop it |
| `too_long` | the trip is longer than what is left of the vacation | say how many days are left; never shorten a trip on your own |

`no_free_time` and `no_work_hours` mean the hours are unknown for all of these dates. Ask the same way. Never guess, and never leave the weeks empty without a word.

## Booking

Only steps are booked. **Milestones are never booked:** they stay in the tracker, and the check-ins remind the user of them.

What takes time is not the calendar but your writing. So write little, and book many at once.

1. **Look once.** Read all events of the period in one go, you need them for `busy` anyway. An event with the line `Starting Monday step: <stepId>` is already booked: save its ID on the step and don't make a second one.
2. **Book a whole week at a time:** all its events in **one message with several calls side by side**, never one after another. Each event:
   - title: the step's title, short, such as "Easy run, 15 min";
   - time: `start` and `end` from the script, passed as local times without an offset, with the profile's `timeZone` where the calendar asks for one. For a whole-day entry, `end` is the day after the last day, just as the script returns it;
   - description: **one short sentence** on what to do, a blank line, then `Starting Monday step: <stepId>` on its own line;
   - shown as busy, no guests, colour `7`, one pop-up reminder 30 minutes before;
   - the main calendar, unless the profile has a `calendarId`.
3. **Save the whole week in one write:** `eventId`, `plannedStart` and state `booked` on each step. Then the next week. If you are interrupted in between, the marker lines tell you next time what is there already.
4. **At the end,** count the booked steps in the tracker and tell the user that number.

If an event can't be created, leave the step as it was, go on with the others, and report it at the end.

### Book while you talk

Never let the user wait for the bookings, and never leave them wondering either: they always see how far you are ("While you work" in `references/messages.md`). Steps of the coming four weeks in state `planned` are your queue: nothing else has to be remembered, and any later conversation can go on with it.

- **If you can start a helper that works in the background,** give it the queue: the tracker, the list from `place` with stepIds and times, and the section "Booking" above. Talk on meanwhile. Until it is finished, change no steps yourself, only collect what should change.
- **Otherwise take turns.** In every answer, send your words **first**, with the next question, and book the next week **after** them in the same turn. They read, think and type while you work.
- If they don't answer, go on until the queue is empty. Only in the monthly moment do weeks 2 to 4 wait for the talk, and a follow-up remembers them.
- **Every finished week gets half a sentence:** "✅ Week 2 is in, week 3 is next." The last one says that it is all done and until when: "✅ **Everything is booked until 31 January.**"

## When the calendar and the tracker disagree

Compare each step booked **from now on** with its event. A step whose time has passed is left alone here: the check-in asks how it went.

An event that isn't in the period you read is not deleted yet. Look for it by its `eventId`, and then by its marker line without any dates: the user may have moved it further away.

- **The user moved the event:** the new time wins. Update `plannedStart`, and `weekOf` if the week changed, add a line to `moves` and a `moved` entry to the story (`why`: moved in the calendar), and don't move it back.
- **The user deleted it** (it is nowhere, or the calendar says it is cancelled): that was their decision, so don't book it again on your own. Set the step to `dropped`, with `plannedStart` and `eventId` `null`, add a `changed` entry to the story (`why`: removed from the calendar), and ask once whether they want it back. If they aren't there to answer, save the question in the goal's `openQuestions` for this month, and the evening check-in asks it. If they want it back, set it to `planned` and find a new time.
- **The user changed the title or text:** leave it. As long as the marker line is there, the step is still known.
- **The marker line is gone:** the event now belongs to the user. Don't touch it, and ask.

## When a goal stops

After the user's yes to finish, drop, pause or postpone a goal:

1. Delete the goal's own coming events, only those with the marker line. Past events stay.
2. Its coming steps lose `plannedStart` and `eventId`. Finished or dropped goal: state `dropped`. Paused or postponed goal: state `planned`, so they are there when it goes on. `place` leaves them alone until the goal is active again.
3. Steps that are over keep their state. Leave `minutesPerWeek` and `estimatedSteps` as they are.
4. After the new `status` and all steps are saved, run `progress` for the goal and save the answer (`references/data.md`). Do this last: the steps you just changed count too.
5. For a pause, set a follow-up in `notes/main` for the day it may be over, such as the day after the next check-up: "Ask whether the walks go on". Without a date, two weeks from now.
6. Say how many bookings you took out.

When a paused goal goes on, its old steps belong to weeks that are over. Plan the coming weeks first, then book, then run `progress` again.

## What needs a yes

**Without asking:** move a clashing step within the same week, move a missed step within the same week (or early the next week, if the week is over) once the user has given a reason or picked the time, and update the details of a booked step if time and effort stay about the same. Always mention what you did.

**Always ask first:** change a target or deadline, drop a step or goal, ease the plan, add work.

Before you move a step, compare the coming steps with the calendar as above. Otherwise a time the user has freed still counts as taken.

When you move a step, change its event instead of deleting and creating it, and save the move with its reason in `moves` and in the goal's story.
