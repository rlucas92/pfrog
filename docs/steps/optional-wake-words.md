# Optional: your own wake words

[Back to the guide](../guide.md) · Related: [Step 2: Voice at the hub](2-voice.md)

**Goal:** wake the hub by saying "Penguin Frog" or "Mr Bones" instead of "Okay Nabu".

**Needs:** step 2 working with "Okay Nabu", and a Mac with Apple Silicon (M1 or later) to train on.

**Checked:** against the WakeWord Trainer for Apple Silicon (v49.7: its README, advanced guide and source), the Assist Satellite app's documentation (2.2.2), Linux Voice Assistant (2.2.1) and the Home Assistant docs, on 19 Dec 2026. No model has been trained yet, and nothing here has been run on the hardware.

No ready-made model for either name was found in the two community collections checked ([Tater Wake Words](https://github.com/TaterTotterson/Tater-Wake-Words) and [the Home Assistant wake words collection](https://github.com/fwartner/home-assistant-wakewords-collection)). So you train one model per name on your Mac, then copy two small files per name to the hub.

## Concepts

| Concept | What it means here | Read more |
| --- | --- | --- |
| Wake word model | A small file that does one job: decide whether a moment of sound was your phrase. Each phrase needs its own model | [About wake words](https://www.home-assistant.io/voice_control/about_wake_word/) · [Wake word in the quickstart](../home-assistant-quickstart.md#wake-word) |
| microWakeWord and openWakeWord | Two kinds of model. The Assist Satellite app runs both. Ava on the R1 and ESPHome satellites use microWakeWord, so this page trains that kind | [microWakeWord](https://github.com/kahrendt/microWakeWord) · [openWakeWord](https://github.com/dscripka/openWakeWord) |
| Generated samples | The trainer has computer voices say your phrase many times and learns from those. You don't have to record anything, but your own recordings can help | [Trainer README](https://github.com/TaterTotterson/microWakeWord-Trainer-AppleSilicon) |
| Phrases to reject | Phrases that sound close to yours. The trainer generates those too, so the model learns not to wake for them | [Trainer README](https://github.com/TaterTotterson/microWakeWord-Trainer-AppleSilicon) |
| Cutoff | How sure the model must be before it wakes, from 0 to 1. Higher means fewer false wakes and more missed ones | [Wake Word Sensitivity](https://github.com/OHF-Voice/linux-voice-assistant/blob/main/docs/configuration.md) |
| Wake word slot | The satellite listens for two wake words at once, one per slot. Each slot can have its own assistant | [Assist Satellite documentation](https://github.com/OHF-Voice/apps/blob/main/assist_satellite/DOCS.md) |

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| The hub with voice working | "Okay Nabu" must work first. If it doesn't, a new wake word won't either | [Step 2](2-voice.md) |
| A Mac with Apple Silicon | macOS 13 or later | [The app's settings file](https://github.com/TaterTotterson/microWakeWord-Trainer-AppleSilicon/blob/main/macos/WakeWordTrainer/Resources/Info.plist) |
| Free disk space | The trainer doesn't publish a total. Its reference voices alone are about 3 GB, and speech models, datasets and generated clips come on top. Free up space first, or keep the data on an external drive | [Advanced guide](https://github.com/TaterTotterson/microWakeWord-Trainer-AppleSilicon/blob/main/docs/advanced.md) |
| A Hugging Face account (free) | Only for the trainer's Pocket voices. The **Piper only** voice source doesn't use them | [Advanced guide](https://github.com/TaterTotterson/microWakeWord-Trainer-AppleSilicon/blob/main/docs/advanced.md) |
| A way to copy files to the hub | The Samba share or SSH app | [Installing and managing apps](https://www.home-assistant.io/common-tasks/os/apps/) |

## How it works

```mermaid
flowchart LR
    subgraph Mac["Your Mac: once per wake word"]
        P["Phrase<br/>&quot;mister bones&quot;"] --> G["Generated voices<br/>say it many times"]
        G --> T["Training"]
        T --> F["mister_bones.tflite<br/>mister_bones.esphome.json"]
    end
    F -- "rename the .json,<br/>copy both" --> S["Hub: custom/microwakeword<br/>folder"]
    S --> A["Assist Satellite app<br/>slot 1 and slot 2"]
```

The Mac is only needed for training. After that, the hub detects the wake words by itself.

## Choices and alternatives

| Decision | Picked | Alternatives | Why |
| --- | --- | --- | --- |
| Where to train | **WakeWord Trainer for Apple Silicon**, on your Mac | See the table below | Actively maintained (v49.7, 12 Dec 2026), has a web page instead of code, and makes the two files the hub needs |
| Kind of model | **microWakeWord** | openWakeWord | One model works on the hub, on Ava and on ESPHome satellites. The trainer's openWakeWord model is an `.onnx` file, and the hub's app wants `.tflite` |
| What you type for "Mr Bones" | `mister bones` | `Mr Bones` | The voices read what you type. Spelling it out leaves nothing to guess |
| Which slots | Slot 1 **Mr Bones**, slot 2 **Penguin Frog** | Keep **Okay Nabu** in one slot and use one of yours | There are only two slots, so using both names turns "Okay Nabu" off. You can switch back at any time |
| Where the files go on the hub | The app's `custom/microwakeword` folder | The `custom_wake_words` folder next to `configuration.yaml`. Home Assistant then offers the model to satellites, and you restart Home Assistant after each change | Both are documented. The app's folder needs only an app restart |

Other ways to train, and why they weren't picked:

| Option | Why not |
| --- | --- |
| [Home Assistant's notebook](https://www.home-assistant.io/voice_control/create_wake_word/) on Google Colab | It was the easy route, but people report that it now fails ([openWakeWord issue 331](https://github.com/dscripka/openWakeWord/issues/331), open on 19 Dec 2026). It also makes openWakeWord models only |
| [Community microWakeWord notebook](https://github.com/pafernanr/custom-microwakeword-training-colab) on Google Colab | The fallback if you can't use the Mac. Its author says about 20 minutes on a free Colab GPU. No report from anyone else was found, good or bad |
| [The same trainer for NVIDIA](https://github.com/TaterTotterson/microWakeWord-Trainer-Nvidia-Docker) or [AMD](https://github.com/TaterTotterson/microWakeWord-Trainer-AMD-Docker) | For a computer with one of those graphics cards |
| Asking for the phrase in the [Tater Wake Words](https://github.com/TaterTotterson/Tater-Wake-Words) catalog | Volunteers train requested phrases. No promise of when, and the request and the model are public |

### Are these good wake words?

Home Assistant's advice is a phrase of 3 to 4 syllables that isn't commonly used. Both names have three.

| Name | For | Against |
| --- | --- | --- |
| Penguin Frog | Not a phrase you'd expect in normal talk or on TV | Less natural to say. Test it in the room |
| Mr Bones | Easy to say | "Mister" is an ordinary word, so "Mr Jones" and similar names on TV may wake it. The phrases to reject in step 3 are there for this |

If one of them keeps waking by mistake, train a longer version: "hey Penguin Frog" or "hey Mr Bones".

## Steps

Do steps 2 to 5 for one name, check that it works, then do the other. If something is wrong, you find out before training twice.

### 1. Install the trainer

1. Check your free space in **System Settings > General > Storage** on the Mac.
2. Download the `.dmg` from the [latest release](https://github.com/TaterTotterson/microWakeWord-Trainer-AppleSilicon/releases/latest), install **WakeWord Trainer** and open it.
3. If its page doesn't open by itself, go to `http://127.0.0.1:8789`.
4. If space is short, plug in an external drive and choose **Data & storage > Change Folder…** before you train. Keep the drive connected whenever the trainer runs.

This is community software from one developer, not from Home Assistant. Its page is also reachable by other devices on your home network, because satellites can send it recordings. Quit it when you're done.

### 2. Enter the phrase

1. Choose **Create a wake word**.
2. In **Wake phrase**, type `mister bones` or `penguin frog`.
3. Set **Language** to English, and **English accent emphasis** to the closest match for the people in your home.
4. Leave **TTS source** on **Qwen + Pocket + Piper**, the recommended one. It needs the Pocket voices: follow **More > Pocket setup**, which has you accept the voices' terms and sign in to Hugging Face. To skip that, pick **Piper only**. It is the older route and uses adult voices only.
5. Select **System preview** and listen. If it sounds wrong, change the spelling. This plays your Mac's own voice, so it checks the spelling and not the training voices.
6. Select **Continue**. The phrase is now fixed for this session.

### 3. Choose the model and train

1. On **Recordings**, add nothing for the first try. You can come back with real recordings later.
2. On **Models**, select **MicroWakeWord** and turn the others off.
3. Look at **Phrases to reject**. The box holds **three phrases at most**, one per line, and you can't start training with more. The trainer may have filled it in already. Keep its choices, or swap some for these:

   | For `mister bones` | For `penguin frog` |
   | --- | --- |
   | `mister jones` | `penguin fog` |
   | `mister stones` | `penguin dog` |

   Use whole phrases that sound close. Don't add `mister` or `penguin` alone: your own phrase starts with that sound, so it would teach the model the wrong thing.

4. Continue to **Review**, check the summary and select **Start training**.
5. Keep the Mac plugged in and awake. The trainer doesn't say how long a run takes, and the first one also downloads everything. If it stops partway, start it again: finished downloads are reused.

### 4. Check the result and get the files

1. Open the word and go to **Results & JSON**. Read the quality report: how often it caught the phrase, and how many false wakes per hour it measured. These come from test audio, not from your room.
2. Open **Raw model files & technical details** and download the model, `mister_bones.tflite`. Not `mister_bones.boundary.tflite`, which is a different model that the hub doesn't use.
3. Under the version's **JSON links**, find **ESPHome JSON**, select **View JSON** and save it as `mister_bones.json`. Don't use the **Tater bundle JSON**: the hub's app can't read it.

   The trainer calls this file `mister_bones.esphome.json`. The short name matters if you ever set it in the app's `wake_word` option, which uses the file name.

4. Open `mister_bones.json` in a text editor. Change `wake_word` to the name you want to see in Home Assistant, and check that `model` is the exact name of the `.tflite` file. Leave the rest alone. It looks like this, with your own numbers:

   ```json
   {
     "type": "micro",
     "wake_word": "Mr Bones",
     "author": "<filled in by the trainer>",
     "model": "mister_bones.tflite",
     "trained_languages": ["en"],
     "version": 2,
     "micro": {
       "probability_cutoff": 0.97,
       "sliding_window_size": 5,
       "feature_step_size": 10,
       "tensor_arena_size": 30000,
       "minimum_esphome_version": "2024.7.0"
     }
   }
   ```

For Penguin Frog the files are `penguin_frog.tflite` and `penguin_frog.json`, with `"wake_word": "Penguin Frog"`.

### 5. Copy the files to the hub

1. With the Samba share or SSH app, open the hub's `share` folder and go to `assist_satellite/wakewords/custom/microwakeword`. The full path is `/share/assist_satellite/wakewords/custom/microwakeword`.
2. Copy the `.tflite` and `.json` files into it. Don't use the `internal` folder next to it: the app replaces that one on every start.
3. Go to **Settings > Apps > Assist Satellite** and restart the app.

### 6. Turn them on

1. Go to **Settings > Devices & services > ESPHome** and open the satellite's device page.
2. Leave **Okay Nabu** in the first **Wake Word** select. Set the second one to your new name. Use these selects, not the app's `wake_word` options: those are ignored once a choice has been saved here.
3. Set the second slot's assistant to the one you use now, so the new name does the same things.
4. Say the name, wait for the response sound, then say "what time is it".
5. Leave it like this for a day or two, with normal talk and the TV on, and note any false wakes.
6. When both names have passed, set the first select to **Mr Bones** and the second to **Penguin Frog**. "Okay Nabu" stops working at this point.

### 7. Tune it

Each slot has a **Wake Word Sensitivity** number on the same device page. It is the cutoff, so **a higher number makes it less sensitive**.

| What happens | Do this |
| --- | --- |
| It often misses you | Lower the number by 0.05 and try again |
| It wakes by mistake | Raise the number slightly |
| No number fixes both | Train a new version with real recordings (below) |

The number goes back to the model's own value when you choose another wake word for that slot, so tune after the names are in their final slots.

To train a better version:

1. Record each person in the house saying the name 10 to 20 times, from different distances. That count is a suggestion, not the trainer's. A phone's voice recorder is fine: the trainer takes M4A, MP3 and WAV.
2. Open the word in the trainer, choose **Train a new version**, and add the clips as personal samples.
3. Add recordings of whatever woke it by mistake as negative samples, and put the worst phrases in **Phrases to reject**, still three in total.
4. Train, then repeat steps 4 and 5 with the new files. The new `.json` needs the same rename and the same `wake_word` edit as before.
5. On the satellite's device page, set that slot to **Okay Nabu**, then back to your name. Otherwise the slot keeps the old model's sensitivity number. Choosing **No wake word** in between doesn't reset it.

## Use the same files on other satellites

- **Rabbit R1 with Ava** (an experimental community app)**:** copy both files to a folder on the R1, pick that folder under **Custom wake words** in Ava's settings, and restart its service. See the [Ava README](https://github.com/brownard/Ava) and [uses for the Rabbit R1](optional-rabbit-r1.md).
- **ESPHome satellites (step 6):** add the model to the `micro_wake_word` section of the device's configuration and flash it again. See [ESPHome micro_wake_word](https://esphome.io/components/micro_wake_word/).

## Done when

- [ ] "Mr Bones", then "what time is it", is answered from across the room
- [ ] "Penguin Frog", then "what time is it", is answered from across the room
- [ ] An evening of normal talk and TV doesn't wake either one
- [ ] The spoken reply doesn't wake it again
- [ ] The two `.tflite` and two `.json` files are saved somewhere other than the hub

## Troubleshooting

| Problem | Try |
| --- | --- |
| The new name isn't in the **Wake Word** select | Check that both files are in `custom/microwakeword`, that the `.json` has `"type": "micro"`, and that you restarted the app. Then turn on `debug_logging` in the app and read its log, which lists every wake word file it finds |
| The name is listed but never wakes | Check that `model` in the `.json` matches the `.tflite` name exactly. Put "Okay Nabu" back in that slot: if that fails too, the problem is the mic, not the model |
| The app won't start after you copied the files | A `.json` file with a typing mistake can cause this. Take your files out, restart, and check for a missing comma or quote |
| The select shows an old name or **No wake word** | Choose **No wake word** once, then choose the name again |
| It hears the name but misses the start of the command | Wait for the response sound before you speak. Or turn on the app's `listen_during_wake_sound` option, which lets you say it all in one go but can make the mic pick up some of that sound |
| Training stops partway | Check the disk space and the connection, then start it again |

## Notes and limits

- **Untested.** Training time, disk use and how well each name works in your room are all open. See the [design's open questions](../design.md#open-questions).
- **A good model can take a few tries.** The microWakeWord project says: "Training a model that works well is still very difficult". The trainer handles much of that, but expect to train each name more than once.
- **Home Assistant can't double-check these names.** The app's `beta` voice pipeline lets Home Assistant confirm a wake word before it answers, but only "Okay Nabu", "Hey Jarvis" and "Hey Mycroft". With a custom name in either slot, it checks neither slot. See [Voice support](https://www.home-assistant.io/integrations/voice_support/).
- **The Assist Satellite app is experimental** and changes often. Read its [documentation](https://github.com/OHF-Voice/apps/blob/main/assist_satellite/DOCS.md) if a setting here doesn't match.

## Ideas to try next

- **Two characters.** Give each name its own assistant with its own voice: Penguin Frog answers in one, Mr Bones in the other. See [Where to change voice settings](../home-assistant-quickstart.md#where-to-change-voice-settings).
- **Two engines.** Use one name for quick commands and the other for free-form speech: option B in [step 5](5-whisper.md). Each name then needs its own assistant.
- **Penguin Frog's own "I'm listening" sound.** The app's `wakeup_sound` option sets the sound it plays when it wakes: [Assist Satellite documentation](https://github.com/OHF-Voice/apps/blob/main/assist_satellite/DOCS.md).

## References

- [WakeWord Trainer for Apple Silicon](https://github.com/TaterTotterson/microWakeWord-Trainer-AppleSilicon) · [advanced guide](https://github.com/TaterTotterson/microWakeWord-Trainer-AppleSilicon/blob/main/docs/advanced.md) (community)
- [Assist Satellite app documentation](https://github.com/OHF-Voice/apps/blob/main/assist_satellite/DOCS.md)
- [Linux Voice Assistant: custom wake words](https://github.com/OHF-Voice/linux-voice-assistant/blob/main/docs/features.md#custom-wake-word) · [sensitivity settings](https://github.com/OHF-Voice/linux-voice-assistant/blob/main/docs/configuration.md)
- [Home Assistant: create your own wake word](https://www.home-assistant.io/voice_control/create_wake_word/) · [about wake words](https://www.home-assistant.io/voice_control/about_wake_word/)
- [microWakeWord](https://github.com/kahrendt/microWakeWord) · [ESPHome micro_wake_word](https://esphome.io/components/micro_wake_word/)
- [openWakeWord issue 331: the Colab notebook needs an update](https://github.com/dscripka/openWakeWord/issues/331)
