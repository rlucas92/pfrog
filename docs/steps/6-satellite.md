# Step 6: Add a second-room satellite (later)

[Back to the guide](../guide.md) · Previous: [Step 5](5-whisper.md) · Optional: [Rabbit R1](optional-rabbit-r1.md)

**Goal:** give voice commands from another room or floor, answered through a speaker there.

**Needs:** step 2 working, and Wi-Fi that reaches the second room.

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| ReSpeaker Lite **with XIAO ESP32S3** (pre-soldered) | The XIAO adds Wi-Fi and runs ESPHome. The USB version you have on the hub can't work on its own away from a computer | [ReSpeaker Lite Voice Assistant Kit (Seeed wiki)](https://wiki.seeedstudio.com/xiao_respeaker/) |
| Case for the ReSpeaker Lite | Keeps the board covered | |
| USB-C power supply, 5 V 2 A | The satellite isn't next to the Pi, so it needs its own | |
| 3.5 mm aux cable and a powered speaker | For replies in that room | |
| A computer with `dfu-util` | To flash the board's I2S firmware | |

The DIY alternative is a second USB-version ReSpeaker Lite with a plain XIAO ESP32S3 soldered onto its header pads. Either way the steps below are the same.

## How it works

```mermaid
flowchart LR
    You(("You, upstairs")) --> Sat["ReSpeaker Lite + XIAO<br/>wake word on the device"]
    Sat -- "3.5 mm aux" --> Spk["Speaker"]
    Sat <-- "Wi-Fi: speech to hub,<br/>reply audio back" --> Hub["Pi 5 hub<br/>Assist pipeline"]
```

The satellite only listens for the wake word. The hub does the speech recognition and sends back the spoken reply.

## Steps

1. **Check Wi-Fi** where the satellite will sit. A weak signal makes it drop out; a mesh node or extender fixes that.
2. **Flash the I2S firmware.** The board's audio chip must run the I2S firmware to talk to the XIAO. Some units ship with the USB firmware even with the XIAO fitted. Connect the board's USB-C port next to the 3.5 mm jack to your computer and flash it with `dfu-util`, as the [Seeed guide](https://wiki.seeedstudio.com/respeaker_lite_ha/) shows.
3. **Flash ESPHome onto the XIAO** from the ESPHome Device Builder, using the ReSpeaker Lite configuration linked from the Seeed guide. This time connect to the XIAO's own USB-C port.
4. **Adopt it** in Home Assistant under the ESPHome integration, assign it the Assist pipeline, and give it an area for that room.
5. **Connect the speaker** by aux and test "Okay Nabu, what time is it?" from across the room.

## Done when

- [ ] The satellite stays online in Home Assistant
- [ ] Commands spoken in the second room are answered through its speaker
- [ ] The hub and the satellite don't both respond when you're between them (adjust wake word sensitivity or placement if they do)

## Alternatives (on the parts list)

- **ReSpeaker XVF3800 with XIAO:** 4 mics and better pickup, no soldering, more expensive.
- **M5Stack Atom VoiceS3R:** a cheap stopgap for close range only.
- **Old Android phone with the Ava app:** free, plugged into the speaker.
- **Rabbit R1 flashed to plain Android, with the Ava app:** free if you have one. See [uses for the Rabbit R1](optional-rabbit-r1.md).

## References

- [ReSpeaker Lite Voice Assistant Kit (Seeed wiki)](https://wiki.seeedstudio.com/xiao_respeaker/)
- [ReSpeaker Lite with Home Assistant (Seeed wiki)](https://wiki.seeedstudio.com/respeaker_lite_ha/)
- [ReSpeaker Lite firmware (GitHub)](https://github.com/respeaker/ReSpeaker_Lite)
- [XIAO ESP32S3 getting started](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/)
