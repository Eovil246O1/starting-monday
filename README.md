# Starting Monday

Tell Claude your goals. Starting Monday turns them into real plans, checks what fits into your time, books the steps in your calendar and keeps track until you reach them.

## Getting started

1. Install the plugin, in one of two ways:

   **In the Claude app or on the website.** Use a computer for this step:

   1. Open [claude.ai/customize/plugins](https://claude.ai/customize/plugins), or **Customize** and then **Plugins** in the desktop app.
   2. Click **Add**, then **Add marketplace**, then **Add from a repository**.
   3. Enter `Eovil246O1/starting-monday`.
   4. Select **Starting Monday** in the list of plugins and click **Add**.

   After that it also works in your chats on the phone.

   **In Claude Code.** Type:

   ```
   /plugin install starting-monday --marketplace Eovil246O1/starting-monday
   ```

   This installs it only in Claude Code, not in the app.

2. In Claude, open Settings, then Connectors, and connect Google Calendar.
3. Open a new chat and say "My goals are…", then list them.

To check that it works, ask "Starting Monday, are you there?"

You need a paid Claude plan, because your goals are kept on a page with saved data. Without Google Calendar you still get the plans and the tracker, but nothing is booked.

## What you can say

| You want to | Say something like |
|---|---|
| Set up your goals | "My goals are: run 10 km in 50 minutes, learn Spanish, read 12 books" |
| Plan a single goal | "Make a plan for learning the guitar" |
| Add or remove a goal | "Add a goal: swim twice a week" or "Take the guitar off my list" |
| See whether it all fits | "Are my goals realistic together?" |
| Book or move steps | "Book the coming weeks" or "I can't on Wednesday" |
| Report how it went | "I ran 5 km today" or "I missed my reading" |
| Look ahead or back | "Morning check-in" or "Evening check-in" |
| See your progress | "How are my goals going?" |
| Plan the next month, or look back at the last one | "Plan and book February" or "How was my month?" |

## How it works

- **A few questions, one yes.** It asks only what it needs, shows you the plan, and saves and books it after you agree.
- **A gentle start.** The first weeks are short, easy steps. The plan grows when you keep up with it.
- **An honest check.** If your goals need more time than you have, it says so and suggests what to extend, shrink or move. You decide.
- **Your order counts.** Drag your goals on the tracker page: the higher one gets time in your week first. Switch one off, and it waits for you. Press "Tell my coach", and the calendar follows.
- **Small daily things stay small.** "Up by eight" or a diary gets no appointment. The check-in simply asks.
- **One tracker.** Every goal has its progress and its story on one page. A tap shows its details. You also see your progress in the chat: a chart after each step you report, and all goals together about once a week, with a link to the page.

Check-ins happen when you ask for them. This version doesn't send daily reminders by itself, but the calendar events it books come with a pop-up reminder.

## Your data

- Your goals, plans, progress and what you share about your routine are saved on an artifact page in your own Claude account. It is private unless you share it.
- Starting Monday also keeps notes there about how to help you. Ask "What do you know about me?" to see them.
- It reads your Google Calendar to find free time. It changes or removes only the events it booked itself.
- The plugin has no server of its own, and its author receives none of your data. The tracker page loads its font from Google Fonts.
- Everything in detail, and how to delete it: [privacy policy](https://github.com/Eovil246O1/starting-monday/blob/main/plugin/PRIVACY.md).

## Try a whole year in a few hours

Want to see how the coach is in March or December, before you trust it with your real goals? Open a new chat and write **"Test 911911"** with a few goals. Then travel with "evening", "next day", "next week", "next month" or "next year", and stop with "end test".

The test has a tracker of its own. Its bookings go into your calendar with "🧪 TEST" in front, don't block your time and have no reminders. "End test" removes them and the test tracker after your yes. Your real goals and appointments are never changed.

## Good to know

Starting Monday is a coach, not a doctor or a therapist. Talk to a professional about pain, an illness or a health condition before you follow a training plan.

## Help

- **Nothing happens?** Ask "Starting Monday, are you there?" It checks the plugin and your calendar, and says what to do next.
- **Something doesn't work, or you found a security problem?** Open an issue at [github.com/Eovil246O1/starting-monday/issues](https://github.com/Eovil246O1/starting-monday/issues). Issues are public, so please leave out anything personal.

## Licence

MIT, see [LICENSE](LICENSE).
