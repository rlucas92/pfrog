# Step 6: Add a second-room satellite (later)

[Back to the guide](../guide.md) · Previous: [Step 5](5-whisper.md) · Optional: [Rabbit R1](optional-rabbit-r1.md)

**Goal:** give voice commands from another room or floor, answered through a speaker there.

**Needs:** step 2 working, and Wi-Fi that reaches the second room.

**Checked:** against the Seeed wiki, the GitHub projects and the Home Assistant and ESPHome docs listed under References, on 18 Dec 2026. Nothing here has been run on the real hardware.

## Concepts

| Concept | What it means here | Read more |
| --- | --- | --- |
| Voice satellite | A small device with a mic and speaker that listens in a room and hands the speech to the hub. The hub does the recognition and sends the spoken reply back | [Assist satellite integration](https://www.home-assistant.io/integrations/assist_satellite/) |
| On-device wake word | The satellite itself listens for "Okay Nabu" using a small model (microWakeWord). Audio only goes to the hub after the wake word | [Wake word in the quickstart](../home-assistant-quickstart.md#wake-word) · [The Home Assistant approach to wake words](https://www.home-assistant.io/voice_control/about_wake_word/) · [ESPHome micro_wake_word](https://esphome.io/components/micro_wake_word/) |
| I2S versus USB audio | On the hub, the ReSpeaker Lite is a USB sound card. On a satellite, the XIAO reads the mics and drives the speaker over I2S, a board-level audio link. The board's audio chip needs different firmware for each, which is why this step has a flashing job the hub doesn't | [ESPHome i2s_audio](https://esphome.io/components/i2s_audio/) |
| ESPHome voice assistant | The ESPHome component that streams mic audio to Home Assistant and plays the reply. It needs 16 kHz, 16-bit, mono audio from the mic | [ESPHome voice_assistant](https://esphome.io/components/voice_assistant/) |
| Assistant and area | In Home Assistant you pick which assistant (pipeline) a satellite uses, and which area it is in. The area is how "turn on the lights" knows which room you mean | [Where to change voice settings](../home-assistant-quickstart.md#where-to-change-voice-settings) · [Assist satellite integration](https://www.home-assistant.io/integrations/assist_satellite/) |
| Room-aware commands | Some built-in sentences use the satellite's area when you don't name a room | [Built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/) |

## What you need

This table is for the ReSpeaker Lite with XIAO build, the plan so far. For the other options, see [Choices and alternatives](#choices-and-alternatives).

| Item | Notes | Spec / docs |
| --- | --- | --- |
| ReSpeaker Lite **with XIAO ESP32S3** (pre-soldered) | The XIAO adds Wi-Fi and runs ESPHome. The USB version you have on the hub can't work on its own away from a computer. No price was confirmed for this page | [ReSpeaker Lite Voice Assistant Kit (Seeed wiki)](https://wiki.seeedstudio.com/xiao_respeaker/) |
| Case for the ReSpeaker Lite | Keeps the board covered | |
| USB-C power supply, 5 V 2 A | The satellite isn't next to the Pi, so it needs its own | |
| 3.5 mm aux cable and a powered speaker | For replies in that room | |
| A computer with `dfu-util` | To flash the board's I2S firmware | [ReSpeaker Lite with Home Assistant (Seeed wiki)](https://wiki.seeedstudio.com/respeaker_lite_ha/) |
| A soldering iron and a little solder | For two pads that make the buttons work. See step 3 below. Check whether your board already has them done | [Seeed button guide](https://wiki.seeedstudio.com/respeaker_button/) |

The DIY alternative is a second USB-version ReSpeaker Lite with a plain XIAO ESP32S3 soldered onto its header pads. Either way the steps below are the same.

## How it works

```mermaid
flowchart LR
    You(("You, upstairs")) --> Sat["ReSpeaker Lite + XIAO<br/>wake word on the device"]
    Sat -- "3.5 mm aux" --> Spk["Speaker"]
    Sat <-- "Wi-Fi: speech to hub,<br/>reply audio back" --> Hub["Pi 5 hub<br/>Assist pipeline"]
```

The satellite only listens for the wake word. The hub does the speech recognition and sends back the spoken reply.

## Choices and alternatives

Nothing is bought for this step, so the hardware is still open. The choice is yours. The suggestion here: **try the Rabbit R1 first if you have one, because it costs nothing.** If you are buying, **consider Voice Preview Edition first**, unless you want the build, because it needs no firmware flashing or soldering.

| Option | Pros | Cons | Notes and sources |
| --- | --- | --- | --- |
| **Home Assistant Voice Preview Edition** | Finished device with a case, built-in speaker, 3.5 mm output, mic mute switch and LED ring. ESPHome is preloaded. On-device wake word ("Okay Nabu", "Hey Jarvis", "Hey Mycroft"). The XMOS chip does echo cancellation and noise removal | Speaker isn't meant for music. No charger or cable in the box. Less to learn | Recommended price **$69 USD or €59 EUR** on 18 Dec 2026 (USD excludes taxes). [Voice Preview Edition](https://www.home-assistant.io/voice-pe/) |
| **ReSpeaker Lite with XIAO** (the plan so far) | Open parts. The community firmware copies Voice Preview Edition's code and is released often | Two firmware jobs (the audio chip, then ESPHome), two pads to solder, no speaker, and you build the case and power yourself. Community firmware, "use this on your own risk" | No price was read for this page. Add up the board, case, supply and cable and compare with $69. See the steps below |
| **ReSpeaker XVF3800 with XIAO** | 4 mics (the project README calls the board a 4-mic array) | No speaker. Its ESPHome project is still marked under development, and the old repository for it is archived (the config moved into the combined repository below). More expensive than the Lite | Search listings in Dec 2026 showed roughly $70 to $78 or €67 to €73, but no Seeed page was opened, so check a shop. [Project README](https://github.com/formatBCE/Respeaker-ESPHome-integration) |
| **M5Stack Atom VoiceS3R** | Tiny, with a built-in 1 W speaker and a MEMS mic | One mic and no echo-cancelling audio chip. Its setup page and price were not read for this page, so its ESPHome support and range are not confirmed | [Product page](https://docs.m5stack.com/en/core/Atom_VoiceS3R). The product page doesn't mention ESPHome, so test close range before relying on it |
| **Android device with Ava** | Free if you have a spare phone or tablet | Experimental app. Constant mic use. The app's port has no authentication, so home network only. Needs Android 8 or later | [Ava](https://github.com/brownard/Ava) v0.6.2, 15 Jun 2026. [Ava Pro](https://github.com/knoop7/Ava-Pro) supports Android 5 and up |
| **Rabbit R1 flashed to plain Android, with Ava** | Free if you have one. The owner's R1 is already flashed to Android 16 | Flashing wipes it and ends its warranty. Ava on the R1 is untested, and so is the way back to rabbitOS. The R1 already works as a push-to-talk remote, which has no wake word. See the notes on the R1 page | [Uses for the Rabbit R1](optional-rabbit-r1.md) |

The M5Stack Atom Echo is left out: no current primary source was found for it as a satellite.

## Steps

These are for the ReSpeaker Lite with XIAO build. The ESPHome part is community software; read its README for current settings.

1. **Check Wi-Fi** where the satellite will sit. A weak signal makes it drop out; a mesh node or extender fixes that.
2. **Flash the I2S firmware** onto the board's audio chip. Some units ship with the USB firmware even with the XIAO fitted.
   - You need the **48 kHz I2S firmware, version 1.1.0 or newer**. The 16 kHz build won't work with the community ESPHome configuration below. The Seeed guide names the file `respeaker_lite_i2s_dfu_firmware_48k_v1.1.0.bin`, and the configuration's repository includes a copy.
   - Connect the board's USB port **near the 3.5 mm jack** (the main board port, not the XIAO's) to your computer, then run `dfu-util -R -e -a 1 -D <path to the firmware file>`. On Linux, install it first with `sudo apt install dfu-util -y` and run it with `sudo`.
   - Source: the [Seeed guide](https://wiki.seeedstudio.com/respeaker_lite_ha/), last updated 11 Feb 2026.
3. **Solder the two button pads.** The community configuration says to solder **USR to D2** and **MUTE to D3**, and that without this the buttons won't work as intended. See the [Seeed button guide](https://wiki.seeedstudio.com/respeaker_button/).
4. **Flash ESPHome onto the XIAO.** Connect to the **XIAO's own USB-C port**. The Seeed guide points to the community `Respeaker-Lite-ESPHome-integration` repository and warns that the newest ESPHome may break its YAML. That repository has since been renamed [Respeaker-ESPHome-integration](https://github.com/formatBCE/Respeaker-ESPHome-integration) (the old address redirects) and now covers several ReSpeaker boards. Use its current instructions for the Lite:
   - **Web installer** (no build): [Respeaker Lite installer](https://formatbce.github.io/Respeaker-ESPHome-integration/lite/), in Chrome or Edge on a computer. You set the Wi-Fi in the installer, or later over Bluetooth (Improv).
   - **Build it yourself**: copy the example configuration from the repository into the ESPHome Device Builder. It pins one release tag, and the device doesn't change until you pick a newer tag.
   - Home Assistant shows a firmware update when a new release is out. Use `main` only to test, because it can break the build.
   - Its README says "Use this on your own risk. Expect breaking changes." It also says the device has feature parity with Voice Preview Edition. Its latest release on 18 Dec 2026 was `2026.12.6` (17 Dec 2026).
5. **Adopt it** in Home Assistant under the ESPHome integration, assign it the Assist pipeline, and give it an area for that room.
6. **Connect the speaker** by aux and test "Okay Nabu, what time is it?" from across the room. The configuration includes the "Okay Nabu" wake word model.

## Done when

- [ ] The satellite stays online in Home Assistant
- [ ] Commands spoken in the second room are answered through its speaker
- [ ] You know what happens when you stand between the hub and the satellite (see below)

## Notes and limits

- **Two satellites hearing the same wake word.** The Home Assistant wake word page doesn't cover this, and no documented fix was found. Community forum posts (seen in search results only, not opened) say Home Assistant keeps the satellite that started streaming first and the other logs "duplicate wake word detected". They also report the wrong room answering sometimes. As general advice, not documented: keep the satellites out of each other's earshot, and test from the places you really talk.
- **Not run on hardware.** Nothing on this page has been tried on a real board.
- **Community software.** The ESPHome configuration is maintained by one community author, not Seeed or Home Assistant.

## Ideas to try next

- **Announce a message in one room** with the `assist_satellite.announce` action: [Assist satellite integration](https://www.home-assistant.io/integrations/assist_satellite/).
- **Let the house ask you a question** or start a conversation on a satellite with `assist_satellite.ask_question` and `start_conversation`: same page.
- **Room-aware commands**: say "turn on the lights" and let the satellite's area decide which room. See [built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/).
- **Nicknames for rooms and devices** so the sentences work as you speak: [aliases](https://www.home-assistant.io/voice_control/aliases/).
- **Your own wake word**: the models trained for the hub also work on ESPHome satellites. See [your own wake words](optional-wake-words.md#use-the-same-files-on-other-satellites).

## References

- [ReSpeaker Lite Voice Assistant Kit (Seeed wiki)](https://wiki.seeedstudio.com/xiao_respeaker/)
- [ReSpeaker Lite with Home Assistant (Seeed wiki)](https://wiki.seeedstudio.com/respeaker_lite_ha/)
- [Respeaker-ESPHome-integration (GitHub, community)](https://github.com/formatBCE/Respeaker-ESPHome-integration)
- [ReSpeaker Lite firmware (GitHub)](https://github.com/respeaker/ReSpeaker_Lite)
- [XIAO ESP32S3 getting started](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/)
- [Home Assistant Voice Preview Edition](https://www.home-assistant.io/voice-pe/)
- [M5Stack Atom VoiceS3R](https://docs.m5stack.com/en/core/Atom_VoiceS3R)
- [The Home Assistant approach to wake words](https://www.home-assistant.io/voice_control/about_wake_word/)
- [Assist satellite integration](https://www.home-assistant.io/integrations/assist_satellite/)
- ESPHome: [voice_assistant](https://esphome.io/components/voice_assistant/), [micro_wake_word](https://esphome.io/components/micro_wake_word/), [i2s_audio](https://esphome.io/components/i2s_audio/)
