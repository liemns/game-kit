# Game naming

Two modes:

- **Generate**: the user describes a game; suggest names and check them.
- **Check-only**: the user gives names ("check tên X, Y, Z"); run Step 3 on exactly those names, then Step 5 without the subtitle and meaning columns.

Names are English, the main part 2–3 words. Everything said to the user is Vietnamese.

## Step 1 — Read the brief

Required: **mechanics** and **theme**, in free text. When one is missing, ask for it in a single question.

Optional: genre/platform, audience, tone, must-use or banned words, countries to check (default `us`). Infer any optional field from the mechanics and theme and carry on.

Done when you can state the core verb (what the player does), the setting, and the tone in one line each.

## Step 2 — Generate a batch of 20

Read [references/naming-techniques.md](references/naming-techniques.md) before the first batch. Spread the 20 candidates across at least five techniques. Every candidate:

- is 2–3 words and easy to say aloud;
- points at the core verb or the setting, so a store browser guesses the game from the name;
- honours the must-use and banned words;
- leaves room for an ASO subtitle within the 30-character title limit (see the reference).

## Step 3 — Check the batch

Run the checker on the whole batch in one call (the skill folder is the base directory this skill was loaded from):

```
python <skill-dir>/scripts/check_store_names.py --countries us "Name One" "Name Two" ...
```

It prints JSON: per name an `overall` verdict (`red` / `yellow` / `green` / `error`), per store the closest `matches` with title, URL, popularity and reason, any `brand_terms` hit, and `unchecked_stores`.

**Fallback.** For every entry in `unchecked_stores` (the script names the cause, usually a missing `pip install -r requirements.txt`), check that store with WebSearch: `site:play.google.com "<name>"` or `site:apps.apple.com "<name>"`. Apply the verdict rules below by hand and mark that cell `(web)`. A name is green only when every store is green.

Verdict rules (the script applies them; apply the same ones by hand):

- 🔴 exact title match with a game (case and punctuation ignored, subtitle after `:` or ` - ` ignored).
- 🟡 near match (similarity ≥ 0.85, or one name contains the other), exact match with a non-game app, near match with a popular game, or a risky brand term in the name.
- 🟢 nothing close.

## Step 4 — Loop until 8 are green

When fewer than 8 candidates are 🟢, generate another batch of 20 (Step 2) that steers away from the words and patterns that clashed, and check it (Step 3). Stop at 8 green or after 3 batches, whichever comes first.

## Step 5 — Present the shortlist

Show the best 8–10 names, 🟢 first, then the strongest 🟡. One Markdown table:

| Tên | Subtitle ASO | Ý nghĩa | App Store | Google Play | Trùng gần nhất |
|---|---|---|---|---|---|
| Ember Drift | Ember Drift: Lava Runner | Gợi lửa và cú trượt né… | 🟢 | 🟢 | — |
| Stack Sprout | Stack Sprout: Tower Puzzle | … | 🟡 | 🟢 | [Stack Sprouts](url): near match |

- **Ý nghĩa**: one Vietnamese sentence linking the name to the mechanic and theme.
- **Trùng gần nhất**: the top match from the script, as a link plus its reason; `—` when clean.

After the table, add one line: before locking a name, look it up in a trademark database (USPTO, EUIPO, or the target market's office), because the store check covers only published apps.
