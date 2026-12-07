# E-ink frame and voice hub: design summary

As of 2026-11-28. Full design: [design.md](design.md). Parts list: [../parts/parts-list.csv](../parts/parts-list.csv).

## Decisions

- **Frame:** BLOOMIN8 E-Ink Canvas 13.3" (1st Gen), purchased. 1200 x 1600 six-color e-ink, 10,000 mAh battery, 2.4 GHz Wi-Fi, 19.5 mm deep. Keeps its stock firmware and uses scheduled pull mode.
- **Hub:** Raspberry Pi 5 (8 GB), headless, on Wi-Fi in normal use (Ethernet for first-time setup only), with a USB speakerphone. Not yet bought.
- **Hub software:** Home Assistant OS (standard install). Voice through the Assist Satellite app on the hub. Speech-to-Phrase first, Whisper as fallback through a community gateway, Piper for spoken replies. The community BLOOMIN8 Pull integration answers the frame's check-ins.
- **Control:** any phone, tablet or computer through a browser or the Home Assistant app, plus voice at the hub.
- **Communication:** local Wi-Fi only. The frame initiates: it wakes on a schedule, asks the hub what to show, downloads the picture, and sleeps until the next wake time the hub gives it. Polling interval is set from the hub.

## Earlier options that were dropped

- Building the frame from a Pimoroni Inky Impression 13.3" with a Pi Zero 2 W and a Witty Pi power board (thickness and a known display/power-board conflict).
- Mounting the Pi 5 behind the display (needed a shadow-box frame about 35-40 mm deep).
- Bigme F13 (closed software, no known custom firmware).

## Open questions

- Sync button: parked. Unconfirmed whether the frame's button triggers an immediate check-in.
- Picture source: local folder or Google Photos albums.
- Picture format the frame expects from the hub.
- Whether both speech engines run comfortably on the 8 GB Pi 5.
- Whether the community fallback gateway works with the current Home Assistant release (alternative: two wake words).

## Build order

1. Home Assistant OS in a virtual machine now.
2. Define how the hub stores the current picture and wake schedule.
3. BLOOMIN8 Pull integration; point the frame at the hub.
4. Speech-to-Phrase, Piper and custom sentences; test by typing.
5. On the Pi 5: install over Ethernet, restore the VM backup, switch to Wi-Fi.
6. Speakerphone, Assist Satellite app and wake word.
7. Whisper and the fallback gateway.
8. Later: smart lights and other devices.
