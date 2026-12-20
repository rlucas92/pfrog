# Home Assistant quickstart

[Back to the guide](guide.md)

This page explains the Home Assistant ideas the build steps rely on, for someone who writes software but is new to Home Assistant. It covers only what this project uses: the hub, voice, the frame and the IR lights. It isn't a full tour.

It was written from the documentation and checked against the Home Assistant 2026.12 docs on 18 Dec 2026. Its frame examples were changed on 19 Dec 2026, when step 3 moved to BLOOMIN8's own integration. The menu paths and YAML here have not been tried on the hub. Home Assistant renames things often, so see [Old names you will meet](#old-names-you-will-meet) when a blog post doesn't match your screen.

## The short version

Home Assistant is an event-driven application built around three pieces:

- **A state machine.** A key-value store with one record per entity: `sensor.living_room_bloomin8_e_ink_canvas_battery` is `87`, `light.living_room_lights` is `on`.
- **Actions.** Named procedures you can call, such as `light.turn_on`. Think of them as the write API.
- **An event bus.** Every state change fires an event. Automations subscribe to those events.

Integrations are the plugins that feed this core. Each one talks to something outside (a board, an app, a web service), writes states for its entities, and handles the actions for them. Everything you interact with (dashboards, automations, voice) is a client that reads states and performs actions.

```mermaid
flowchart LR
    subgraph Outside["Outside Home Assistant"]
        Dev["Devices and services<br/>AtomS3 Lite, frame, weather"]
        Apps["Apps<br/>Speech-to-Phrase, Piper,<br/>Assist Satellite"]
    end
    subgraph Core["Home Assistant"]
        Int["Integrations<br/>ESPHome, Wyoming Protocol,<br/>BLOOMIN8"]
        SM["State machine<br/>one state per entity"]
        AR["Actions<br/>light.turn_on, button.press"]
        Bus["Event bus"]
    end
    Clients["Dashboards, automations,<br/>scripts, Assist"]
    Dev <--> Int
    Apps <--> Int
    Int -- "write states" --> SM
    AR -- "handled by" --> Int
    SM -- "changes fire events" --> Bus
    Bus -- "trigger" --> Clients
    Clients -- "read" --> SM
    Clients -- "perform" --> AR
```

## Core concepts

