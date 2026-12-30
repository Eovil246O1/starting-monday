# When the plan is running

Goals go on until they are reached, others join, some leave. All of it happens on the same tracker page.

## A goal joins

The usual setup, only for this goal, and shorter. **What is running stays as it is:** no booking of another goal is moved, shortened or dropped to make room, unless the user picks that.

1. **Look first.** Read the profile, all goals, your notes and the steps from today on. Is the goal there already, perhaps under another name or paused, postponed or dropped? Then offer to change that one or bring it back, instead of adding a double. A parked goal (`postponed`) whose turn has come joins this way too: same ID, status `active`, new dates and a full plan.
2. **Ask only about the goal** ("Asking questions" in `references/asking.md`). You know their days, their sleep and their vacations. If they told you everything that matters, go straight on.
3. **Plan it while you talk:** half a line and one question first ("While you work" in `references/messages.md`), then plan by `references/planning.md`, starting on the `startDate` that `horizon` returns. It joins gently: **one easy step a week for two weeks, then two,** 10 to 20 minutes, each a sure win.
4. **Check it and find real times.** Run `fit` with all goals, and `place` for its steps with everything that is booked. A week that is full (`day_limit`, `no_room`) is left out, and the goal gets its step in the next week with room. If no week has room, say what could give way: parking it until another goal is done, or less of a goal that matters less. The user chooses.
5. **One result, one yes.** Not a second yearly plan, only what is new:

   > 🏊 **Swim one length of the pool:** floating by end of March, half a length by June, **the whole length by October**
   >
   > **It fits:** your week goes from **3** to **4 hours** at its busiest, and you have 12.
   >
   > First splashes:
   > 🏊 **Tue 19 Jan, 18:30** hello, pool! Stand, breathe, blow bubbles, 20 min
   > 🏊 **Tue 2 Feb, 18:30** the same, plus a first float
   >
   > *Everything else stays where it is.*
   >
   > **Shall I add it like this?** 🚀
   >
   > 👉 **Yes, add it** or **Change something**

6. **After the yes:** first a message with a curious question about the goal, then the work. Save the goal with the next free `order`, its steps, a story entry of type `started` and your notes in as few writes as possible, checked with `check`. Then **put its steps into the calendar,** all four weeks of them, next to what is there ("Booking" in `references/calendar.md`), even if the other goals aren't booked that far yet. What you showed with a day and a time is in the calendar afterwards.
7. **The end:** "🏊 Swimming is in! First splash [**Tuesday, 19 January at 18:30**](https://calendar.google.com/…), and [your tracker](https://claude.ai/…) has a new lane. **Goggles: yours, or do we go shopping?**"

**Six goals run already?** Then say so before you plan another, and ask which one it is worth parking ("Which goals run first" in `references/planning.md`).

Several goals at once join together: one round of questions, one result, one yes, and two of their steps a week at first.

**A daily habit** ("Daily habits" in `references/planning.md`) joins with one line: "Diary, every evening: I'll ask you 🌙"

A deeply personal goal joins as `references/personal.md` says: with warmth and one gentle question. No plan, no result to agree to, no calendar.

## A new year

From 1 December on, or as soon as the weeks to plan lie after the `plannedUntil` of a goal.

1. **Read** all goals with their steps and stories, and your notes. `horizon` gives the new `startDate` and `plannedUntil`.
2. **Look back first,** in three or four lines from the saved data, and make it a party: "**41 runs.** In January you walked half of them."
3. **Go through the open goals** in the same message, one line each with your suggestion:

   | The goal | Suggest |
   |---|---|
   | takes longer than the year anyway | it goes on, with the next milestones |
   | not reached yet | it goes on with a new date, or with a target that suits them better. Without a hint of failure. |
   | reached | finished 🎉 Would they like a next level? |
   | counted per year, like books | this year's runs until 31 December and is then finished with whatever number it has, which is a reason to cheer: set a follow-up for that day. Next year's is a new goal that starts at 0, with the year in its title: "Read 6 books in 2028". |
   | a habit, a relationship (`heart`) | it simply goes on |
   | parked (`postponed`) | the first in line: its turn now, if there is room? The others stay parked, one line for all of them. |

   Then one round of questions: what is new on the list, whether their weekdays and weekends still look the same, and vacations that are already fixed. A deeply personal goal is not in the list. It goes on without a word.
4. **Plan the new year** once they have answered. A goal that goes on keeps its ID, its story, its results and its done steps. Give it the new `plannedUntil`, and add the new months to `minutesPerWeek`, `outline`, `milestones` and `estimatedSteps`. The pace goes on as it was in December. Only new goals begin with quick wins.
5. **`fit` over everything, one result, one yes,** like in setup, also with a question while you work. Then save, with a story entry of type `changed` ("goes on in 2028"), write out the first four weeks and book them. The weeks that are left in December belong to it too: one or two light steps a week for the goals that go on, and the last week of the year stays free. One line of the result says so.
6. Set the follow-up for next December.

**The follow-up:** `{"on": "2027-12-01", "about": "person", "text": "Offer to plan 2028", "doneOn": null}`, always for 1 December of the year in which the plans end. Setup writes the first one.
