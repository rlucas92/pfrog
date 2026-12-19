# Step 2: Add voice at the hub

[Back to the guide](../guide.md) · Previous: [Step 1](1-hub.md) · Next: [Step 3: Frame](3-frame.md)

**Goal:** say "Okay Nabu, what time is it?" near the hub and hear the answer from your speaker.

This step has two halves. The software half (2a) needs only the hub, so you can do it now. The hardware half (2b) waits for the ReSpeaker Lite.

**Checked:** against the Home Assistant docs, the OHF-Voice apps repository (Assist Satellite 2.2.2, Speech-to-Phrase 2.2.0) and the Seeed wiki on 18 Dec 2026. One thing was seen on the real hub, ReSpeaker Lite (USB firmware 2.0.5) and speaker that day: the cable problem under [Troubleshooting](#troubleshooting). The rest of the page has not been checked on the hardware.

## Concepts

The ideas this step relies on. Read the linked section when a step doesn't make sense.

| Concept | What it means here | Read more |
| --- | --- | --- |
| Assist pipeline | The chain a spoken command goes through: wake word, speech-to-text, intent, text-to-speech. Home Assistant calls each saved chain an assistant | [Voice pipeline, stage by stage](../home-assistant-quickstart.md#the-voice-pipeline-stage-by-stage) |
| Wake word | The phrase that starts listening. In this step the satellite app listens for it on the hub itself, so no audio streams until it hears it | [Wake word](../home-assistant-quickstart.md#wake-word) · [About wake words](https://www.home-assistant.io/voice_control/about_wake_word/) |
| Speech-to-text, closed or open-ended | Speech-to-Phrase only returns phrases it knows, which is fast. An open-ended engine tries to transcribe anything (step 5) | [Speech-to-Phrase announcement](https://www.home-assistant.io/blog/2025/02/13/voice-chapter-9-speech-to-phrase/) |
| Intents and sentences | Home Assistant matches the text against sentences like "what time is it" to find what to do | [Built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/) · [Adding a command](../home-assistant-quickstart.md#adding-a-command) |
| Wyoming | The protocol Home Assistant uses to talk to speech-to-text and text-to-speech apps | [Wyoming integration](https://www.home-assistant.io/integrations/wyoming/) |
| Satellite | A device with a mic and speaker that sends commands to Home Assistant. Here it is an app on the hub that looks like an ESPHome device | [Assist Satellite](https://www.home-assistant.io/integrations/assist_satellite/) |
| Echo cancellation | The ReSpeaker board removes what its own speaker plays from what its mics hear, so the reply doesn't trigger the wake word | [Acoustic echo cancellation (Linux Voice Assistant docs)](https://github.com/OHF-Voice/linux-voice-assistant/blob/main/docs/features.md) |

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| ReSpeaker Lite, **USB version** (no XIAO) | Two mics with on-board noise suppression and echo cancellation. Ships with USB firmware, so it works as a plain USB sound card. Latest USB firmware in the repository: 2.0.7 | [Seeed wiki](https://wiki.seeedstudio.com/reSpeaker_usb_v3/) (describes the XIAO route, not USB into a Pi) · [Firmware (GitHub)](https://github.com/respeaker/ReSpeaker_Lite/tree/master/xmos_firmwares) · [Linux Voice Assistant README](https://github.com/OHF-Voice/linux-voice-assistant) (recommends it with a Pi 3 or newer) |
| USB-A to USB-C data cable | Connects the board to the Pi. Must carry data at USB high speed (480 Mbit/s), not just charge. A slower data cable makes the board show up but stay silent: see [Troubleshooting](#troubleshooting) | |
| 3.5 mm aux cable | From the board's headphone jack to the speaker's aux input | |
| Your powered speaker | Plugged in by aux, not Bluetooth: Home Assistant OS can't play Bluetooth audio | |

## How it fits together

```mermaid
flowchart LR
    You(("You")) -- speech --> RS["ReSpeaker Lite USB<br/>2 mics + echo cancelling"]
    RS -- "USB: mic audio in,<br/>reply audio out" --> Pi["Pi 5<br/>Assist Satellite app"]
    RS -- "3.5 mm aux" --> Spk["Powered speaker"]
    Pi --> Pipe["Assist pipeline:<br/>wake word, Speech-to-Phrase,<br/>intent, Piper"]
```

The speaker is driven by the ReSpeaker rather than the Pi, so the board knows what is playing and can cancel it out of what the mics hear.

## Choices and alternatives

| Decision | Picked | Alternatives | Why |
| --- | --- | --- | --- |
| Satellite software on the hub | **Assist Satellite** app (Linux Voice Assistant) | wyoming-satellite: archived, "no longer maintained", replaced by Linux Voice Assistant. Assist Microphone app: marked deprecated, points to Assist Satellite | A clear pick: the other two are retired. It is still experimental ("An experimental voice satellite software" in its README) and releases often, so read its documentation for current settings |
| Hub voice hardware | ReSpeaker Lite USB plus the app, as ordered | **Home Assistant Voice Preview Edition**: $69 / 59 EUR recommended price, ESP32-S3 with on-device wake word, XMOS echo cancellation, built-in speaker plus a 3.5 mm jack, mute switch, runs ESPHome out of the box | The ReSpeaker is already ordered and keeps the hub a single box. Pros of Voice PE: no repository or USB setup, supported hardware, can sit in any room on Wi-Fi. Cons: another device and another cost. Make it the fallback if the experimental app disappoints |
| Speech-to-text now | **Speech-to-Phrase** | An open-ended engine, added in [step 5](5-whisper.md) | Fast for known commands. Open-ended speech is a later, separate decision |
| Which Speech-to-Phrase app | The **OHF Apps** one (version 2.x) | The Home Assistant core store one (version 1.4.5) | Development moved to OHF-Voice/apps. It has a web interface for custom sentences, and this step adds that repository anyway. The core store app is the conservative choice: older engine (Kaldi), no web interface (custom sentences go in `/share/speech-to-phrase/custom_sentences/<language>/sentences.yaml`). Install only one |
| Text-to-speech | **Piper**, `piper` backend | Piper's `omnivoice` backend | The Piper app says OmniVoice is experimental and "really needs a desktop or server CPU", so it is impractical on a Pi |
| Wake word engine and word | **microWakeWord**, `okay_nabu` (the app's default) | `alexa`, `hey_jarvis`, `hey_mycroft`, `hey_home_assistant` and others bundled; openWakeWord versions of some | The default already works. Change it later in the **Wake Word** select on the satellite's device page |

## 2a. Software: speech engines, tested by typing

* [Piper example voices](https://rhasspy.github.io/piper-samples/#en_US-lessac-high)

1. Add the OHF apps repository: **Settings > Apps > Install app**, the menu button at the top right, **Repositories**, **Add**, and enter `https://github.com/OHF-Voice/apps`. You may need **Check for updates** in the same menu before the apps show.
2. Install **Speech-to-Phrase**. The store may list two apps with that name: one under **OHF Apps** (version 2.x, the one to pick) and one in the core store (version 1.4.5). Install only one of them. Start it and turn on **Start on boot**.
3. Install **Piper** from the core store, which speaks the replies. Start it and turn on **Start on boot**.
4. Home Assistant offers to add each one under **Settings > Devices & services** (Wyoming Protocol). Accept both.
5. Go to **Settings > Voice assistants**, open the **Assist** pipeline, and set speech-to-text to **Speech-to-Phrase** and text-to-speech to **Piper**. Pick a Piper voice you like.
6. Check there's a weather integration under **Settings > Devices & services** (the default is usually Met.no). Add one if not.
7. Open Assist from the top-right of the dashboard and type: `what time is it`, then `what's the weather`.
8. Take a backup.

Speech-to-Phrase only knows a fixed set of sentences: the built-in commands you enable in its web interface, your custom sentences, the names of your exposed devices and areas, and the sentence triggers in your automations. The built-in list includes "what time is it" and "what's the weather", but only about half the commands are on the first time. Open the app's web interface and check that the date and time command is enabled. To add a sentence of your own, see [Adding a command](../home-assistant-quickstart.md#adding-a-command). Not confirmed: which of these are on by default in version 2.x.

## 2b. Hardware: the ReSpeaker Lite and wake word

1. Connect the ReSpeaker Lite's USB-C port (next to the 3.5 mm jack; the USB version has only this one) to a USB port on the Pi.
2. Connect the aux cable from the board's 3.5 mm jack to your speaker, and set the speaker to its aux input at a moderate volume.
3. Install the **Assist Satellite** app from the OHF apps repository you added in 2a.
4. In the app's **Configuration** tab, set `audio_input_device` and `audio_output_device` to the ReSpeaker Lite. The app's **Documentation** tab says how. Leave `wake_word` as `okay_nabu`, then start the app.
5. Home Assistant should discover the satellite through the **ESPHome** integration. If it doesn't, add the **ESPHome** integration by hand: **Settings > Devices & services > Add integration > ESPHome**, host `127.0.0.1`, port `6053`. The app's documentation says `localhost` does not work yet.
6. Open the satellite's device page and assign it the Assist pipeline from 2a.
7. Say "Okay Nabu", wait for the response sound, then "what time is it".
8. Take a backup.

### Placement

Put the hub and mic where you'll talk to it, away from a TV and not boxed in. Seeed claims the ReSpeaker Lite captures far-field speech "up to 3 meters" even in noisy environments. That is the vendor's figure, not a test, so try it in your room. Background sound makes the wake word less reliable.

## Done when

- [ ] Typed "what time is it" and "what's the weather" get correct answers
- [ ] The satellite shows in Home Assistant under the ESPHome integration
- [ ] "Okay Nabu, what time is it?" is answered through the speaker from across the room
- [ ] The answer doesn't trigger the wake word again (echo cancellation working)

## Troubleshooting

| Problem | Try |
| --- | --- |
| Typed commands fail | Fix this first; it's the pipeline, not the mic. Check the pipeline's engines and that the entities are exposed to Assist |
| "what time is it" typed works but spoken doesn't | Open the Speech-to-Phrase web interface, check the command is on, and save so it re-trains |
| The app doesn't list the ReSpeaker | Check the cable carries data, not just power. Restart the app after plugging in |
| Wake word ignored | Check the app's log for audio. Move closer, lower background noise |
| No reply sound | Check the speaker is on its aux input, and the output device in the app's settings |
| The ReSpeaker is listed, but nothing plays, even from `assist_satellite.announce` | Change the USB cable. Seen on the owner's board: a cable that carried data only at full speed (12 Mbit/s) left the hub silent. On a Mac, the board showed up as a sound card with that cable, but playback never started. A high-speed cable fixed both. To test a cable, plug the board into a computer, pick it as the sound output and play something. If playback stalls, use another cable. On a Mac, `ioreg -p IOUSB -l -w0 \| grep -A40 "ReSpeaker Lite" \| grep '"Device Speed"'` prints `2` for high speed and `1` for full speed |
| Spoken answer arrives about 15 seconds late | The Linux Voice Assistant README lists a known Home Assistant bug (home-assistant/core#193459) that applies only if you installed the **Voice Support** app or integration. If you did not, ignore this |
| The board drops out after a while | Open reports in the [ReSpeaker Lite issues](https://github.com/respeaker/ReSpeaker_Lite/issues) (#8, #14) describe the mic freezing on a Pi Zero 2 W. One reporter fixed it by switching the Pi's USB driver with `dtoverlay=dwc2,dr_mode=host`. No report for a Pi 5 was found, so this is not known to apply here. Check you have the latest USB firmware, 2.0.7 |

## Ideas to try next

- **Timers:** "set a 10 minute timer" is built in, and the Assist Satellite app rings when it ends. [Built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/)
- **Announcements:** make the hub speak a message, for example when the frame's battery is low. [`assist_satellite.announce`](https://www.home-assistant.io/actions/assist_satellite.announce/)
- **Your own sentences:** a sentence trigger can pause the frame or run any automation, and Speech-to-Phrase picks the trigger up by itself. [Custom sentences](https://www.home-assistant.io/voice_control/custom_sentences/)
- **Ask a question by voice:** the satellite can ask and use the spoken answer. [Assist Satellite actions](https://www.home-assistant.io/integrations/assist_satellite/)
- **A second wake word:** the app has a second slot, set with `wake_word_2` or the **Wake Word** selects. [Assist Satellite app documentation](https://github.com/OHF-Voice/apps/blob/main/assist_satellite/DOCS.md)

## References

- [Home Assistant: fully local voice assistant](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/)
- [Home Assistant: installing and managing apps](https://www.home-assistant.io/common-tasks/os/apps/)
- [Home Assistant: built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/)
- [Speech-to-Phrase (OHF Apps, version 2.x)](https://github.com/OHF-Voice/apps/tree/main/speech-to-phrase) · [its DOCS.md](https://github.com/OHF-Voice/apps/blob/main/speech-to-phrase/DOCS.md) · [older Kaldi version, development moved](https://github.com/OHF-Voice/speech-to-phrase) · [announcement and limits](https://www.home-assistant.io/blog/2025/02/13/voice-chapter-9-speech-to-phrase/)
- [Assist Satellite app](https://github.com/OHF-Voice/apps/tree/main/assist_satellite) · [its DOCS.md](https://github.com/OHF-Voice/apps/blob/main/assist_satellite/DOCS.md) · [Linux Voice Assistant README](https://github.com/OHF-Voice/linux-voice-assistant)
- [Piper app documentation](https://github.com/home-assistant/apps/blob/master/piper/DOCS.md)
- [Home Assistant Voice Preview Edition](https://www.home-assistant.io/voice-pe/)
- [ReSpeaker Lite (Seeed wiki)](https://wiki.seeedstudio.com/reSpeaker_usb_v3/) · [ReSpeaker Lite firmware and issues (GitHub)](https://github.com/respeaker/ReSpeaker_Lite)