| Concept | What it is | In this project | Docs |
| --- | --- | --- | --- |
| Integration | Code inside Home Assistant that connects it to a device, app or service. Each has a unique name, its domain | ESPHome, Wyoming Protocol, System Monitor, the weather integration, BLOOMIN8's integration for the frame (a custom integration) | [Concepts](https://www.home-assistant.io/getting-started/concepts-terminology/) · [Integrations list](https://www.home-assistant.io/integrations/) |
| Device | A physical or logical unit that groups entities | The AtomS3 Lite, the voice satellite, the frame | [Concepts](https://www.home-assistant.io/getting-started/concepts-terminology/) |
| Entity | One thing Home Assistant tracks or controls, with a state | A battery sensor, a light, a button that sends one IR code | [Entities and domains](https://www.home-assistant.io/docs/configuration/entities_domains/) |
| State and attributes | The entity's current value as text, plus a dictionary of extra data | `on`, `87`, a timestamp; attributes such as the unit or friendly name | [State objects](https://www.home-assistant.io/docs/configuration/state_object/) |
| Action | Something Home Assistant can do, named `domain.name`, with a target and data | `light.turn_on`, `button.press`, `assist_satellite.announce` | [Performing actions](https://www.home-assistant.io/docs/automation/action/) |
| Area, floor, label | Ways to group devices and entities. Areas are rooms. Voice commands use them ("turn on the living room lights") | The area you give each IR board and satellite | [Concepts](https://www.home-assistant.io/getting-started/concepts-terminology/) |
| Automation | Steps that run by themselves: a trigger, optional conditions, then actions | A custom voice command (see below) | [Automation basics](https://www.home-assistant.io/docs/automation/basics/) |
| Script | A saved list of steps with no trigger. You run it yourself, or an automation does | Not used yet | [Concepts](https://www.home-assistant.io/getting-started/concepts-terminology/) |
| Helper | A virtual entity you create inside Home Assistant, with no device behind it | Not used yet. The template light is similar: an entity with no device of its own | [Glossary](https://www.home-assistant.io/docs/glossary/) |
| Template | A Jinja2 expression used where a fixed value won't do | Spoken replies, the template light | [Templating](https://www.home-assistant.io/docs/templating/) |
| App | A separate program that Home Assistant OS runs next to Home Assistant | Speech-to-Phrase, Piper, Assist Satellite, ESPHome Device Builder, File editor | [Apps](https://www.home-assistant.io/common-tasks/os/apps/) |
| Dashboard | The pages you see in the browser or phone app, made of cards that show and control entities | The default dashboard | [Dashboards](https://www.home-assistant.io/dashboards/) |

### Entities

Yes, entities are the central idea. Almost everything you see or control is one, and the rest of the system is built on them.

- **The ID has two parts:** `domain.object_id`. In `sensor.living_room_bloomin8_e_ink_canvas_battery`, `sensor` is the domain (the entity type) and `frame_battery` is the object ID. Renaming an entity in the interface doesn't change its ID.
- **The domain decides what you can do with it.** A `sensor` is read-only. A `light` accepts `light.turn_on`. A `button` accepts `button.press`, and its state is the time it was last pressed. A `switch` accepts `switch.turn_on` and `switch.turn_off`.
- **The state is always text**, even when it looks like a number. Extra data lives in attributes.
- **An integration creates entities for you.** One device usually brings several. A frame named `Frame` in step 3 brings `sensor.living_room_bloomin8_e_ink_canvas_battery`, `button.living_room_bloomin8_e_ink_canvas_wake_bluetooth`, `select.living_room_bloomin8_e_ink_canvas_max_idle_time` and more.
- **Entities can be disabled.** Many integrations create some entities switched off. If your CPU and fan sensors came from [System Monitor](https://www.home-assistant.io/integrations/systemmonitor/), that is why you had to enable them: its docs say all its entities are disabled by default. They list "Processor temperature", "Processor use" and "Fan speed".

To browse them, go to **Settings > Devices & services > Entities**. To see the raw state and attributes of any entity, go to **Settings > Tools > States**.

### Integrations and apps are different things

This is the usual early confusion, and this project has several pairs.

- An **integration** runs inside Home Assistant and provides entities and actions.
- An **app** is a separate program, in its own container, that Home Assistant OS starts and stops. By itself it provides no entities.

They often come in pairs: the app does the work and an integration connects Home Assistant to it.

| App (the program) | Integration (the connection) |
| --- | --- |
| Speech-to-Phrase, Piper, Whisper | [Wyoming Protocol](https://www.home-assistant.io/integrations/wyoming/) |
| Assist Satellite | [ESPHome](https://www.home-assistant.io/integrations/esphome/): the app presents itself as an ESPHome device |
| ESPHome Device Builder (builds and flashes firmware) | [ESPHome](https://www.home-assistant.io/integrations/esphome/) (talks to the flashed boards) |

So "install the app, then accept the integration it offers" in the step pages is two separate things happening.

A **custom integration** is one that doesn't ship with Home Assistant, such as BLOOMIN8's integration for the frame. It is published "at their own risk" and the Home Assistant project doesn't support it.

### Actions

An action is a call with a name, a target and optional data. This is the documentation's own example:

```yaml
action: light.turn_on
target:
  entity_id: light.bedroom
data:
  brightness: 100
```

The target can be an entity, a device, an area, a floor or a label. Try any action by hand under **Settings > Tools > Actions**. Posts written before 2024.8 call actions "services" and write `service:` in place of `action:`.

### Interface or YAML

Most things are set up in the interface, and Home Assistant stores them itself. A few are still set in `configuration.yaml`. In this project those are the frame's shell and RESTful commands (step 3), the template light (if step 4 needs one), and YAML custom sentences. Settings keep moving from the file to the interface: the web port was set there until 2026.8, and is now under **Settings > System > Network**.

- Edit the file with the **File editor** or **Studio Code Server** app.
- Keep secrets out of it: write a line such as `api_key: !secret weather_api_key` and put the value in `secrets.yaml`. See [storing secrets](https://www.home-assistant.io/docs/configuration/secrets/).
- After a change, go to **Settings > Tools > YAML**. Check the configuration there, then reload the part you changed. If it isn't in the reload list, restart Home Assistant.

## How a light differs from the voice assistant

A light is an **entity**: one record in the state machine, with a state and a set of actions. The voice assistant is not an entity. It is a **pipeline**, a chain of stages that turns audio into an action. Voice is one more client of the same actions the dashboard uses.

```mermaid
flowchart TD
    subgraph Voice["Voice: a pipeline of stages"]
        W["1. Wake word<br/>Assist Satellite app"] --> STT["2. Speech-to-text<br/>Speech-to-Phrase"]
        STT --> CA["3. Conversation agent<br/>matches the sentence to an intent"]
        CA --> TTS["4. Text-to-speech<br/>Piper speaks the reply"]
    end
    Dash["Dashboard"] --> Act
    Auto["Automation"] --> Act
    CA -- "intent: HassTurnOn" --> Act["Action: light.turn_on"]
    Act --> L["light entity<br/>template light"]
    L -- "button.press" --> B["button entities<br/>from the AtomS3 Lite"]
    B -- "ESPHome API over Wi-Fi" --> IR["AtomS3 Lite sends the IR code"]
```

| | A light | The voice assistant |
| --- | --- | --- |
| What it is | An entity | A pipeline: a named set of engines, called an assistant |
| Has a state | Yes: `on` or `off` | No. The satellite device has one (idle, listening, processing, responding) |
| How you use it | Perform `light.turn_on` or `light.turn_off` on it | Speak or type a sentence. It ends by performing an action on an entity |
| Where it comes from | An integration | Apps for each stage, joined under **Settings > Voice assistants** |
| What it needs to work | The device to be reachable | Every stage to work, and the target entity to be exposed to Assist |

### The light, end to end

Step 4 has two routes to a light. If the remote matches a layout that Home Assistant's [LED Infrared](https://www.home-assistant.io/integrations/led_infrared/) integration knows, the board is set up as an infrared emitter (an entity other integrations send through), and that integration creates the light for you. There is nothing more to write.

For any other remote, step 4 builds the light in two layers, because the board only knows how to send codes. The rest of this section, and the diagram above, describe that route.

1. **ESPHome on the AtomS3 Lite** defines one button per remote key. The ESPHome integration keeps a connection open to the board, and each button appears in Home Assistant as a `button` entity.
2. **A template light** in Home Assistant wraps the on and off buttons, so the rest of the system sees a `light`. It shows as a light on the dashboard, and "turn on the living room lights" works by voice.

A sketch of the second layer. The entity IDs are examples: copy the real ones from **Settings > Devices & services > Entities** once the board is set up.

```yaml
template:
  - light:
      - name: "Living room lights"
        unique_id: living_room_lights
        turn_on:
          - action: button.press
            target:
              entity_id: button.ir_living_room_lights_on
        turn_off:
          - action: button.press
            target:
              entity_id: button.ir_living_room_lights_off
```

The `unique_id` lets you give the light an area and change its settings in the interface. With no `state` template the light is optimistic: Home Assistant assumes the last command worked, since IR gives no feedback. The [Template integration page](https://www.home-assistant.io/integrations/template/) has the full list of light options.

### The voice pipeline, stage by stage

| Stage | Done by | Runs in | Notes |
| --- | --- | --- | --- |
| 1. Wake word | Assist Satellite app | The app, on the hub | It listens to the ReSpeaker and detects the wake word itself |
| 2. Speech-to-text | Speech-to-Phrase | Its app, reached through Wyoming Protocol | Closed-ended: it only transcribes sentences it has been trained on |
| 3. Conversation agent | The built-in agent, named Home Assistant | Home Assistant | Matches the text to an intent such as `HassTurnOn` or `HassGetWeather`, then performs the action |
| 4. Text-to-speech | Piper | Its app, reached through Wyoming Protocol | Turns the reply text into audio |
| 5. Playback | Assist Satellite app | The app, on the hub | Plays the audio through the ReSpeaker to the speaker |

Three things follow from this:

- **Typing skips stages 1, 2, 4 and 5.** Typing into Assist tests only the conversation agent. That is why the guide says to test by typing first.
- **A spoken command has two gates.** Speech-to-Phrase must know the sentence, and the conversation agent must match it to an intent on an exposed entity. A command that works typed but not spoken failed at the first gate.
- **The satellite is a device with entities.** Automations can use it: `assist_satellite.announce` makes it speak a message. See the [Assist satellite integration](https://www.home-assistant.io/integrations/assist_satellite/).

## Where to change voice settings

| To do this | Go to |
| --- | --- |
| Change the speech engines, the voice or the language | **Settings > Voice assistants**, then select the assistant |
| Choose which entities voice can control | **Settings > Voice assistants**, the "entities exposed" count at the bottom of the Assist card, then **Expose entities**. For one entity: open it, select **Settings** at the upper right, then **Voice assistants** |
| Give an entity another spoken name | Open the entity, select **Settings**, then **Voice assistants**, then **Add alias** under Aliases |
| Give an area or floor another spoken name | **Settings > Areas, labels & zones**, edit the area or floor, then **Add alias** |
| Change the wake word | The satellite's device page under **Settings > Devices & services > ESPHome**, in the **Wake Word** select |
| Change the mic, speaker or mic gain | **Settings > Apps > Assist Satellite**, in its configuration |
| Add a new command | An automation with a **Sentence** trigger (below) |
| See why a command failed | **Settings > Voice assistants**, the three dots next to the assistant, then **Debug** |
| Check how a sentence is understood without running it | **Settings > Tools > Assist** |

### Wake word

The Assist Satellite app holds two wake words. Change either one in the **Wake Word** selects on the satellite's device page. The [project's README](https://github.com/OHF-Voice/linux-voice-assistant) says the change takes effect at once.

The app's `wake_word` and `wake_word_2` options set the wake words it starts with before any are saved. The default is `okay_nabu`. The README lists these bundled models: `okay_nabu`, `alexa`, `hey_jarvis`, `hey_mycroft`, `hey_morgan`, `hey_luna`, `hey_home_assistant`, `okay_computer` and `choo_choo_homie`. The [app's documentation](https://github.com/OHF-Voice/apps/blob/main/assist_satellite/DOCS.md) says where to put a custom model. To train one, see [your own wake words](steps/optional-wake-words.md).

You can ignore the **Add streaming wake word** setting on the assistant. It is for satellites that send audio to the hub for wake word detection, and this app detects the wake word itself. [About wake words](https://www.home-assistant.io/voice_control/about_wake_word/) explains the two approaches.

The app is experimental, so read its documentation for the current options.

### Adding a command

The quickest way is an automation with a sentence trigger. In **Settings > Automations & scenes**, create an automation, choose **Sentence** as the trigger, and add the action **Set conversation response** for the spoken reply.

The same thing in YAML, as a sketch that shows the next picture on the frame. It assumes the frame is awake. [Step 3](steps/3-frame.md#10-next-picture-by-voice) has the full version, which wakes it first:

```yaml
alias: "Voice: next picture"
triggers:
  - trigger: conversation
    command:
      - "(next|new) (picture|photo) [on the frame]"
actions:
  - action: bloomin8_eink_canvas.show_next
    target:
      entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
  - set_conversation_response: "Here comes the next one"
```

In a sentence, `[word]` is optional, `(a|b)` gives alternatives, and `{name}` captures a wildcard into `trigger.slots.name`. Don't use punctuation. The [sentence trigger page](https://www.home-assistant.io/triggers/conversation/) has the full syntax.

The second way is a sentence file under `config/custom_sentences/en/` with a matching `intent_script:` entry. Use it when you want a reusable intent with typed slots. See [custom sentences in YAML](https://www.home-assistant.io/voice_control/custom_sentences_yaml/).

**Speech-to-Phrase must learn the sentence too.** This describes version 2 of the app, from the OHF-Voice repository, which step 2 installs. The older version 1 in the built-in store has no web interface. The [current app's documentation](https://github.com/OHF-Voice/apps/blob/main/speech-to-phrase/DOCS.md) says it builds its sentences from built-in commands you enable in its web interface, custom sentences you write there, names from Home Assistant, and the sentence triggers in your automations. It re-trains when you save in its web interface. If a new command works typed but not spoken, open the app's web interface and save again. Your installed version may differ from that page, so check the app's own **Documentation** tab.

Before adding a command, check it isn't already built in. Weather, date and time, timers and lights are. See [built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/).

## Tools for finding out what is going on

| Tool | Where | Use it to |
| --- | --- | --- |
| States | **Settings > Tools > States** | See any entity's state and attributes |
| Actions | **Settings > Tools > Actions** | Perform an action by hand, with a YAML view of the call |
| Template | **Settings > Tools > Template** | Try a Jinja2 template against live states |
| Events | **Settings > Tools > Events** | Watch events as they fire |
| Assist | **Settings > Tools > Assist** | See which intent a sentence matches |
| Pipeline debug | **Settings > Voice assistants**, three dots, **Debug** | See each stage of a voice command and where it stopped |
| Logs | **Settings > System > Logs** | Read Home Assistant's log. For more detail on one integration, open it under **Settings > Devices & services** and choose **Enable debug logging** from the menu |
| App logs | **Settings > Apps**, the app, its log | Read what Speech-to-Phrase, Piper or the satellite printed |

The **Terminal & SSH** app gives a shell on the hub, where `ha core logs --follow` tails the log.

Home Assistant also has a REST API and a WebSocket API over the same states and actions, if you ever want to script against it. See the [REST API docs](https://contributors.home-assistant.io/core/internals/rest-api/).

## Old names you will meet

| Now | Older name | Notes |
| --- | --- | --- |
| Action | Service | Renamed in 2024.8. Old YAML uses `service:` |
| App | Add-on | Renamed in 2026.2. The docs say "apps, formerly known as add-ons" |
| **Settings > Tools** | Developer tools | Moved into Settings in 2026.2 and renamed Tools in 2026.8. Older posts show it in the sidebar |
| Marketplace | HACS | The [HACS site](https://www.hacs.xyz/) says HACS is built into Home Assistant as the Marketplace from 2026.11, under **Settings > Marketplace**. There is nothing to install: the "Get HACS" app in older guides is only for 2026.10 and earlier |
| Dashboards | Lovelace | Lovelace was the code name |
| **Settings > System > Network**, HTTP server | `http:` in `configuration.yaml` | Moved in 2026.8. Home Assistant OS now serves on port 80 by default, so new installs need no `:8123`. An `http:` block in the file is ignored. See the [HTTP integration](https://www.home-assistant.io/integrations/http/) |
| Assistant | Pipeline, voice assistant | The interface says assistant. The developer docs say pipeline |
| `contributors.home-assistant.io` | `developers.home-assistant.io` | Old developer-docs links redirect |

## Where to read next

Start here:

- [Concepts and terminology](https://www.home-assistant.io/getting-started/concepts-terminology/): the official ten-minute version of this page
- [Glossary](https://www.home-assistant.io/docs/glossary/): one-line definitions for every term
- [Assist overview](https://www.home-assistant.io/voice_control/): how the voice pieces fit together
- [Troubleshooting Assist](https://www.home-assistant.io/voice_control/troubleshooting/): the debug view and the sentence parser

For the engineer in you:

- [Architecture: the big picture](https://contributors.home-assistant.io/architecture/big-picture/) and [the core](https://contributors.home-assistant.io/architecture/core/): the event loop, state machine, event bus and action registry
- [Assist pipelines](https://contributors.home-assistant.io/core/internals/assist-pipelines/): the pipeline stages and the events each one emits
- [Built-in intents](https://contributors.home-assistant.io/core/internals/built-in-intents/) and the [sentence definitions](https://github.com/OHF-Voice/intents/tree/main/sentences): exactly what Assist understands out of the box
- [Creating an integration](https://contributors.home-assistant.io/core/integrations/create/) and [the entity class](https://contributors.home-assistant.io/core/entities/entity-class/): for when this repository grows its own integration

Reference, when you need it:

- [Automation triggers](https://www.home-assistant.io/docs/automation/trigger/) · [Templating](https://www.home-assistant.io/docs/templating/) · [The configuration.yaml file](https://www.home-assistant.io/docs/configuration/)
- [Exposing entities to Assist](https://www.home-assistant.io/voice_control/voice_remote_expose_devices/) · [Aliases](https://www.home-assistant.io/voice_control/aliases/) · [Custom sentences](https://www.home-assistant.io/voice_control/custom_sentences/)
- [ESPHome integration](https://www.home-assistant.io/integrations/esphome/) · [Light](https://www.home-assistant.io/integrations/light/) · [Button](https://www.home-assistant.io/integrations/button/) · [Template](https://www.home-assistant.io/integrations/template/)
- [Tools](https://www.home-assistant.io/docs/tools/dev-tools/) · [Troubleshooting your configuration](https://www.home-assistant.io/docs/configuration/troubleshooting/)
- [Home Assistant community forum](https://community.home-assistant.io/): the best place to search for a specific error or device
