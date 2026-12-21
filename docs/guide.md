# Build guide

This guide takes the project from a bare Raspberry Pi to a working frame, voice assistant and light control. Each step has its own detailed page with the parts it needs, the steps, and how to know it's done. For the reasoning behind the choices, see [the design](design.md). If Home Assistant is new to you, the [Home Assistant quickstart](home-assistant-quickstart.md) explains the concepts the steps use.

The pages are written so you learn as you build. Each one opens with a **Concepts** table (the ideas that step relies on, with links), has a **Choices and alternatives** section (what was picked where several tools could do the job, and why), and ends with **Ideas to try next**. Each also has a **Checked** line saying which software versions it was checked against and when. Home Assistant changes every month, so if a menu doesn't match, that date tells you how old the page is. Nothing has been run on the hardware yet.

```mermaid
flowchart LR
    S1["1. Build the hub"] --> S2["2. Voice at the hub"]
    S1 --> S3["3. Set up the frame"]
    S1 --> S4["4. Light control"]
    S2 --> S5["5. Free-form voice"]
    S2 --> S6["6. Second-room satellite<br/>(later)"]
    S6 -.- R1["Optional: Rabbit R1<br/>as the satellite"]
    S1 -.- RA["Optional: remote access<br/>with Tailscale"]
    S2 -.- WW["Optional: your own<br/>wake words"]
```

Step 1 comes first. After that, steps 2, 3 and 4 can be done in any order, as their parts arrive. Voice commands for the lights and the frame work once both step 2 and the matching step are done.

## Where things stand

| Step | Parts | Ready to start? |
| --- | --- | --- |
| 1. Build the hub | Pi 5, cooler, case, microSD, power supply, Ethernet cable | Yes |
| 2. Voice at the hub | ReSpeaker Lite USB (ordered), aux cable, USB-A to USB-C data cable, your speaker | Software part now; hardware when the ReSpeaker arrives |
| 3. Set up the frame | BLOOMIN8 frame (bought) | When the frame arrives |
| 4. Light control | AtomS3 Lite (ordered), spare USB-C charger; M5Stack Unit IR (U002) only if the remote doesn't match a built-in layout and its codes can't be found online | Remote test and key count now; the rest when the AtomS3 arrives |
| 5. Free-form voice | Nothing new | After step 2 |
| 6. Satellite | Hardware still to be chosen: see the page's Choices and alternatives. Plan so far: ReSpeaker Lite with XIAO, case, supply, aux cable | Later; not bought |
| Optional: Rabbit R1 | A Rabbit R1 you already have | The R1 is flashed to Android 16 (CipherOS) and works as a push-to-talk voice remote, with a page of lights and switches for each room. The satellite setup with Ava is still to try, and can stand in for step 6's hardware |
| Optional: remote access | Nothing to buy. A free Tailscale account | After step 1 |
| Optional: your own wake words | Nothing to buy. A Mac with Apple Silicon to train on | After step 2 |

## The steps

### 1. Build the hub

Install Home Assistant OS on the Pi 5, finish first-time setup over Ethernet, then move the hub to Wi-Fi, give it a fixed address on your router, and name it. You finish with a headless hub at `http://penguinfrog.local`, reachable from any browser or the Home Assistant app, with automatic backups on and a copy kept off the Pi.

[Detailed steps](steps/1-hub.md)

### 2. Add voice at the hub

Add the OHF-Voice app repository, install Speech-to-Phrase and Piper, and test commands by typing. When the ReSpeaker Lite arrives, plug it into the Pi, connect your speaker to its 3.5 mm jack, and install the Assist Satellite app so the hub listens for the wake word. You finish able to say "Okay Nabu, what time is it?" and hear the answer.

[Detailed steps](steps/2-voice.md)

### 3. Set up the frame

Turn off the frame's check-ins, then test by hand that it plays a gallery of pictures by itself while asleep. Add BLOOMIN8's integration through the Marketplace (formerly HACS) and test waking the frame over Bluetooth. Then assign a Google Photos album: a refill script takes a batch of pictures from it, edits each one with a script from this repo, wakes the frame once and uploads them. Two settings hold how often the picture changes and how many pictures the frame keeps. You finish with the frame changing pictures on its own, asleep nearly all the time, "Penguin Frog, next picture" working by voice, a dashboard that shows the picture and the next change, and a way to measure the battery. Last come the two phone features: "Penguin Frog, send me the frame picture" sends the frame's picture to your phone, and a picture you share from your phone goes on the frame. See also [Frame battery](frame-battery.md).

[Detailed steps](steps/3-frame.md)

### 4. Set up light control

Confirm the lights' remote is infrared and count its keys, then flash ESPHome onto the AtomS3 Lite. If the remote matches a layout Home Assistant's LED Infrared integration knows, that integration makes the light with no codes to find. If not, find the remote's codes and wrap them in a template light. You finish able to switch the lights from the dashboard and, with step 2 done, by voice.

[Detailed steps](steps/4-lights.md)

### 5. Add free-form voice

Install the Whisper app, whose default English model is now a fast Parakeet-based one, and measure it on the Pi. Then pick the simplest setup that works: that engine alone, two wake words (one per engine), or a community fallback gateway. You finish able to say free-form things, such as shopping list items and named timers.

[Detailed steps](steps/5-whisper.md)

### 6. Add a second-room satellite (later)

Choose the hardware first: a Rabbit R1 you already have, Home Assistant Voice Preview Edition, or the ReSpeaker Lite with XIAO build. The page's steps cover the build: flash its I2S firmware and ESPHome, and add it to Home Assistant over Wi-Fi. You finish able to give commands from another room or floor.

[Detailed steps](steps/6-satellite.md)

## Optional: uses for the Rabbit R1

A spare Rabbit R1, flashed to plain Android, can serve as a push-to-talk voice remote, the second-room voice satellite, or a small dashboard. The push-to-talk remote runs on the owner's R1: hold the side button, speak, and Penguin Frog answers. Its scroll wheel flips to a page for each room, where a press turns the lights and switches on and off. As a satellite it can replace the hardware in step 6, so try it before ordering anything. Rabbit allows the unlock through its developer mode, and the page lists the steps that put Android 16 (CipherOS) on the owner's R1. Flashing wipes the R1 and ends its warranty, so take the page's full backup first.

[Detailed steps](steps/optional-rabbit-r1.md)

## Optional: remote access

After step 1 the hub only answers at home. This page puts the hub and your phone on Tailscale, a free VPN that links your own devices, so you can open Home Assistant from anywhere at an HTTPS address that nobody else can reach. Your router needs no open port. The page also says why NordVPN and Home Assistant Link weren't used.

[Detailed steps](steps/optional-remote-access.md)

## Optional: your own wake words

After step 2 the hub wakes to "Okay Nabu". This page trains two new wake words on your Mac, "Mr Bones" and "Penguin Frog", copies them to the hub, and tunes them so they wake when you call and not when the TV is on. The satellite app holds two wake words, so using both names replaces "Okay Nabu".

[Detailed steps](steps/optional-wake-words.md)

## Habits that help

- **Take a backup** (Settings > System > Backups) before each step. Step 1 turns on automatic backups too. Keep the emergency kit safe: backups are encrypted, and its key is the only way to restore one.
- **Test by typing first.** If a typed command works but a spoken one doesn't, the problem is the mic or satellite, not Home Assistant.
- **Keep the [parts list](https://claude.ai/artifact/Y6HkNDKBNvvYfmLJw9EoDq) current** as things arrive: tick the Ordered column and put in what you paid.
