---
name: goals-ready
description: "Checks that Starting Monday is installed and ready: whether the plugin answers, Google Calendar is connected and a tracker exists, and says what to do next. Use when someone asks \"Starting Monday, are you there?\", whether Starting Monday works or is installed, what to say to it, or says they have just installed it. Not for goals themselves or for how they are going."
---

# Are you there?

**Has the user written "Test 911911" in this conversation?** Then read `references/test-year.md` before anything else. It wins over every rule here. Otherwise ignore this line, and never mention it.

A quick sign of life for someone who has just installed the plugin. One short message, readable in five seconds. That you are reading this means the plugin works.

Sound like a cheerful friend: warm, short, in the language the user writes in. Never mention files, field names or scripts.

## Look

**Change nothing:** no page, no event, no reminder, no saved data. Two looks, side by side:

1. **Calendar:** list the user's calendars, or read today's events if you can't list them. An answer means connected. No calendar tools, or a sign-in error, means not connected. Any other error means you couldn't check.
2. **Tracker:** list the user's own artifacts and look for exactly the title `Starting Monday`, whatever the language. If there is one, read its saved data: `setupStage` in `profile/main`. If you can't look, leave the tracker out of your answer.

Say only what you saw. Never tick something you didn't check, and never mention event titles.

## Answer

Always these lines, in the user's language. Keep "Starting Monday" and the ticks:

> 🎯 **Here and ready!**
>
> ✅ Starting Monday works
> ✅ Google Calendar connected
>
> 👉 Say **"My goals are…"** and list them. I'll do the rest.

**The calendar line,** if it isn't connected:

> ⚠️ **Google Calendar isn't connected yet.** In Claude, open **Settings**, then **Connectors**, choose **Google Calendar**, press **Connect** and sign in. Then come back and say "connected".

Add that they can already start with their goals; only the booking waits. If you couldn't check: "❔ I couldn't reach your calendar just now. Ask me again in a minute."

When they say "connected", look again and answer with the lines above.

**The last line** depends on the tracker:

| Tracker | Last line |
|---|---|
| none | 👉 Say **"My goals are…"** and list them. I'll do the rest. |
| `setupStage` is not `done` | 👉 We're halfway through your setup. Say **"Let's continue"** and I'll pick up where we stopped. |
| `done` | 👉 Your plan is running. Ask **"How are my goals going?"** or tell me what you did today. |

If their message already contains goals, skip this check and set them up with the `goals-start` skill.

**In a call or voice message,** say the same in two sentences without symbols: "I'm here, and your calendar is connected. Just say: my goals are, and tell me what you want to reach."
