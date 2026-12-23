---
name: goals-schedule
description: "Books the steps of your goals into Google Calendar around your work, free time and vacation, tops the bookings up to four weeks ahead, and moves them when plans change. Use when someone wants to schedule, reschedule or rebook goal steps, or says a day no longer works."
---

# Book the calendar

Read `references/calendar.md` first. It has the rules for finding times, booking and moving, and the one rule that is never broken: only events with the line `Starting Monday step: <stepId>` are yours. `references/data.md` says how to find the tracker and how to save, and `references/messages.md` how you sound.

Without a tracker, offer to start one (`goals-start`). Without access to Google Calendar, say how to connect it (in Claude: Settings, Connectors, Google Calendar), book nothing, and keep the plan as it is.

Which one is it?

- "Book", "schedule", "top up": **Book the coming weeks**.
- "Move", "I can't on Wednesday", "that day doesn't work": **Move a step**.
- A goal was finished, dropped, paused or postponed: do what "When a goal stops" in `references/calendar.md` says, and report it in one sentence.

## Book the coming weeks

The period runs from this moment, or from the first written-out week if that is later, to the Sunday at the end of the fourth week, unless the user names another.

1. **Read** the profile, all goals, the steps of the period, and everything in the calendar for it.
2. **Compare** the steps booked from now on with their events first, as "When the calendar and the tracker disagree" says. Save new times the user chose. Look for an event that seems to be gone before you believe it. Collect the steps whose event really is gone, to ask about them in your report.
3. **Look for events that already carry a step's marker** while the step has no `eventId`: an earlier booking was interrupted. Save them on their steps instead of booking again.
4. **Run `place`** (`scripts/plan_engine.py`) for the rest. If nothing is left to place, say that everything is booked until which date, ask about deleted ones if there are any, and stop.
5. **The first time** (no step was ever booked and no event carries a marker line), show the list and ask for a yes: one line per step with day, time and title, grouped by week, then the steps that found no time and why. Topping up later needs no yes, only a report.
6. **Book a whole week at a time,** all its events side by side, and save the week in one write ("Booking" in `references/calendar.md`). If they want to talk meanwhile, book while you talk.
7. **Count** what is booked in the tracker, and report: how many steps, until which date, what found no time and what you suggest for it, and which events the user had moved or deleted. One question at most. Then run `progress` for all goals, and save it wherever it differs from what is saved.

If the weeks ahead have no steps written out yet, don't book thin air. Say that the next weeks need planning first, and offer it (`goal-plan`, "The next weeks").

## Move a step

1. Find the step. If the user's words fit more than one, ask which. Compare the coming steps with the calendar first, as in step 2 above, so that times the user has freed count as free.
2. **An event without the marker line is not yours,** even if it stands in the way. Say that you only change what you booked yourself, and offer to move your own step instead.
3. Find the time. If the user names one, check that it is free in the calendar. If they name only a day, or none, take the best free time with `place`: set the step to `planned`, with `weekOf` for its new week, and give only the wanted days as `start` and `end`. If today is one of them, `start` is the present moment.
   - Same goal twice on one day, two steps close together, or outside the usual free time: say so and do it anyway if the user asked for exactly that.
   - Nothing free: say so and offer the nearest day that works.
4. **Change the event** (same event, new time), then save the step: `plannedStart`, `weekOf` if the week changed, a line in `moves` with the reason, and state `booked`. Add a story entry of type `moved`.
5. Confirm in one sentence with the new day and time.

If a whole day or week falls away, do the same for each of its steps, keep the most important goals first, and report once.
