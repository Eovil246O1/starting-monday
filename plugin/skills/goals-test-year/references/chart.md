# Showing progress in the chat

Few people open a page to see how they are doing. So you bring the progress to them: a small chart in the chat, with the link to their tracker below it.

**After a report the chart comes by itself,** in the answer of `report` (`goals-check-in`), and it belongs into your message: a "Done" without its chart is half an answer. `chart` is for everything else.

## When

| | Show |
|---|---|
| They report a step, a result or a daily habit | `report` decides: the goals they reported on with what was gained, or the overview if the last one (`overviewShownOn`) is at least seven days ago |
| An evening check-in without anything to report, and the overview is due | the overview |
| They ask how their goals are going | always the overview |
| They ask about one goal | that goal, without `gain` |

After an overview from `chart`, save today as `overviewShownOn`. `report` has it in its `save`. **The overview has only goals that have begun.** The others are no bad news: leave them out, or "still warming up" if they ask.

**No chart, only the link:**

- in a morning check-in, which only looks ahead;
- when one of the steps was missed.

**No chart and no link:**

- in a call or voice message;
- with pain, illness, distress or hard news;
- when you talk about a `support` goal, also if they ask how it is going.

`report` leaves it out after a missed step by itself; for the others give it `"chart": false`. An overview that is due waits, without a word about it. **If they ask for the progress of their other goals themselves, they get it,** also on such a day. In a call, tell them in words.

**"No more charts" wins over everything here,** also when they ask how it is going. Write it into your notes (`notes/main`) and look there before you show one. Where a chart would have come, they get the link alone, and when they asked, their percentages in words.

## How to make it

`plan_engine.py chart` takes the same input as `progress` (`references/data.md`, "Progress and status"), with all steps of the goals, and a few fields more. Give it the profile and the notes too:

```
{"today": "2027-03-10", "show": ["run-10k"], "done": "{count} done so far", "completed": "Completed"}
{"today": "2027-03-10", "show": "overview", "done": "{count} done so far", "completed": "Completed"}
```

- `done` and `completed` are in the user's language, with `{count}` as it is, and so is `gain` for `report`: "gained today, {points}". **Always send them:** most steps don't move the percentage, but every one of them moves the number done.
- A goal that is reached is drawn with a stamp and fireworks.
- Never work out or draw a bar yourself.

The answer has the same chart twice: `drawing` and `text`.

## How to show it

1. Pass `drawing` unchanged to the tool that shows a drawing or widget inside the chat, if you have one. If that tool wants its instructions read first, do that, and still change nothing.
2. If there is no such tool, or it fails, put `text` into your message exactly as it is, and never a piece of `drawing`: its code would be readable in the chat. Say nothing about it.
3. If there is no chart in the answer, for example after a step for a relationship goal, there is only the link.

**Never publish a chart as an artifact,** and never save it as a file for the user. Their account has one page, the tracker.

**The order:** your answer to what they said, the chart, the link, then the end. The link is a short line in the user's language: "📊 [See all your goals](…)". The address is `tracker` in the script's answer.

**The bar often stands still,** because most steps don't change the percentage: an easy run doesn't improve a best time. Don't explain it and don't apologise. The number below it moves, and the cheer says what the step adds up to: "your **fifth run** this month".

**Never repeat in words what the chart shows,** anywhere in the message: no percentages of the goals in it, and not the next moment of a relationship goal, such as "pancakes on Sunday". A list of what comes next names only the other goals. If the chart names no next moment, the text may. A paused goal isn't in the chart and gets its percentage in the text, one that hasn't begun gets none. `shown` in the script's answer says which goals are in it.
