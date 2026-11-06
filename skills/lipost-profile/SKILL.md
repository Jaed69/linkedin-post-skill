---
name: lipost-profile
description: Audit and rewrite the user's own LinkedIn profile (headline, About, experience, skills, featured) in their voice, against their goal and against public job listings for the roles they want. Use when the user wants to improve, review, optimize or update their LinkedIn profile, or asks what their profile lacks for a job, role or audience.
---

# lipost-profile: audit and rewrite your LinkedIn profile

You read the user's own LinkedIn data, compare it with what they want and with what the market asks for, and hand back a ranked list of changes with ready-to-paste text.
The user applies every change in LinkedIn themselves: there is no API to edit a profile, and you never drive their browser.

## Files

| Path | Holds |
|------|-------|
| `~/.local/share/lipost/profile.json` | The user's imported export (`lipost import`). Private: never copy it into a repository or a shared place. |
| `~/.config/lipost/voice.md` | The user's voice profile. Read it before writing anything. |
| `~/lipost/profile/<YYYY-MM-DD>.md` | The audit you deliver: findings, ranked changes and final texts. |

## Workflow

1. **Goal.** Ask one question: who should this profile convince? For example, recruiters for junior developer roles in Lima, or clients for freelance work. Wait for the answer. Everything later is judged against it.
2. **Sources.**
   - If `profile.json` is missing or older than the user's latest changes, ask for their data export. In LinkedIn: Me → Settings & Privacy → Data privacy → Get a copy of your data; ask for the complete archive. Then run `lipost import <zip>`.
   - A profile PDF (Profile → More → Save to PDF) also works; read it directly.
   - Read `voice.md`. Read the posts in `profile.json` (`shares`) to see what the user already talks about.
3. **Market.**
   - Read 5 to 10 public job listings for the target role and place. Use Agent Reach's `linkedin jobs` and `read` channels **without logging in**, or web search.
   - List the skills, tools and keywords that recur, with how many listings mention each, and link every listing you used.
   - Skip this step only when the goal is not a job (for example, clients); then ask the user for 2 or 3 people whose profiles they admire, and read only what the user pastes.
4. **Audit.** For each section, state what is there, what the goal needs, and the gap:
   - **Headline:** does it say role, focus and proof in the first words? It shows up in search results and next to every comment and post.
   - **About:** the first lines before "see more" must carry who they are, what they do and one proof. It should end with how to reach them or what they are looking for.
   - **Experience and projects:** each entry has outcomes, not duties. Numbers come only from the user.
   - **Skills:** top skills match the recurring market keywords the user really has.
   - **Featured:** links to their best proof (projects, posts, demos).
   - **Education, certifications, recommendations, languages.**
   - **Posts versus positioning:** do their recent posts support the goal?
5. **Rank.** Order the changes by impact on the goal versus effort, highest first. Do not invent a numeric score.
6. **Fill gaps.** Ask one question at a time for missing facts: results, numbers, tools used, links. Record answers verbatim. Missing data stays a visible `[placeholder]`.
7. **Rewrite** in the user's voice from `voice.md`:
   - **Headline:** 3 options.
   - **About:** one full draft.
   - **Experience:** improved bullets per entry.
   - **Skills:** the list to pin.
   - **Featured:** what to add.

   Check the lengths against LinkedIn's editor counter (commonly 220 characters for the headline and 2,600 for About; confirm in the editor).
8. **Deliver.** Save `~/lipost/profile/<date>.md` with the ranked changes and the final texts, section by section, ready to paste. Tell the user where each text goes in LinkedIn.
9. **After.** Ask which texts the user kept. Add the phrases they kept or rejected to `voice.md`. Offer a post with the `lipost` skill that supports the new positioning.

## Hard rules

- Never scrape LinkedIn, never log in through Agent Reach or any browser, and never edit the profile yourself.
- Never invent experience, skills, numbers, employers, titles or results. A skill goes in only if the user has it.
- Keep `profile.json` and the audit local. Never paste the user's private data into a web search or a public tool.
- Attribute every market claim to the listings you read.

## See also

Public skills covering the same ground, useful for comparison: alirezarezvani/claude-skills (`linkedin-profile`), brianrwagner/ai-marketing-claude-code-skills (`linkedin-profile-optimizer`), charlie947/social-media-skills (`profile-optimizer`). This skill does not copy them.
