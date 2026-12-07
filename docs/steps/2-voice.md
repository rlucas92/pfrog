# Step 2: Add voice at the hub

[Back to the guide](../guide.md) · Previous: [Step 1](1-hub.md) · Next: [Step 3: Frame](3-frame.md)

**Goal:** say "Okay Nabu, what time is it?" near the hub and hear the answer from your speaker.

This step has two halves. The software half (2a) needs only the hub, so you can do it now. The hardware half (2b) waits for the ReSpeaker Lite.

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| ReSpeaker Lite, **USB version** (no XIAO) | Two mics with on-board noise suppression and echo cancellation. Ships with USB firmware, so it works as a plain USB sound card | [Getting started (Seeed wiki)](https://wiki.seeedstudio.com/reSpeaker_usb_v3/) · [Firmware and docs (GitHub)](https://github.com/respeaker/ReSpeaker_Lite) |
| USB-A to USB-C data cable | Connects the board to the Pi. Must carry data, not just charge | |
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

## 2a. Software: speech engines, tested by typing

1. Go to **Settings > Apps > Install app** and install **Speech-to-Phrase**. Start it and turn on **Start on boot**.
2. Do the same for **Piper**, which speaks the replies.
3. Home Assistant offers to add each one under **Settings > Devices & services** (Wyoming Protocol). Accept both.
4. Go to **Settings > Voice assistants**, open the **Assist** pipeline, and set speech-to-text to **Speech-to-Phrase** and text-to-speech to **Piper**. Pick a Piper voice you like.
5. Check there's a weather integration under **Settings > Devices & services** (the default is usually Met.no). Add one if not.
6. Open Assist from the top-right of the dashboard and type: `what time is it`, then `what's the weather`.
7. Take a backup.

Speech-to-Phrase only knows a fixed set of sentences, built from your device and area names. If a command you want isn't recognised, you can add it as a custom sentence; we'll work through that as needed. Check "what time is it" in particular once you can speak to it.

## 2b. Hardware: the ReSpeaker Lite and wake word

1. Connect the ReSpeaker Lite's USB-C port (next to the 3.5 mm jack; the USB version has only this one) to a USB port on the Pi.
2. Connect the aux cable from the board's 3.5 mm jack to your speaker, and set the speaker to its aux input at a moderate volume.
3. Add the OHF-Voice apps repository to the app store: **Settings > Apps > Install app**, the menu at the top right, **Repositories**. The address is `https://github.com/OHF-Voice/apps`; the [Linux Voice Assistant wiki](https://github.com/OHF-Voice/linux-voice-assistant/wiki) has the current instructions.
4. Install the **Assist Satellite** app, choose the ReSpeaker Lite as both microphone and speaker in its settings, and start it.
5. Home Assistant discovers the satellite through the **ESPHome** integration. Accept it, and assign it the Assist pipeline from 2a.
6. Say "Okay Nabu", wait for the response sound, then "what time is it".
7. Take a backup.

### Placement

Put the hub and mic where you'll talk to it, away from a TV and not boxed in. The ReSpeaker Lite picks up speech up to about 3 m away. Background sound makes the wake word less reliable.

## Done when

- [ ] Typed "what time is it" and "what's the weather" get correct answers
- [ ] The satellite shows in Home Assistant under the ESPHome integration
- [ ] "Okay Nabu, what time is it?" is answered through the speaker from across the room
- [ ] The answer doesn't trigger the wake word again (echo cancellation working)

## Troubleshooting

| Problem | Try |
| --- | --- |
| Typed commands fail | Fix this first; it's the pipeline, not the mic. Check the pipeline's engines and that the entities are exposed to Assist |
| The app doesn't list the ReSpeaker | Check the cable carries data, not just power. Restart the app after plugging in |
| Wake word ignored | Check the app's log for audio. Move closer, lower background noise |
| No reply sound | Check the speaker is on its aux input, and the output device in the app's settings |
| The board drops out after a while | Others have reported USB stability problems; see the issues on the [ReSpeaker Lite GitHub](https://github.com/respeaker/ReSpeaker_Lite) and try the latest USB firmware |

## References

- [Home Assistant: fully local voice assistant](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/)
- [Home Assistant: built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/)
- [Speech-to-Phrase](https://github.com/OHF-Voice/speech-to-phrase) · [announcement and limits](https://www.home-assistant.io/blog/2025/02/13/voice-chapter-9-speech-to-phrase/)
- [Linux Voice Assistant / Assist Satellite app](https://github.com/OHF-Voice/linux-voice-assistant)
- [ReSpeaker Lite getting started](https://wiki.seeedstudio.com/reSpeaker_usb_v3/)
