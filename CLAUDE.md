# CLAUDE.md

Guidance for Claude when working in this repository.

## What this repo is

pfrog (Penguin Frog) is a home hub: a Raspberry Pi 5 running Home Assistant OS that answers local voice commands, serves pictures to a battery-powered BLOOMIN8 13.3" color e-ink frame, and switches IR-controlled lights through an ESPHome board. Everything stays on the home network.

The repo is documentation only. There is no code, build or test suite. Home Assistant configuration lives on the hub, not here.

## Where things live

| Path | Holds |
| --- | --- |
| `README.md` | Short overview and the repo layout |
| `docs/design.md` | Components, decisions, dropped options, open questions. Carries a "Last updated" date |
| `docs/guide.md` | The build steps in brief, and the "Where things stand" table |
| `docs/steps/` | One detailed page per step (`1-hub.md` to `6-satellite.md`), plus `optional-*.md` pages |
| `archive/` | The parts list for the first, dropped design. Leave it as it is |

The parts list is a Claude Sheet: https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq. The repo links to it and keeps no copy, so don't add a parts file here.

`.gitignore` is GitHub's Python template. It ignores directories named `parts/`, `lib/`, `build/`, `dist/` and `downloads/`, among others, so don't put docs in directories with those names.

## Keeping the pages consistent

The same fact usually appears in several places. When a decision, part or status changes, search the repo for it and update every place:

- `docs/design.md`: the Components table, Decisions, Open questions, and the "Last updated" date
- `docs/guide.md`: the "Where things stand" table and the step's summary
- the step page itself
- `README.md`, if the layout or the overview changes

When adding or renaming a page, also fix the Previous/Next links on its neighbors, the flowchart in `docs/guide.md`, and the layout block in `README.md`.

## Step page structure

Follow the existing pages:

1. `# Step N: <title>`, then a navigation line: `[Back to the guide](../guide.md) · Previous: ... · Next: ...`
2. `**Goal:**` in one sentence, then `**Time:**` or `**Needs:**` if useful
3. `## What you need`: a table with columns `Item | Notes | Spec / docs`
4. `## How it works` (or `## How it fits together`): a Mermaid diagram and a sentence or two
5. `## Steps`: numbered `###` sections with numbered lists inside
6. `## Done when`: a checklist
7. `## Troubleshooting` or `## Notes and limits`
8. `## References`

## Writing style

- The reader is building this at home. Write to "you", in plain words and short sentences.
- Sentence-case headings. No em dashes; use a colon, comma or a new sentence.
- Interface paths in bold with `>`: **Settings > System > Backups**.
- Sizes and units as the pages already write them: `1200 x 1600`, `2.4 GHz`, `3.5 mm`.
- Diagrams are Mermaid, rendered by GitHub. Quote node labels, use `<br/>` for line breaks and `&quot;` for inch marks. After editing a diagram, check that it renders (for example with `@mermaid-js/mermaid-cli`).

## Accuracy

- Check hardware and software claims against primary sources (vendor pages, project READMEs) before writing them, and link the source in the "Spec / docs" column or under References.
- Several pieces are community or early-stage software (BLOOMIN8 Pull, the Assist Satellite app, the speech fallback gateway, R1 Escape). Say so, and point to the project's README for current settings.
- If something can't be confirmed, record it under Open questions in `docs/design.md`. Don't guess.
- The frame's picture size is a known open question (BLOOMIN8 lists 1200 x 1600; the BLOOMIN8 Pull README asks for 1600 x 1200). Don't "correct" either figure until it has been tested on the frame.
- Whether a part is bought, ordered or not bought comes from the owner. Don't change a status unless told.

## Secrets

This repository is public. Never commit real tokens, passwords, Wi-Fi details or home network addresses. Use placeholders such as `<hub address>` and `<your token>`, and `!secret` in Home Assistant YAML.

## Workflow

- Work on a branch named `docs/<topic>` and open a pull request into `main`. The owner merges; don't push to `main`.
- One topic per pull request, with a description of what changed and why.
