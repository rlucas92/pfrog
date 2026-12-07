# Step 4: Set up light control

[Back to the guide](../guide.md) · Previous: [Step 3](3-frame.md) · Next: [Step 5: Free-form voice](5-whisper.md)

**Goal:** switch the remote-controlled lights from Home Assistant, and by voice once step 2 is done.

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| M5Stack AtomS3 Lite (C124) | Tiny ESP32-S3 board with Wi-Fi and a built-in IR LED. Sends codes only; can't learn them | [AtomS3 Lite docs](https://docs.m5stack.com/en/core/AtomS3-Lite) |
| USB-C cable and a spare phone charger | To flash it, then to power it near the lights. USB is power only; the board talks to Home Assistant over Wi-Fi | |
| The lights' remote | To check it's IR, and to identify its codes | |
| M5Stack Unit IR (U002) | Plugs into the AtomS3 Lite's Grove port so it can capture the remote's codes (receiver on GPIO1). About $3.95 at Electromaker | [Unit IR docs](https://docs.m5stack.com/en/unit/ir) |

More lights in other rooms means one AtomS3 Lite per spot, each on its own USB charger.

## How it works

```mermaid
flowchart LR
    V["Voice or dashboard:<br/>'turn on the lights'"] --> HA["Home Assistant<br/>light entity"]
    HA -- "Wi-Fi (ESPHome API)" --> A["AtomS3 Lite<br/>near the lights"]
    A -. "IR code, about 2 m,<br/>line of sight" .-> L["Lights' IR receiver"]
```

## Steps

### 1. Check the remote is infrared (do this now)

1. Point the remote at your phone's camera and press a button. A flashing purple or white tip on screen means IR. Some phones' main cameras filter IR, so try the front camera if you see nothing.
2. If the remote works from another room or with your hand over its tip, it's radio (433 MHz) instead, and this board won't work. The fallback is a Broadlink RM4 Pro (on the parts list).

### 2. Flash ESPHome onto the AtomS3 Lite

1. Install the **ESPHome Device Builder** app in Home Assistant (**Settings > Apps**) and open it.
2. Create a new device for the AtomS3 Lite (an ESP32-S3 board) and give it your Wi-Fi details.
3. Connect the board to your computer by USB-C and do the first install from the browser. If it isn't detected, hold the board's reset button for about 2 seconds until the green LED lights, which puts it into download mode.
4. Once it's on Wi-Fi, Home Assistant discovers it under the ESPHome integration. Later updates go over Wi-Fi.

### 3. Add the IR transmitter

Add an IR transmitter on the board's IR LED pin (GPIO4) to its ESPHome configuration, then one button per remote key you want (on, off, brighter, and so on). We'll write this configuration together.

### 4. Find the remote's codes

Cheap LED lights mostly use the NEC protocol and a few common code sets. Two routes:

- **Look them up:** search for your remote's model or its button layout (for example "24-key RGB LED remote NEC codes") and try the codes on the buttons.
- **Capture them:** plug the Unit IR into the Grove port, have ESPHome log the codes it receives on GPIO1 as you press each remote button, then copy them into the buttons.

### 5. Make it a light in Home Assistant

1. Wrap the on and off buttons in a light entity (a template light), so Assist treats it as a light. IR has no feedback, so Home Assistant assumes the state it last sent.
2. Name it and give it an area (for example "living room lights"), and expose it to Assist. Speech-to-Phrase picks up the name automatically.
3. Try it from the dashboard, then say "Okay Nabu, turn on the living room lights".

### 6. Place the board

Put it within about 2 m of the lights, aimed straight at their IR receiver, on USB power. If it misses, move it closer before changing anything else.

## Done when

- [ ] The AtomS3 Lite shows as online in Home Assistant
- [ ] The dashboard turns the lights on and off from where the board will live
- [ ] The voice command works (after step 2)
- [ ] A backup is taken

## Troubleshooting

| Problem | Try |
| --- | --- |
| Lights don't respond | Move the board closer and aim it straight at the receiver. Try the code with a few repeats |
| Some buttons work, others don't | The codes may be from a different code set; capture them from the real remote |
| Board not detected for flashing | Use a data cable; enter download mode with the 2-second reset hold |
| Light state wrong in Home Assistant | Expected after using the real remote, which Home Assistant can't see |

## References

- [AtomS3 Lite docs](https://docs.m5stack.com/en/core/AtomS3-Lite)
- [Unit IR docs](https://docs.m5stack.com/en/unit/ir) · [Unit IR ESPHome notes (M5Stack)](https://docs.m5stack.com/en/homeassistant/components/sensor/unit_ir)
- [ESPHome: Remote Transmitter](https://esphome.io/components/remote_transmitter/)
- [ESPHome: Setting up IR devices](https://esphome.io/guides/setting_up_rmt_devices/)
- [Community guide: faking an IR remote with ESPHome](https://community.home-assistant.io/t/faking-an-ir-remote-control-using-esphome/369071)
