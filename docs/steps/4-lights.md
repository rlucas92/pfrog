# Step 4: Set up light control

[Back to the guide](../guide.md) · Previous: [Step 3](3-frame.md) · Next: [Step 5: Free-form voice](5-whisper.md)

**Goal:** switch the remote-controlled lights from Home Assistant, and by voice once step 2 is done.

**Checked:** against the Home Assistant, ESPHome and M5Stack documentation on 18 Dec 2026 (Home Assistant 2026.12 era, ESPHome 2026.12.1). Nothing here has been run on the real hardware, and the YAML sketches are untested.

## Concepts

This step joins an ESPHome board to Home Assistant. These are the ideas it relies on.

| Concept | What it means here | Read more |
| --- | --- | --- |
| ESPHome | You describe the board in YAML. ESPHome compiles it into firmware and you install it on the board. Home Assistant then sees the board's parts as devices | [Getting started with ESPHome](https://esphome.io/install/getting-started/) |
| Native API | How Home Assistant talks to an ESPHome board over Wi-Fi. USB is only used to flash the first time and to power the board | [ESPHome API component](https://esphome.io/components/api/) |
| How an IR remote encodes a command | Each press flashes an infrared LED on and off in a pattern, on a carrier of about 38 kHz. A protocol such as NEC defines the pattern. A code is an address plus a command | [Setting up RMT devices](https://esphome.io/guides/setting_up_rmt_devices/), [Remote transmitter](https://esphome.io/components/remote_transmitter/) |
| Infrared emitter entity | Since Home Assistant 2026.4, an IR transmitter can be an entity of its own. Other integrations send commands through it | [Infrared integration](https://www.home-assistant.io/integrations/infrared) |
| Entities and the template integration | A button, a light and a sensor are all entities. A template light builds a light out of other entities | [Entities](../home-assistant-quickstart.md#entities), [Template integration](https://www.home-assistant.io/integrations/template/) |
| Assumed state | IR is one way, so Home Assistant guesses the light's state from the last command it sent. The real remote can put it out of step | [The light, end to end](../home-assistant-quickstart.md#the-light-end-to-end) |
| Areas and Assist | An area groups the light with a room. Exposing the entity lets voice control it | [Where to change voice settings](../home-assistant-quickstart.md#where-to-change-voice-settings), [Areas](https://www.home-assistant.io/docs/organizing/areas/) |

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| M5Stack AtomS3 Lite (C124) | Tiny ESP32-S3 board with Wi-Fi and a built-in IR transmitter LED. Sends codes only; can't learn them. M5Stack's page gives no range figure | [AtomS3 Lite docs](https://docs.m5stack.com/en/core/AtomS3-Lite) |
| USB-C data cable and a spare phone charger | To flash it, then to power it near the lights. USB is power only; the board talks to Home Assistant over Wi-Fi | |
| The lights' remote | To check it's IR, count its keys, and (for route B) identify its codes | |
| Optional: M5Stack Unit IR (U002) | Only to capture codes you can't find. Plugs into the AtomS3 Lite's port with the included cable, no wiring. Receiver (white wire, `IR_RX`) and transmitter (yellow wire, `IR_TX`). M5Stack lists 940 nm, 38 kHz and an effective range of 5 m or less. $3.95 at [Electromaker](https://www.electromaker.io/shop/product/mini-infrared-unit) (listed as "A Pair Of Infrared Photoelectric Sensors From The M5go Kit Family", 14 in stock on 7 Dec 2026). One is enough for all boards | [Unit IR docs](https://docs.m5stack.com/en/unit/Unit_IR), [ESPHome guide](https://docs.m5stack.com/en/homeassistant/components/sensor/unit_ir) |
| Cheaper alternative: bare IR receiver (TSOP38238 or VS1838B) | About $1-2, but needs jumper wires to the board's 3.3V, GND and a spare GPIO. Power it from 3.3V, not 5V, to keep the signal safe for the ESP32 | |

## How it works

There are two routes from the board to a light in Home Assistant. Step 1 picks one.

```mermaid
flowchart LR
    V["Voice or dashboard:<br/>'turn on the lights'"] --> HA["Home Assistant<br/>light entity"]
    HA -- "Wi-Fi (ESPHome API)" --> A["AtomS3 Lite<br/>near the lights"]
    A -. "IR code,<br/>line of sight" .-> L["Lights' IR receiver"]
```

- **Route A (the remote matches a layout):** the board is an infrared emitter. Home Assistant's LED Infrared integration creates the light and knows the codes.
- **Route B (any other remote):** the board has one ESPHome button per code. A template light in Home Assistant wraps the on and off buttons.

## Choices and alternatives

| Decision | Picked | Alternatives | Why |
| --- | --- | --- | --- |
| How the light is made | Route A: [LED Infrared](https://www.home-assistant.io/integrations/led_infrared) if the remote matches a layout. Otherwise route B: template light over ESPHome buttons | A light defined inside ESPHome; SmartIR | See the notes below the table |
| IR hardware | AtomS3 Lite, because it is ordered | Seeed XIAO Smart IR Mate; Broadlink RM4 Mini; Athom boards | See the notes below the table |
| Capturing codes (route B) | Unit IR on the AtomS3 Lite's port | A bare receiver; look the codes up | The Unit IR needs no wiring and moves between boards |
| Fallback if the remote is radio | Broadlink RM4 Pro | Athom RF433 + IR remote | Covers 305-335 MHz and 431-438 MHz (Home Assistant's Broadlink page), so it is not limited to 433 MHz |

**How the light is made.**

- **LED Infrared (route A).** Pros: no codes to find, no template YAML, and you get a light with effects plus buttons for brightness, color and so on. It is rated Platinum and Home Assistant is building its IR support around it. Cons: it needs a remote that matches one of its layouts (10, 13, 21, 24, 40 or 44 keys). The integration is new (introduced in Home Assistant 2026.8). The ESPHome side is marked experimental. Nobody has tried this on the AtomS3 Lite.
- **Template light over buttons (route B).** Pros: works with any NEC remote and uses only long-standing parts. Cons: you find or capture every code, write a button for each, and keep the template light in step.
- **A light defined inside ESPHome.** ESPHome has no IR light platform. The documented parts are a [template output](https://esphome.io/components/output/template/) and a [binary light](https://esphome.io/components/light/binary/), so the board itself would show a light entity. Pros: one entity, no Home Assistant YAML. Cons: on and off only, and you write the logic yourself. Not recommended here.
- **SmartIR.** A community integration, still maintained, installed through HACS as a custom repository. Its [light support](https://github.com/smartHomeHub/SmartIR/blob/master/docs/LIGHT.md) covers on, off, brighter, dimmer, warmer, colder and night, with no RGB colors, and you write a JSON code file. Not worth it here.

**IR hardware.** The AtomS3 Lite stays the pick because it is ordered. It is ESPHome-native, small and cheap, but it only sends, so route B needs a Unit IR or a bare receiver to capture codes, and it has one LED. What the others would have made easier:

- **[Seeed XIAO Smart IR Mate](https://wiki.seeedstudio.com/XIAO_IR_Mate_Smart_IR_Remote/)** ($10.90 on [Seeed's page](https://www.seeedstudio.com/XIAO-Smart-IR-Mate-p-6492.html)): ESP32-C3, three IR LEDs for "360° signal transmission", and a receiver, so it both sends and learns. It ships with ESPHome, and Home Assistant's 2026.4 release post names it as the quickest start for IR.
- **Broadlink RM4 Mini** (about $26 in June 2026, per a price tracker): no firmware work, learns codes from the real remote, and Home Assistant's integration is local. It is closed hardware. Since Home Assistant 2026.5 it can also be an infrared emitter. The RM4 Pro adds radio.
- **[Athom AR01](https://devices.esphome.io/devices/athom-ar01-ir-controller/)**: sends and receives, but ships with Tasmota, so you flash ESPHome yourself. Its price is not confirmed. Athom also sells an [RF433 + IR remote](https://www.athom.tech/blank-1/esphome-rf433-ir-remote-controller) that ships with ESPHome.

## Steps

### 1. Check the remote and pick a route (do this now)

1. Point the remote at your phone's camera and press a button. A flashing purple or white tip on screen means IR. Some phones' main cameras filter IR, so try the front camera if you see nothing.
2. If the remote works from another room or with your hand over its tip, it's radio instead, and this board won't work. The fallback is a Broadlink RM4 Pro (on the parts list), which Home Assistant's Broadlink page says covers 305-335 MHz and 431-438 MHz.
3. Count the keys on the remote and compare its layout with the six on the [LED Infrared page](https://www.home-assistant.io/integrations/led_infrared): 10, 13, 21, 24, 40 and 44 keys. If one matches, use **route A** (steps 3A and 5A). If not, use **route B** (steps 3B, 4B and 5B).

### 2. Flash ESPHome onto the AtomS3 Lite

1. Install the **ESPHome Device Builder** app in Home Assistant (**Settings > Apps**) and open it.
2. Create a new device for the AtomS3 Lite (an ESP32-S3 board) and give it your Wi-Fi details.
3. Connect the board to your computer by USB-C (a data cable) and do the first install. This hub is reached over plain `http://`, and browsers only allow serial access from a secure context (HTTPS). A maintainer's comment on the Home Assistant forum (25 Jul 2026) says what happens: over plain HTTP the dashboard fetches the compiled firmware into your browser, opens web.esphome.io (which is HTTPS) and hands the firmware to that tab. So expect a new tab, and use Chrome or Edge. This comes from that comment, not from the official ESPHome docs, which don't cover it. The button wording may differ in your version. If it fails, the same thread says you can download the firmware file and flash it with ESPTool or the ESPHome command line.
4. If the board isn't detected, hold its reset button until the internal green LED lights up, then release it. M5Stack says this puts it into download mode and gives no hold time.
5. Once it's on Wi-Fi, Home Assistant discovers it under the ESPHome integration. Later updates go over Wi-Fi.

### 3A. Route A: add the infrared emitter

Add an IR transmitter and an infrared entity to the board's configuration. This sketch is built from the ESPHome [IR/RF proxy](https://esphome.io/components/ir_rf_proxy/) and [Remote transmitter](https://esphome.io/components/remote_transmitter/) pages and is untested:

```yaml
remote_transmitter:
  id: ir_tx
  pin: GPIO4              # the board's IR LED; see the note below
  carrier_duty_percent: 50%

infrared:
  - platform: ir_rf_proxy
    name: IR Transmitter
    remote_transmitter_id: ir_tx
```

- **The pin.** M5Stack's AtomS3 Lite page names the IR LED but gives no pin number in text (its pin map is an image). GPIO4 comes from the [ESPHome device page for this board](https://devices.esphome.io/devices/m5stack-atoms3-lite/), a community-maintained page, which says the board "has a built-in IR LED on GPIO4".
- **Experimental.** ESPHome marks the `infrared` component experimental and says its API may change without notice.
- **Optional receiver.** If the Unit IR stays plugged in, the same page shows a `remote_receiver` with an `infrared` entry that has `receiver_frequency: 38kHz` and `remote_receiver_id`. Home Assistant then gets a receiver entity, and LED Infrared can fire an event when you press a key on the real remote.

### 3B. Route B: add the IR transmitter and one button per key

Add the same `remote_transmitter` block (without the `infrared` part), then one template button per remote key, using the [NEC action](https://esphome.io/components/remote_transmitter/). The address and command below are placeholders. Replace them with your remote's codes (step 4B). Untested:

```yaml
remote_transmitter:
  pin: GPIO4              # see the pin note in step 3A
  carrier_duty_percent: 50%

button:
  - platform: template
    name: "Lights on"
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x00FF
          command: 0x02FD
```

Add buttons for off, brighter and so on in the same way. `command_repeats` (1 to 10) repeats the code in one send.

### 4B. Route B: find the remote's codes

Many cheap LED light remotes use the NEC protocol, but the codes differ between remotes, so use your own remote's codes. Published tables exist: for example one [24-key table](https://gist.github.com/elisaado/49022541be4d84c5cf4818e81af3e01f) lists ON as `0xF7C03F` and OFF as `0xF740BF`, and an [ESPHome forum thread](https://community.home-assistant.io/t/magichome-with-ir-working-using-esphome/182555) shows two remotes of the same style with different addresses and commands. The 24-key gist doesn't say "NEC", and no 44-key table has been checked. Two routes:

- **Look them up:** search for your remote's model or its button layout, and test each code on the lights.
- **Capture them:** plug the M5Stack Unit IR into the AtomS3 Lite's port, have ESPHome log the codes as you press each remote button, then copy them into the buttons.

To capture with the Unit IR:

1. Add a receiver to the board's ESPHome configuration. The AtomS3 Lite's port is Grove-compatible (M5Stack calls it HY2.0-4P). M5Stack's own example puts the Unit IR receiver (white wire) on GPIO1:

   ```yaml
   remote_receiver:
     pin: GPIO1
     dump: all
   ```

   If the log shows nothing useful when you press the remote, try `inverted: true` on the pin. M5Stack's example doesn't use it. Neither setting has been tested here.
2. Install the update, open the device's logs in ESPHome Device Builder, and press each remote button from about 30 cm away, pointed at the Unit IR.
3. Note the decoded line for each button (for example `Received NEC: address=0x..., command=0x...`) and copy the values into that button's NEC action.
4. Remove the receiver section, install again, and unplug the Unit IR. It can then be used to capture codes for the next board.

The board's own IR LED stays the transmitter. The Unit IR also has its own IR LED on the yellow wire (GPIO2 in M5Stack's example), which can be a second transmitter if it's ever useful.

### 5A. Route A: add the light in Home Assistant

1. Open **Settings > Devices & services > Add integration**, search for **LED Infrared**, and choose your remote's layout. Then select the board's infrared emitter. Optionally select a receiver.
2. The integration creates a light, plus buttons for brightness, color and similar keys, depending on the layout.
3. Name the light, give it an area (for example "living room lights"), and expose it to Assist. Speech-to-Phrase picks up the name automatically.
4. Try it from the dashboard, then say "Okay Nabu, turn on the living room lights".

The integration page says it works one way, so Home Assistant can't read the light's real state.

### 5B. Route B: make it a light in Home Assistant

1. Wrap the on and off buttons in a template light so Assist treats it as a light. The YAML is in [The light, end to end](../home-assistant-quickstart.md#the-light-end-to-end). IR has no feedback, so Home Assistant assumes the state it last sent.
2. Name it and give it an area (for example "living room lights"), and expose it to Assist.
3. Try it from the dashboard, then say "Okay Nabu, turn on the living room lights".

### 6. Place the board

M5Stack gives no range figure for the AtomS3 Lite's LED, and it is a single small LED. Start close, with a clear line of sight, aimed straight at the lights' IR receiver, on USB power. Move away in steps and find where it stops working. If it misses, move it closer before changing anything else.

It doesn't need to be near the hub or plugged into it: any USB charger works, because Home Assistant reaches it over Wi-Fi. That also applies to a first board placed next to the hub.

### 7. Adding more boards later

IR needs line of sight, so lights in other spots or rooms each need their own AtomS3 Lite (C124, $7.69 at Electromaker on 7 Dec 2026).

1. Flash each one with ESPHome as in step 2, with its own name (for example `ir-bedroom`).
2. Power it from a USB charger near its lights. No USB link to the hub is needed, and wireless-USB or USB-over-network adapters would only add cost and unreliability.
3. Route B only: capture or look up that remote's codes (step 4B); the same Unit IR can be moved between boards.
4. Make a light entity for it (step 5A or 5B) and give it the right area.

Boards that send the same codes can share one configuration through ESPHome [packages](https://esphome.io/components/packages/) or [substitutions](https://esphome.io/components/substitutions/), changing only the name.

## Done when

- [ ] The AtomS3 Lite shows as online in Home Assistant
- [ ] The dashboard turns the lights on and off from where the board will live
- [ ] The voice command works (after step 2)
- [ ] A backup is taken

## Troubleshooting

| Problem | Try |
| --- | --- |
| Lights don't respond | Move the board closer and aim it straight at the receiver. In route B, try the code with a few `command_repeats` |
| Some buttons work, others don't | The codes may be from a different code set; capture them from the real remote. In route A, check you chose the right layout |
| Board not detected for flashing | Use a data cable, use Chrome or Edge, and enter download mode (hold reset until the green LED lights) |
| The install button does nothing or asks for HTTPS | The hub is on plain HTTP. See step 2: the dashboard should hand the firmware to web.esphome.io. If it doesn't, download the firmware file and flash it another way |
| No infrared entity in route A | Check the board is online, the `infrared` block is in the configuration, and your Home Assistant is 2026.4 or newer |
| Light state wrong in Home Assistant | Expected after using the real remote, which Home Assistant can't see |
| Nothing logged while capturing codes | Check the Unit IR is in the port, try with `inverted: true` on the pin, and hold the remote closer |

## Ideas to try next

- More keys as buttons: brightness, color and effect keys, using [template buttons](https://esphome.io/components/button/template/), or the extra buttons LED Infrared creates in route A.
- A scene such as "evening", using the [scene integration](https://www.home-assistant.io/integrations/scene/).
- Turn the light on at sunset with a [sun trigger](https://www.home-assistant.io/docs/automation/trigger/#sun-trigger) and an offset.
- Use the board's own button to toggle the light, as a [GPIO binary sensor](https://esphome.io/components/binary_sensor/gpio/).
- Other IR devices: an air conditioner through [climate_ir](https://esphome.io/components/climate/climate_ir/), or a TV or fan with raw or protocol actions from [Remote transmitter](https://esphome.io/components/remote_transmitter/).

## References

- [AtomS3 Lite docs](https://docs.m5stack.com/en/core/AtomS3-Lite)
- [Unit IR docs](https://docs.m5stack.com/en/unit/Unit_IR) · [Unit IR ESPHome notes (M5Stack)](https://docs.m5stack.com/en/homeassistant/components/sensor/unit_ir)
- [ESPHome: Remote Transmitter](https://esphome.io/components/remote_transmitter/)
- [ESPHome: Remote Receiver](https://esphome.io/components/remote_receiver/)
- [ESPHome: Setting up RMT devices](https://esphome.io/guides/setting_up_rmt_devices/)
- [ESPHome: Infrared component](https://esphome.io/components/infrared/) · [IR/RF Proxy](https://esphome.io/components/ir_rf_proxy/) (experimental)
- [Home Assistant: Infrared](https://www.home-assistant.io/integrations/infrared) · [LED Infrared](https://www.home-assistant.io/integrations/led_infrared) · [2026.4 release post](https://www.home-assistant.io/blog/2026/04/01/release-20264/)
- [Home Assistant: Template integration](https://www.home-assistant.io/integrations/template/) · [Broadlink](https://www.home-assistant.io/integrations/broadlink/)
- [Forum comment on flashing over plain HTTP (maintainer, 25 Jul 2026)](https://community.home-assistant.io/t/concern-about-esphome-usb-flashing-now-requiring-an-online-web-flasher/1018443/11) · [ESP Web Tools](https://esphome.github.io/esp-web-tools/)
- [Community guide: faking an IR remote with ESPHome](https://community.home-assistant.io/t/faking-an-ir-remote-control-using-esphome/369071)
