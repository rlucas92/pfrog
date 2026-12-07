# Step 5: Add free-form voice

[Back to the guide](../guide.md) · Previous: [Step 4](4-lights.md) · Next: [Step 6: Satellite](6-satellite.md)

**Goal:** keep fixed commands fast, and add free-form ones (such as "create a reminder to...") that Speech-to-Phrase can't handle.

**Needs:** step 2 working. No new parts.

## How it works

```mermaid
flowchart TD
    W["Wake word + command"] --> G["Fallback gateway"]
    G --> S{"Speech-to-Phrase<br/>matched?"}
    S -- "yes (~0.15 s)" --> HA["Home Assistant runs it"]
    S -- "no text returned" --> Wh["Whisper transcribes<br/>(a few seconds)"]
    Wh --> HA
```

Speech-to-Phrase returns nothing when it can't match a known phrase. The gateway uses that to replay the same recording to Whisper, so only unmatched commands pay Whisper's delay.

## Steps

1. Take a backup.
2. Install the **Whisper** app, start it, and accept the Wyoming integration it offers. Start with a small model; a larger one is more accurate but slower.
3. Test Whisper alone: make a second pipeline that uses Whisper, and type or speak a few commands to see how long it takes on the Pi 5. Note the time here: `____ s`.
4. Choose how to combine the two:
   - **Option A, fallback gateway (preferred):** install the [community gateway](https://github.com/seb5594/Home-Assistant-Assist-AI-Router-App/pull/17) and set it as the main pipeline's speech-to-text. It sends each command to Speech-to-Phrase first and Whisper second.
   - **Option B, two wake words:** keep two pipelines, one per engine, and give each its own wake word. Supported features only, but you choose the engine by which name you say. Check the Assist Satellite app supports two wake words first.
5. Try a free-form command, and check that fixed commands are still fast.

## Done when

- [ ] Fixed commands still answer in well under a second
- [ ] A free-form command (for example a reminder) works
- [ ] The Pi stays responsive with both engines running (check **Settings > System > Hardware**)

## Things to watch

- **Look-alike sentences:** a free-form sentence that resembles a known command may be matched as that command, such as "create a reminder to turn on the porch light" heard as "turn on the porch light". Starting free-form commands with a distinctive phrase helps.
- **Community software:** the gateway could break after a Home Assistant update. Option B is the fallback.
- **Mishearing:** Whisper can produce text that matches nothing, and then the command fails.

## References

- [Home Assistant: fully local voice assistant](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/)
- [Speech fallback gateway (community)](https://github.com/seb5594/Home-Assistant-Assist-AI-Router-App/pull/17)
