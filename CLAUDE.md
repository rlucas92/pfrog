# CLAUDE.md

Guidance for Claude when working in this repository.

## What this repo is

pfrog (Penguin Frog) is a home hub: a Raspberry Pi 5 running Home Assistant OS that answers local voice commands, keeps a battery-powered BLOOMIN8 13.3" color e-ink frame supplied with pictures, and switches IR-controlled lights through an ESPHome board. Voice and light control stay on the home network; the frame's pictures come from a Google Photos album.

This is the main repository for everything related to the project: the documentation, and any custom code or plugins the project needs (for example a Home Assistant integration, an ESPHome device configuration, or a script that prepares pictures for the frame).

So far it holds documentation and one script. There is no build or test suite; see [Code and plugins](#code-and-plugins) for where code goes.

## Who Penguin Frog is

Penguin Frog is the character who is the smart house. The people in the house talk to him, and he does things on their behalf. He is "he", not "it".

When the owner asks for names, sample phrases, spoken replies or other examples, prefer ones that fit this theme: "Penguin Frog, turn on the lights", or a reply in his voice. Keep the usual technical terms (hub, satellite, frame) when describing the parts.

## Where things live

| Path | Holds |
| --- | --- |
| `README.md` | Short overview and the repo layout |
| `docs/design.md` | Components, decisions, dropped options, open questions. Carries a "Last updated" date |
| `docs/guide.md` | The build steps in brief, and the "Where things stand" table |
| `docs/frame-battery.md` | What is known about the frame's battery, and the tests that measure it. Step 3's battery rules come from it |
| `docs/home-assistant-quickstart.md` | Home Assistant concepts the steps rely on, and where to change voice settings. Carries the date and version it was checked against |
| `docs/steps/` | One detailed page per step (`1-hub.md` to `6-satellite.md`), plus `optional-*.md` pages |
| `archive/` | The parts list for the first, dropped design. Leave it as it is |
| `.claude/skills/idea/` | The `/idea <text>` command, which saves an idea as a GitHub issue labelled `enhancement`, then has a background agent research it and comment on the issue |
| `.claude/skills/todo/` | The `/todo <text or issue number>` command, which saves a task as a GitHub issue labelled `todo`, or turns an idea issue into one, then has a background agent add the steps to the issue |
| `.claude/skills/home-assistant/` | How Claude works on the live hub through its REST and WebSocket APIs (lights, devices, dashboards, automations, voice checks), with two helpers, `ha.sh` and `ws.mjs`. They read `HA_HUB_HOST` and `HA_ADMIN_TOKEN` from the shell |
| `scripts/` | Standalone scripts for the hub, with a `README.md`. So far `prepare_frame_picture.py`, which step 3 uses to edit pictures for the frame's gallery. Check it with `--self-test` (needs Pillow) |
| Other code directories | None yet. See [Code and plugins](#code-and-plugins) |

The parts list is a Claude Sheet: https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq. The repo links to it and keeps no copy, so don't add a parts file here.

The Rabbit R1's launcher is its own repository, a fork of a community project: https://github.com/rlucas92/rabbit-r1-launcher (branch `penguin-frog`). It holds the Penguin Frog push-to-talk page and the Rooms pages for lights and switches. `docs/steps/optional-rabbit-r1.md` links to it, and no copy is kept here.

`.gitignore` is GitHub's Python template. It ignores directories named `parts/`, `lib/`, `build/`, `dist/` and `downloads/`, among others, so don't put docs or code in directories with those names.

## Code and plugins

The only code so far is in `scripts/`. When adding more:

- Give each piece its own top-level directory, named for what it is. Defaults, unless the owner says otherwise:
  - `custom_components/<domain>/` for a Home Assistant integration. The Marketplace (formerly HACS) expects this path at the root of the repo, and manages only one integration per repo ([HACS requirements](https://hacs.xyz/docs/publish/integration)).
  - `esphome/` for ESPHome device configurations
  - `scripts/` for standalone scripts
- Put a `README.md` in the directory: what the piece does, how to install it on the hub or device, and how to configure it.
- Link it from the step page that uses it, and add it to the layout block in `README.md` and the table above.
- Say plainly what has been run on the real hardware and what hasn't. A Claude session usually has no hub, frame or board to test against.
- Keep the docs and the code in step: if code changes what a step page tells the reader to do, update the page in the same pull request.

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
3. `**Checked:**` what the page was checked against (software versions) and the date, and that it has not been run on the hardware
4. `## Concepts`: the ideas the step relies on, so the reader learns while building. A table with columns `Concept | What it means here | Read more`. Link to the [Home Assistant quickstart](docs/home-assistant-quickstart.md) section where it already explains the idea, and to the official docs otherwise. Don't repeat the quickstart
5. `## What you need`: a table with columns `Item | Notes | Spec / docs`
6. `## How it works` (or `## How it fits together`): a Mermaid diagram and a sentence or two
7. `## Choices and alternatives`: wherever more than one app, integration or part can do the job. A table with columns `Decision | Picked | Alternatives | Why`. Either pick one and say why, or give the options with pros and cons and what to test
8. `## Steps`: numbered `###` sections with numbered lists inside
9. `## Done when`: a checklist
10. `## Troubleshooting` or `## Notes and limits`
11. `## Ideas to try next`: a few things the reader could add once the step works, each with a link
12. `## References`

## Writing style (docs)

- The reader is building this at home. Write to "you", in plain words and short sentences.
- Sentence-case headings. No em dashes; use a colon, comma or a new sentence.
- Interface paths in bold with `>`: **Settings > System > Backups**.
- Sizes and units as the pages already write them: `1200 x 1600`, `2.4 GHz`, `3.5 mm`.
- Diagrams are Mermaid, rendered by GitHub. Quote node labels, use `<br/>` for line breaks and `&quot;` for inch marks. After editing a diagram, check that it renders (for example with `@mermaid-js/mermaid-cli`).

## Accuracy

- Check hardware and software claims against primary sources (vendor pages, project READMEs) before writing them, and link the source in the "Spec / docs" column or under References.
- Several pieces are community or early-stage software (BLOOMIN8's Home Assistant integration, Album Slideshow, the Assist Satellite app, ESPHome's infrared component, the speech fallback gateway, Ava, CipherOS, mtkclient, R1 Escape, the R1 launcher and its fork, the Tailscale app, the WakeWord Trainer). Say so, and point to the project's README for current settings.
- Home Assistant and its apps change every month. When a page names a menu path, a default or a version, check it against the current docs and update the page's `**Checked:**` line.
- If something can't be confirmed, record it under Open questions in `docs/design.md`. Don't guess.
- The frame's picture size is a known open question. BLOOMIN8 lists the panel as 1200 x 1600, the frame's device info reports that size, and its pull API document says to store pictures at that size in portrait pixels. The vendor's integration sends 1200 x 1600 for a portrait frame (read from its code). Don't state the size as settled until it has been tested on the frame.
- Whether a part is bought, ordered or not bought comes from the owner. Don't change a status unless told.

## Secrets

This repository is public. Never commit real tokens, passwords, Wi-Fi details or home network addresses. Use placeholders such as `<hub address>` and `<your token>`, and `!secret` in Home Assistant and ESPHome YAML. Never commit a `secrets.yaml`, and keep secrets out of code, example configurations and test data.

### Variables in shell commands

Write `sh` blocks so the reader can paste them unchanged and the page can still be committed:

- Use exported shell variables for addresses, tokens and IDs, never a real value or a `<placeholder>` inside the command: `curl -sS "http://${BLOOMIN8_FRAME_HOST}/deviceInfo"`.
- Reuse the names the pages already have: `HA_HUB_HOST`, `HA_ADMIN_TOKEN`, `BLOOMIN8_FRAME_HOST`. Name a new one for the thing it holds, in capitals, prefixed with what it belongs to.
- List a page's variables once, in a `### Shell variables` section under **What you need**: one `export NAME="<placeholder>"` block, then a table with columns `Variable | Holds`. Link back to it from the steps that need it.
- Use double quotes around anything that holds a variable. Single quotes stop the shell from filling it in, so escape the inner quotes in a JSON body: `-d "{\"token\": \"${HA_ADMIN_TOKEN}\"}"`.
- Keep commands working in both bash and zsh, on macOS and Linux. Leave `#` comments out of them: zsh, the macOS default, doesn't accept them when pasted.
- YAML can't read shell variables, so YAML blocks keep `<frame address>` style placeholders.
- Don't ask the reader to write a real value into a page ("Note it here").

## Issues

Every issue gets one of these labels:

- `enhancement`: an idea, not decided yet. `/idea` adds this label.
- `todo`: work the owner has decided to do, with steps and a "Done when" checklist. `/todo` adds this label.

When the owner decides to go ahead with an idea, swap its label to `todo` and add the steps, rather than opening a second issue. `/todo <issue number>` does this.

## Workflow

- Work on a branch and open a pull request into `main`. The owner merges; don't push to `main`.
- Name the branch `docs/<topic>` for documentation, and `feat/<topic>` or `fix/<topic>` for code.
- One topic per pull request, with a description of what changed and why.
