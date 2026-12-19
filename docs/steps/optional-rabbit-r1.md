# Optional: uses for the Rabbit R1

[Back to the guide](../guide.md) · Related: [Step 6: Satellite](6-satellite.md)

**Goal:** put a spare Rabbit R1 to work in the project, most usefully as the second-room voice satellite.

**Needs:** step 1 for any use, and step 2 for the voice uses. No new parts beyond the R1 and a USB-C charger.

**Checked:** against the R1 Escape, Ava and Ava Pro repositories, the rollback guide and the Home Assistant Android page, on 18 Dec 2026. Nothing here has been run on the real hardware.

The Rabbit R1 runs Android underneath its own software. With RabbitOS replaced by plain Android 13 (the community [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape) project, which flashes an AOSP 13 system image), it behaves like a small Android phone with a screen, mic, speaker, Wi-Fi and Bluetooth.

## Concepts

The ideas behind a voice satellite, on-device wake word and areas are in [step 6](6-satellite.md#concepts). Two things are specific to this page.

| Concept | What it means here | Read more |
| --- | --- | --- |
| Flashing a custom Android build | R1 Escape unlocks the bootloader and writes a different system image. That wipes the device, and on some firmware it may not be reversible | [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape) |
| Android battery optimisation | Android stops background apps to save power. Ava has to keep running to hear the wake word, so you exempt it in Android's settings | [Ava README](https://github.com/brownard/Ava) |

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| Rabbit R1 | Flashed to plain Android 13. This replaces RabbitOS and wipes the device | [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape) · [rollback guide](https://gist.github.com/taichikuji/6c0254e013b07b71eaf9ce42ae343fc2) |
| A computer and a USB-C data cable | To flash it. The project page has the method and says what drivers you need on Windows | |
| USB-C charger | The R1 stays plugged in | |
| Optional: a Bluetooth speaker | For louder replies than the R1's own small speaker | |

### Optional Items

* https://www.printables.com/model/1066521-slide-charge-dock-and-stand-for-rabbit-r1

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
| **Second-room voice satellite** | Install the [Ava](https://github.com/brownard/Ava) app. It is experimental. Home Assistant sees the R1 as an ESPHome voice satellite, with local wake word detection using up to two microWakeWord models | Android 8 or later (the [Ava Pro](https://github.com/knoop7/Ava-Pro) fork says it supports Android 5.0 to 16), Wi-Fi in that room, optionally your speaker paired over Bluetooth |
| **Small dashboard and remote** | Install the Home Assistant Companion app for touch control of the lights and frame, and to show the time and weather | Steps 1, 3 and 4 for something to control |
| **Hand-held voice remote** | Set Home Assistant Assist as the default assistant app in the Companion app and talk to it by the Android assistant gesture. Wake word is also documented, but **experimental** and needs Companion app **2026.2.3 or later** | Step 2's speech engines. A working assistant. Continuous listening drains the battery |
| **Bluetooth proxy** | The [Ava Pro](https://github.com/knoop7/Ava-Pro) README describes an ESPHome Bluetooth proxy, so the R1 can forward Bluetooth devices, such as sensors, to Home Assistant | Only if you add Bluetooth devices later |

The satellite use is the most useful, and it can replace buying hardware for step 6. Step 6's [Choices and alternatives](6-satellite.md#choices-and-alternatives) compares it with the other options.

About Ava (read on 18 Dec 2026):

- **Ava** is by one author, not by Home Assistant. Latest release v0.6.2 on 15 Jun 2026. Its README calls it experimental and says it requires Android 8 or above.
- **Its port has no authentication.** The README warns that it exposes a port with no authentication, so use it on a trusted home network only. It also listens to the mic all the time, which drains a battery.
- **Ava Pro** is a separate fork. Its README claims Android 5.0 to 16, an ESPHome Bluetooth proxy, and on-device voice processing. Latest release 0.7.8 on 9 Oct 2026. It was not installed for this page, so those claims are the project's own.

## Before you flash it

Treat flashing as possibly one-way.

- **RabbitOS and the Rabbit assistant are replaced, and flashing wipes the R1's storage.**
- **R1 Escape's only release is from June 2024**, and its last code change was in August 2024. It has open reports from 2026 of failures on newer R1 firmware. Only the issue titles were read for this page, not their detail, so whether they can be fixed is not known:
  - "Troubleshooting: dm-verity corruption on firmware v2.3.1 (seccfg dm_verity_state=0)" (Nov 2026)
  - "Persistent dm-verity corruption even after full stock restore + bootloader re-lock via official flash tool ... suspected fused anti-rollback" (shortened) (Sep 2026)
  - "Restoring an R1 from a dm-verity boot loop with mtkclient" (Jun 2026)
- **The rollback guide needs a system backup taken before you flash.** Its first step is "A system backup is required." It is a community gist, last updated Apr 2026, and its author says they no longer have the device. Read [the guide](https://gist.github.com/taichikuji/6c0254e013b07b71eaf9ce42ae343fc2) first and make the backup first, or assume you can't go back to RabbitOS.
- **No headphone jack.** Replies play through the R1's small speaker or a Bluetooth speaker. Bluetooth audio works on Android, unlike on the hub.
- **Mic range is untested** for Home Assistant. Expect it to be like a phone: fine in a small room, weaker across a large one. Test from where you'll actually talk before relying on it.
- **Plugged in all the time.** The R1 has a small battery. The 1,000 mAh figure comes from third-party spec sheets, not from Rabbit, whose battery-life page gives only run times. Like any phone left on a charger for months, watch it for swelling.

## Steps (satellite use)

1. **Flash plain Android** by following the R1 Escape project's current instructions, then join the R1 to your home Wi-Fi.
2. **Install Ava** from its GitHub page and give it microphone permission.
3. **Turn off battery optimisation** for Ava in Android's settings, so Android doesn't stop it in the background.
4. **Start the satellite service** in the app. It keeps running until you stop it.
5. **Add it to Home Assistant.** It is usually discovered under the ESPHome integration. If it isn't, add it there by the R1's IP address and port 6053 (Ava's default). Complete the setup wizard, then assign it the Assist pipeline from step 2 and an area for that room.
6. **Pair a Bluetooth speaker** if you want louder replies.
7. **Test** "Okay Nabu, what time is it?" from where you'll actually talk.

## Done when (satellite use)

- [ ] The R1 runs plain Android and stays on Wi-Fi
- [ ] Ava shows in Home Assistant under the ESPHome integration, assigned to the Assist pipeline and the right area
- [ ] "Okay Nabu, what time is it?" is answered from across that room

## Ideas to try next

- **Announce a message on the R1** with `assist_satellite.announce`: [Assist satellite integration](https://www.home-assistant.io/integrations/assist_satellite/). Ava lists announcements and conversations as implemented.
- **Timers on the R1.** Ava lists timers as implemented; see [built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/).
- **Room-aware commands** through the R1's area: same built-in sentences page.
- **Custom wake word.** Ava can load microWakeWord models from a folder on the device: [Ava README](https://github.com/brownard/Ava).

## References

- [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape) · [rollback guide](https://gist.github.com/taichikuji/6c0254e013b07b71eaf9ce42ae343fc2)
- [Rabbit R1 battery life (Rabbit support)](https://rabbit.tech/support/article/rabbit-r1-battery-life)
- [Ava](https://github.com/brownard/Ava) · [Ava Pro fork](https://github.com/knoop7/Ava-Pro)
- [Home Assistant: Assist on Android](https://www.home-assistant.io/voice_control/android/)
- [Assist satellite integration](https://www.home-assistant.io/integrations/assist_satellite/)
