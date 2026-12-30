# The tracker page

## Create it

Only after the user agreed to start.

1. Check once more that no tracker exists (`references/data.md`, "Finding the tracker").
2. Copy `assets/tracker.html` to your working folder, unchanged. Publishing straight from the skill's folder doesn't work everywhere.
3. Publish the copy as a new private artifact titled `Starting Monday`.
4. Declare what the page may use: `{"db": {"rules": [{"path": "", "read": "owner", "write": "owner"}]}, "room": {}}`. The first is saved data that only the owner can read and change, the second lets the button "Tell my coach" reach you.
5. Write `profile/main`, with `pageVersion` set to the number in the page's `starting-monday-page-version` tag, the page's address as `trackerLink`, and `pageTexts` as "The language of the page" says. Read it back.
6. Give the user the link, and say that only they can see the page.

If saved data can't be turned on, say so and stop. Don't keep goals anywhere else instead.

## Update it

When `pageVersion` in the profile is lower than the number in the `starting-monday-page-version` tag of `assets/tracker.html`, **first** make sure that the artifact declares both parts of step 4, with exactly these rules, and **then** publish the new page **to the same artifact**, without a new title. Saved data stays as it is. Then save the new `pageVersion`, `trackerLink`, and `pageTexts` as "The language of the page" says. Never publish a second tracker, and never go back to an older page.

## What the user can do there

- **Drag a goal** to its place: the higher it stands, the sooner it gets time in the week.
- **Switch it on or off.** Active goals have cards, parked and paused ones a line at the bottom.
- **Tap it** for its details: their words, when it is done, the way there, what comes next.
- **Completed goals** get a green stamp and fireworks, once.

A change is saved at once, but the page can't plan, touch the calendar or call you. **So you look for changes yourself,** as "Changed on the page" in `references/data.md` says. Where it can, the page also shows **"Tell my coach"**, which sends them to you.

## The language of the page

The page shows its own words, such as "On track", in the language saved in the profile. You translate them once and save them there. Nobody has to ask for it, and it needs no question.

- **`language`** is the code of the language the user writes in, such as `cs`, `de` or `pt-BR`. The page takes its weekdays and months from it.
- **`pageTexts`** is `null` for English. For every other language it holds all the texts below: the same keys, with your translations as the values.
- **Translate the meaning, not the words.** Short, warm and natural, the way a good app in that language says it, with the same form of address you use with the user.
- **Keep every `{placeholder}` exactly as it is,** and put it where the language wants it. A text with a changed or missing one is shown in English.
- `on_track` to `new` describe a goal, `done` to `unanswered` a step. `time_first`, `time_best`, `count_of` and `number_range` stand below a big number: "56:40, best so far, from 62:00", "2 of 12 books". `own_words` to `coming_up` are headings in the details of a goal.
- **When a new page comes,** translate the texts that are missing in `pageTexts`, and leave the others as they are.
- **When the user wants another language,** or has clearly changed to one, change `language` and all of `pageTexts` together. One message in another language is no reason.

```json
{
  "on_track": "On track",
  "ahead": "Ahead",
  "behind": "Behind",
  "no_news": "No news",
  "paused": "Paused",
  "new": "New",
  "moments": "Moments, not numbers",
  "done": "Done",
  "partly": "Partly done",
  "missed": "Missed",
  "unanswered": "No answer yet",
  "all_day": "All day",
  "today": "today",
  "tomorrow": "tomorrow",
  "next": "Next: {step}",
  "complete": "complete",
  "percent_complete": "{percent}% complete",
  "time_first": "to start with, aiming for {target}",
  "time_best": "best so far, from {start}",
  "count_of": "of {target} {unit}",
  "number_range": "{unit}, from {start} to {target}",
  "nothing_today": "Nothing planned today.",
  "no_goals": "No goals yet. Tell Claude what you want to reach.",
  "no_active": "No active goals right now.",
  "out_of_date": "This may be out of date. Reload the page to see the latest.",
  "todays_steps": "Today's steps",
  "goals": "Goals",
  "test": "Test: {date}",
  "done_so_far": "{count} done so far",
  "inactive": "Not active now",
  "parked": "Parked",
  "next_in_line": "Next in line",
  "goal_is_on": "{goal}: active",
  "switched_on": "Switched on. Your coach sees it with your next message.",
  "switched_off": "Switched off. Your coach sees it with your next message.",
  "not_saved": "That didn't work. Please try again.",
  "completed": "Completed",
  "you_did_it": "You did it!",
  "priority_hint": "The higher a goal, the sooner it gets time in your week. Drag it to its place.",
  "move_goal": "Move {goal}, now in place {place}",
  "changes": "Changed: {count}",
  "tell_coach": "Tell my coach",
  "coach_sees": "Saved. Your coach brings it up with your next message.",
  "own_words": "In your words",
  "done_when": "Done when",
  "by_date": "{what} by {date}",
  "every_day_until": "Every day until {date}",
  "the_way": "The way there",
  "coming_up": "Coming up",
  "nothing_booked": "Nothing booked yet.",
  "close": "Close"
}
```
