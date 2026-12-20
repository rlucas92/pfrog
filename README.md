# pfrog
Penguin Frog: Home automation hub

A Raspberry Pi 5 running Home Assistant that:

- answers local voice commands like "what's the weather" or "what time is it", through a ReSpeaker Lite mic and your own speaker
- keeps a battery-powered BLOOMIN8 13.3" color e-ink frame supplied with pictures: the frame holds a gallery and changes the picture itself, and the hub refills it over Wi-Fi
- switches remote-controlled lights through an ESPHome IR blaster

Voice and light control run on the home network, with no cloud service. The frame's pictures come from a Google Photos album, which the hub fetches over the internet. Reaching the hub from outside the home is optional, through Tailscale.

This is the main repository for the project. It holds the documentation now, and will hold any custom code or plugins the project needs.

## Start here

- **[Build guide](docs/guide.md)**: the six build steps, what each one involves, and links to the detailed pages (plus optional pages on using a Rabbit R1, on remote access and on your own wake words)
- [Home Assistant quickstart](docs/home-assistant-quickstart.md): the Home Assistant concepts the steps rely on, and where to change voice settings
- [Design](docs/design.md): components, decisions, how it works, options dropped and open questions
- [Parts list](https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq) (Claude Sheet): parts, what was paid, sources and notes. Edit it there

## Layout

```
CLAUDE.md             guidance for Claude when working in this repo
.claude/skills/idea/  the /idea command: saves an idea as a GitHub issue and researches it
.claude/skills/todo/  the /todo command: saves a task as a GitHub issue and works out its steps
.claude/skills/home-assistant/  how Claude manages the live hub through its API
.vscode/              VS Code settings: groups GitHub issues into todos and ideas
docs/
  guide.md            main build guide
  design.md           design and decisions
  frame-battery.md    frame battery findings and test plan
  home-assistant-quickstart.md  Home Assistant concepts for this project
  steps/
    1-hub.md          Home Assistant OS on the Pi 5
    2-voice.md        voice at the hub
    3-frame.md        BLOOMIN8 frame
    4-lights.md       IR light control
    5-whisper.md      free-form voice
    6-satellite.md    second-room satellite (later)
    optional-rabbit-r1.md  optional: a Rabbit R1 as satellite, dashboard or remote
    optional-remote-access.md  optional: reach the hub from outside with Tailscale
    optional-wake-words.md  optional: train "Penguin Frog" and "Mr Bones" as wake words
scripts/
  prepare_frame_picture.py  fits and color-adjusts a picture for the frame (step 3)
archive/
  parts-list-inky-diy-v1.csv  parts list for the first, dropped design (Inky Impression with a Pi 5 behind it)
```

Migrated from the "E Ink Display" Claude project on 2026-12-07.
