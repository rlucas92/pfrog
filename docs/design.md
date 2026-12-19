# E-ink frame and voice hub: design

Last updated 19 Dec 2026, after the Rabbit R1 was flashed to Android. The last review of every page against the current Home Assistant (2026.12) and ESPHome (2026.12.1) docs was on 18 Dec 2026. To build it, follow the [build guide](guide.md). Parts and prices are in [the parts list](https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq) (a Claude Sheet).

A Raspberry Pi 5 hub runs Home Assistant. It answers voice commands spoken at the hub, controls the lights by infrared, and holds the picture for a battery-powered BLOOMIN8 e-ink frame. The frame wakes on a schedule and fetches that picture over home Wi-Fi. Voice and light control stay on the home network, with no cloud service. The one exception is the frame's pictures: they come from a Google Photos album, which the hub fetches over the internet. Opening Home Assistant from outside the home is optional, and goes through Tailscale.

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
    Sat["Later: second-room satellite<br/>(hardware still open)"] -. Wi-Fi .-> Voice
```

## Components

| Component | Role | Hardware | Software | Status |
| --- | --- | --- | --- | --- |
| Hub | Runs the smart home, recognises speech, holds the frame's picture and schedule | Raspberry Pi 5 (8 GB), Active Cooler, case, 64 GB high-endurance microSD, official 27 W supply | Home Assistant OS | Bought |
| Hub audio | Hears commands and plays spoken replies | ReSpeaker Lite USB 2-mic array (no XIAO), plugged into the Pi; your powered speaker on its 3.5 mm jack | Assist Satellite app on the hub | ReSpeaker ordered; need aux cable and USB-A to USB-C data cable |
| Frame | Shows the picture; wakes, fetches, sleeps | BLOOMIN8 E-Ink Canvas 13.3" (1st Gen), 1200 x 1600 six-color e-ink, 10,000 mAh battery, 2.4 GHz Wi-Fi | Stock firmware in scheduled pull mode | Bought |
| Lights | Turns the remote-controlled lights on and off | M5Stack AtomS3 Lite (C124), ESP32-S3 with a built-in IR LED, on USB power near the lights | ESPHome, plus Home Assistant's LED Infrared integration if the remote matches one of its layouts | Ordered |
| Control | Pick pictures, change settings | Any phone, tablet or computer | Browser or the Home Assistant app | Ready |
| Remote access (optional) | Opens Home Assistant from outside the home, on your own devices only | None | Tailscale app on the hub, Tailscale on the phone | Nothing to buy |
| Satellite (later) | Voice in a second room | Plan so far: ReSpeaker Lite with XIAO ESP32S3, case, 5 V 2 A supply, aux cable to a speaker. The choice is still open: see [step 6](steps/6-satellite.md) | ESPHome | Not bought |

## Decisions

- **Frame:** BLOOMIN8 13.3" keeps its stock firmware and uses scheduled pull: it wakes, asks the hub for a picture, downloads it, and sleeps until the next wake time the hub gives it. The community BLOOMIN8 Pull integration answers it. BLOOMIN8's own integration pushes pictures instead, which needs the frame awake, so it costs battery.
- **Pictures:** a requirement from the owner: adding a picture to a Google Photos album puts it in the frame's rotation, with no copying by hand. Google's Library API can no longer read albums, so the hub reads the album another way: through its shared link, or through Google's Ambient API. Which one is an open question below. A folder you copy into is only for the first test.
- **Hub:** Raspberry Pi 5 (8 GB), headless, on Wi-Fi after first-time setup over Ethernet. It's named `penguinfrog`, so its address is `http://penguinfrog.local`. There is no port to add or change: Home Assistant OS has served on port 80 by default since 2026.8. The 8 GB model leaves room to run a second speech engine next to Speech-to-Phrase.
- **Hub audio:** a ReSpeaker Lite **USB version** plugged into the Pi, with the existing powered speaker on its 3.5 mm jack by aux cable. Because the board drives the speaker, its echo cancellation can hear the replies. Not Bluetooth: Home Assistant OS doesn't support Bluetooth audio. The USB version ships with USB firmware and needs no soldering.
- **Speech:** Speech-to-Phrase first, because it answers known commands in a fraction of a second and ignores everything else. An open-ended engine comes later for free-form speech, such as shopping list items and timer names. That engine is the Whisper app, whose default for English is no longer Whisper: it is Fluid Speech Pro, a Parakeet-based model that the app's docs put at about 0.35 s per command on a Pi 5. If that holds on this hub, it may be fast enough to use by itself. So [step 5](steps/5-whisper.md) measures first, then picks, in order of preference: one engine, two wake words (one per engine), or the community fallback gateway. Piper speaks the replies.
- **Lights:** the AtomS3 Lite sends the lights' IR codes. It runs ESPHome, so Home Assistant sees it natively. It only sends codes (it can't learn them). M5Stack gives no range for its single small IR LED, so it goes close to the lights with a clear line of sight, and the range is tested in place. Home Assistant's LED Infrared integration (new in 2026.8) turns the common 10 to 44-key LED remotes into a light with no codes to find, so [step 4](steps/4-lights.md) tries that first. If the remote doesn't match, the fallback is one ESPHome button per code under a template light. USB only powers it: Home Assistant talks to it over Wi-Fi, so it can sit on any charger near the lights. To capture codes the remote won't give up online, an M5Stack Unit IR (U002, $3.95 at Electromaker) plugs into its Grove port for the one-off capture.
- **More lights:** each spot or room with IR lights gets its own AtomS3 Lite on Wi-Fi and a USB charger, because IR needs line of sight. Where a remote's codes have to be captured, one Unit IR is moved between boards.
- **Satellite (later):** a ReSpeaker Lite **with the XIAO ESP32S3**. The XIAO adds the Wi-Fi and runs ESPHome, so the board can work away from the Pi. The USB version can't do this on its own. Either way, the board needs the I2S firmware (the 48 kHz build) for this role. Nothing is bought yet, and Home Assistant Voice Preview Edition does the same job with no firmware flashing or soldering, so [step 6](steps/6-satellite.md) compares them before anything is ordered. A Rabbit R1 flashed to plain Android can fill the same role with no new hardware; see [uses for the Rabbit R1](steps/optional-rabbit-r1.md).
- **Communication:** local Wi-Fi only for voice, the lights and the frame. The frame starts every exchange, because it's asleep most of the time and the hub can't reach it.
- **Remote access (optional):** Tailscale, with the community Tailscale app on the hub and Tailscale on the phone. Away from home the address is `https://<hub tailnet name>`, shared with Tailscale Serve so only devices in your own tailnet can open it. The router needs no open port, and the free Personal plan covers it. Tailscale's servers handle sign-in and exchange public keys; the traffic is encrypted end to end. At home the hub is still `http://penguinfrog.local`. See [remote access with Tailscale](steps/optional-remote-access.md).

