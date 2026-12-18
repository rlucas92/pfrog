# Optional: uses for the Rabbit R1

[Back to the guide](../guide.md) · Related: [Step 6: Satellite](6-satellite.md)

**Goal:** put a spare Rabbit R1 to work in the project, most usefully as the second-room voice satellite.

**Needs:** step 1 for any use, and step 2 for the voice uses. No new parts beyond the R1 and a USB-C charger.

The Rabbit R1 runs Android underneath its own software. With RabbitOS replaced by plain Android 13 (the community [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape) project), it behaves like a small Android phone with a screen, mic, speaker, Wi-Fi and Bluetooth.

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| Rabbit R1 | Flashed to plain Android 13. This replaces RabbitOS and wipes the device | [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape) · [rollback guide](https://gist.github.com/taichikuji/6c0254e013b07b71eaf9ce42ae343fc2) |
| A computer and a USB-C data cable | To flash it. The project page has the current method | |
| USB-C charger | The R1 stays plugged in | |
| Optional: a Bluetooth speaker | For louder replies than the R1's own small speaker | |

## How it works (satellite use)

```mermaid
flowchart LR
    You(("You, in the<br/>second room")) -- speech --> R1["Rabbit R1<br/>plain Android + Ava<br/>wake word on the device"]
    R1 <-- "Wi-Fi: speech to hub,<br/>reply audio back" --> Hub["Pi 5 hub<br/>Assist pipeline"]
    R1 -. "Bluetooth (optional)" .-> Spk["Speaker"]
```

## Ways to use it

| Use | What it does | Needs |
| --- | --- | --- |
| **Second-room voice satellite** | Install the [Ava](https://github.com/brownard/Ava) app. Home Assistant sees the R1 as an ESPHome voice satellite with on-device wake word, the same as the ReSpeaker build in [step 6](6-satellite.md) | Android 8 or later (the [Ava Pro](https://github.com/knoop7/Ava-Pro) fork supports Android 5 and up), Wi-Fi in that room, optionally your speaker paired over Bluetooth |
| **Small dashboard and remote** | Install the Home Assistant Companion app for touch control of the lights and frame, and to show the time and weather | Steps 1, 3 and 4 for something to control |
| **Hand-held voice remote** | Set Home Assistant Assist as the default assistant in the Companion app and talk to it from anywhere in the house, by wake word or button | Step 2's speech engines |
| **Bluetooth proxy** | [Ava Pro](https://github.com/knoop7/Ava-Pro) can forward Bluetooth devices, such as sensors, to Home Assistant from wherever the R1 sits | Only if you add Bluetooth devices later |

The satellite use is the most useful, and it can replace buying hardware for step 6. Try it before ordering the ReSpeaker Lite with XIAO.

## Before you flash it

- **RabbitOS and the Rabbit assistant are replaced, and flashing wipes the R1's storage.** Read the [rollback guide](https://gist.github.com/taichikuji/6c0254e013b07b71eaf9ce42ae343fc2) first, in case you want RabbitOS back.
- **Most guides are from 2024.** Check the project page for current instructions and whether newer R1 firmware still allows it.
- **No headphone jack.** Replies play through the R1's small speaker or a Bluetooth speaker. Bluetooth audio works fine on Android, unlike on the hub.
- **Mic range is untested** for Home Assistant. Expect it to be like a phone: fine in a small room, weaker across a large one. Test from where you'll actually talk before relying on it.
- **Plugged in all the time.** The R1 has a small 1,000 mAh battery. Like any phone left on a charger for months, watch it for swelling.

## Steps (satellite use)

1. **Flash plain Android** by following the R1 Escape project's current instructions, then join the R1 to your home Wi-Fi.
2. **Install Ava** from its GitHub page and give it microphone permission.
3. **Turn off battery optimisation** for Ava in Android's settings, so Android doesn't stop it in the background.
4. **Add it to Home Assistant.** It's discovered under the ESPHome integration; if it isn't, add it there by the R1's IP address and port 6053. Assign it the Assist pipeline from step 2 and an area for that room.
5. **Pair a Bluetooth speaker** if you want louder replies.
6. **Test** "Okay Nabu, what time is it?" from where you'll actually talk.

## Done when (satellite use)

- [ ] The R1 runs plain Android and stays on Wi-Fi
- [ ] Ava shows in Home Assistant under the ESPHome integration, assigned to the Assist pipeline and the right area
- [ ] "Okay Nabu, what time is it?" is answered from across that room

## References

- [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape) · [rollback guide](https://gist.github.com/taichikuji/6c0254e013b07b71eaf9ce42ae343fc2)
- [Ava](https://github.com/brownard/Ava) · [Ava Pro fork](https://github.com/knoop7/Ava-Pro)
- [Home Assistant: Assist on Android](https://www.home-assistant.io/voice_control/android/)
