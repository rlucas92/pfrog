# Step 5: Add free-form voice

[Back to the guide](../guide.md) · Previous: [Step 4](4-lights.md) · Next: [Step 6: Satellite](6-satellite.md)

**Goal:** keep fixed commands fast, and add free-form ones (such as "add oat milk to my shopping list" or "set a 10 minute timer for pizza") that Speech-to-Phrase can't handle.

**Needs:** step 2 working. No new parts.

**Checked:** against the Home Assistant app documentation for Whisper (version 3.10.0), the Assist AI Router README and the Assist Satellite app documentation on 18 Dec 2026. Nothing here has been run on the real hub. The speed figure below is the app's own claim, not a measurement.

## Concepts

The ideas this step relies on. The first two decide whether you need this step at all.

| Concept | What it means here | Read more |
| --- | --- | --- |
| Closed against open-ended speech-to-text | Speech-to-Phrase answers "which of the phrases I know did you say?". An open-ended engine answers "what did you say?" | [Speech-to-Phrase announcement](https://www.home-assistant.io/blog/2025/02/13/voice-chapter-9-speech-to-phrase/) |
| Conversation agent | The part after speech-to-text that decides what the text means. The default one matches sentences and uses no LLM | [Voice pipeline, stage by stage](../home-assistant-quickstart.md#the-voice-pipeline-stage-by-stage) |
| Free words in sentences | List items and timer names are free text, and a sentence trigger can capture a wildcard such as `{name}` | [Built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/) · [Adding a command](../home-assistant-quickstart.md#adding-a-command) |
| Assistant | A saved chain of wake word, speech-to-text, agent and text-to-speech. You can have several, each with its own wake word | [About wake words](https://www.home-assistant.io/voice_control/about_wake_word/) · [Wake word](../home-assistant-quickstart.md#wake-word) |
| Wyoming | How Home Assistant talks to the speech apps, and how a gateway can sit between them | [Wyoming integration](https://www.home-assistant.io/integrations/wyoming/) |

## What the Whisper app is now

The app is still called **Whisper**, but its default no longer is. With `model` and `stt_library` left on `auto`, English (and German, Spanish, French and several other languages) runs the **Fluid Speech Pro** model through sherpa-onnx. The app's documentation calls it a fine-tune of Parakeet v3, a download of about 800 MB, at "about 0.35 s per command on a Raspberry Pi 5". That is the app's own figure, not an independent test. For comparison, the Home Assistant docs give "around 8 seconds" for Whisper on a Raspberry Pi 4, and no published Pi 5 figure for Whisper itself was found.

To run real Whisper, set `stt_library` to `faster-whisper` and pick a model. `tiny-int8` is what `auto` picks for Whisper on ARM devices like the Pi 4. The other models offered are `tiny`, `base`, `small`, `medium`, `large` and `turbo` families, some compressed (`int8`) and some English-only (`.en`). Larger ones are more accurate but slower.

## What open-ended speech adds

With the default conversation agent (no LLM), an open-ended engine adds these:

- **Free words in list items:** "add oat milk to my shopping list". Speech-to-Phrase can't do this out of the box, though its README shows adding list values by hand.
- **Named timers:** "set a 20 minute timer for pizza", then "cancel pizza timer".
- **Wildcard sentence triggers:** a trigger such as `note {text}` captures whatever you say.

Home Assistant has **no built-in reminder command**. The built-in sentences page lists only delayed actions like "pause TV in 10 minutes", which can't be changed or cancelled. For a reminder, write your own sentence trigger with a wildcard (see [Adding a command](../home-assistant-quickstart.md#adding-a-command)) and have the automation do the rest.

## How it works

```mermaid
flowchart TD
    M["Measure the open-ended<br/>engine on the Pi<br/>(step 3 below)"] --> Q{"Fast and accurate<br/>enough?"}
    Q -- "yes" --> A["A: one engine<br/>open-ended engine for everything"]
    Q -- "no, or you want both" --> B["B: two assistants<br/>two wake words"]
    Q -- "no, or you want both" --> C["C: fallback gateway<br/>Speech-to-Phrase first,<br/>open-ended engine if no text"]
```

## Choices and alternatives

Only a test on your Pi can decide between these. Start with A.

| Option | How it works | Pros | Cons |
| --- | --- | --- | --- |
| **A. One engine** (try first) | Set the open-ended engine as speech-to-text for the main assistant and stop. | Simplest: no extra software, no wake word to remember | You give up Speech-to-Phrase's tuning to your own commands, and its rejection of anything it doesn't know. The open-ended engine may mishear a known command, and it is slower if the 0.35 s figure doesn't hold on your Pi |
| **B. Two assistants, two wake words** | Keep two assistants, one per engine. The Assist Satellite app supports "Dual Assistant Pipeline": two assistants at once "with different wake words". You pick the engine by the name you say | Only supported features. Fast path stays fast | You must remember which name does what. Two sets of settings |
| **C. Fallback gateway** | The Assist AI Router app answers as one speech-to-text service. It tries Speech-to-Phrase and, if that returns no text, replays the same recording to the open-ended engine | One wake word, fast for known commands, free words when needed | Community software with one maintainer, created in October 2026. The only fallback trigger is "no text" (Wyoming gives no confidence score). It could break after a Home Assistant update |

Other fallback projects exist (mitrokun/asr_proxy, and a merged "stt-fallback" pull request in rhasspy/wyoming-addons), but they were not checked here, and Home Assistant has no built-in fallback between speech engines.

## Steps

1. Take a backup.
2. Install the **Whisper** app from the core store, start it, and accept the Wyoming integration it offers. The first start downloads the model (about 800 MB for the default).
3. Test it alone: make a second assistant under **Settings > Voice assistants** that uses the Whisper app for speech-to-text, then type or speak a few commands and note how long it takes on the Pi 5. Note the time here: `____ s`. Try a shopping list item, a named timer and a few fixed commands.
4. Choose, in this order of preference:
   - **A. One engine:** if it is fast and accurate enough, set it as speech-to-text on the main assistant and skip option C.
   - **B. Two assistants:** give each assistant its own wake word: open the satellite's device page and use the **Wake Word** selects, or set `wake_word` and `wake_word_2` in the Assist Satellite app before you have saved a choice there. See [Wake word](../home-assistant-quickstart.md#wake-word). There are only two slots, so if you use [your own wake words](optional-wake-words.md), give each name one engine.
   - **C. Fallback gateway:**
     1. Add `https://github.com/seb5594/Home-Assistant-Apps` as an app repository (**Settings > Apps > Install app**, **Menu**, **Repositories**, **Add**).
     2. Install and start **Assist AI Router**, open its web interface, and enable the **Speech input** page.
     3. The router's defaults are `tcp://core-speech-to-phrase:10300` and `tcp://core-whisper:10300`. Those host names assume the core store apps. The **Speech-to-Phrase from the OHF Apps repository (step 2) has a different host name**, so change the first engine to match. Not confirmed: check the app's own page for the host name.
     4. Home Assistant discovers the router as a Wyoming device called "Assist AI Router". Accept it, then set it as speech-to-text for the main assistant.
5. Try a free-form command, and check that fixed commands are still fast.

## Done when

- [ ] Fixed commands still answer in well under a second
- [ ] A free-form command (a shopping list item or a named timer) works
- [ ] The Pi stays responsive with both engines running (check **Settings > System > Hardware**)

## Things to watch

- **Look-alike sentences:** a free-form sentence that resembles a known command may be matched as that command, such as "add turn on the porch light to my shopping list" heard as "turn on the porch light". Starting free-form commands with a distinctive phrase helps.
- **Community software:** the gateway could break after a Home Assistant update. Options A and B use only supported features.
- **Mishearing:** an open-ended engine can produce text that matches nothing, and then the command fails.
- **Memory:** the default model is about 800 MB to download. With an 8 GB Pi that should leave room beside Speech-to-Phrase, but nothing has been measured here.

## Ideas to try next

- **A local conversation agent (LLM):** the Home Assistant Ollama integration needs "a computer in your network" and gives no figures for a Pi. Community reports suggest only 1 to 2 billion parameter models are fast enough on a Pi 5, and small models "are more likely to make mistakes". Not tested here. [Ollama integration](https://www.home-assistant.io/integrations/ollama/)
- **Script Agent app:** an experimental OHF app that runs your scripts by voice with a local model (Gemma 4). It needs a Pi 5 or newer, downloads about 4 GB, and takes several minutes on first start. [Script Agent](https://github.com/OHF-Voice/apps/tree/main/script-agent)
- **A reminder sentence:** a sentence trigger with a wildcard that adds a to-do item or a calendar entry. [Custom sentences](https://www.home-assistant.io/voice_control/custom_sentences/)
- **Shopping list by voice:** works once speech-to-text can hear the item. [Built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/)

## References

- [Home Assistant: fully local voice assistant](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/)
- [Whisper app documentation (models, defaults, `stt_library`)](https://github.com/home-assistant/apps/blob/master/whisper/DOCS.md)
- [Assist AI Router (community)](https://github.com/seb5594/Home-Assistant-Assist-AI-Router-App)
- [Assist Satellite app documentation](https://github.com/OHF-Voice/apps/blob/main/assist_satellite/DOCS.md)
- [Speech-to-Phrase (OHF Apps)](https://github.com/OHF-Voice/apps/tree/main/speech-to-phrase)
- [Forum thread: Speech-to-Phrase fallback to faster-whisper](https://community.home-assistant.io/t/speech-to-phrase-fallback-to-faster-whisper-no-cloud/997205)
