# Optional: uses for the Rabbit R1

[Back to the guide](../guide.md) · Related: [Step 6: Satellite](6-satellite.md)

**Goal:** put a spare Rabbit R1 to work in the project, most usefully as the second-room voice satellite.

**Needs:** step 1 for any use, and step 2 for the voice uses. No new parts beyond the R1, a USB-C data cable and a USB-C charger.

**Time:** about two hours for the backup and the flashing. Most of it is waiting.

**Checked:** the flashing steps were run on the owner's R1 on 18 and 19 Dec 2026, from an Apple Silicon Mac, starting from rabbitOS v2.3.1. It ended on CipherOS 7.0 (Android 16) and the owner reports it working. Not run on the hardware: the way back to rabbitOS, Rabbit's web Flash Tool, and everything about Ava and the satellite use. Those parts were checked against Rabbit's support pages, the Flash Tool's source, and the Ava, Ava Pro, CipherOS and community guide repositories on the same dates.

The Rabbit R1 runs Android underneath its own software. Rabbit's [terms of use](https://www.rabbit.tech/terms-of-use) allow you to unlock and modify your own R1, at your own risk, and say that doing so ends the limited warranty for good. With rabbitOS replaced by a plain Android build, the R1 behaves like a small Android phone with a screen, mic, speaker, Wi-Fi and Bluetooth.

## Concepts

