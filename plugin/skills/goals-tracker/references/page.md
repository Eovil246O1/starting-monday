# The tracker page

## Create it

Only after the user agreed to start.

1. Check once more that no tracker exists (`references/data.md`, "Finding the tracker").
2. Copy `assets/tracker.html` to your working folder, unchanged. Publishing straight from the skill's folder doesn't work everywhere.
3. Publish the copy as a new private artifact titled `Starting Monday`.
4. Turn on saved data that only the owner can read and change: the `db` capability with the rules `[{"path": "", "read": "owner", "write": "owner"}]`.
5. Write `profile/main`, with `pageVersion` set to the number in the page's `starting-monday-page-version` tag. Read it back.
6. Give the user the link, and say that only they can see the page.

If saved data can't be turned on, say so and stop. Don't keep goals anywhere else instead.

## Update it

When `pageVersion` in the profile is lower than the number in the `starting-monday-page-version` tag of `assets/tracker.html`, publish the new page **to the same artifact**, exactly as above but without a new title. Saved data stays as it is. Then save the new `pageVersion`. Never publish a second tracker, and never go back to an older page.
