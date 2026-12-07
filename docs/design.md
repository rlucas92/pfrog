# E-ink frame and voice hub: design

Nov 28, 2026 · @RJ

A headless Raspberry Pi 5 hub takes voice and browser commands, and a battery-powered Bloomin8 e-ink frame collects its pictures from the hub over home Wi-Fi.

## At a glance

_(System overview diagram not exported.)_

Your devices send commands to the hub, and the frame wakes on a schedule to ask the hub for its picture.

## Components

The system has three parts: a hub that is always on, a frame that sleeps, and whatever screen you use to control them.

| Component | Role | Hardware | Software |
| --- | --- | --- | --- |
| Hub | Runs the smart-home software, listens for voice commands, and holds the current picture and settings for the frame | Raspberry Pi 5 (8 GB), headless, on Wi-Fi, with a USB speakerphone | Home Assistant with its voice assistant and local speech engines |
| Frame | Shows the picture. Wakes on a schedule, asks the hub what to show, then sleeps | BLOOMIN8 E-Ink Canvas 13.3" (1st Gen), battery powered | Bloomin8's stock firmware in scheduled pull mode |
| Control screens | Where you pick pictures and change settings | Any phone, tablet or computer on the home network | A web browser or the Home Assistant app |

## How it works

The frame always starts the conversation, because it is asleep most of the time and the hub cannot reach it. Everything stays on the home network, with no cloud service involved.

### Changing the picture

1. You pick a picture in the browser or app, or say a voice command at the hub.
2. The hub records it as the current picture. Nothing reaches the frame yet.
3. At its next scheduled wake-up, the frame joins Wi-Fi and asks the hub what to show.
4. The hub replies with the picture and the time of the next wake-up, so the polling interval is set from the hub.
5. The frame downloads the picture, refreshes the display (about 20 seconds), and goes back to sleep.

### Speaking a command

1. The speakerphone on the hub hears the wake word.
2. Speech-to-Phrase tries to match the command against the phrases it knows, which takes a fraction of a second.
3. If nothing matches, the same recording goes to Whisper, which handles free-form speech but takes a few seconds.
4. Home Assistant carries out the command and answers through the speaker.

## Hardware

The frame is bought; everything for the hub is still to buy. Prices and sources are in the [parts list](../parts/parts-list.csv), which totals about $703.

| Device | Part | Why |
| --- | --- | --- |
| Frame | [BLOOMIN8 E-Ink Canvas 13.3" (1st Gen)](https://www.bloomin8.com/product/einkcanvas133) | One finished unit: 1200 × 1600 six-color e-ink, 10,000 mAh battery, 2.4 GHz Wi-Fi, 19.5 mm deep |
| Hub | Raspberry Pi 5, 8 GB | Enough memory to run both speech engines side by side |
| Hub | Official 27 W power supply, Active Cooler and case | The hub runs all the time |
| Hub | microSD card, 64 GB, high endurance | Storage for Home Assistant |
| Hub | USB speakerphone (Anker PowerConf S330 or similar) | Microphone and speaker for voice |
| Hub | Ethernet cable | First-time setup only; the hub runs on Wi-Fi afterward |

## Software

Almost all the software runs on the hub; the frame keeps its stock firmware and needs no code of its own.

| Where | Software | What it does |
| --- | --- | --- |
| Hub | [Home Assistant OS](https://www.home-assistant.io/installation/raspberrypi) | The standard all-in-one install. Provides the web interface, the phone app connection and device integrations |
| Hub | [Assist Satellite app](https://github.com/OHF-Voice/linux-voice-assistant) | Turns the hub's speakerphone into the voice assistant's microphone and speaker |
| Hub | [Speech-to-Phrase](https://github.com/OHF-Voice/speech-to-phrase) | First-pass speech recognition for known commands, including your own sentences with fixed lists such as album names |
| Hub | [Whisper](https://www.home-assistant.io/docs/assist/voice_remote_local_assistant/) | Fallback speech recognition for free-form commands such as reminders |
| Hub | [Speech fallback gateway](https://github.com/seb5594/Home-Assistant-Assist-AI-Router-App/pull/17) (community) | Sends each command to Speech-to-Phrase first and to Whisper only when nothing matches |
| Hub | [Piper](https://www.home-assistant.io/docs/assist/voice_remote_local_assistant/) | Generates the spoken replies |
| Hub | [BLOOMIN8 Pull integration](https://github.com/fwmone/bloomin8_pull) (community) | Answers the frame's check-ins with the current picture and the next wake time, and reports the frame's battery |
| Frame | [Bloomin8 stock firmware](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) | Scheduled pull: wake, ask the hub, display, sleep |

## Build steps

Software work can start now in a virtual machine and move to the Pi 5 when it arrives.

1. Set up Home Assistant OS in a virtual machine on your computer.
2. Define how the hub stores the current picture and the frame's wake schedule.
3. Install the BLOOMIN8 Pull integration, then point the frame at the hub once the frame arrives.
4. Add Speech-to-Phrase and Piper, write your custom voice sentences, and test them by typing commands.
5. When the Pi 5 arrives, install Home Assistant OS over Ethernet, restore the backup from the virtual machine, then switch the hub to Wi-Fi.
6. Plug in the speakerphone, set up the Assist Satellite app and wake word, and test voice in the room.
7. Add Whisper and the fallback gateway.
8. Later, add smart lights and other devices as Home Assistant integrations.

## Open questions

None of these block the first build.

- [ ] Sync button: parked for now. It is unconfirmed whether the frame's button triggers an immediate check-in.
- [ ] Picture source: decide where the hub gets photos from, such as a local folder or Google Photos albums.
- [ ] Picture format: confirm the size and file type the frame expects from the hub.
- [ ] Memory: confirm both speech engines run comfortably together on the 8 GB Pi 5.
- [ ] Fallback gateway: it is community software, so confirm it works with the current Home Assistant release. The alternative is two wake words, one per speech engine.

## References

- [Parts list](../parts/parts-list.csv)
- [BLOOMIN8 E-Ink Canvas 13.3" 1st Gen product page](https://www.bloomin8.com/product/einkcanvas133)
- [BLOOMIN8 Home Assistant integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component)
- [BLOOMIN8 Pull integration](https://github.com/fwmone/bloomin8_pull)
- [Home Assistant on Raspberry Pi: install guide](https://www.home-assistant.io/installation/raspberrypi)
- [Home Assistant: fully local voice assistant](https://www.home-assistant.io/docs/assist/voice_remote_local_assistant/)
- [Speech-to-Phrase announcement and limits](https://www.home-assistant.io/blog/2025/02/13/voice-chapter-9-speech-to-phrase/)