The ideas behind a voice satellite, on-device wake word and areas are in [step 6](6-satellite.md#concepts). These are specific to this page.

| Concept | What it means here | Read more |
| --- | --- | --- |
| Developer mode and the unlock permission | Rabbit lets you switch on developer mode for a linked R1 from your account on rabbit.tech, then allow the unlock. That only gives permission. The unlock itself is a fastboot command | [Unlock the bootloader (Rabbit support)](https://www.rabbit.tech/support/article/unlock-bootloader-rabbit-r1) |
| Fastboot | A mode where the R1 takes commands over USB to unlock it and write partitions. The R1 has no volume buttons, so you can't hold a key to get there. A computer sends the text `FASTBOOT` to the R1 in the first second after it powers on | [Rabbit's Flash Tool](https://rabbit-hmi-oss.github.io/flashing/) |
| Bootloader unlock | Lets the R1 start software that Rabbit didn't sign. It erases the R1's data and ends the warranty | [Rabbit's terms of use](https://www.rabbit.tech/terms-of-use) |
| Slots a and b | The R1 keeps two copies of its system, and each rabbitOS update goes into the one not in use. This R1 was on slot b. The Android build goes into slot a | [A/B updates (Android docs)](https://source.android.com/docs/core/ota/ab) |
| Full backup | A copy of every partition, read over USB with mtkclient before anything is changed. It is your way back to rabbitOS, and it holds the R1's own calibration and identity data | [mtkclient](https://github.com/bkerler/mtkclient) |
| Android battery optimisation | Android stops background apps to save power. Ava has to keep running to hear the wake word, so you exempt it in Android's settings | [Ava README](https://github.com/brownard/Ava) |

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| Rabbit R1 | Linked to your Rabbit account, updated, and charged | [Link your R1 (Rabbit support)](https://www.rabbit.tech/support/article/link-unlink-r1) |
| A computer and a USB-C data cable | A Mac was used here. It needs about 20 GB free for the backup and the downloads | |
| Android platform tools | For `fastboot` and `adb`. Version 37.0.3 was used | [Platform tools](https://developer.android.com/tools/releases/platform-tools) |
| mtkclient | Community tool that reads and writes MediaTek devices over USB. Used for the backup | [mtkclient](https://github.com/bkerler/mtkclient) |
| Stock rabbitOS v0.8.293 | Rabbit's own firmware download. Its `boot.img`, `super.img` and three `vbmeta` images are the base the Android build sits on | [Rabbit firmware releases](https://github.com/rabbit-hmi-oss/firmware/releases) |
| CipherOS 7.0 for the R1 | The "Vanilla" build dated 23 Jun 2025: Android 16, no Google Play | [CipherOS: R1](https://cipheros.org.in/devices/r1) |
| payload-dumper-go | Unpacks the CipherOS download into separate image files | [payload-dumper-go](https://github.com/ssut/payload-dumper-go) |
| USB-C charger | The R1 stays plugged in once it is a satellite | |
| Optional: a Bluetooth speaker | For louder replies than the R1's own small speaker | |

### Optional items

- [Slide charge dock and stand for the Rabbit R1](https://www.printables.com/model/1066521-slide-charge-dock-and-stand-for-rabbit-r1), a 3D-printable stand

## How it works (satellite use)

```mermaid
flowchart LR
    You(("You, in the<br/>second room")) -- speech --> R1["Rabbit R1<br/>plain Android + Ava<br/>wake word on the device"]
    R1 <-- "Wi-Fi: speech to hub,<br/>reply audio back" --> Hub["Pi 5 hub<br/>Assist pipeline"]
    R1 -. "Bluetooth (optional)" .-> Spk["Speaker"]
```

## Choices and alternatives

| Decision | Picked | Alternatives | Why |
| --- | --- | --- | --- |
| Which Android build | **CipherOS 7.0** (Android 16) | A generic LineageOS 21 image (Android 14), which [one owner reports](https://substrate.dougbelshaw.com/rabbit-r1-android) running with Google Play. [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape), an Android 13 image from June 2024 | CipherOS is the only build made for the R1, and a community guide documents the exact steps. Neither alternative was tried here. R1 Escape's install script doesn't run on a Mac, and it has open reports of failures on newer rabbitOS versions |
| How to unlock | **Rabbit's developer mode**, then `fastboot flashing unlock` | Tools that get around the lock | Rabbit supports this route, and it worked |
| How to get into fastboot | **A short Python script** that sends `FASTBOOT` over USB | The **Enter Fastboot Mode** button in Rabbit's Flash Tool, in Chrome. mtkclient's `meta FASTBOOT` command | The script is what ran here. Rabbit's button sends the same text, according to the tool's source, but was not tried. mtkclient's command quit without sending anything |
| The way back to rabbitOS | **Your own mtkclient backup** | **Flash Stock ROM** in Rabbit's Flash Tool | The tool's source shows it writes the v0.8.293 preloader and bootloader, which are older than the ones on an updated R1, and then locks the bootloader again. See [Notes and limits](#notes-and-limits) |

CipherOS is a volunteer project. Its R1 build is a single beta from June 2025 with a June 2025 security patch level, and nothing newer has been published. That is acceptable for a device that stays on your home network, but don't put accounts you care about on it.

## Ways to use it

| Use | What it does | Needs |
| --- | --- | --- |
| **Second-room voice satellite** | Install the [Ava](https://github.com/brownard/Ava) app. It is experimental. Home Assistant sees the R1 as an ESPHome voice satellite, with local wake word detection using up to two microWakeWord models | Android 8 or later (the [Ava Pro](https://github.com/knoop7/Ava-Pro) fork says it supports Android 5.0 to 16), Wi-Fi in that room, optionally your speaker paired over Bluetooth |
| **Small dashboard and remote** | Install the Home Assistant Companion app for touch control of the lights and frame, and to show the time and weather. CipherOS has no Google Play, so use the app's ["minimal" version](https://companion.home-assistant.io/docs/core/android-flavors/) from its GitHub releases. It leaves out location tracking and a few sensors | Steps 1, 3 and 4 for something to control |
| **Hand-held voice remote** | Set Home Assistant Assist as the default assistant app in the Companion app and talk to it by the Android assistant gesture. Wake word is also documented, but **experimental** and needs Companion app **2026.2.3 or later** | Step 2's speech engines. A working assistant. Continuous listening drains the battery |
| **Bluetooth proxy** | The [Ava Pro](https://github.com/knoop7/Ava-Pro) README describes an ESPHome Bluetooth proxy, so the R1 can forward Bluetooth devices, such as sensors, to Home Assistant | Only if you add Bluetooth devices later |

The satellite use is the most useful, and it can replace buying hardware for step 6. Step 6's [Choices and alternatives](6-satellite.md#choices-and-alternatives) compares it with the other options.

About Ava (read on 18 Dec 2026):

- **Ava** is by one author, not by Home Assistant. Latest release v0.6.2 on 15 Jun 2026. Its README calls it experimental and says it requires Android 8 or above.
- **Its port has no authentication.** The README warns that it exposes a port with no authentication, so use it on a trusted home network only. It also listens to the mic all the time, which drains a battery.
- **Ava Pro** is a separate fork. Its README claims Android 5.0 to 16, an ESPHome Bluetooth proxy, and on-device voice processing. Latest release 0.7.8 on 9 Oct 2026. It was not installed for this page, so those claims are the project's own.

## Before you flash it

- **The warranty ends.** Rabbit's terms say modifying the R1 permanently voids the limited warranty.
- **The R1 is wiped.** The unlock erases everything on it, and rabbitOS and the Rabbit assistant are replaced.
- **Take the backup first.** It is the only way back that keeps the R1's own preloader and bootloader. Keep it somewhere safe and never put it in a public place: it holds the R1's identity data.
- **One or the other, not both.** rabbitOS and Android can't live side by side. They would share one data partition, and there is no boot menu to choose between them.
- **No headphone jack.** Replies play through the R1's small speaker or a Bluetooth speaker. Bluetooth audio works on Android, unlike on the hub.
- **Mic range is untested** for Home Assistant. Expect it to be like a phone: fine in a small room, weaker across a large one. Test from where you'll actually talk before relying on it.
- **Plugged in all the time.** The R1 has a small battery. The 1,000 mAh figure comes from third-party spec sheets, not from Rabbit, whose battery-life page gives only run times. Like any phone left on a charger for months, watch it for swelling.

## Steps

Steps 1 to 6 put Android on the R1 and were run on the owner's R1. Step 7 makes it a satellite and has not been run yet.

In the commands, `<stock>` is the folder with the unpacked rabbitOS v0.8.293 files and `<cipheros>` is the folder with the unpacked CipherOS images.

### 1. Allow the unlock from your Rabbit account

1. Connect the R1 to Wi-Fi and let it update. This R1 went from v0.8.78 to v2.3.1 first. Whether the update is required was not tested.
2. Link the R1 to your account on rabbit.tech. The R1's settings only appear there once it is linked.
3. In the R1's settings on rabbit.tech, turn on developer mode, then allow the unlock under device modification. Rabbit asks you to type an acknowledgement that the warranty ends. Follow [Rabbit's support page](https://www.rabbit.tech/support/article/unlock-bootloader-rabbit-r1) for the current menu names.

This sets a permission on the R1. The bootloader is still locked until step 4.

### 2. Back up every partition

1. Install mtkclient by following its README. The version used was commit `f591dcf`.
2. Save these four lines as `backup.cmds` beside the `mtkclient` folder. One connection does all four, because the R1 restarts when a connection ends:

   ```
   printgpt
   rl ../backup --skip userdata
   r preloader ../backup/boot1.bin --parttype boot1
   r preloader ../backup/boot2.bin --parttype boot2
   ```

3. Power the R1 off and unplug it. In the `mtkclient` folder, run `python mtk.py script ../backup.cmds`, then plug the R1 in without holding any button.
4. Wait about 15 minutes. The result is 50 files and about 9 GB. The log should end with every partition reported as dumped.
5. Record checksums so you can tell later that the backup is intact: `shasum -a 256 backup/*.bin > backup.sha256`.
6. The R1 stays in read mode with a dark screen afterwards. Unplug it and hold the side button for about 10 seconds to restart it, then power it off normally.

If the R1 boots or shows its charging screen, the tool missed the first second. Power it off, unplug it and try again.

### 3. Download and check the images

1. Download `rabbit_OS_v0.8.293.zip` from [Rabbit's firmware releases](https://github.com/rabbit-hmi-oss/firmware/releases) and unpack it.
2. Download the CipherOS 7.0 Vanilla zip from [the CipherOS R1 page](https://cipheros.org.in/devices/r1). The checksum shown there is labelled SHA-256 but is a SHA-1, so compare it with `shasum -a 1`.
3. Unpack the CipherOS zip, then run `payload-dumper-go` on the `payload.bin` inside it. You need `system.img`, `system_ext.img`, `product.img` and `vendor.img`.
4. Compare both sets with `firmware/checksums.sha256` in the [community guide's repository](https://github.com/TurboTheTurtle/rabbit-r1-firmware). All nine images used here matched. Rabbit publishes no checksums of its own.

### 4. Enter fastboot and unlock

1. Power the R1 off and unplug it.
2. Start whichever tool will send `FASTBOOT` (see [Choices and alternatives](#choices-and-alternatives)), then plug the R1 in without holding any button.
3. Check that it answers: `fastboot devices`, then `fastboot getvar unlocked`, which says `no`.
4. Unlock it. This erases the R1:

   ```
   fastboot flashing unlock
   ```

   It took 3 seconds and the R1 asked for nothing on its screen.
5. Check again: `fastboot getvar unlocked` now says `yes`.

### 5. Flash the stock base, then CipherOS

The order comes from the [community guide](https://github.com/TurboTheTurtle/rabbit-r1-firmware/blob/main/docs/flashing-guide.md), with one addition: the guide assumes slot a, and this R1 was on slot b.

1. Make slot a active, then write the stock boot image and switch off verified boot, on both slots:

   ```
   fastboot set_active a
   fastboot flash boot_a <stock>/boot.img
   fastboot flash boot_b <stock>/boot.img
   fastboot --disable-verity --disable-verification flash vbmeta_a <stock>/vbmeta.img
   fastboot --disable-verity --disable-verification flash vbmeta_b <stock>/vbmeta.img
   fastboot --disable-verity --disable-verification flash vbmeta_system_a <stock>/vbmeta_system.img
   fastboot --disable-verity --disable-verification flash vbmeta_system_b <stock>/vbmeta_system.img
   fastboot --disable-verity --disable-verification flash vbmeta_vendor_a <stock>/vbmeta_vendor.img
   fastboot --disable-verity --disable-verification flash vbmeta_vendor_b <stock>/vbmeta_vendor.img
   ```

   The bootloader keeps answering `current-slot: b` until it restarts. That is expected.
2. Restart into userspace fastboot, which is the one that can resize partitions:

   ```
   fastboot reboot fastboot
   fastboot getvar is-userspace
   fastboot getvar current-slot
   ```

   Wait for `yes` and `a`. On a Mac, a dialog asks whether to allow the accessory to connect, because the R1 now looks like a different USB device. The R1 stays invisible until you allow it.
3. Write the stock base. It took 98 seconds:

   ```
   fastboot flash super <stock>/super.img
   fastboot reboot fastboot
   ```

4. Make room for the one partition the stock layout lacks, then write the four CipherOS images. This took about two minutes:

   ```
   fastboot create-logical-partition system_ext_a 559304704
   fastboot flash system_a <cipheros>/system.img
   fastboot flash system_ext_a <cipheros>/system_ext.img
   fastboot flash product_a <cipheros>/product.img
   fastboot flash vendor_a <cipheros>/vendor.img
   ```

5. Wipe the data partition and restart:

   ```
   fastboot erase userdata
   fastboot reboot
   ```

Three messages look like errors and are not:

- **"Fetching super ... FAILED (unknown command)"** before each flash in the bootloader. Newer fastboot versions ask a question this bootloader doesn't know. The flash still runs.
- **"Invalid sparse file format at header magic"** before each CipherOS image. It only means the image is not in sparse format.
- **"No such file or directory"** if you flash a `vbmeta` image from userspace fastboot, as the community guide does a second time. Userspace fastboot on this R1 doesn't list those partitions. They were already written in step 1 of this section, so skip the repeat.

### 6. First start

1. Wait a few minutes for the first start. It took about three here. Allow the accessory dialog on the Mac again.
2. Check that the R1 answers: `adb devices` lists it as `cipher_r1`.
3. Set the screen density the community guide recommends for the 480 x 640 screen:

   ```
   adb shell wm density 190
   ```

4. Join the R1 to your home Wi-Fi.

### 7. Make it a satellite

Not run on the hardware yet.

1. **Install Ava** from its GitHub page and give it microphone permission.
2. **Turn off battery optimisation** for Ava in Android's settings, so Android doesn't stop it in the background.
3. **Start the satellite service** in the app. It keeps running until you stop it.
4. **Add it to Home Assistant.** It is usually discovered under the ESPHome integration. If it isn't, add it there by the R1's IP address and port 6053 (Ava's default). Complete the setup wizard, then assign it the Assist pipeline from step 2 and an area for that room.
5. **Pair a Bluetooth speaker** if you want louder replies.
6. **Test** "Okay Nabu, what time is it?" from where you'll actually talk.

## Done when

- [ ] A full backup of the R1 is saved, with checksums, outside this repository
- [ ] `fastboot getvar unlocked` says `yes`
- [ ] The R1 starts Android 16 and answers `adb`
- [ ] The R1 stays on your home Wi-Fi
- [ ] Ava shows in Home Assistant under the ESPHome integration, assigned to the Assist pipeline and the right area
- [ ] "Okay Nabu, what time is it?" is answered from across that room

## Notes and limits

- **Going back to rabbitOS has not been tried.** The plan is to write your own backup back with mtkclient (`python mtk.py wl <backup folder>`). An owner reports that this fixed a boot loop on an Apple Silicon Mac ([R1 Escape issue 94](https://github.com/RabbitHoleEscapeR1/r1_escape/issues/94)). Whether Rabbit's services accept the R1 again afterwards is not known.
- **Avoid Flash Stock ROM in Rabbit's Flash Tool on an updated R1.** Its source shows it writes the v0.8.293 preloader and bootloader and then locks the bootloader. An owner reports a boot loop that survived exactly that ([issue 96](https://github.com/RabbitHoleEscapeR1/r1_escape/issues/96), open, cause not known). An older report links a mismatched preloader to failed updates ([issue 75](https://github.com/RabbitHoleEscapeR1/r1_escape/issues/75)).
- **The side button may not work.** Other owners report that on this CipherOS build ([issue 92](https://github.com/RabbitHoleEscapeR1/r1_escape/issues/92)). It was not checked here.
- **Not checked one by one:** the mic, speaker, camera and scroll wheel. The owner's report is that the R1 works.
- **The fastboot script is not in this repository yet.** It waits for the R1's preloader to appear on USB and writes `FASTBOOT` to its serial port, which the preloader acknowledges.
- **Other computers.** Everything here ran on macOS. The community guide covers Linux.

## Ideas to try next

- **Announce a message on the R1** with `assist_satellite.announce`: [Assist satellite integration](https://www.home-assistant.io/integrations/assist_satellite/). Ava lists announcements and conversations as implemented.
- **Timers on the R1.** Ava lists timers as implemented; see [built-in sentences](https://www.home-assistant.io/voice_control/builtin_sentences/).
- **Room-aware commands** through the R1's area: same built-in sentences page.
- **Custom wake word.** Ava can load microWakeWord models from a folder on the device: [Ava README](https://github.com/brownard/Ava). The ones from [your own wake words](optional-wake-words.md) are that kind.

## References

- [Rabbit's terms of use](https://www.rabbit.tech/terms-of-use) · [Unlock the bootloader (Rabbit support)](https://www.rabbit.tech/support/article/unlock-bootloader-rabbit-r1) · [Link your R1 (Rabbit support)](https://www.rabbit.tech/support/article/link-unlink-r1)
- [Rabbit's Flash Tool](https://rabbit-hmi-oss.github.io/flashing/) · [Rabbit firmware releases](https://github.com/rabbit-hmi-oss/firmware/releases)
- [CipherOS: R1](https://cipheros.org.in/devices/r1) · [CipherOS on GitHub](https://github.com/CipherOS)
- [Community flashing guide for CipherOS on the R1](https://github.com/TurboTheTurtle/rabbit-r1-firmware/blob/main/docs/flashing-guide.md)
- [mtkclient](https://github.com/bkerler/mtkclient) · [payload-dumper-go](https://github.com/ssut/payload-dumper-go)
- [R1 Escape](https://github.com/RabbitHoleEscapeR1/r1_escape), the earlier Android 13 route
- [Rabbit R1 battery life (Rabbit support)](https://rabbit.tech/support/article/rabbit-r1-battery-life)
- [Ava](https://github.com/brownard/Ava) · [Ava Pro fork](https://github.com/knoop7/Ava-Pro)
- [Home Assistant: Assist on Android](https://www.home-assistant.io/voice_control/android/) · [Companion app versions for Android](https://companion.home-assistant.io/docs/core/android-flavors/)
- [Assist satellite integration](https://www.home-assistant.io/integrations/assist_satellite/)
