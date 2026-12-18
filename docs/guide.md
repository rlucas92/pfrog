# Build guide

This guide takes the project from a bare Raspberry Pi to a working frame, voice assistant and light control. Each step has its own detailed page with the parts it needs, the steps, and how to know it's done. For the reasoning behind the choices, see [the design](design.md). If Home Assistant is new to you, the [Home Assistant quickstart](home-assistant-quickstart.md) explains the concepts the steps use.

```mermaid
flowchart LR
    S1["1. Build the hub"] --> S2["2. Voice at the hub"]
    S1 --> S3["3. Set up the frame"]
    S1 --> S4["4. Light control"]
    S2 --> S5["5. Free-form voice"]
    S2 --> S6["6. Second-room satellite<br/>(later)"]
    S6 -.- R1["Optional: Rabbit R1<br/>as the satellite"]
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
| Optional: Rabbit R1 | A Rabbit R1 you already have | After step 2; can stand in for step 6's hardware |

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

A spare Rabbit R1, flashed to plain Android, can serve as the second-room voice satellite, a small dashboard, or a hand-held voice remote. As a satellite it can replace the hardware in step 6, so try it before ordering the ReSpeaker Lite with XIAO.

[Detailed steps](steps/optional-rabbit-r1.md)

## Habits that help

- **Take a backup** (Settings > System > Backups) before each step and download it to your computer.
- **Test by typing first.** If a typed command works but a spoken one doesn't, the problem is the mic or satellite, not Home Assistant.
- **Keep the [parts list](https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq) current** as things arrive: tick the Ordered column and put in what you paid.
