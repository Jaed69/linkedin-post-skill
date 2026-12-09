# lipost-profile: read your own LinkedIn data, audit the profile, learn from past posts

Objective: extend lipost so Claude can read the user's own LinkedIn profile and posts from the official data export, audit and rewrite the profile in the user's voice, and learn from past posts to improve future ones.
Branch: feat/profile · Delivery: ask-on-risk · Test runner: `python3 -m unittest discover -s tests`

## Specs

- S1 Outcome. The user asked for something "que nos permita, leer, nuestro perfil de linkedin, ver la publicacion mejoraos nuestro perfil y de mas, asi que este de acuerdo con lo que hacemos" (L1), "en el mismo repo" (L3).
- S2 Data sources (decided L2, L3):
  - The user's own LinkedIn data export ("Get a copy of your data", complete archive) is the source for profile and posts.
  - A profile "Save to PDF" file may be read directly by the skill.
  - No scraping, no logged-in browser automation, and no `agent-reach login linkedin`. Agent Reach is used only for public job listings (`jobs`, `read`) without login, to learn what the market asks for.
- S3 `lipost import EXPORT`, where EXPORT is the export `.zip` or its extracted folder:
  - Reads only these files: Profile.csv, Positions.csv, Education.csv, Skills.csv, Shares.csv, Certifications.csv, Projects.csv, Honors.csv, Languages.csv, Courses.csv, Recommendations_Received.csv. Never opens messages, connections, invitations, emails, phone numbers or any other file.
  - Drops these private columns wherever they appear: Address, Birth Date, Zip Code, Maiden Name, Instant Messengers, Email Address, Phone Number(s).
  - Keeps every other column of the files it reads.
  - Writes `$XDG_DATA_HOME/lipost/profile.json` (default `~/.local/share`), with the file at mode 600 and its folder at 700. Never modifies the export.
  - Prints a summary: counts per section, post date range, and the files it could not find. A missing file is reported, not fatal.
  - Skips a leading "Notes:" preamble before the CSV header.
  - Refuses (exit 2) a path that is neither a zip nor a folder, a zip without any of the known files, and zip members that try to escape the archive.
- S4 Profile skill: audits headline, About, experience, skills and featured content against the user's goal and against public job listings; proposes rewrites in the voice from `voice.md`. The user applies changes in LinkedIn themselves (there is no API to edit a profile). Nothing is invented.
- S5 Review skill: analyses past posts from profile.json (topics, structure, hooks, length, cadence) and proposes additions to `voice.md`; the user approves before anything is written.
- S6 Skills live at `skills/<name>/SKILL.md`; README documents install for all of them, the import command and the data sources.
- Assumption A1: the column names of the export CSVs come from memory and third-party guides, not from a real export; validate on the user's export (T4).

## Tasks

| ID | Specs | Route | Status | Evidence |
|----|-------|-------|--------|----------|
| T1 | S3 S6 | inline (no writer reason: one unit, skills depend on its output) | done | d2d8daa; RED 9/11 failing, GREEN 11/11, suite 46/46 |
| T2 | S2 S4 S6 | inline | done | this commit; skills moved to skills/, symlinks repointed |
| T3 | S5 S6 | inline | done | this commit |
| T4 | A1 | inline | blocked: waiting for the user's export (up to 24 h) | |

## Log

- L1 (2026-11-05, user): "AHora con todos los skil y de mas que tenemso , podemos armar, otro repo, o quiza en el emismo, que nos pemrita, leer, nuestro perfil de linkedin,ver la psublicacion mejraos nuestro perfil y de mas, asi que este de acuado con lo que hacermoes, bsucas mas refereifa en intebrte"
- L2 (2026-11-05): research. LinkedIn's `r_member_social` is closed; there is no official API for personal post analytics; the DMA portability API covers only EU/EEA and Swiss members (user is in Peru). The legitimate source is the user's own data export. Agent Reach's LinkedIn channel only does `jobs` and `read` of public listings; its login mode drives the user's logged-in browser, which the plan rules out. User asked "y porque no usar el agent reach que tenias?"; answered with its real scope and proposed it for public job listings only.
- L3 (2026-11-05, user): "sí, arráncalo en el mismo repo"
- L4 (2026-11-05): T1-T3 done. Next: T4 needs the user's real export to confirm the CSV column names (A1).
- L5 (2026-11-05): native review of 6e42b41..a4f8786 approved and acknowledged (lineage review-cc15a1f923b6f69a, lens reliability). Non-blocking follow-ups for T4: a non-UTF-8 CSV raises a traceback (importer.py:56); an OSError while writing profile.json raises a traceback (importer.py:109-119); post date range compares strings, valid only for ISO dates (confirm on the real export); existing installs of the public repo still link `skill/`, now `skills/lipost`; add more negative import tests.
- L6 (2026-11-05): branch feat/profile is local only; push and merge to main wait for the user. Next session: the user brings the complete LinkedIn export; run `lipost import <zip>`, check the real CSV column names against A1, fix the follow-ups above, then run the lipost-profile skill.
- L7 (2026-11-06): ran the lipost-profile skill on the user's "Save to PDF" profile and CV (not the data export), plus their GitHub repos and 11 public job listings read without login. Audit saved locally at ~/lipost/profile/2026-11-06.md. T4 stays blocked: the PDF is not the export, so the CSV column names (A1) and past posts are still unverified. Observed skill gap: the user's answers came in many fragments; recording them verbatim needed a scratch file the skill does not define.
- L8 (2026-11-06, user): exception to S2 for a read-only check of their own profile with Claude in Chrome: "Prefiero al extension pues, em gusatria qeu veas mas cosas, com fotos, el bane y de mas". Scope: view only their own profile, no clicks on edit controls. Extension not connected yet.
- L9 (2026-11-18): user shared profile screenshots and said "tambies peudes usar la extencia de google para visualizar y ver el perdil". Read-only view of /in/, /details/skills, /details/experience and /details/certifications; tab closed. Most of the 2026-11-06 audit is applied. Follow-up audit saved locally at ~/lipost/profile/2026-11-18.md with 10 public listings (RAG 8/10 is the main gap). T4 still blocked on the export.
