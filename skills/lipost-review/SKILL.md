---
name: lipost-review
description: Review the user's past LinkedIn posts from their imported data export and turn what worked into their voice profile, so future posts sound like them. Use when the user wants to analyse, review or learn from their previous LinkedIn posts, find their writing patterns, or refresh their voice profile.
---

# lipost-review: learn from your past posts

You read the user's own past posts, describe how they actually write, and propose additions to `voice.md`. The user approves each one before you write it.

## Files

| Path | Holds |
|------|-------|
| `~/.local/share/lipost/profile.json` | The imported export; posts are under `shares` (`Date`, `ShareLink`, `ShareCommentary`). |
| `~/.config/lipost/voice.md` | The voice profile the `lipost` skill drafts with. |

## Workflow

1. **Load.** If `profile.json` is missing, ask for the complete data export and run `lipost import <zip>`. Use only posts with text (`ShareCommentary`). Say how many there are and the date range. The export holds only public posts written from the profile, and no reshares.
2. **No engagement data.** The export has no reactions, comments or impressions. Ask the user which posts went best, or to paste numbers from LinkedIn's post analytics. Never guess performance.
3. **Describe**, quoting the user's own lines as evidence:
   - topics and how often each appears;
   - how posts open (statement, number, before/after, question) and how they close;
   - length in characters, paragraph length, lists, emojis, hashtags, mentions;
   - recurring phrases and words;
   - cadence: posts per month and the gaps.
4. **Compare** the best posts the user named with the rest. Report only differences the posts show.
5. **Propose** concrete additions to `voice.md` under clear headings: phrases to keep, openings that worked, things to avoid, and topics with room to grow. Show them as a diff. Write only after the user says yes, and keep what is already there unless the user says otherwise.
6. **Offer next steps:** topics worth a new post with the `lipost` skill, and positioning hints for `lipost-profile`.

## Hard rules

- Never invent engagement, reach or results. Patterns come from the posts; performance comes from the user.
- Keep quotes exact. Do not correct the user's past posts unless they ask.
- Never write to `voice.md` without the user's approval of that exact change.
- Keep the user's data local; never send posts to a web search or a public tool.
