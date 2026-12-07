# pfrog
Penguin Frog: Home automation hub

A Raspberry Pi 5 running Home Assistant that:

- answers local voice commands like "what's the weather" or "what time is it", through a ReSpeaker Lite mic and your own speaker
- serves pictures to a battery-powered BLOOMIN8 13.3" color e-ink frame, which wakes on a schedule and pulls them over Wi-Fi
- switches remote-controlled lights through an ESPHome IR blaster

Everything runs on the home network, with no cloud service.

## Start here

- **[Build guide](docs/guide.md)**: the six build steps, what each one involves, and links to the detailed pages
- [Design](docs/design.md): components, decisions, how it works, options dropped and open questions
- [Parts list](parts/parts-list.csv): parts, what was paid, sources and notes

## Layout

```
docs/
  guide.md            main build guide
  design.md           design and decisions
  steps/
    1-hub.md          Home Assistant OS on the Pi 5
    2-voice.md        voice at the hub
    3-frame.md        BLOOMIN8 frame
    4-lights.md       IR light control
    5-whisper.md      free-form voice
    6-satellite.md    second-room satellite (later)
parts/
  parts-list.csv      current parts list (a copy of the Claude Sheet)
  archive/            earlier parts list for the dropped Inky Impression build
```

Migrated from the "E Ink Display" Claude project on 2026-12-07.
