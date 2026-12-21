# E-ink frame and voice hub: design

Last updated 20 Dec 2026, after the frame got a dashboard, a "previous picture" script and color settings that can be tested on the frame, and after the phone was tied in both ways: the frame's picture can be sent to the phone, and a picture shared from the phone goes on the frame. Before that, the frame was redone around battery life: a gallery of pictures kept on the frame and refilled by the hub, in place of scheduled pull, after the wake words were planned, and after the Rabbit R1 was set up as a push-to-talk voice remote with room pages. The last review of every page against the current Home Assistant (2026.12) and ESPHome (2026.12.1) docs was on 18 Dec 2026. To build it, follow the [build guide](guide.md). Parts and prices are in [the parts list](https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq) (a Claude Sheet).

A Raspberry Pi 5 hub runs Home Assistant. It answers voice commands spoken at the hub, controls the lights by infrared, and keeps a battery-powered BLOOMIN8 e-ink frame supplied with pictures: every couple of weeks it takes a batch from a Google Photos album, edits them, wakes the frame over Bluetooth and uploads them. The frame keeps them in a gallery and changes the picture by itself, so it stays asleep nearly all the time. Voice and light control stay on the home network, with no cloud service. The one exception is the frame's pictures: they come from a Google Photos album, which the hub fetches over the internet. Opening Home Assistant from outside the home is optional, and goes through Tailscale.

## At a glance

```mermaid
flowchart LR
    subgraph Hub["Hub: Raspberry Pi 5, Home Assistant OS"]
        HA["Home Assistant"]
        Voice["Voice: Speech-to-Phrase, Whisper, Piper"]
        Slides["Album Slideshow<br/>+ picture script"]
        Canvas["BLOOMIN8 integration"]
        ESPH["ESPHome"]
    end
    Mic["ReSpeaker Lite USB<br/>mic array"] -- USB --> Hub
    Mic -- "3.5 mm aux" --> Spk["Powered speaker"]
    Phone["Phone, tablet or computer"] -- "browser / HA app" --> HA
    Canvas -- "Bluetooth wake, then<br/>a batch of pictures (Wi-Fi)" --> Frame["BLOOMIN8 13.3&quot; frame<br/>battery, sleeps,<br/>holds a gallery"]
    Photos["Google Photos albums<br/>shared by link"] -- internet --> Slides
    Slides -- "a batch of pictures, edited" --> Canvas
    ESPH -- Wi-Fi --> IR["AtomS3 Lite<br/>IR blaster"]
    IR -. infrared .-> Lights["Lights"]
    Sat["Later: second-room satellite<br/>(hardware still open)"] -. Wi-Fi .-> Voice
```

## Components

| Component | Role | Hardware | Software | Status |
| --- | --- | --- | --- | --- |
| Hub | Runs the smart home, recognises speech, refills the frame's gallery | Raspberry Pi 5 (8 GB), Active Cooler, case, 64 GB high-endurance microSD, official 27 W supply | Home Assistant OS | Bought |
| Hub audio | Hears commands and plays spoken replies | ReSpeaker Lite USB 2-mic array (no XIAO), plugged into the Pi; your powered speaker on its 3.5 mm jack | Assist Satellite app on the hub | ReSpeaker ordered; need aux cable and USB-A to USB-C data cable |
| Frame | Holds a gallery of pictures and changes the picture itself | BLOOMIN8 E-Ink Canvas 13.3" (1st Gen), 1200 x 1600 six-color e-ink, 10,000 mAh battery, 32 GB of storage, 2.4 GHz Wi-Fi, Bluetooth | Stock firmware, playing a gallery slideshow | Bought |
| Lights | Turns the remote-controlled lights on and off | M5Stack AtomS3 Lite (C124), ESP32-S3 with a built-in IR LED, on USB power near the lights | ESPHome, plus Home Assistant's LED Infrared integration if the remote matches one of its layouts | Ordered |
| Control | Pick pictures, change settings, get the frame's picture on the phone, share a picture to the frame | Any phone, tablet or computer | Browser or the Home Assistant app. For sharing a picture to the frame: HTTP Shortcuts on an Android phone, or Shortcuts on an iPhone | Ready |
| Remote access (optional) | Opens Home Assistant from outside the home, on your own devices only | None | Tailscale app on the hub, Tailscale on the phone | Nothing to buy |
| Satellite (later) | Voice in a second room | Plan so far: ReSpeaker Lite with XIAO ESP32S3, case, 5 V 2 A supply, aux cable to a speaker. The choice is still open: see [step 6](steps/6-satellite.md) | ESPHome | Not bought |

