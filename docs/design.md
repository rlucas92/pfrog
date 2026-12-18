# E-ink frame and voice hub: design

Last updated 11 Dec 2026. To build it, follow the [build guide](guide.md). Parts and prices are in [the parts list](https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq) (a Claude Sheet).

A Raspberry Pi 5 hub runs Home Assistant. It answers voice commands spoken at the hub, controls the lights by infrared, and holds the picture for a battery-powered BLOOMIN8 e-ink frame. The frame wakes on a schedule and fetches that picture over home Wi-Fi. Everything stays on the home network, with no cloud service.

## At a glance

```mermaid
flowchart LR
    subgraph Hub["Hub: Raspberry Pi 5, Home Assistant OS"]
        HA["Home Assistant"]
        Voice["Voice: Speech-to-Phrase, Whisper, Piper"]
        Pull["BLOOMIN8 Pull integration"]
        ESPH["ESPHome"]
    end
    Mic["ReSpeaker Lite USB<br/>mic array"] -- USB --> Hub
    Mic -- "3.5 mm aux" --> Spk["Powered speaker"]
    Phone["Phone, tablet or computer"] -- "browser / HA app" --> HA
    Frame["BLOOMIN8 13.3&quot; frame<br/>battery, sleeps"] -- "wakes on schedule,<br/>asks for picture (Wi-Fi)" --> Pull
    ESPH -- Wi-Fi --> IR["AtomS3 Lite<br/>IR blaster"]
    IR -. infrared .-> Lights["Lights"]
    Sat["Later: ReSpeaker Lite + XIAO<br/>satellite, second room"] -. Wi-Fi .-> Voice
```

## Components

| Component | Role | Hardware | Software | Status |
| --- | --- | --- | --- | --- |
| Hub | Runs the smart home, recognises speech, holds the frame's picture and schedule | Raspberry Pi 5 (8 GB), Active Cooler, case, 64 GB high-endurance microSD, official 27 W supply | Home Assistant OS | Bought |
| Hub audio | Hears commands and plays spoken replies | ReSpeaker Lite USB 2-mic array (no XIAO), plugged into the Pi; your powered speaker on its 3.5 mm jack | Assist Satellite app on the hub | ReSpeaker ordered; need aux cable and USB-A to USB-C data cable |
| Frame | Shows the picture; wakes, fetches, sleeps | BLOOMIN8 E-Ink Canvas 13.3" (1st Gen), 1200 x 1600 six-color e-ink, 10,000 mAh battery, 2.4 GHz Wi-Fi | Stock firmware in scheduled pull mode | Bought |
| Lights | Turns the remote-controlled lights on and off | M5Stack AtomS3 Lite (C124), ESP32-S3 with a built-in IR LED, on USB power near the lights | ESPHome | Ordered |
| Control | Pick pictures, change settings | Any phone, tablet or computer | Browser or the Home Assistant app | Ready |
| Satellite (later) | Voice in a second room | ReSpeaker Lite with XIAO ESP32S3, case, 5 V 2 A supply, aux cable to a speaker | ESPHome | Not bought |

## Decisions

- **Frame:** BLOOMIN8 13.3" keeps its stock firmware and uses scheduled pull: it wakes, asks the hub for a picture, downloads it, and sleeps until the next wake time the hub gives it.
- **Hub:** Raspberry Pi 5 (8 GB), headless, on Wi-Fi after first-time setup over Ethernet. It's named `penguinfrog` and serves Home Assistant on port 80, so its address is `http://penguinfrog.local` with no port. The 8 GB model leaves room to run Speech-to-Phrase and Whisper side by side.
- **Hub audio:** a ReSpeaker Lite **USB version** plugged into the Pi, with the existing powered speaker on its 3.5 mm jack by aux cable. Because the board drives the speaker, its echo cancellation can hear the replies. Not Bluetooth: Home Assistant OS doesn't support Bluetooth audio. The USB version ships with USB firmware and needs no soldering.
- **Speech:** Speech-to-Phrase first, because it answers known commands in a fraction of a second. Whisper comes later as a fallback for free-form speech, through a community gateway or a second wake word. Piper speaks the replies.
- **Lights:** the AtomS3 Lite sends the lights' IR codes. It runs ESPHome, so Home Assistant sees it natively. It only sends codes (it can't learn them), and its LED reaches about 2 m when aimed straight at the lights' receiver. USB only powers it: Home Assistant talks to it over Wi-Fi, so it can sit on any charger near the lights. To capture codes the remote won't give up online, an M5Stack Unit IR (U002, $3.95 at Electromaker) plugs into its Grove port for the one-off capture.
- **More lights:** each spot or room with IR lights gets its own AtomS3 Lite on Wi-Fi and a USB charger, because IR needs line of sight. One Unit IR is moved between boards to capture each remote's codes.
- **Satellite (later):** a ReSpeaker Lite **with the XIAO ESP32S3**. The XIAO adds the Wi-Fi and runs ESPHome, so the board can work away from the Pi. The USB version can't do this on its own. Either way, the board needs the I2S firmware for this role. A Rabbit R1 flashed to plain Android can fill the same role with no new hardware; see [uses for the Rabbit R1](steps/optional-rabbit-r1.md).
- **Communication:** local Wi-Fi only. The frame starts every exchange, because it's asleep most of the time and the hub can't reach it.

## How it works

### Changing the picture

