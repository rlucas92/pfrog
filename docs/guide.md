# Build guide

This guide takes the project from a bare Raspberry Pi to a working frame, voice assistant and light control. Each step has its own detailed page with the parts it needs, the steps, and how to know it's done. For the reasoning behind the choices, see [the design](design.md).

```mermaid
flowchart LR
    S1["1. Build the hub"] --> S2["2. Voice at the hub"]
    S1 --> S3["3. Set up the frame"]
    S1 --> S4["4. Light control"]
    S2 --> S5["5. Free-form voice"]
    S2 --> S6["6. Second-room satellite<br/>(later)"]
    S4 -.-> S2
```

Step 1 comes first. After that, steps 2, 3 and 4 can be done in any order, as their parts arrive. Voice commands for the lights and the frame work once both step 2 and the matching step are done.

## Where things stand

| Step | Parts | Ready to start? |
| --- | --- | --- |
| 1. Build the hub | Pi 5, cooler, case, microSD, power supply, Ethernet cable | Yes |
| 2. Voice at the hub | ReSpeaker Lite USB (ordered), aux cable, USB-A to USB-C data cable, your speaker | Software part now; hardware when the ReSpeaker arrives |
| 3. Set up the frame | BLOOMIN8 frame (bought) | When the frame arrives |
| 4. Light control | AtomS3 Lite (ordered), spare USB-C charger; M5Stack Unit IR (U002) only if the remote's codes can't be found online | Remote test now; the rest when the AtomS3 arrives |
| 5. Free-form voice | Nothing new | After step 2 |
| 6. Satellite | ReSpeaker Lite with XIAO, case, supply, aux cable | Later; not bought |

## The steps

### 1. Build the hub

Install Home Assistant OS on the Pi 5, finish first-time setup over Ethernet, then move the hub to Wi-Fi and give it a fixed address on your router. You finish with a headless hub at `http://homeassistant.local:8123`, reachable from any browser or the Home Assistant app, and a first backup.

[Detailed steps](steps/1-hub.md)

### 2. Add voice at the hub

Install Speech-to-Phrase and Piper and test commands by typing. When the ReSpeaker Lite arrives, plug it into the Pi, connect your speaker to its 3.5 mm jack, and install the Assist Satellite app so the hub listens for the wake word. You finish able to say "Okay Nabu, what time is it?" and hear the answer.

[Detailed steps](steps/2-voice.md)

### 3. Set up the frame

Install HACS and the community BLOOMIN8 Pull integration, choose a folder of prepared pictures, then point the frame at the hub and set its wake schedule. You finish with the frame changing pictures on its own, and its battery level showing in Home Assistant.

[Detailed steps](steps/3-frame.md)

### 4. Set up light control

Confirm the lights' remote is infrared, flash ESPHome onto the AtomS3 Lite, find the remote's codes, and turn them into a light in Home Assistant. You finish able to switch the lights from the dashboard and, with step 2 done, by voice.

[Detailed steps](steps/4-lights.md)

### 5. Add free-form voice

Install Whisper and route only unrecognised commands to it, through a community fallback gateway or a second wake word. You finish with fast fixed commands and slower free-form ones, such as reminders.

[Detailed steps](steps/5-whisper.md)

### 6. Add a second-room satellite (later)

Build a ReSpeaker Lite with a XIAO ESP32S3, flash its I2S firmware and ESPHome, and add it to Home Assistant over Wi-Fi. You finish able to give commands from another room or floor.

[Detailed steps](steps/6-satellite.md)

## Optional: uses for the Rabbit R1

The Rabbit R1 runs Android underneath its own software. With RabbitOS replaced by plain Android 13 (the community [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape) project), it behaves like a small Android phone with a screen, mic, speaker, Wi-Fi and Bluetooth. Then it can join the project in any of these ways.

| Use | What it does | Needs |
| --- | --- | --- |
| **Second-room voice satellite** | Install the [Ava](https://github.com/brownard/Ava) app. Home Assistant sees the R1 as an ESPHome voice satellite with on-device wake word, the same as the ReSpeaker build in step 6 | Android 8 or later (the [Ava Pro](https://github.com/knoop7/Ava) fork supports Android 5 and up), Wi-Fi in that room, your speaker paired over Bluetooth |
| **Small dashboard and remote** | Install the Home Assistant Companion app for touch control of the lights and frame, and to show the time and weather | Steps 1, 3 and 4 for something to control |
| **Hand-held voice remote** | Set Home Assistant Assist as the default assistant in the Companion app and talk to it from anywhere in the house, wake word or button | Step 2's speech engines |
| **Bluetooth proxy** | [Ava Pro](https://github.com/knoop7/Ava) can forward Bluetooth devices, such as sensors, to Home Assistant from wherever the R1 sits | Only if you add Bluetooth devices later |

The satellite use is the most useful, and it can replace buying hardware for step 6. Try it before ordering the ReSpeaker Lite with XIAO.

### Before you flash it

- **RabbitOS and the Rabbit assistant are replaced, and flashing wipes the R1's storage.** Read a [rollback guide](https://gist.github.com/taichikuji/6c0254e013b07b71eaf9ce42ae343fc2) first, in case you want RabbitOS back.
- **Most guides are from 2024.** Check the project page for current instructions and whether newer R1 firmware still allows it.
- **No headphone jack.** Replies play through the R1's small speaker or a Bluetooth speaker. Bluetooth audio works fine on Android, unlike on the hub.
- **Mic range is untested** for Home Assistant. Expect it to be like a phone: fine in a small room, weaker across a large one. Test from where you'll actually talk before relying on it.
- **Plugged in all the time.** The R1 has a small 1,000 mAh battery. Like any phone left on a charger for months, watch it for swelling.
- **Turn off battery optimisation** for Ava so Android doesn't stop it in the background.

### Done when (satellite use)

- [ ] The R1 runs plain Android and stays on Wi-Fi
- [ ] Ava shows in Home Assistant under the ESPHome integration, assigned to the Assist pipeline and the right area
- [ ] "Okay Nabu, what time is it?" is answered from across that room

## Habits that help

- **Take a backup** (Settings > System > Backups) before each step and download it to your computer.
- **Test by typing first.** If a typed command works but a spoken one doesn't, the problem is the mic or satellite, not Home Assistant.
- **Keep the [parts list](https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq) current** as things arrive: tick the Ordered column and put in what you paid.