## Decisions

- **Frame:** BLOOMIN8 13.3" keeps its stock firmware. Battery life comes first, so the frame keeps a gallery of pictures on itself and plays it as a slideshow on its own timer, with no check-ins. The hub reaches it through BLOOMIN8's own Home Assistant integration: a Bluetooth wake, then requests over Wi-Fi, then sleep. Scheduled pull was dropped: see below. This rests on frame behaviour the vendor doesn't document, so [step 3](steps/3-frame.md) starts with a test.
- **Pictures:** a requirement from the owner: adding a picture to a Google Photos album puts it in the frame's rotation, with no copying by hand. Google's Library API can no longer read albums, so the hub reads the album another way: through its shared link, with the community Album Slideshow integration. Google's Ambient API is the fallback. Pictures copied from a computer are only for the first test.
- **Slideshow:** the frame runs it, and the hub keeps it supplied. A refill script takes a batch of pictures from the album (30 to start), has this repo's [`prepare_frame_picture.py`](../scripts/README.md) fit each one to the frame while the frame is asleep, then wakes the frame once, uploads them into its gallery, starts the gallery slideshow and puts the frame to sleep. Two number helpers hold the settings: how many times a day the picture changes (2 to start) and how many pictures the gallery holds. The refill runs when the gallery has been shown once through, about every 15 days at those values. "Penguin Frog, next picture" wakes the frame and moves it to the next picture it already holds. Only the refill and the things you ask for may wake the frame: next or previous picture, a test of the color settings, a new change rate, a picture from your phone. Left for later: switching albums by voice. Dropped: the pause when nobody is home, since there are no check-ins left to pause. See [step 3](steps/3-frame.md).
- **Phone and frame:** the frame's picture goes to the phone as a notification from the Home Assistant app, by voice or from the dashboard. The hub sends its own copy of the picture it works out the frame is showing, so the frame stays asleep. A picture goes the other way through the phone's share sheet: a shortcut uploads it to a folder on the hub (HTTP Shortcuts on Android, which is community software), the built-in Folder Watcher notices it, and a script wakes the frame once, puts the picture in the gallery slot after the one showing, shows it and puts the frame to sleep. The album slideshow carries on from it, and the next refill replaces it. The Home Assistant app's own share target was not used, because it only carries text and links. Home Assistant only lets admin users upload, so the shortcut holds an admin's long-lived token. See [step 3](steps/3-frame.md), sections 14 and 15.
- **Picture editing:** on the hub, by the script. It resizes, and can adjust saturation, contrast and gamma. Those are three number helpers that start neutral, because the frame may do the color work itself: it dithers every picture and reports its own gamma and saturation. The hub keeps each picture's original, so a new setting can be tested on the picture the frame is showing. Step 3, section 12 has the test.
- **Hub:** Raspberry Pi 5 (8 GB), headless, on Wi-Fi after first-time setup over Ethernet. It's named `penguinfrog`, so its address is `http://penguinfrog.local`. There is no port to add or change: Home Assistant OS has served on port 80 by default since 2026.8. The 8 GB model leaves room to run a second speech engine next to Speech-to-Phrase.
- **Hub audio:** a ReSpeaker Lite **USB version** plugged into the Pi, with the existing powered speaker on its 3.5 mm jack by aux cable. Because the board drives the speaker, its echo cancellation can hear the replies. Not Bluetooth: Home Assistant OS doesn't support Bluetooth audio. The USB version ships with USB firmware and needs no soldering.
- **Speech:** Speech-to-Phrase first, because it answers known commands in a fraction of a second and ignores everything else. An open-ended engine comes later for free-form speech, such as shopping list items and timer names. That engine is the Whisper app, whose default for English is no longer Whisper: it is Fluid Speech Pro, a Parakeet-based model that the app's docs put at about 0.35 s per command on a Pi 5. If that holds on this hub, it may be fast enough to use by itself. So [step 5](steps/5-whisper.md) measures first, then picks, in order of preference: one engine, two wake words (one per engine), or the community fallback gateway. Piper speaks the replies.
- **Wake words (optional):** "Mr Bones" and "Penguin Frog", in the satellite app's two slots, which replaces "Okay Nabu". No ready-made model was found for either, so each is trained on a Mac with the community WakeWord Trainer. They are microWakeWord models, because that kind also works in Ava and on ESPHome satellites. Home Assistant's own training notebook is reported broken. See [your own wake words](steps/optional-wake-words.md).
- **Lights:** the AtomS3 Lite sends the lights' IR codes. It runs ESPHome, so Home Assistant sees it natively. It only sends codes (it can't learn them). M5Stack gives no range for its single small IR LED, so it goes close to the lights with a clear line of sight, and the range is tested in place. Home Assistant's LED Infrared integration (new in 2026.8) turns the common 10 to 44-key LED remotes into a light with no codes to find, so [step 4](steps/4-lights.md) tries that first. If the remote doesn't match, the fallback is one ESPHome button per code under a template light. USB only powers it: Home Assistant talks to it over Wi-Fi, so it can sit on any charger near the lights. To capture codes the remote won't give up online, an M5Stack Unit IR (U002, $3.95 at Electromaker) plugs into its Grove port for the one-off capture.
- **More lights:** each spot or room with IR lights gets its own AtomS3 Lite on Wi-Fi and a USB charger, because IR needs line of sight. Where a remote's codes have to be captured, one Unit IR is moved between boards.
- **Satellite (later):** a ReSpeaker Lite **with the XIAO ESP32S3**. The XIAO adds the Wi-Fi and runs ESPHome, so the board can work away from the Pi. The USB version can't do this on its own. Either way, the board needs the I2S firmware (the 48 kHz build) for this role. Nothing is bought yet, and Home Assistant Voice Preview Edition does the same job with no firmware flashing or soldering, so [step 6](steps/6-satellite.md) compares them before anything is ordered. A Rabbit R1 flashed to plain Android can fill the same role with no new hardware; see [uses for the Rabbit R1](steps/optional-rabbit-r1.md).
- **Communication:** local Wi-Fi only for voice, the lights and the frame, plus Bluetooth from the hub to wake the frame. The frame is asleep nearly all the time and can't be reached over Wi-Fi then.
- **Remote access (optional):** Tailscale, with the community Tailscale app on the hub and Tailscale on the phone. Away from home the address is `https://<hub tailnet name>`, shared with Tailscale Serve so only devices in your own tailnet can open it. The router needs no open port, and the free Personal plan covers it. Tailscale's servers handle sign-in and exchange public keys; the traffic is encrypted end to end. At home the hub is still `http://penguinfrog.local`. See [remote access with Tailscale](steps/optional-remote-access.md).

