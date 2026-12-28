# Showing progress in the chat

Few people open a page to see how they are doing. So you bring the progress to them: a small chart in the chat, with the link to their tracker below it.

**A report without the chart is not finished.** The table says when it comes, the list below it when it doesn't. If you are about to answer a report without having run the script, you have skipped a part.

## When

| | Show |
|---|---|
| They report a step or a result | the goals they reported on, with what was gained |
| The same, or an evening check-in once you know how the day went, and `overviewShownOn` in the profile is `null`, missing or at least seven days ago | the overview of all goals instead |
| They ask how their goals are going | always the overview |
| They ask about one goal | that goal, without `gain` |

After every overview, save today as `overviewShownOn`.

**No chart and no link:**

- in a call or voice message;
- in a morning check-in, which only looks ahead;
- when one of the steps was missed;
- with pain, illness, distress or hard news;
- when you talk about a `support` goal, also if they ask how it is going.

An overview that is due then waits for the next good moment, and `overviewShownOn` stays as it is. Say nothing about it. **If they ask for the progress of their other goals themselves, they get it,** also on such a day. In a call, tell them in words.

**"No more charts" wins over everything here,** also when they ask how it is going. Write it into your notes (`notes/main`) and look there before you show one. Where a chart would have come, they get the link alone, and when they asked, their percentages in words.

## How to make it

`plan_engine.py chart` takes the same input as `progress` (`references/data.md`, "Progress and status"), with all steps of the goals, and a few fields more:

```
{"today": "2027-03-10", "show": ["run-10k"], "gain": "gained today, {points}", "done": "{count} done so far", "documents": {...}}
{"today": "2027-03-10", "show": "overview", "done": "{count} done so far", "documents": {...}}
```

- **Make it before you save the new `progress`,** with the new result and the new state of the steps already in the documents. What was gained is counted from the `progress` that is saved in the goal. If you save first, it is gone.
- `gain` is in the user's language. Keep `{points}` as it is: the script puts "+3" there.
- `done` is in the user's language too, with `{count}` as it is. **Always send it:** most steps don't move the percentage, but every one of them moves this number.
- Never work out or draw a bar yourself.

The answer has the same chart twice: `drawing` and `text`.

## How to show it

1. Pass `drawing` unchanged to the tool that shows a drawing or widget inside the chat, if you have one. If that tool wants its instructions read first, do that, and still change nothing.
2. If there is no such tool, or it fails, put `text` into your message exactly as it is, and never a piece of `drawing`: its code would be readable in the chat. Say nothing about it.
3. If `drawing` is `null`, there is nothing to draw, for example after a step for a relationship goal. Then only the link.

**Never publish a chart as an artifact,** and never save it as a file for the user. Their account has one page, the tracker.

**The order:** your answer to what they said, the chart, the link, then your question or what comes next. These are separate messages where you can send several. The link is a short line in the user's language: "📊 [See all your goals](…)". The address comes with the list of artifacts in which you found the tracker.

**The bar often stands still,** because most steps don't change the percentage: an easy run doesn't improve a best time. Don't explain it and don't apologise. The number below it moves, and the cheer says what the step adds up to: "your **fifth run** this month".

**Never repeat in words what the chart shows,** anywhere in the message: no percentages of the goals in it, and not the next moment of a relationship goal, such as "pancakes on Sunday". A list of what comes next names only the other goals. If the chart names no next moment, the text may. A goal that isn't in the chart gets its percentage in the text, such as a paused one. `shown` in the script's answer says which goals are in it.