## How it works

### Changing the picture

```mermaid
sequenceDiagram
    participant You
    participant Hub as Hub (Home Assistant)
    participant Frame as BLOOMIN8 frame
    You->>Hub: Add a picture to the Google Photos album.<br/>The hub fetches and prepares it
    Note over Hub: Nothing reaches the frame yet.
    Frame->>Hub: Scheduled wake: "what should I show?"
    Note over Hub: Picks a picture at random,<br/>skipping recent ones
    Hub-->>Frame: Picture URL + next wake time
    Frame->>Hub: Downloads the JPEG
    Note over Frame: Refreshes the display (10 to 30 s), then sleeps
```

### Speaking a command

```mermaid
flowchart LR
    A["Wake word heard<br/>by ReSpeaker Lite"] --> B{"Speech-to-Phrase:<br/>known phrase?"}
    B -- "yes, well under a second" --> D["Home Assistant<br/>runs the command"]
    B -- "no match (later, step 5)" --> C["Open-ended engine<br/>free-form speech"]
    C --> D
    D --> E["Piper speaks the reply<br/>through the speaker"]
```

## Software

| Where | Software | What it does |
| --- | --- | --- |
| Hub | [Home Assistant OS](https://www.home-assistant.io/installation/raspberrypi/) | The standard all-in-one install: web interface, phone app connection, integrations |
| Hub | [Assist Satellite app](https://github.com/OHF-Voice/linux-voice-assistant) (Linux Voice Assistant) | Turns the ReSpeaker Lite and speaker into the hub's own voice satellite. Experimental; its repository is added by hand. It replaces wyoming-satellite and the Assist Microphone app, which are both retired |
| Hub | [Speech-to-Phrase](https://github.com/OHF-Voice/apps/tree/main/speech-to-phrase) | Fast recognition of known commands, built from your device names and custom sentences. Two apps carry this name: version 2 from the OHF-Voice repository, which step 2 uses, and the older version 1 in the built-in store |
| Hub | [Piper](https://github.com/OHF-Voice/piper1-gpl) | Generates spoken replies |
| Hub | [Whisper app](https://github.com/home-assistant/apps/tree/master/whisper) (later) | Open-ended speech recognition. For English its default model is now Fluid Speech Pro, not Whisper |
| Hub | [Speech fallback gateway](https://github.com/seb5594/Home-Assistant-Assist-AI-Router-App) (Assist AI Router; community, one maintainer; later and only if needed) | Sends each command to Speech-to-Phrase first, and to the open-ended engine only when nothing matches |
| Hub | [BLOOMIN8 Pull integration](https://github.com/fwmone/bloomin8_pull) (community, installed through the Marketplace, formerly HACS) | Answers the frame's check-ins with the current picture and next wake time; reports battery |
| Hub | [ESPHome Device Builder](https://esphome.io/) | Builds and updates firmware for the AtomS3 Lite and, later, the satellite |
| Hub | [Tailscale app](https://github.com/hassio-addons/app-tailscale) (community; optional) | Puts the hub on your tailnet and serves Home Assistant over HTTPS to your own devices |
| Frame | BLOOMIN8 stock firmware | Scheduled pull: wake, ask the hub, display, sleep |
| Hub | [LED Infrared](https://www.home-assistant.io/integrations/led_infrared/) (if the remote matches) | Makes a light from a common LED remote layout and sends its commands through the AtomS3 Lite |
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
- **Seeed XIAO Smart IR Mate:** an ESPHome IR board with a receiver built in, so it can capture codes without an add-on. Not chosen only because the AtomS3 Lite was already ordered. Worth a look for a second room.
- **Home Assistant Voice Preview Edition as the hub's mic and speaker:** a finished device that needs no app on the hub. Not chosen because the ReSpeaker Lite was already ordered and it reuses your speaker. It is the fallback if the experimental Assist Satellite app proves unreliable, and a candidate for the second room.
- **wyoming-satellite and the Assist Microphone app:** the earlier ways to use a mic on the hub. Both are retired in favor of the Assist Satellite app.
- **BLOOMIN8's own Home Assistant integration:** it pushes pictures to the frame, so the frame must be awake, which means waking it over Bluetooth or keeping it awake. That costs battery. It could still be added later for showing a picture on demand.
- **Google's Library API, and Home Assistant's Google Photos integration, as the way to read the album:** since 31 Mar 2025 the Library API only returns pictures an app uploaded itself (Google's [update notice](https://developers.google.com/photos/support/updates)), and the Home Assistant integration only uploads. Google Photos is still the picture source, by another route (see Pictures under Decisions).
- **Home Assistant Link for remote access** (formerly Home Assistant Cloud): it works and is the option Home Assistant recommends, but it is a subscription ($6.50 a month on 18 Dec 2026), which the owner doesn't want.
- **NordVPN for remote access:** the owner already pays for it. The regular service protects outgoing traffic and gives no way in to a device at home. Its Meshnet feature links devices the way Tailscale does, but NordVPN has no app for Home Assistant OS, so it would need a computer left on at home to route to the hub.
- **The WireGuard app, a reverse proxy, or port forwarding for remote access:** each needs an open router port or puts Home Assistant on the public internet.
- **Google's Picker API for the album:** you choose the pictures by hand in a Google screen each time, so adding to the album would not be enough.

## Open questions

- [ ] **Remote type:** confirm the lights' remote is IR, not 433 MHz radio (phone camera test, step 4).
- [ ] **Remote layout:** does the lights' remote match one of the LED Infrared layouts (10, 13, 21, 24, 40 or 44 keys)? If not, capture its codes with an M5Stack Unit IR (U002) plugged into the AtomS3 Lite (step 4).
- [ ] **IR on the AtomS3 Lite:** M5Stack gives no range for its IR LED, and ESPHome's infrared component is marked experimental and untried on this board. Test both from where the board will live (step 4).
- [ ] **How the hub reads the Google Photos album:** two routes, neither tried. (1) Share the album by link and read it with the community [Album Slideshow](https://github.com/eyalgal/album_slideshow) integration, which turns it into a camera entity; an automation saves the current picture to a file before each wake. It needs no Google sign-in, but anyone with the link can see the album, and it relies on Google web pages that are not a documented API, so it can break. (2) Google's [Ambient API](https://developers.google.com/photos/ambient/guides/get-started), the official route for photo frames: you sign in once, choose the album in the Google Photos app, and a script on the hub lists and downloads the pictures at the size you ask for. No Home Assistant integration for it was found, so it means writing that script in this repo, and it is not confirmed that a personal, unverified Google Cloud project can keep using it. Try route 1 first (step 3).
- [ ] **From album picture to frame picture:** whether a camera snapshot is a baseline JPEG, what pixel size it has, and whether BLOOMIN8 Pull and the frame pick up a file that is replaced under the same name. Test with one picture (step 3).
- [ ] **Picture size and orientation:** BLOOMIN8 lists the panel as 1200 x 1600, and its pull API document says to store every picture at that size in portrait pixels, rotating a landscape one. The BLOOMIN8 Pull README no longer gives a size. Test one portrait and one landscape picture before preparing an album (step 3).
- [ ] **Picture preparation:** how to resize to that size and boost color for the Spectra 6 panel. The BLOOMIN8 Pull author's eink-optimize settings are a starting point, untried here. Files must be baseline JPEGs, not progressive.
- [ ] **Sync button:** unconfirmed whether the frame's button triggers an immediate check-in.
- [ ] **"What time is it":** confirm it is switched on in Speech-to-Phrase's web interface; add a custom sentence if not.
- [ ] **Open-ended engine speed:** how long the Whisper app's default English model takes on this Pi 5 (its docs say about 0.35 s per command), and how well it hears commands. If it is fast and accurate enough, is Speech-to-Phrase still needed? (step 5)
- [ ] **Fallback gateway:** only needed if both engines are kept and two wake words isn't good enough. It is a new community app with one maintainer; confirm it works with the current Home Assistant release before relying on it.
- [ ] **Satellite hardware:** Rabbit R1, Home Assistant Voice Preview Edition, or the ReSpeaker Lite with XIAO build (step 6). Nothing is bought yet.
- [ ] **Rabbit R1 as a satellite:** the R1 was flashed to CipherOS 7.0 (Android 16) on 19 Dec 2026 and works. Still to test: Ava on it, how well its mic hears across a room, and whether the side button works (other owners report it doesn't on this build).
- [ ] **Rabbit R1, the way back:** restoring rabbitOS from the mtkclient backup has not been tried, and neither has Rabbit's web Flash Tool. It is not known whether Rabbit's services accept the R1 again after a restore.
- [ ] **Hub and satellite both hearing the wake word:** the Home Assistant docs don't say what happens, and no fix is documented. Test it once there are two.
- [ ] **Remote access on this hub:** untested. Does the plain `http://<hub tailnet name>` address load with the Tailscale app's default settings, and does Tailscale Serve work with Home Assistant on port 80? The app's documentation doesn't say which port Serve forwards to ([remote access page](steps/optional-remote-access.md)).
- [ ] **NordVPN and inbound connections:** NordVPN's own pages on port forwarding and on keeping Meshnet returned errors when the remote access page was written, so those two points rest on search summaries and news titles. Read them in a browser to confirm.
- [ ] **One VPN at a time on the phone:** Tailscale's docs say iOS and Android run only one VPN at once, so NordVPN and Tailscale can't both be on. See how much switching that means day to day.

## References

- [Build guide](guide.md)
- [Parts list (Claude Sheet)](https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq)
- [Raspberry Pi 5 product brief](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008348-DS-10-raspberry-pi-5-product-brief.pdf)
- [BLOOMIN8 E-Ink Canvas 13.3" product page](https://bloomin8.com/products/bloomin8-eink-canvas)
- [Google Photos API updates](https://developers.google.com/photos/support/updates) · [Google Photos Ambient API](https://developers.google.com/photos/ambient/guides/get-started) · [Album Slideshow](https://github.com/eyalgal/album_slideshow) (community)
- [ReSpeaker Lite getting started (Seeed wiki)](https://wiki.seeedstudio.com/reSpeaker_usb_v3/)
- [M5Stack AtomS3 Lite docs](https://docs.m5stack.com/en/core/AtomS3-Lite)
- [Home Assistant: fully local voice assistant](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/)
- [Home Assistant: infrared](https://www.home-assistant.io/integrations/infrared/) and [LED Infrared](https://www.home-assistant.io/integrations/led_infrared/)
- [HACS is now the Marketplace](https://www.hacs.xyz/)
- [BLOOMIN8 schedule pull API](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component/blob/main/docs/Schedule_Pull_API.md)
- [Home Assistant: remote access](https://www.home-assistant.io/docs/configuration/remote/) · [Tailscale app](https://github.com/hassio-addons/app-tailscale) (community)
- [Speech-to-Phrase announcement and limits](https://www.home-assistant.io/blog/2025/02/13/voice-chapter-9-speech-to-phrase/)