## How it works

### Changing the picture

```mermaid
sequenceDiagram
    participant You
    participant Hub as Hub (Home Assistant)
    participant Frame as BLOOMIN8 frame
    You->>Hub: Add a picture to the Google Photos album
    Note over Hub: Refill, about every 15 days:<br/>takes a batch from the album and edits it.<br/>The frame is still asleep.
    Hub->>Frame: Bluetooth wake
    Hub->>Frame: Uploads the batch, starts the gallery slideshow, says sleep
    Note over Frame: Twice a day, with no hub: wakes itself,<br/>shows the next picture (10 to 30 s), sleeps
    You->>Hub: "Penguin Frog, next picture"
    Hub->>Frame: Bluetooth wake, show next, sleep
    You->>Hub: Share a picture from your phone
    Hub->>Frame: Bluetooth wake, upload it, show it, sleep
    You->>Hub: "Penguin Frog, send me the frame picture"
    Hub->>You: Its own copy of the picture, as a phone notification. No wake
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
| Hub | [BLOOMIN8 integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) (the vendor's, version 1.7.0; custom, installed through the Marketplace, formerly HACS) | Wakes the frame over Bluetooth, tells it to show the next picture or to sleep, and reports the battery whenever the frame is read |
| Hub | [Album Slideshow integration](https://github.com/eyalgal/album_slideshow) (community, installed through the Marketplace) | Reads the link-shared Google Photos album and hands the refill one picture at a time, as a camera entity. Holds the order and filter settings |
| Hub | [`prepare_frame_picture.py`](../scripts/README.md) (this repo) | Fits each picture to the frame, adjusts its color if asked, and saves a baseline JPEG |
| Hub | [Folder Watcher](https://www.home-assistant.io/integrations/folder_watcher/) (built into Home Assistant) | Notices a picture uploaded from a phone, so a script can put it on the frame |
| Phone | The Home Assistant app, and [HTTP Shortcuts](https://http-shortcuts.rmy.ch/) on Android (community; free and open source) | The app shows the frame's picture as a notification. The shortcut sends a picture from the share sheet to the hub |
| Hub | [ESPHome Device Builder](https://esphome.io/) | Builds and updates firmware for the AtomS3 Lite and, later, the satellite |
| Hub | [Tailscale app](https://github.com/hassio-addons/app-tailscale) (community; optional) | Puts the hub on your tailnet and serves Home Assistant over HTTPS to your own devices |
| Frame | BLOOMIN8 stock firmware | Keeps the gallery, plays it as a slideshow on its own timer, and answers the hub while awake |
| Hub | [LED Infrared](https://www.home-assistant.io/integrations/led_infrared/) (if the remote matches) | Makes a light from a common LED remote layout and sends its commands through the AtomS3 Lite |
| Lights | ESPHome on the AtomS3 Lite | Sends IR codes when Home Assistant asks |
| Rabbit R1 (optional) | [Launcher fork](https://github.com/rlucas92/rabbit-r1-launcher/tree/penguin-frog) with the Penguin Frog and Rooms pages (community launcher, one author; its own repository) | Push-to-talk: sends speech to the hub's Assist pipeline while the side button is held, and plays the reply. Rooms: a page for each area, with a tile to turn each light and switch on and off |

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
- **Scheduled pull, with the community BLOOMIN8 Pull integration:** the first frame design. The frame woke on a schedule, asked the hub for one picture, and slept. It is documented by the vendor, but it hands over one picture per check-in, so every change costs a Wi-Fi exchange, the frame can't keep a stock of pictures, and "next picture" would wait for the next wake. It is the fallback if the frame won't play a gallery by itself. The earlier version of step 3 in this repo's history has its steps.
- **The vendor's cloud (remote push):** the frame wakes every 10 minutes to 6 hours to ask BLOOMIN8's cloud for one picture. It needs the cloud, and it is a check-in on a schedule.
- **The BLOOMIN8 app as the slideshow runner:** it sends pictures you select from Google Photos, and has playlists, schedules and a Night Mode. It can't be driven by voice or presence, its editing is per picture by hand, and the vendor doesn't say whether it keeps syncing an album or what happens to earlier pictures on the frame. Still handy for a one-off picture.
- **eink-optimize on the hub:** the BLOOMIN8 Pull author's picture service needs Docker or systemd, which Home Assistant OS doesn't give you. Its settings for this frame are kept as a starting point.
- **Google's Library API, and Home Assistant's Google Photos integration, as the way to read the album:** since 31 Mar 2025 the Library API only returns pictures an app uploaded itself (Google's [update notice](https://developers.google.com/photos/support/updates)), and the Home Assistant integration only uploads. Google Photos is still the picture source, by another route (see Pictures under Decisions).
- **Home Assistant Link for remote access** (formerly Home Assistant Cloud): it works and is the option Home Assistant recommends, but it is a subscription ($6.50 a month on 18 Dec 2026), which the owner doesn't want.
- **NordVPN for remote access:** the owner already pays for it. The regular service protects outgoing traffic and gives no way in to a device at home. Its Meshnet feature links devices the way Tailscale does, but NordVPN has no app for Home Assistant OS, so it would need a computer left on at home to route to the hub.
- **The WireGuard app, a reverse proxy, or port forwarding for remote access:** each needs an open router port or puts Home Assistant on the public internet.
- **Google's Picker API for the album:** you choose the pictures by hand in a Google screen each time, so adding to the album would not be enough.

## Open questions

- [ ] **Remote type:** confirm the lights' remote is IR, not 433 MHz radio (phone camera test, step 4).
- [ ] **Remote layout:** does the lights' remote match one of the LED Infrared layouts (10, 13, 21, 24, 40 or 44 keys)? If not, capture its codes with an M5Stack Unit IR (U002) plugged into the AtomS3 Lite (step 4).
- [ ] **IR on the AtomS3 Lite:** M5Stack gives no range for its IR LED, and ESPHome's infrared component is marked experimental and untried on this board. Test both from where the board will live (step 4).
- [ ] **How the hub reads the Google Photos album:** two routes, neither tried. Route 1 is the one step 3 is written for. (1) Share the album by link and read it with the community [Album Slideshow](https://github.com/eyalgal/album_slideshow) integration, which turns it into a camera entity; the refill saves one picture after another from it. It needs no Google sign-in, but anyone with the link can see the album, and it relies on Google web pages that are not a documented API, so it can break. (2) Google's [Ambient API](https://developers.google.com/photos/ambient/guides/get-started), the official route for photo frames: you sign in once, choose the album in the Google Photos app, and a script on the hub lists and downloads the pictures at the size you ask for. No Home Assistant integration for it was found, so it means writing that script in this repo, and it is not confirmed that a personal, unverified Google Cloud project can keep using it. Try route 1 first (step 3).
- [ ] **From album picture to frame picture:** still to test with one refill: the snapshot's pixel size (expected 1440 x 1920), and that 30 seconds is long enough for Album Slideshow to load each next picture, so the batch has no repeats (step 3, section 8).
- [ ] **Picture size and orientation:** BLOOMIN8 lists the panel as 1200 x 1600, the frame's device info reports that size, and the vendor's integration sends 1200 x 1600 for a portrait frame (read from its code). Its pull API document says to store every picture at that size in portrait pixels, rotating a landscape one. Test with the three pictures in step 3, section 3 before filling the gallery.
- [ ] **Picture editing:** the script resizes and saves a baseline JPEG. Open: whether the hub should adjust color too. The frame dithers every picture and reports its own gamma and saturation. Not known: whether those apply to an uploaded picture. Look at the test pictures in step 3, section 3, then see section 12.
- [ ] **The frame's upload reply:** the vendor's page says `"status": 100` "indicates success". On 20 Dec 2026 one upload over an existing file name answered `"status": 0` with HTTP 200, and the next, 45 seconds later, answered `"status": 100`. Later that day all 30 uploads of a refill answered 0, over existing names and into an empty gallery alike, and the files were stored: `001.jpg` read back from the frame matched the hub's copy byte for byte. So 0 is not a failure. What sets 100 apart? The refill only checks the HTTP code.
- [ ] **Pictures from the phone:** the hub's side works. On 20 Dec 2026 a picture uploaded from a computer was on the frame 57 seconds later, and the frame stayed on the album. On 21 Dec 2026 a photo shared from the owner's Pixel with the HTTP Shortcuts shortcut was on the frame about 12 seconds later, sent under the photo's own file name. Still open: whether the app needs Android 17's local network permission, whether the phone finds `penguinfrog.local` from it, the upload from the Home Assistant app's media browser, and the iPhone steps, which were written from Apple's guide and not run (step 3, sections 14 and 15).
- [ ] **The script and `curl` on the hub:** the script was run on a computer only. Confirm `python3` in Home Assistant's container can load Pillow from a shell command, that its `curl` is 7.71 or newer, and that a failed shell command shows only as a `returncode` (step 3, section 7).
- [x] **The frame's own slideshow:** a gallery slideshow does move on by itself while the frame sleeps. Tested on the owner's frame (firmware 1.8.46) on 19 Dec 2026 with step 3, section 3: with a 10 minute interval and `sleep_duration` at 3 days, the frame woke after 10 minutes, so the slideshow's interval decides the wake. It joined Wi-Fi at that change, and went on to the second picture afterwards.
- [ ] **The frame's own picture changes:** the frame stayed on Wi-Fi for about 40 seconds at one change timed with `ping` on 19 Dec 2026, with the max idle time at 2 minutes. Is that the same every time? It plays in file-name order as far as seen: `004.jpg` followed `003.jpg` at the frame's own change on 20 Dec 2026, and "show next" went 001, 002, 003. What does it do after the last picture?
- [x] **Bluetooth wake from the hub:** the Pi 5's own Bluetooth reaches the frame. Tested on 19 Dec 2026 (step 3, section 5): the frame answered 8 seconds after the **Wake (Bluetooth)** press, from sleep. The earlier failures ("not found in HA Bluetooth cache or not connectable") came from the Bluetooth address being saved without colons. The integration takes it in any form but only finds the frame when it is in capitals with colons. The same mistake made Home Assistant offer the frame as a new device at each wake.
- [ ] **Bluetooth wake over time:** two wakes in a row worked. How often does it work over weeks, and from where the frame hangs? The refill on a schedule and "next picture" both need it.
- [ ] **Battery cost:** the vendor gives only "1-3 years on a daily refresh basis". What do a picture change, a refill and a "next picture" each cost, and does the frame report 100% whenever it's on the charger? See [Frame battery](frame-battery.md).
- [ ] **Changing the slideshow while it plays:** does sending `/show` again redraw the screen or start the gallery from its first picture, and does "show next" move the time of the frame's own next change? (step 3, sections 3, 9 and 10)
- [ ] **A picture sent from the BLOOMIN8 app:** it goes in the frame's `default` gallery and takes the frame off the album. On 20 Dec 2026, "show next" and a `/show` that named no picture each moved the frame one picture along in `default`, while it reported `gallery: album`. A `/show` naming `/gallerys/album/001.jpg` brought it back. The refill now ends by naming `001.jpg`. The **Back to the album** button does the same in one wake: on 21 Dec 2026 it brought the frame back to `004.jpg`. Does the frame return to the album by itself at its next change? (step 3, sections 8, 10 and 13)
- [ ] **The frame's button:** does it wake the frame? The product page lists only a "Sleep button".
- [ ] **"What time is it":** confirm it is switched on in Speech-to-Phrase's web interface; add a custom sentence if not.
- [ ] **Open-ended engine speed:** how long the Whisper app's default English model takes on this Pi 5 (its docs say about 0.35 s per command), and how well it hears commands. If it is fast and accurate enough, is Speech-to-Phrase still needed? (step 5)
- [ ] **Fallback gateway:** only needed if both engines are kept and two wake words isn't good enough. It is a new community app with one maintainer; confirm it works with the current Home Assistant release before relying on it.
- [ ] **Training the wake words:** how long a run takes on the Mac and how much disk space it needs. The trainer gives neither ([your own wake words](steps/optional-wake-words.md)).
- [ ] **Wake words in the room:** how often "Mr Bones" and "Penguin Frog" are missed, and how often they wake by mistake. "Mr Bones" is the bigger risk, because "mister" is an ordinary word.
- [ ] **Satellite hardware:** Rabbit R1, Home Assistant Voice Preview Edition, or the ReSpeaker Lite with XIAO build (step 6). Nothing is bought yet.
- [ ] **Rabbit R1 as a satellite:** the R1 was flashed to CipherOS 7.0 (Android 16) on 19 Dec 2026. It works as a push-to-talk voice remote, with the side button, through a [launcher fork](https://github.com/rlucas92/rabbit-r1-launcher/tree/penguin-frog). Its room pages turn lights and switches on and off, and set a light's brightness, warmth and colour. Still to test: Ava on it, for a wake word, and how well its mic hears across a room.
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
- [BLOOMIN8 device API reference](https://bloomin8.readme.io/reference/get_deviceinfo.md) · [BLOOMIN8 Home Assistant integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) · [Frame battery: findings and tests](frame-battery.md)
- [ReSpeaker Lite getting started (Seeed wiki)](https://wiki.seeedstudio.com/reSpeaker_usb_v3/)
- [M5Stack AtomS3 Lite docs](https://docs.m5stack.com/en/core/AtomS3-Lite)
- [Home Assistant: fully local voice assistant](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/)
- [Home Assistant: infrared](https://www.home-assistant.io/integrations/infrared/) and [LED Infrared](https://www.home-assistant.io/integrations/led_infrared/)
- [HACS is now the Marketplace](https://www.hacs.xyz/)
- [BLOOMIN8 schedule pull API](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component/blob/main/docs/Schedule_Pull_API.md) · [BLOOMIN8 Pull](https://github.com/fwmone/bloomin8_pull) (the dropped pull design)
- [Home Assistant: remote access](https://www.home-assistant.io/docs/configuration/remote/) · [Tailscale app](https://github.com/hassio-addons/app-tailscale) (community)
- [Speech-to-Phrase announcement and limits](https://www.home-assistant.io/blog/2025/02/13/voice-chapter-9-speech-to-phrase/)
