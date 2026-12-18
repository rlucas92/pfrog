# Step 4: Set up light control

[Back to the guide](../guide.md) · Previous: [Step 3](3-frame.md) · Next: [Step 5: Free-form voice](5-whisper.md)

**Goal:** switch the remote-controlled lights from Home Assistant, and by voice once step 2 is done.

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| M5Stack AtomS3 Lite (C124) | Tiny ESP32-S3 board with Wi-Fi and a built-in IR LED. Sends codes only; can't learn them | [AtomS3 Lite docs](https://docs.m5stack.com/en/core/AtomS3-Lite) |
| USB-C cable and a spare phone charger | To flash it, then to power it near the lights. USB is power only; the board talks to Home Assistant over Wi-Fi | |
| The lights' remote | To check it's IR, and to identify its codes | |
| Optional: M5Stack Unit IR (U002) | Only if the codes can't be found online. Plugs into the AtomS3 Lite's Grove port with the included cable, no wiring. $3.95 at [Electromaker](https://www.electromaker.io/shop/product/mini-infrared-unit) (listed as "A Pair Of Infrared Photoelectric Sensors From The M5go Kit Family", 14 in stock on 7 Dec 2026). One is enough for all boards | [Unit IR docs](https://docs.m5stack.com/en/unit/Unit_IR), [ESPHome guide](https://docs.m5stack.com/en/homeassistant/components/sensor/unit_ir) |
| Cheaper alternative: bare IR receiver (TSOP38238 or VS1838B) | About $1-2, but needs jumper wires to the board's 3.3V, GND and a spare GPIO. Power it from 3.3V, not 5V, to keep the signal safe for the ESP32 | |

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
- **Capture them:** plug the M5Stack Unit IR into the AtomS3 Lite's Grove port, have ESPHome log the codes as you press each remote button, then copy them into the buttons.

To capture with the Unit IR:

1. Add a receiver to the board's ESPHome configuration. On the AtomS3 Lite's Grove port, the Unit IR's receiver (white wire) is on GPIO1:

   ```yaml
   remote_receiver:
     pin:
       number: GPIO1
       inverted: true
     dump: all
   ```

   If nothing shows up in the logs, try removing `inverted: true`; M5Stack's own example leaves it out.
2. Install the update, open the device's logs in ESPHome Device Builder, and press each remote button from about 30 cm away, pointed at the Unit IR.
3. Note the decoded line for each button (for example `Received NEC: address=0x..., command=0x...`) and copy the values into that button's transmit action.
4. Remove the receiver section, install again, and unplug the Unit IR. It can then be used to capture codes for the next board.

The board's own IR LED (GPIO4) stays the transmitter. The Unit IR also has its own IR LED on GPIO2 (yellow wire), which can be used as a second transmitter if it's ever useful.

### 5. Make it a light in Home Assistant

1. Wrap the on and off buttons in a light entity (a template light), so Assist treats it as a light. IR has no feedback, so Home Assistant assumes the state it last sent.
2. Name it and give it an area (for example "living room lights"), and expose it to Assist. Speech-to-Phrase picks up the name automatically.
3. Try it from the dashboard, then say "Okay Nabu, turn on the living room lights".

### 6. Place the board

Put it within about 2 m of the lights, aimed straight at their IR receiver, on USB power. If it misses, move it closer before changing anything else.

It doesn't need to be near the hub or plugged into it: any USB charger works, because Home Assistant reaches it over Wi-Fi. That also applies to a first board placed next to the hub.

### 7. Adding more boards later

IR needs line of sight, so lights in other spots or rooms each need their own AtomS3 Lite (C124, $7.69 at Electromaker on 7 Dec 2026).

1. Flash each one with ESPHome as in step 2, with its own name (for example `ir-bedroom`).
2. Power it from a USB charger near its lights. No USB link to the hub is needed, and wireless-USB or USB-over-network adapters would only add cost and unreliability.
3. Capture or look up that remote's codes (step 4); the same Unit IR can be moved between boards.
4. Make a light entity for it (step 5) and give it the right area.

Boards that send the same codes can share one configuration through ESPHome packages or substitutions, changing only the name.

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
| Nothing logged while capturing codes | Check the Unit IR is in the Grove port, try without `inverted: true`, and hold the remote closer |

## References

- [AtomS3 Lite docs](https://docs.m5stack.com/en/core/AtomS3-Lite)
- [Unit IR docs](https://docs.m5stack.com/en/unit/Unit_IR) · [Unit IR ESPHome notes (M5Stack)](https://docs.m5stack.com/en/homeassistant/components/sensor/unit_ir)
- [ESPHome: Remote Transmitter](https://esphome.io/components/remote_transmitter/)
- [ESPHome: Remote Receiver](https://esphome.io/components/remote_receiver/)
- [ESPHome: Setting up IR devices](https://esphome.io/guides/setting_up_rmt_devices/)
- [Community guide: faking an IR remote with ESPHome](https://community.home-assistant.io/t/faking-an-ir-remote-control-using-esphome/369071)
