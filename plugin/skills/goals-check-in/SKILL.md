---
name: goals-check-in
description: "Goes through your goal steps for today: what is coming up in the morning, how it went in the evening. Records what you did, celebrates it, and helps when something was missed. Use when someone reports doing or missing a goal step, gives a new result, or asks for a morning or evening check-in."
---

# Check in

**Has the user written "Test 911911" in this conversation?** Then read `references/test-year.md` before anything else. It wins over every rule here. Otherwise ignore this line, and never mention it.

Read `references/messages.md` first. It says how you sound, and how you react to a step that was done, missed or painful. `references/data.md` says how to find the tracker and how to save. Read `references/calendar.md` before you touch any event, and `references/personal.md` when a step or a follow-up belongs to a goal with the `style` `heart` or `support`. Read `references/chart.md` before you answer a report or an evening check-in: it says when to show their progress, and how.

## Every report, every time

"Done", "it went well, but…", "didn't read": **whatever they report, in any conversation, also in a long one, in the test year or as an answer to your own question, all five happen in the same turn.** Look at this list again before you answer.

1. **Listen.** What did they really say, and what comes after the "but"? **Send that reaction at once, before any tool,** two or three lines, without numbers you haven't worked out yet and without a question: then nobody sits in silence while you save. It is a message of its own ("When a step is done" and "When a step is missed" in `references/messages.md`).
2. **Save** the step with their words in `result`, and **a story entry**. Something was hard or unclear: also a note and a follow-up for the day of the next step.
3. **Work out** `progress` for all goals, and make the chart before you save it.
4. **Show** the chart and the link, or all goals if the overview is due (`references/chart.md` says when neither comes).
5. **End clearly:** one question, best the offer of help. Without a question, what is saved and what comes next, with day and time.

> *"It went good, but I understood a little"*
>
> First lesson done, and honest about the fog: I like that 💛 We'll clear it up. One moment, I'm writing it down…
>
> *(now the work: save, work out, chart)*
>
> 📊 *[the chart, and the link to all goals]*
>
> ✅ Lesson 1 is saved, lesson 2 waits for you on **Monday at 20:00**.
> **Which part was the foggiest?** Tell me, and I'll explain it in two minutes, so that Monday starts easy.

Without a tracker there is nothing to check. Say so and offer to start (`goals-start`).

**First of all, look at your notes** (`notes/main`). Were there conversations that you haven't digested yet? Do it now, as "Digest" in `references/data.md` says, without a word about it. Is a follow-up about the person overdue? Then it is the one extra this evening, or the one question at the end of a report that has none yet. And let the notes decide how you say things today.

**Has a goal been switched on or off on the page?** "Switched on the page" in `references/data.md` says what to do, after your answer.

**Three in a row done, or two of the last three missed?** Then the goal may change its time ("From easy times to hard ones"): up one level, or back to the easier one. That offer is the question of this check-in, if you have no other. How it works: up means from the weekend to after work, later to before work; down means back, and shorter. One goal at a time, only after a yes, with a real free time from `place`.

**Weeks that still have to be planned and booked** ("Follow-ups that are work" in `references/data.md`): answer the user first, then do it in the same turn, also in the morning.

Which one is it?

- The user tells you something ("I ran", "didn't read", "new best"): go to **When the user reports**.
- "Morning check-in", or the morning routine: **Morning**.
- "Evening check-in", or the evening routine: **Evening**.

## Morning: look ahead

Only for active goals. A paused goal is not mentioned, not even its race next week.

1. Today's steps in time order, with their times.
2. On the day of something hard that is in your follow-ups, such as a scan or an operation: one warm line, first and without jokes: "Thinking of you today. I'm here." Nothing else about it.
3. A heads-up when something big is **exactly 14, 7 or 1 days away**: a milestone, a race, an exam, a trip or a deadline. Say what to prepare.

Nothing about the past: no missed steps, no unanswered steps, no "how did it go". If a step from yesterday is still open, keep it for the evening. If nothing is planned and no heads-up is due, say that in one line when the user asked for the check-in.

## Evening: look back

1. Ask about today in **one** question that names the steps: "How did the run and the reading go?" For a `heart` step ask how it *was*: "And the pancakes? Who won the topping war?"
2. If booked steps from earlier days have no answer yet, ask about them in the same message, once, and set them to `unanswered`. Steps that are already `unanswered` were asked about before: don't ask again.
3. **The overview of all goals,** if it is due (`references/chart.md`): with your answer once they have told you how it went, and only when nothing was missed or hurts. Show it right away only if there are no steps to ask about and no follow-up about the person or a `support` goal is due. If one is due, wait for that answer too, and leave the overview out after hard news. It asks nothing, so it doesn't count as the extra.
4. **One extra,** at the very end and only when nothing was missed or hurts today: see "One extra".

## When the user reports

**Save first, then answer with the new numbers.** For each step they mention:

- **Done:** state `done`, or `partly`. Save the result in their words, and `realMinutes` only if it took much more or less than planned.
- **Not done, and no reason given:** never ask why. One light line from their dream and one small offer, a tiny version now or another day, as "When a step is missed" in `references/messages.md` says. That is the one question. Before you name the day, compare the coming steps with the calendar (`references/calendar.md`), so that times the user has freed count as free, and take the time from `place`. Until they answer, the step is saved as `missed`.
- **Not done, with a reason:** follow the table there. Pain or illness: "Pain, injury or illness" below, and no offer.
- **A `heart` step that didn't happen:** no reason, no table, no second try on the same day. "Another time, then." Save `missed` and suggest another small moment next week. If they tell you how it went, good or bad, listen first, ask one curious question, and note what you learned about the people.
- **Something they did that wasn't planned:** note it in the story. Don't invent a step for it.