```mermaid
sequenceDiagram
    participant You
    participant Hub as Hub (Home Assistant)
    participant Frame as BLOOMIN8 frame
    You->>Hub: Pick a picture or album (browser, app or voice)
    Note over Hub: Stores it as the next picture.<br/>Nothing reaches the frame yet.
    Frame->>Hub: Scheduled wake: "what should I show?"
    Hub-->>Frame: Picture URL + next wake time
    Frame->>Hub: Downloads the JPEG
    Note over Frame: Refreshes the display (~20 s), then sleeps
```

### Speaking a command

```mermaid
flowchart LR
    A["Wake word heard<br/>by ReSpeaker Lite"] --> B{"Speech-to-Phrase:<br/>known phrase?"}
    B -- yes, ~0.15 s --> D["Home Assistant<br/>runs the command"]
    B -- "no match (later)" --> C["Whisper<br/>free-form, a few seconds"]
    C --> D
    D --> E["Piper speaks the reply<br/>through the speaker"]
```

## Software

| Where | Software | What it does |
| --- | --- | --- |
| Hub | [Home Assistant OS](https://www.home-assistant.io/installation/raspberrypi/) | The standard all-in-one install: web interface, phone app connection, integrations |
| Hub | [Assist Satellite app](https://github.com/OHF-Voice/linux-voice-assistant/wiki) (Linux Voice Assistant) | Turns the ReSpeaker Lite and speaker into the hub's own voice satellite. Experimental; its repository is added by hand |
| Hub | [Speech-to-Phrase](https://github.com/OHF-Voice/speech-to-phrase) | Fast recognition of known commands, built from your device names and custom sentences |
| Hub | [Piper](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/) | Generates spoken replies |
| Hub | [Whisper](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/) (later) | Free-form speech recognition |
| Hub | [Speech fallback gateway](https://github.com/seb5594/Home-Assistant-Assist-AI-Router-App/pull/17) (community, later) | Sends each command to Speech-to-Phrase first, and to Whisper only when nothing matches |
| Hub | [BLOOMIN8 Pull integration](https://github.com/fwmone/bloomin8_pull) (community, via HACS) | Answers the frame's check-ins with the current picture and next wake time; reports battery |
| Hub | [ESPHome Device Builder](https://esphome.io/) | Builds and updates firmware for the AtomS3 Lite and, later, the satellite |
| Frame | BLOOMIN8 stock firmware | Scheduled pull: wake, ask the hub, display, sleep |
| Lights | ESPHome on the AtomS3 Lite | Sends IR codes when Home Assistant asks |

## Options considered and dropped

- **USB speakerphone (Anker PowerConf S330) on the hub:** replaced by the ReSpeaker Lite USB plus the speaker you already own. It stays on the parts list as an alternative.
- **Bluetooth speaker's own mic as the hub mic:** Home Assistant OS doesn't support Bluetooth audio, and Bluetooth range doesn't reach other floors.
- **Mounting a Pi 5 behind a Pimoroni Inky Impression 13.3"** (the first design, with the mic and speaker in the frame too): needed a shadow-box frame about 35 to 40 mm deep. Its parts list is archived in [`archive/`](../archive/parts-list-inky-diy-v1.csv).
- **Building a battery frame from the Inky Impression 13.3"** with a Pi Zero 2 W and a Witty Pi power board: thickness, and a known display and power-board conflict.
- **Bigme F13:** closed software, no known custom firmware.
- **Home Assistant in a virtual machine first:** skipped now that the Pi is in hand.
- **Wireless USB or USB-over-network links for extra IR boards:** unnecessary, since the AtomS3 Lite has its own Wi-Fi; they would add cost and another point of failure.
- **Broadlink RM4 Mini IR blaster:** a fallback if the AtomS3 Lite's range is too short or the remote can't be decoded. It can learn codes from the real remote.

## Open questions

- [ ] **Remote type:** confirm the lights' remote is IR, not 433 MHz radio (phone camera test, step 4).
- [ ] **IR codes:** find the remote's NEC codes online, or capture them with an M5Stack Unit IR (U002) plugged into the AtomS3 Lite (step 4).
- [ ] **Picture source:** a local folder on the hub, or albums synced from Google Photos or Immich.
- [ ] **Picture size and orientation:** BLOOMIN8 lists the panel as 1200 x 1600, but the BLOOMIN8 Pull README asks for 1600 x 1200 and doesn't say how that relates to its orientation setting. Test one picture at each size (step 3).
- [ ] **Picture preparation:** how to resize to that size and boost color for the Spectra 6 panel.
- [ ] **Sync button:** unconfirmed whether the frame's button triggers an immediate check-in.
- [ ] **"What time is it":** confirm Speech-to-Phrase recognises it; add a custom sentence if not.
- [ ] **Whisper speed:** how long Whisper takes to answer on the Pi 5, and which model size to use.
- [ ] **Fallback gateway:** community software; confirm it works with the current Home Assistant release. The alternative is two wake words, one per speech engine.

## References

- [Build guide](guide.md)
- [Parts list (Claude Sheet)](https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq)
- [Raspberry Pi 5 product brief](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008348-DS-10-raspberry-pi-5-product-brief.pdf)
- [BLOOMIN8 E-Ink Canvas 13.3" product page](https://bloomin8.com/products/bloomin8-eink-canvas)
- [ReSpeaker Lite getting started (Seeed wiki)](https://wiki.seeedstudio.com/reSpeaker_usb_v3/)
- [M5Stack AtomS3 Lite docs](https://docs.m5stack.com/en/core/AtomS3-Lite)
- [Home Assistant: fully local voice assistant](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/)
- [Speech-to-Phrase announcement and limits](https://www.home-assistant.io/blog/2025/02/13/voice-chapter-9-speech-to-phrase/)
