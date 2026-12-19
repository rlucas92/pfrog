# Step 3: Set up the frame

[Back to the guide](../guide.md) · Previous: [Step 2](2-voice.md) · Next: [Step 4: Lights](4-lights.md)

**Goal:** the frame wakes on a schedule and shows the next picture from a Google Photos album you chose, edited for e-ink by the hub. You can change the slideshow's settings, switch albums by voice, have the current picture sent to your phone, and the slideshow pauses when nobody is home.

**Checked:** against the BLOOMIN8 Pull 0.2.3 README and code, the vendor's Schedule Pull API document (last updated 2025-12-22), the vendor's device API reference, the vendor's Home Assistant integration 1.7.0, the BLOOMIN8 product page, FAQ and app listing (1.5.1), the Home Assistant 2026.12 docs (Marketplace, HTTP, Google Photos, camera, shell command, zone, helpers, sentence trigger), the Companion app's notification docs, Google's Photos API docs and the Album Slideshow 1.19.1 docs and code, on 19 Dec 2026. Nothing here has been run on the real frame or hub. The script in [`scripts/`](../../scripts/README.md) was run on a computer only.

## Concepts

This step leans on a few ideas. Skim the table first, then follow the links when a step doesn't make sense.

| Concept | What it means here | Read more |
| --- | --- | --- |
| Custom integration and the Marketplace | BLOOMIN8 Pull is community code that adds a new integration to Home Assistant. From Home Assistant 2026.11 the HACS store is built in as the **Marketplace**. | [Integrations and apps](../home-assistant-quickstart.md#integrations-and-apps-are-different-things), [Marketplace](https://www.home-assistant.io/integrations/marketplace/) |
| `configuration.yaml` and secrets | BLOOMIN8 Pull has no setup screen, so you configure it in a YAML file. The token goes in `secrets.yaml` and is referred to as `!secret`. | [Interface or YAML](../home-assistant-quickstart.md#interface-or-yaml), [Secrets](https://www.home-assistant.io/docs/configuration/secrets/) |
| The `/media` folder | Where your prepared pictures live on the hub. | [Local media](https://www.home-assistant.io/more-info/local-media/setup-media/) |
| `/config/www` served at `/local/` | Home Assistant serves files in this folder at `/local/`, with no login. The frame downloads its picture from there. | [HTTP integration](https://www.home-assistant.io/integrations/http/) |
| Sensor, binary sensor and switch entities | The integration shows the battery as a sensor, the last check-in result as a binary sensor, and a pause control as a switch. | [Entities](../home-assistant-quickstart.md#entities) |
| Pull versus push | The frame sleeps most of the time, so it can't be sent anything. It wakes, asks the hub, and sleeps again. A push model needs the frame awake. | [Vendor's Schedule Pull API](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component/blob/main/docs/Schedule_Pull_API.md) |
| Helper | A value you create inside Home Assistant, with no device behind it. Here: a dropdown that holds the album, and three numbers for the color settings. | [Core concepts](../home-assistant-quickstart.md#core-concepts), [Dropdown](https://www.home-assistant.io/integrations/input_select/), [Number](https://www.home-assistant.io/integrations/input_number/) |
| Sentence trigger | An automation that starts when you say or type a sentence. Here: switching albums, and asking for the picture on your phone. | [Adding a command](../home-assistant-quickstart.md#adding-a-command) |
| Shell command | An action that runs a command inside Home Assistant's own container. Here it runs the script that edits each picture. | [Shell command](https://www.home-assistant.io/integrations/shell_command/) |
| Notification attachment | The Home Assistant app on your phone can show a picture inside a notification. | [Attachments](https://companion.home-assistant.io/docs/notifications/notification-attachments/) |
| Zone and presence | `zone.home` counts the people at home, from the location each phone's Home Assistant app shares. | [Zone](https://www.home-assistant.io/integrations/zone/), [Presence detection](https://www.home-assistant.io/getting-started/presence-detection/) |
| Why e-ink color needs prepared pictures | Spectra 6 shows six colors and makes the rest by dithering, so a photo looks dull unless you resize it and lift its brightness and saturation first. | [E Ink Spectra 6](https://www.eink.com/brand/detail/Spectra6), [BLOOMIN8 product page](https://bloomin8.com/products/bloomin8-eink-canvas) |

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| BLOOMIN8 E-Ink Canvas 13.3" (1st Gen) | 1200 x 1600 six-color (Spectra 6) e-ink, 10,000 mAh battery, 2.4 GHz Wi-Fi | [Product page](https://bloomin8.com/products/bloomin8-eink-canvas) |
| USB-C charger | To charge the frame before setup | |
| BLOOMIN8 phone app | To wake the frame and join it to Wi-Fi | |
| The Home Assistant Marketplace (formerly HACS) | Built in from Home Assistant 2026.11, under **Settings > Marketplace**. On 2026.10 and older you install the **Get HACS** app first | [Marketplace](https://www.home-assistant.io/integrations/marketplace/), [HACS and the Marketplace](https://www.hacs.xyz/docs/marketplace/) |
| A GitHub account | The Marketplace needs a GitHub connection to add a repository that isn't in its catalog, and BLOOMIN8 Pull isn't. The connection can only read public information | [Marketplace: connecting GitHub](https://www.home-assistant.io/integrations/marketplace/#connecting-github) |
| The hub's reserved address | From step 1 | |
| A computer on the same network | To run the `curl` commands below | |
| A Google Photos album shared by link | One per album you want on the frame. Anyone with the link can see it | [Album Slideshow: Google Photos](https://github.com/eyalgal/album_slideshow/blob/main/docs/provider-setup.md#google-photos) |
| `prepare_frame_picture.py` | This repo's script that fits and color-adjusts each picture. You copy it to the hub in section 8 | [`scripts/`](../../scripts/README.md) |
| The Home Assistant app on each person's phone | For the picture notification, and with location sharing on, for pausing when nobody is home | [Companion app](https://companion.home-assistant.io/) |

## How it works

```mermaid
sequenceDiagram
    participant Frame as BLOOMIN8 frame
    participant Hub as Hub: BLOOMIN8 Pull
    participant Folder as Picture folder on the hub
    Note over Frame: Asleep (hours)
    Frame->>Hub: Wake at scheduled time, check in with token
    Hub->>Folder: Pick the next picture
    Hub-->>Frame: Picture URL + next wake time
    Frame->>Hub: Download the JPEG
    Note over Frame: Refresh display, report battery, sleep
```

The hub never contacts the frame. Changing the picture on the hub takes effect at the frame's next wake.

The hub's side, once sections 7 to 9 are done:

```mermaid
flowchart LR
    Albums["Google Photos albums<br/>shared by link"] --> Slideshow["Album Slideshow<br/>one camera per album"]
    Slideshow -- "45 min before each wake:<br/>next slide, snapshot" --> Copy["Copy in normal colors<br/>media/frame/album.jpg"]
    Copy -- "prepare_frame_picture.py" --> Ready["Frame size, e-ink colors<br/>media/bloomin8/portrait/album.jpg"]
    Ready --> Pull["BLOOMIN8 Pull"]
    Pull -- "at the next wake" --> Frame["Frame"]
    Copy -. "when you ask" .-> Phone["Your phone"]
```

The folder BLOOMIN8 Pull serves holds one picture at a time: the next one. Which picture that is, and in what order, is decided by Album Slideshow.

## Choices and alternatives

| Decision | Picked | Alternatives | Why |
| --- | --- | --- | --- |
| What runs the slideshow | **The hub.** It reads the album, edits each picture and hands the frame one at a time | The **BLOOMIN8 app** on your phone: it sends pictures you select from Google Photos to the frame, with playlists, schedules, custom intervals and a Night Mode that pauses them | Only the hub can do all of this without you: switch albums by voice, send the picture to your phone, edit every picture the same way, and pause by presence. The app is the simplest start, and worth keeping for a one-off picture. What the vendor's pages don't say: whether the app keeps syncing an album as you add to it, and what happens to earlier pictures on the frame when you choose another. Its editing is done per picture, by hand ([app listing](https://apps.apple.com/us/app/-/id6737453755), [FAQ](https://bloomin8.com/pages/faq)) |
| How the frame gets pictures | [BLOOMIN8 Pull](https://github.com/fwmone/bloomin8_pull) (community, YAML, pull) | The vendor's [integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) (v1.7.0, push, has a setup screen, in the HACS default list) | The frame sleeps between scheduled wakes, so battery life is best. The vendor's integration sends commands, so the frame must be awake. Its README says polling can keep the device awake and a low Max Idle Time causes "more frequent wake-ups", and it offers a Bluetooth wake. It is better for showing a picture right now, managing galleries and playlists, or sending a picture on demand. With it the hub does control the frame directly (upload, show next, start a playlist), so a voice command could too. It talks to the frame, not to the phone app, so it can't use the app's Google Photos link, and the pictures it uploads are stored on the frame. To reach a sleeping frame it first wakes it over Bluetooth, from the hub's own adapter or an ESPHome Bluetooth proxy. It doesn't implement pull itself and lists BLOOMIN8 Pull as a community project |
| Where pictures come from | **A Google Photos album**, read through its shared link by [Album Slideshow](https://github.com/eyalgal/album_slideshow) (community, version 1.19.1). This is the owner's requirement: add a picture to the album and it joins the rotation. Use a folder you copy into for the first test only | Google's [Ambient API](https://developers.google.com/photos/ambient/guides/get-started) (official, made for photo frames, but needs a script written for this project). Google's Picker API (you pick pictures by hand each time). **Immich** with the author's [sync script](https://github.com/fwmone/home-assistant-gists) (it syncs favorites; the script was not read for this page) | The obvious route is closed: Google's [update notice](https://developers.google.com/photos/support/updates) says "You can now only list, search, and retrieve albums and media items that were created by your app." since 31 Mar 2025, and the Home Assistant [Google Photos page](https://www.home-assistant.io/integrations/google_photos/) says it "does not give Home Assistant access to your entire Google Photos library". Two routes still read an album you add to. The shared link works today with an integration that is already written, so try it first. Its costs: anyone with the link can see the album, and it "relies on Google's public web endpoints", so it can break until the integration is updated. The Ambient API is the documented route, kept as the fallback because nothing ready-made uses it. See [section 7](#7-assign-a-google-photos-album) |
| How to edit pictures for the frame | This repo's [`prepare_frame_picture.py`](../../scripts/README.md), run by a shell command. It fits the picture to the frame and saves a baseline JPEG. Saturation, contrast and gamma are settings, neutral until the test in [section 8](#8-edit-pictures-automatically) says they are needed | **The frame's own rendering:** the frame dithers every picture itself, and its device API reports a `gamma` and a `saturation` "applied during rendering". **The BLOOMIN8 app's editing** (smart enhancement, saturation, contrast). The author's [eink-optimize](https://github.com/fwmone/eink-optimize) service. Home Assistant's [Camera Proxy](https://www.home-assistant.io/integrations/proxy/) | The script needs nothing installed: it uses Pillow, which Home Assistant already ships. The vendor's docs don't say whether the app's enhancement and color settings are applied by the app before sending or by the frame, or whether the frame's own gamma and saturation apply to a picture it pulls. So test that first. If the frame does the color work, leave the script's color settings neutral. eink-optimize needs Docker or systemd, which Home Assistant OS doesn't give you, and it has no Home Assistant app. Its settings are still a starting point: `gamma 0.85, saturation 1.15`, the author's own taste. Camera Proxy can only resize and crop, and is marked legacy. The vendor integration's own `process` option also only resizes and crops |
| How to switch albums | One Album Slideshow entry per album, and a dropdown helper that says which one feeds the frame | One entry that holds several albums: under **Configure > Shared albums** you can add links, and they are combined into one slideshow | Separate entries switch cleanly, and each keeps its own order and filter settings. A combined entry mixes the albums, which is a different thing. Use it when you want "all of these" |

## Steps

### 1. Charge and join the frame to Wi-Fi

1. Charge the frame fully.
2. Set it up with the BLOOMIN8 app and join it to your home Wi-Fi (2.4 GHz).
3. In your router, reserve the frame's address too. Write it down somewhere outside this repository: the commands below use it as `FRAME_ADDRESS`.
4. Find the frame's **device ID**: in the app, go to **Devices**, open your frame, tap the cogwheel, then **About canvas**. The README says the serial number there is the device ID. Write it down in the same place: the commands use it as `DEVICE_ID`.

### 2. Add the repository to the Marketplace

The Marketplace is Home Assistant's store for community integrations. It was a separate project called HACS until 2026.11. BLOOMIN8 Pull is community software, so take a backup first.

1. Go to **Settings > Marketplace**.
2. In the upper-right corner, select **Add from link**.
3. Under **GitHub link**, enter `https://github.com/fwmone/bloomin8_pull`, then select **Add**. If the Marketplace asks for a type, choose the integration type and select **Add** again.
4. The first time, the Marketplace asks you to connect GitHub. Select **Continue**, open the link it shows, sign in to GitHub, enter the code, and approve. You never type your GitHub password into Home Assistant.

On Home Assistant 2026.10 or older there is no Marketplace. Follow the [HACS download instructions](https://hacs.xyz/docs/use/download/download/) there, or update Home Assistant first, which is simpler.

### 3. Install BLOOMIN8 Pull

1. Select **BLOOMIN8 Pull** in the Marketplace list, install it, and restart Home Assistant.
2. Add its settings to `configuration.yaml`. It has no setup screen (its README: "there is no Config Flow yet"). This is the 0.2.x layout from the README. Check there for the current keys:

   ```yaml
   bloomin8_pull:
     access_token: !secret bloomin8_pull_token
     image_dir: /media/bloomin8          # holds portrait/ and landscape/ folders
     publish_dir: /config/www/bloomin8   # the current picture is copied here
     publish_webpath: /local/bloomin8    # the same folder as the frame sees it
     devices:
       "<your frame's device ID>":
         name: Hall                      # used in the entity names
         orientation: P                  # P = portrait, L = landscape
         wake_up_hours: "6,18"           # local hours, comma separated
   ```

   | Key | Meaning (from the README) |
   | --- | --- |
   | `access_token` | A token you make up, also given to the frame |
   | `image_dir` | Root folder with `portrait/` and `landscape/` pools. Only `.jpg` files directly in those two folders are used. Subfolders are not searched (read from its code) |
   | `publish_dir`, `publish_webpath` | Where the chosen picture is copied, and the web path for the same folder. A subfolder per device is added |
   | `devices` | Map keyed by device ID. At least one is required, and unknown IDs are refused |
   | `name` | Friendly name used in entity names |
   | `orientation` | `P` or `L`: "Determines whether the frame uses the `portrait/` or `landscape/` image pool" |
   | `wake_up_hours` | Local hours. It skips a slot that is less than 30 minutes away |

3. Make up a long random token and add it to `secrets.yaml` as `bloomin8_pull_token: "<your token>"`. Never commit the real token to this repository.
4. Create the picture folders on the hub (for example with the File editor or Samba), then restart Home Assistant again.

### 4. Prepare pictures

The integration serves pictures from a folder on the hub as they are. It does no preparation (README: "Image preprocessing is intentionally out of scope"). Put each file in the folder that matches the `orientation` you set:

```text
/media/bloomin8/
├── portrait/    (used when orientation is P)
└── landscape/   (used when orientation is L)
```

The files must be:

- **JPEG files** ending in `.jpg`
- **Baseline JPEG, not progressive.** The vendor document says the frame can't decode progressive files. Check with `file your.jpg`, which should say "baseline". Convert with `convert input.jpg -interlace none output.jpg` or `jpegtran -copy none input.jpg > output.jpg`
- **Color-adjusted for the e-ink panel**: boosted brightness and saturation, since Spectra 6 colors are muted compared with a screen
- **The right size.** This is not fully settled, so test it:
  - BLOOMIN8 lists the panel as 1200 x 1600.
  - The current BLOOMIN8 Pull README gives no pixel size. It says only "correct resolution".
  - The vendor's Schedule Pull API document says to match the screen's size (it names 1200 x 1600 for a large one), to store the file in portrait pixels (taller than wide), and to rotate a landscape picture 90 degrees clockwise before saving. It says the file name ending `_P.jpg` or `_L.jpg` chooses how the frame shows it.
  - BLOOMIN8 Pull copies your file unchanged and publishes it as `<date and time>_<device>_P.jpg` or `_L.jpg`, taking the ending from the `orientation` you set (read from its code). So it never resizes or rotates. Not confirmed: the pixel shape a picture in `landscape/` needs. Going by the vendor document it would be stored as portrait pixels, rotated.
  - **Test one picture first.** Put a picture with a clear top (a horizon or a face) in `portrait/` and one in `landscape/` if you use both. After the frame shows each, check three things: it fills the screen with no bars, it is the right way up, and nothing is stretched or cut off. Keep whichever size and rotation passes, and write it down before preparing an album.

Start with a handful of test pictures. From section 7 on, the hub does this for you.

### 5. Point the frame at the hub

> [!IMPORTANT]
> **Set these variables first.** The `curl` commands on this page read your addresses and token from shell variables, so you can paste them unchanged. Put your own values between the quotes:
>
> ```sh
> HUB_ADDRESS='<hub address>'
> FRAME_ADDRESS='<frame address>'
> DEVICE_ID='<your device ID>'
> ```
>
> Then run this on its own, paste the token from `secrets.yaml`, and press Enter. Nothing shows as you paste, and the token stays out of your shell history:
>
> ```sh
> read -rs PULL_TOKEN
> ```
>
> The variables last until you close the terminal window. Set them again in a new one. Don't save your real values in this page: the repository is public.

1. Wake the frame with the BLOOMIN8 app so it's reachable.
2. Optional: check the hub side first, using a computer on the same network. This is the README's test. `DEVICE_ID` must be one you listed under `devices:`:

   ```sh
   curl -i -H "X-Access-Token: $PULL_TOKEN" \
     "http://$HUB_ADDRESS/eink_pull?device_id=$DEVICE_ID&pull_id=test-uuid&cron_time=$(date -u +%Y-%m-%dT%H:%M:%SZ)&battery=80"
   ```

   You should get a JSON reply with a picture URL and the next wake time. An unknown device ID gets HTTP 400.
3. Send the frame its pull settings. The README gives two routes.

   **Route A, a web request** (from a computer on the same network):

   ```sh
   CRON_TIME=$(date -u -v+5M +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -d '+5 minutes' +%Y-%m-%dT%H:%M:%SZ)
   curl -X PUT "http://$FRAME_ADDRESS/upstream/pull_settings" \
     -H "Content-Type: application/json" \
     -d "{\"upstream_on\": true, \"upstream_url\": \"http://$HUB_ADDRESS\", \"token\": \"$PULL_TOKEN\", \"cron_time\": \"$CRON_TIME\"}"
   ```

   The first line sets `CRON_TIME` to five minutes from now, in UTC, written like `YYYY-MM-DDTHH:MM:SSZ`. It tries the macOS form of `date`, then the Linux one. The vendor document requires UTC and a time in the future. The frame adds `/eink_pull` itself.

   **Route B, the app:** go to **Devices**, open your frame, tap the cogwheel, scroll to **upstream configuration**, and enter the same values. Type the real values here: the app doesn't know your shell variables.

   The address may include a port: the vendor's own example has one (`:8080`). So the hub's port doesn't matter. Add the port only if your hub doesn't serve on port 80, for example `HUB_ADDRESS='<hub address>:8123'`.
4. Wait for the first scheduled wake. The README and the vendor document don't mention a manual sync, so don't count on one.

### 6. Check it in Home Assistant

For a device named `Hall`, the README says the integration creates these three entities. `<name>` is the `name` you gave the frame in `configuration.yaml`, in lowercase:

- `sensor.bloomin8_pull_<name>_battery` shows the battery level the frame reported at its last check-in.
- `binary_sensor.bloomin8_pull_<name>_last_pull_success` shows whether the last picture was shown successfully. Its attributes include `last_seen`, `last_image_url` and `device_id`.
- `switch.bloomin8_pull_<name>_pull_enabled` pauses picture changes, for example while you're away.

### 7. Assign a Google Photos album

Do this after the frame works with pictures you copied by hand. Sections 7 to 13 have not been run, and joining these pieces together is this project's own idea, not a published recipe. Treat the first picture as a test.

1. In Google Photos, make an album for the frame and turn on link sharing for it. **Anyone who has the link can see the album.** Treat the link like a password: put only pictures you'd be happy to share in it, and never paste the link into this repository.
2. In **Settings > Marketplace**, install [Album Slideshow](https://github.com/eyalgal/album_slideshow) and restart. It is community software, so take a backup first.
3. Go to **Settings > Devices & services > Add Integration**, choose Album Slideshow, and paste the link. Name the slideshow after the album, for example `Family`. It makes a camera entity that shows one picture from the album at a time, plus the settings below.
4. Open the slideshow's device page and set it up for a portrait frame:

   | Setting | Value | Why |
   | --- | --- | --- |
   | **Pause slideshow** | On | Left alone, the slideshow moves on every 60 seconds. Paused, it only moves when the automation in section 9 says. Its docs say "Next slide" still works while paused |
   | **Aspect ratio** | `3:4` | The frame's shape, hung portrait |
   | **Fill mode** | `cover` | "Crop to fill canvas", so there are no bars |
   | **Orientation mismatch** | `single` or `avoid` | What to do with a landscape picture. `single` crops it to portrait. `avoid` skips it. The default, `pair`, shows two side by side |
   | **Max resolution** | `1440p` | The short edge, so above the 1200 the frame needs. There is no 1200 option. The script in section 8 brings it down to the exact size |

5. Remove the test pictures from `/media/bloomin8/portrait/`, and create the folder `/media/frame/` on the hub. From here on, the hub keeps one picture in each.

### 8. Edit pictures automatically

A picture from the album has to become a 1200 x 1600 baseline JPEG, and may need more color for the e-ink panel. This repo's script does both. See its [README](../../scripts/README.md) for the details.

1. Copy [`prepare_frame_picture.py`](../../scripts/prepare_frame_picture.py) to `/config/scripts/` on the hub, with the File editor or Samba.
2. Create three helpers. Go to **Settings > Devices & services > Helpers**, select **Create helper**, then **Number**. Set each one to `1` after you create it, since a new number may start at its minimum. At `1` the script leaves the color alone.

   | Name | Entity | Minimum | Maximum | Step |
   | --- | --- | --- | --- | --- |
   | Frame saturation | `input_number.frame_saturation` | 0.5 | 2 | 0.05 |
   | Frame contrast | `input_number.frame_contrast` | 0.5 | 2 | 0.05 |
   | Frame gamma | `input_number.frame_gamma` | 0.5 | 1.5 | 0.05 |

3. Add the shell command to `configuration.yaml`:

   ```yaml
   shell_command:
     prepare_frame_picture: >-
       python3 /config/scripts/prepare_frame_picture.py
       /media/frame/album.jpg /media/bloomin8/portrait/album.jpg
       --saturation {{ states('input_number.frame_saturation') | float(1) }}
       --contrast {{ states('input_number.frame_contrast') | float(1) }}
       --gamma {{ states('input_number.frame_gamma') | float(1) }}
   ```

   The first time, restart Home Assistant. After a later edit, reloading **Shell command** under **Settings > Tools > YAML** is enough.
4. Test it. Copy any photo to `/media/frame/album.jpg`. Go to **Settings > Tools > Actions**, perform `shell_command.prepare_frame_picture`, and read the response. `returncode: 0` means it worked, and `/media/bloomin8/portrait/album.jpg` now exists. Anything else, read `stderr`. Not confirmed: that `python3` in Home Assistant's container can load Pillow from a shell command. It should, since Home Assistant itself uses Pillow, but this is the test.

Then decide whether the hub should adjust color at all. In the BLOOMIN8 app you may already use its smart enhancement, with saturation and contrast turned up, when you send a picture from your phone. The vendor's docs don't say whether that work is done by the app before it sends, or by the frame when it draws. If the frame does it, a pulled picture may get the same treatment with no help from the hub. Find out:

> [!NOTE]
> In a new terminal window, set `FRAME_ADDRESS` first, as in [section 5](#5-point-the-frame-at-the-hub).

1. Wake the frame with the app. From a computer, run this and note the `gamma`, `saturation` and `dither` values:

   ```sh
   curl "http://$FRAME_ADDRESS/deviceInfo"
   ```

2. Change the saturation setting in the app, then run the command again. If the values moved, those app settings live on the frame.
3. Let the frame pull one picture that the script prepared with all three numbers at `1`. Then send the same picture from the app with your usual settings. Compare the two on the frame.
4. If the pulled picture looks as good, leave the numbers at `1`. If it looks dull, raise them a little at a time and compare again at the next wake. As a starting point, the BLOOMIN8 Pull author uses saturation `1.15` and gamma `0.85` for this frame. A gamma below 1 brightens the picture.

Write down what you find. The answer belongs in the [open questions](../design.md#open-questions).

### 9. Change the picture before each wake

1. Add this automation. It moves the album to its next picture, saves a copy, and has the script prepare it:

   ```yaml
   automation:
     - alias: "Frame: prepare the next picture"
       triggers:
         - trigger: time
           at: ["05:15:00", "17:15:00"]     # 45 minutes before the 6 and 18 wake hours
       conditions:
         - condition: state
           entity_id: switch.bloomin8_pull_<name>_pull_enabled
           state: "on"
       variables:
         camera: camera.<your slideshow camera>
       actions:
         - action: album_slideshow.next_slide
           data:
             entry_id: "{{ state_attr(camera, 'entry_id') }}"
         - delay: "00:00:30"
         - action: camera.snapshot
           target:
             entity_id: "{{ camera }}"
           data:
             filename: /media/frame/album.jpg
         - action: shell_command.prepare_frame_picture
   ```

2. Keep the times 45 minutes ahead of every hour in `wake_up_hours`. The BLOOMIN8 Pull README says the frame can wake "up to 30 minutes early", so a picture prepared ten minutes before the hour could miss it.
3. Run the automation once by hand and look at both files.

Check these with the first picture:

- The size of `/media/frame/album.jpg`. It should be 1440 x 1920. The script copes with any size, but a different one means a setting in section 7 is off.
- The frame shows the new picture at its next wake. BLOOMIN8 Pull reads the file again at every check-in, so replacing it under the same name should work (read from its code, not tested).
- How long a picture takes to appear after you add it to the album. It can't be faster than the **Album refresh** setting plus the wait for the next wake.

If the shared link stops working, or you don't want a link-shared album, the fallback is Google's [Ambient API](https://developers.google.com/photos/ambient/guides/get-started). You enable it in your own Google Cloud project, sign in once with a code, and choose the album in the Google Photos app. A script on the hub then lists the pictures and downloads each at the size it asks for. That script doesn't exist yet and would live in this repo under `scripts/`. Not confirmed: whether a personal project that Google hasn't verified can keep using the API without signing in again every week.

### 10. Slideshow settings

Every setting below except the first is an entity, so you can change it on the slideshow's device page, put it on a dashboard, or set it from an automation.

| You want | Setting | Where | Takes effect |
| --- | --- | --- | --- |
| Pictures to change more or less often | `wake_up_hours` (whole hours only), and the times in the section 9 automation | `configuration.yaml`, then restart | After the frame's next wake. It learns its next wake time only when it checks in |
| A different order | **Order mode**: `random`, `album_order`, `newest_taken`, `oldest_taken`, `newest_added`, `oldest_added` | Album Slideshow | The next prepared picture |
| Random, but leaning to newer or older pictures | **Shuffle age bias**, from -100 (older) to 100 (newer). Only used in random order | Album Slideshow | The next prepared picture |
| Only some of the album | **Date filter**: the last 7, 30 or 365 days, this month, this year, a custom number of days, or `on_this_day` | Album Slideshow | The next prepared picture |
| Landscape pictures cropped, skipped or paired | **Orientation mismatch** | Album Slideshow | The next prepared picture |
| A picture never shown again | **Hide current photo**, and **Undo hide** | Album Slideshow | At once for the album. The frame keeps showing it until its next wake |
| New album pictures to join sooner | **Album refresh** (24 hours by default), or the **Refresh album** button | Album Slideshow | The next refresh |
| Stronger or weaker color | The three numbers from section 8 | Helpers | The next prepared picture |
| The picture to stop changing | `switch.bloomin8_pull_<name>_pull_enabled` | BLOOMIN8 Pull | The frame's next wake |

BLOOMIN8 Pull also picks at random, from the files in its folder. That no longer matters: the folder holds one file, so it always gets that one (read from its code).

More wakes cost more battery. The product page gives "1-3 years on a daily refresh basis" and no figure for more.

### 11. Switch albums

Each album gets its own Album Slideshow entry, and a dropdown says which one feeds the frame.

1. Share the second album by link and add it as another Album Slideshow entry, with the same settings as in section 7.
2. Create a dropdown helper: **Settings > Devices & services > Helpers > Create helper > Dropdown**. Name it `Frame album`, so its entity is `input_select.frame_album`. Add one option per album, for example `Family` and `Travel`.
3. In the section 9 automation, add a second trigger, and replace the `variables` block so the camera follows the dropdown:

   ```yaml
       triggers:
         - trigger: time
           at: ["05:15:00", "17:15:00"]
         - trigger: state
           entity_id: input_select.frame_album   # prepare a picture as soon as the album changes
       variables:
         cameras:
           Family: camera.<family slideshow camera>
           Travel: camera.<travel slideshow camera>
         camera: "{{ cameras[states('input_select.frame_album')] }}"
   ```

4. Add the voice command, with one sentence trigger per album:

   ```yaml
     - alias: "Frame: switch album by voice"
       triggers:
         - trigger: conversation
           command: "(show|put) [the] family album on the frame"
           id: Family
         - trigger: conversation
           command: "(show|put) [the] travel album on the frame"
           id: Travel
       actions:
         - action: input_select.select_option
           target:
             entity_id: input_select.frame_album
           data:
             option: "{{ trigger.id }}"
         - set_conversation_response: "Okay. The frame will show the {{ trigger.id }} album next time it wakes."
   ```

   Now "Penguin Frog, show the travel album on the frame" works, and so does picking from the dropdown on a dashboard. Type the sentence into Assist first. If it works typed but not spoken, Speech-to-Phrase has to learn it: see [Adding a command](../home-assistant-quickstart.md#adding-a-command).

The new album shows at the frame's next wake, not at once, because the hub can't reach a sleeping frame. For a way to show it right away, see [Ideas to try next](#ideas-to-try-next).

To add an album later, change three places: a new Album Slideshow entry, a new option in the dropdown, and a new line in both `cameras` and the sentence triggers.

### 12. Send the current picture to your phone

The copy in `/media/frame/album.jpg` is the picture the frame shows, cropped for the frame but in normal colors, so it looks right on a phone.

1. Install the Home Assistant app on your phone and sign in. It adds a notify action named `notify.mobile_app_<your phone>`.
2. Add the automation:

   ```yaml
     - alias: "Frame: send the current picture to my phone"
       triggers:
         - trigger: conversation
           command: "send [me] the frame (picture|photo)"
       variables:
         camera: camera.<your slideshow camera>
       actions:
         - action: notify.mobile_app_<your phone>
           data:
             message: "Here is the picture on the frame."
             data:
               image: /media/local/frame/album.jpg
               clickAction: "{{ state_attr(camera, 'current_url') }}"   # Android: opens when tapped
               url: "{{ state_attr(camera, 'current_url') }}"           # iOS: the same
         - set_conversation_response: "On its way to your phone."
   ```

   If you switch albums (section 11), use the same `variables` block here as in the section 9 automation.

Things to know, and to check the first time:

- **The link to the original.** Album Slideshow's camera has a `current_url` attribute, "URL of the current slide". Not confirmed: that it is filled for a Google Photos album, or what it opens. Look at the camera's attributes under **Settings > Tools > States**. If it is empty, delete the two link lines. The picture is still attached.
- **Which picture.** For the 45 minutes between the automation in section 9 and the frame's wake, the copy is already the next picture. The same is true if the frame misses a wake.
- **Size.** The attached copy is 1440 x 1920, not the full original. The limit for an attached picture is 10 MB.
- **Away from home.** The app's docs say an attachment must be reachable from the internet, or the phone must be on the same network. Away from home it needs [remote access](optional-remote-access.md).
- **Who gets it.** The automation names one phone. To send it to whoever asked, you would need one automation per person, or a notify group. Not worked out here.
- Not confirmed: that the phone shows a fresh picture each time, since the file name never changes.

### 13. Pause when nobody is home

1. On each person's phone, open the Home Assistant app and let it share location all the time, so it reports when the app is closed. In **Settings > People**, check each person has their phone as a tracker.
2. Check `zone.home` under **Settings > Tools > States**. Its state is the number of people at home.
3. Add the automation. It turns BLOOMIN8 Pull's switch off, which pauses the frame, when the count reaches zero, and on again when someone is back:

   ```yaml
     - alias: "Frame: pause when nobody is home"
       triggers:
         - trigger: state
           entity_id: zone.home
       actions:
         - action: "switch.turn_{{ 'on' if states('zone.home') | int(0) > 0 else 'off' }}"
           target:
             entity_id: switch.bloomin8_pull_<name>_pull_enabled
   ```

What pausing does, and what it doesn't:

- While the switch is off, the section 9 automation skips its turn, so the album doesn't move on with nobody there to see it.
- BLOOMIN8 Pull hands the frame the same picture again, with the next wake time (read from its code).
- **The frame still wakes at every scheduled hour.** The hub can't tell a sleeping frame to stay asleep. So pausing can save the screen refresh, but not the wake and the Wi-Fi check-in.
- Not confirmed: that the frame skips the refresh when it is handed the same picture. Test it: turn the switch off, and watch the frame at its next wake hour. If the screen flashes and redraws, pausing saves almost nothing yet. See [Ideas to try next](#ideas-to-try-next).
- A guest or a house sitter has no phone in Home Assistant. Turn this automation off while they stay.
- Someone who comes home after the 45-minute mark sees the old picture for one more wake.

## Where pictures are stored

Album size is not a storage concern on this route. Nothing is downloaded in bulk, and switching albums deletes nothing.

| Place | What it holds |
| --- | --- |
| Google Photos | The albums themselves |
| Album Slideshow, on the hub | The list of each album's pictures, kept on disk, up to 20,000 pictures per album. Pictures are downloaded "at the size the slideshow shows them" and kept in memory, up to the **Image cache size** setting (75 MB per album by default) |
| `/media/frame/album.jpg` | One picture: the copy in normal colors |
| `/media/bloomin8/portrait/album.jpg` | One picture: the prepared one, replaced each time |
| `/config/www/bloomin8/<device>/` | One picture: the one handed to the frame. BLOOMIN8 Pull empties this folder at every check-in |
| The frame | It downloads one picture per wake. The vendor's pages don't say whether a pulled picture is kept. The FAQ says only that the frame "caches recent images locally" |

The product page lists the frame's memory as 32 GB, and a prepared picture is well under 1 MB. To see whether pulled pictures pile up anyway, wake the frame, set `FRAME_ADDRESS` as in [section 5](#5-point-the-frame-at-the-hub), and run `curl "http://$FRAME_ADDRESS/deviceInfo"`. Note `free_size` and `total_size` (in bytes), and look again after a few weeks.

It is different when pictures are sent from the BLOOMIN8 app or the vendor's integration. Those upload pictures into galleries on the frame, where they stay until deleted. The vendor's device API can list a gallery and delete a picture from it.

## Done when

- [ ] The frame shows a picture from the hub's folder
- [ ] The picture changes at the next scheduled wake
- [ ] A picture added to the Google Photos album reaches the frame with no copying by hand
- [ ] The color test in section 8 is done, and its result is written down
- [ ] Changing **Order mode** changes which picture comes next
- [ ] "Show the travel album on the frame" changes the album at the next wake
- [ ] "Send me the frame picture" puts the picture on your phone
- [ ] The switch turns off when everyone leaves, and on when someone returns
- [ ] The battery sensor has a value
- [ ] A backup is taken

## Notes and limits

- BLOOMIN8 Pull is community software, in active development (its README says so), and configured in YAML only.
- It supports several frames since 0.2.0, each with its own orientation, schedule, pause switch and picture history.
- BLOOMIN8 Pull chooses at random from its folder, skipping recently shown files (the code keeps a history of about half the files, at least 5 and at most 250). With one file in the folder it always serves that file, so the order comes from Album Slideshow.
- Album Slideshow is community software too. It reads Google's public web pages, not a documented API, so its docs warn that "album refreshes fail until the integration is updated" if Google changes them. Videos in the album are skipped.
- The frame's wake hours are whole hours, set in YAML. BLOOMIN8 Pull has no action or entity to change them while running.
- Each check-in clears the frame's published folder and copies the chosen picture in.
- With the switch off, no new picture is chosen. The frame gets its last picture again and its next wake time. It still wakes on schedule: see [section 13](#13-pause-when-nobody-is-home).
- Pictures published under `/local/` are not protected by Home Assistant's login. Home Assistant's docs say "if the URL is known, can be accessed by anybody without authentication". So anyone on your home network who knows the address can fetch the picture. Keep private photos in mind.
- The frame's download client is simple. Per the vendor document, the picture URL must give a `Content-Length`, no redirect, and no gzip or chunked encoding. Plain `http://` on the home network avoids the TLS problems it lists. Whether Home Assistant's `/local/` meets all of these hasn't been tested.
- Wake, render and refresh takes about 10 to 30 s, per the vendor document. The old "about 20 s" figure had no source, and the product page gives no refresh time.
- Battery life: the product page says "1-3 years on a daily refresh basis". It gives no figure for two wakes a day. The fewer wakes per day, the longer the battery lasts. Two a day (say 6:00 and 18:00) is a sensible start.
- If the hub ever answers a check-in with a bare HTTP 204, the frame may never wake again (vendor document). BLOOMIN8 Pull already avoids this. If you write your own endpoint, keep it in mind.
- Open question: whether the frame's button triggers an immediate check-in. None of the sources checked says so. The product page lists only a "Sleep button".

## Ideas to try next

- **Show it now.** The vendor's [integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) can wake the frame over Bluetooth and upload a picture at once, so an album switch wouldn't wait for the next wake. It needs the hub's Bluetooth, or an ESPHome Bluetooth proxy, in range of the frame. Not confirmed: that it can be used on a frame that is also in scheduled pull mode.
- **A pause that skips the refresh.** The vendor document has a reply for "no new image" (a `204` status inside the JSON body). BLOOMIN8 Pull doesn't send it while paused. If the test in section 13 shows the screen redrawing, ask for it on the [project's issues page](https://github.com/fwmone/bloomin8_pull/issues).
- **Albums by season or time of day.** An [automation](https://www.home-assistant.io/docs/automation/trigger/) that sets the `Frame album` dropdown, or **Order mode**, on a date or at a time.
- A low-battery notification: an automation with a numeric state trigger on the battery sensor, sending a phone message through the [Companion app](https://companion.home-assistant.io/docs/notifications/notifications-basic/).
- A dashboard card showing the current picture, using the `last_image_url` attribute with a [picture card](https://www.home-assistant.io/dashboards/picture/). The BLOOMIN8 Pull README has a full example.
- A generated picture, such as a calendar or weather image, made by a script ([shell command](https://www.home-assistant.io/integrations/shell_command/)) and saved into the picture folder. You write the script. There is no official recipe.
- **Albums outside Google.** Album Slideshow also reads Immich, iCloud shared albums, a local folder and others, with the same settings. See its [provider setup](https://github.com/eyalgal/album_slideshow/blob/main/docs/provider-setup.md).

## References

- [BLOOMIN8 Pull integration](https://github.com/fwmone/bloomin8_pull) (README, CHANGELOG and code, version 0.2.3)
- [Vendor's Schedule Pull API document](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component/blob/main/docs/Schedule_Pull_API.md) and [Configure Schedule Pull](https://bloomin8.readme.io/reference/put_upstream-pull-settings.md)
- Vendor's device API reference: [device info](https://bloomin8.readme.io/reference/get_deviceinfo.md) (`gamma`, `saturation`, `dither`, `free_size`), [list a gallery](https://bloomin8.readme.io/reference/get_gallery.md), [delete a picture](https://bloomin8.readme.io/reference/post_image-delete.md)
- [BLOOMIN8 official Home Assistant integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) (version 1.7.0, push-based; not used here)
- [BLOOMIN8 E-Ink Canvas 13.3" product page](https://bloomin8.com/products/bloomin8-eink-canvas) · [FAQ](https://bloomin8.com/pages/faq) · [photo features](https://bloomin8.com/pages/explore-photos) · [app listing](https://apps.apple.com/us/app/-/id6737453755) (version 1.5.1)
- [`prepare_frame_picture.py`](../../scripts/README.md) (this repo) · [eink-optimize](https://github.com/fwmone/eink-optimize) (its settings for this frame)
- [Home Assistant: Marketplace](https://www.home-assistant.io/integrations/marketplace/) (custom repositories, connecting GitHub) · [HACS and the Marketplace](https://www.hacs.xyz/docs/marketplace/)
- [Home Assistant HTTP integration](https://www.home-assistant.io/integrations/http/) (`/local/`)
- [Google Photos integration](https://www.home-assistant.io/integrations/google_photos/) (upload only) · [Google Photos API updates](https://developers.google.com/photos/support/updates)
- [Album Slideshow](https://github.com/eyalgal/album_slideshow): [provider setup](https://github.com/eyalgal/album_slideshow/blob/main/docs/provider-setup.md#google-photos) (shared album links, limits) and [reference](https://github.com/eyalgal/album_slideshow/blob/main/docs/reference.md) (settings, actions, camera attributes)
- [Google Photos Ambient API](https://developers.google.com/photos/ambient/guides/get-started) · [configuring an app for it](https://developers.google.com/photos/ambient/guides/configure-your-app)
- Home Assistant: [camera snapshot action](https://www.home-assistant.io/actions/camera.snapshot/) · [shell command](https://www.home-assistant.io/integrations/shell_command/) · [sentence trigger](https://www.home-assistant.io/triggers/conversation/) · [dropdown helper](https://www.home-assistant.io/integrations/input_select/) · [number helper](https://www.home-assistant.io/integrations/input_number/) · [zone](https://www.home-assistant.io/integrations/zone/) · [presence detection](https://www.home-assistant.io/getting-started/presence-detection/)
- Companion app: [notifications](https://companion.home-assistant.io/docs/notifications/notifications-basic/) · [attachments](https://companion.home-assistant.io/docs/notifications/notification-attachments/)