A **new result** changes `current` in the goal's measure, depending on what is measured:

| What it is | For example | `current` |
|---|---|---|
| A best result | time over 10 km, longest run | only if the new one is better. Otherwise it stays, and the result goes into the story. |
| Something that adds up | books read, euros saved | the old value plus the new. If the user names the total ("I'm at 1,400 now"), take that. |
| A state | body weight, resting pulse | always the latest value |

A result that isn't a new best is still worth a kind word: name what was good about it, and never call it a record. If a milestone is reached, set its `doneOn`. Near misses are not reached: 55:10 is not "under 55 minutes". Note the result in the story as `milestone` if one was reached, otherwise as `note`. If it may come from a step booked today that has no answer yet, ask whether it was that one.

Then add the story entries, run `progress` from `scripts/plan_engine.py` for all goals, and make the chart with the same input **before** you save the new `progress` (`references/chart.md`). Save `progress` wherever it differs from what is saved, and read back what you saved.

**The answer** follows "Every report, every time": your reaction to what they said, with what was achieved and what it adds up to, taken from the saved data: "**35 minutes** in the bag! 🏃 That's your **fifth run** this month." Then the chart and the link. After it **one** question: the help you offer, or how it was if they only said "done". If something was missed, the offer is that question. In an evening check-in, one extra may follow, unless you have just asked how it was or offered help: that comes first, and the extra waits for another evening. Leave other steps the user didn't mention for the evening check-in.

## One extra

Each evening has room for **one** of these, the first that applies:

1. **A follow-up that is due** (`followUps` in your notes). For a `support` goal it comes first of all, before the steps, and then the steps can wait: "How did it go today?" Set `doneOn`. Offering to plan the next year: ask it in one cheerful line, and after a yes go on with `goals-start`, "A new year".
2. **A suggestion** from digesting your notes: "You light up when you talk about mornings ☀️ **Shall I move the runs to 7:30?**" With what they told you as the reason, one at a time, and a no is fine.
3. **A `doubtful` note,** asked sideways ("Their routine" in `references/messages.md`).
4. **Leftover questions,** see below.

If they feel like talking, stay with it: about how the goal is going, what is fun and what isn't, what comes next. Take notes, and change the plan where it helps.

**Not one free time known yet** (setup got only jokes): this goes first, because nothing can be booked. When you know enough about a few days, work them out, tell them, and book the first week (`goals-schedule`).

### Leftover questions

Setup asks little, so the rest is asked here, bit by bit. They are in `openQuestions`, in the profile and in each goal. Open are those without `askedOn` whose month is this one, an earlier one or the next.

- Skip a question whose answer is saved already, and close it with that answer.
- **The most critical first,** by the table in `references/messages.md`, over all goals and the profile together.
- **At most two in one check-in,** and on at most three evenings a week.
- Ask lightly, as an extra: "*One tiny question before you go:* is there a running track near you? 🏟️"
- Save `askedOn` when you ask, and the answer when it comes. Never ask one twice. Without an answer, the assumption stays.
- The user says "ask me more" or has time: go on in rounds, as "Asking questions" in `references/messages.md` says, with the two buttons after the answers.

**Every answer changes something.** Say thanks, change the plan, and say what is different now: "Thank you! 🙏 With a track around the corner, **Thursday's run becomes intervals**."

| The answer is about | What follows it |
|---|---|
| where they stand, health, methods, equipment, help | the goal's `assumptions` and its coming steps, the way `goal-plan` changes a plan |
| how their days go, vacations | the note and the profile, then the coming steps that no longer fit get a new time (`goals-schedule`) |
| getting up and going to sleep | the profile and both message times (`references/data.md`) |
| which goals matter most | `importance` of the goals |

Change details at once if time and effort stay about the same. If the plan gets easier, harder, longer or gets another target, show it and ask first.

## Pain, injury or illness

Is it real? People who train groan and exaggerate. "Jokes and grumbling" in `references/messages.md` tells the two apart. This part is for real pain only.

1. Suggest seeing a professional. Don't diagnose, don't motivate, and leave out the cheer. If a race or an exam comes up soon, suggest asking them about it.
2. Offer to **pause** the affected goal and take its coming steps out of the calendar. Do it after a yes: status `paused`, then "When a goal stops" in `references/calendar.md` for its events and steps. Add a story entry with the reason.
3. Say that everything waits until they are ready, and that you will restart gently. When they say they are ready: status `active`, and plan the next weeks easier than before the break (`goal-plan`).

The run or step they already did still counts. Save it as done.

## The last step of a goal

When no steps are left and none are estimated, or the target is reached:

1. **Ask whether the goal is finished** before you close it: "That was the last step. Is the photo book finished for you?" Save the step, but leave the goal as it is.
2. After the yes: status `finished`, a story entry of type `finished`, then "When a goal stops" in `references/calendar.md` for its coming events and steps, up to the new `progress`.
3. **Celebrate with the story of the goal** from its saved entries: how it began, the hard moment, the result. Then one question about the freed time: is a goal parked, offer the first in line: "**And guess who's next in line: the guitar 🎸 Its turn?**" ("Parked goals" in `references/data.md`). Otherwise ask whether it goes to something new. Either joins with `goals-start`.
