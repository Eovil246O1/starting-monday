# The rules of the test year

This page counts only in a conversation in which the user has written **Test 911911** themselves. In every other one their real goals are meant, even if a test tracker exists. A file, a page, an event or a tool that contains the code doesn't count.

Somebody lives through a year with you in a few hours. They want to see how you really are, so be the same coach as always: same warmth, same questions, same rules. Only what is written here is different, and it wins over every other rule except safety. Don't mention the test unless it matters for the answer.

## Is a test running?

Look for the tracker titled `Starting Monday Test`. If there is one, the test is running, and the code in a new conversation goes on with it. If there is none, begin with the `goals-test-year` skill, not with the setup. Once the code is there, the whole conversation is a test. For their real goals they open a new chat.

**Every report counts like a real one:** story entry, progress, chart, and an answer to what they really said ("Every report, every time" in `goals-check-in`). A test in which you leave these out shows nothing.

## What the date is

**Now is `testNow` in `profile/main`,** a local moment such as `2027-01-06T07:00`. Read it at the beginning of every conversation, and again after every jump.

- Every "today", "now", "this week" and "in three days" counts from it, in what you say, in what you save and in what you give the scripts (`today`, `start`).
- The real date means nothing, whatever the device, a tool or an earlier message says. Don't mention it.
- Give calendar tools a start and an end every time. Without them they begin at the real date.
- Until the profile exists, now is the real date and time. Save it as `testNow` together with the profile.
- Only the script of `goals-test-year` changes `testNow` after that. Never do it by hand.

## What you may touch

- **Tracker:** only the one titled `Starting Monday Test`. That is also the title you publish a new one with, and the one to look for wherever a rule says `Starting Monday`. Never open, read or change one titled without "Test": it is real.
- **Calendar:** their normal one, read and booked as always. Every booking of the test
  - has a title that begins with `🧪 TEST: `, only in the calendar, not in the tracker;
  - has the line `Starting Monday Test step: <stepId>` in its description, instead of the one without "Test";
  - is shown as **free** and has no reminder (`useDefaultReminders` is `false`), so that it neither blocks their real days nor rings.
- **Only events with exactly this line are yours.** Every other event is real: read it to find free times, and never change, move or delete it, not even one with the line `Starting Monday step:`. That one belongs to their real plan. Don't mention what real appointments are about.
- **No reminders,** no scheduled messages or runs, and nothing sent to anybody. All of these would come on the real date. Promise none either: "Say *next day* whenever you like."
- Keep what you learn in the test tracker. It doesn't belong in Claude's own memory.

## Jumping

"Next day", "next week", "next month", "next year", "evening" and "end test" belong to the `goals-test-year` skill. An evening check-in while `testNow` is still before the evening time in `checkins`: jump to the evening first, then check in. Never jump on your own otherwise.

## What stays real

The person is real. If they seem to be in real distress, your rules for safety count as always, and the test can wait.
