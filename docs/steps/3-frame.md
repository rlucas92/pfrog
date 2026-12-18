# Step 3: Set up the frame

[Back to the guide](../guide.md) · Previous: [Step 2](2-voice.md) · Next: [Step 4: Lights](4-lights.md)

**Goal:** the frame wakes on a schedule, fetches a picture from the hub, and shows it, with its battery level visible in Home Assistant.

**Checked:** against the BLOOMIN8 Pull 0.2.3 README, the vendor's Schedule Pull API document (last updated 2025-12-22), the BLOOMIN8 product page, the Home Assistant 2026.12 docs (Marketplace, HTTP, Google Photos), Google's Photos API docs and the Album Slideshow 1.19.1 docs, on 18 Dec 2026. Nothing here has been run on the real frame or hub.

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

## Choices and alternatives

| Decision | Picked | Alternatives | Why |
| --- | --- | --- | --- |
| How the frame gets pictures | [BLOOMIN8 Pull](https://github.com/fwmone/bloomin8_pull) (community, YAML, pull) | The vendor's [integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) (v1.7.0, push, has a setup screen, in the HACS default list) | The frame sleeps between scheduled wakes, so battery life is best. The vendor's integration sends commands, so the frame must be awake. Its README says polling can keep the device awake and a low Max Idle Time causes "more frequent wake-ups", and it offers a Bluetooth wake. It is better for showing a picture right now, managing galleries and playlists, or sending a picture on demand. It doesn't implement pull itself and lists BLOOMIN8 Pull as a community project |
| Where pictures come from | **A Google Photos album**, read through its shared link by [Album Slideshow](https://github.com/eyalgal/album_slideshow) (community, version 1.19.1). This is the owner's requirement: add a picture to the album and it joins the rotation. Use a folder you copy into for the first test only | Google's [Ambient API](https://developers.google.com/photos/ambient/guides/get-started) (official, made for photo frames, but needs a script written for this project). Google's Picker API (you pick pictures by hand each time). **Immich** with the author's [sync script](https://github.com/fwmone/home-assistant-gists) (it syncs favorites; the script was not read for this page) | The obvious route is closed: Google's [update notice](https://developers.google.com/photos/support/updates) says "You can now only list, search, and retrieve albums and media items that were created by your app." since 31 Mar 2025, and the Home Assistant [Google Photos page](https://www.home-assistant.io/integrations/google_photos/) says it "does not give Home Assistant access to your entire Google Photos library". Two routes still read an album you add to. The shared link works today with an integration that is already written, so try it first. Its costs: anyone with the link can see the album, and it "relies on Google's public web endpoints", so it can break until the integration is updated. The Ambient API is the documented route, kept as the fallback because nothing ready-made uses it. See [section 7](#7-feed-the-folder-from-a-google-photos-album) |
| How to prepare pictures | By hand to start | The author's [eink-optimize](https://github.com/fwmone/eink-optimize) service (Node.js, Docker or systemd) | By hand is fine for a handful. For a whole album, eink-optimize resizes and adjusts in one step. Its settings for this frame: `outW 1200, outH 1600, fit cover, gamma 0.85, saturation 1.15, lift 13, liftThreshold 90`. It's the author's own taste, not a vendor figure |

## Steps

### 1. Charge and join the frame to Wi-Fi

1. Charge the frame fully.
2. Set it up with the BLOOMIN8 app and join it to your home Wi-Fi (2.4 GHz).
3. In your router, reserve the frame's address too. Note it here: `__________`.
4. Find the frame's **device ID**: in the app, go to **Devices**, open your frame, tap the cogwheel, then **About canvas**. The README says the serial number there is the device ID. Note it here: `__________`.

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
   | `image_dir` | Root folder with `portrait/` and `landscape/` pools |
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
  - Not confirmed: how BLOOMIN8 Pull names the files it serves, or what pixel shape it expects in `landscape/`. Its README shows published names ending `_P` and `_L`.
  - **Test one picture first.** Put a picture with a clear top (a horizon or a face) in `portrait/` and one in `landscape/` if you use both. After the frame shows each, check three things: it fills the screen with no bars, it is the right way up, and nothing is stretched or cut off. Keep whichever size and rotation passes, and write it down before preparing an album.

Start with a handful of test pictures. For a whole album, see the choices above.

### 5. Point the frame at the hub

1. Wake the frame with the BLOOMIN8 app so it's reachable.
2. Optional: check the hub side first, using a computer on the same network. This is the README's test, with a placeholder device ID that must be one you listed under `devices:`:

   ```sh
   curl -i -H "X-Access-Token: <your token>" \
     "http://<hub address>/eink_pull?device_id=<your device ID>&pull_id=test-uuid&cron_time=<UTC time>&battery=80"
   ```

   You should get a JSON reply with a picture URL and the next wake time. An unknown device ID gets HTTP 400.
3. Send the frame its pull settings. The README gives two routes.

   **Route A, a web request** (from a computer on the same network):

   ```sh
   curl -X PUT "http://<frame address>/upstream/pull_settings" \
     -H "Content-Type: application/json" \
     -d '{"upstream_on": true, "upstream_url": "http://<hub address>", "token": "<your token>", "cron_time": "<UTC time>"}'
   ```

   Set `cron_time` to a few minutes from now, in UTC, written like `YYYY-MM-DDTHH:MM:SSZ`. The vendor document requires UTC and a time in the future. The frame adds `/eink_pull` itself.

   **Route B, the app:** go to **Devices**, open your frame, tap the cogwheel, scroll to **upstream configuration**, and enter the same values.

   The address may include a port: the vendor's own example has one (`:8080`). So the hub's port doesn't matter. Add the port only if your hub doesn't serve on port 80, for example `http://<hub address>:8123`.
4. Wait for the first scheduled wake. The README and the vendor document don't mention a manual sync, so don't count on one.

### 6. Check it in Home Assistant

For a device named `Hall`, the README says the integration creates these three entities. `<name>` is the `name` you gave the frame in `configuration.yaml`, in lowercase:

- `sensor.bloomin8_pull_<name>_battery` shows the battery level the frame reported at its last check-in.
- `binary_sensor.bloomin8_pull_<name>_last_pull_success` shows whether the last picture was shown successfully. Its attributes include `last_seen`, `last_image_url` and `device_id`.
- `switch.bloomin8_pull_<name>_pull_enabled` pauses picture changes, for example while you're away.

### 7. Feed the folder from a Google Photos album

Do this after the frame works with pictures you copied by hand. None of it has been run, and the link from the album to the folder is this project's own idea, not a published recipe. Treat the first picture as a test.

1. In Google Photos, make an album for the frame and turn on link sharing for it. **Anyone who has the link can see the album.** Treat the link like a password: put only pictures you'd be happy to share in it, and never paste the link into this repository.
2. In **Settings > Marketplace**, install [Album Slideshow](https://github.com/eyalgal/album_slideshow), restart, then add it under **Settings > Devices & services > Add Integration** and paste the link. It makes a camera entity that shows one picture from the album at a time.
3. Set the slideshow's entities for the frame: **Aspect ratio** `3:4`, **Fill mode** `cover`, **Orientation mismatch** `single`, **Max resolution** `1440p` (the short edge, so above the 1200 the frame needs), and turn **Pause slideshow** on so the picture only changes when the automation says. **Album refresh** is 24 hours by default; lower it if new pictures should appear sooner.
4. Add an automation that runs a few minutes before each wake hour. It moves to the next picture and saves it to a file:

   ```yaml
   automation:
     - alias: Frame picture from the Google Photos album
       triggers:
         - trigger: time
           at: ["05:50:00", "17:50:00"]      # before the 6 and 18 wake hours
       actions:
         - action: album_slideshow.next_slide
           data:
             entry_id: <slideshow entry ID>   # the camera's entry_id attribute
         - delay: "00:00:30"
         - action: camera.snapshot
           target:
             entity_id: camera.<your slideshow camera>
           data:
             filename: /media/frame-incoming/album.jpg   # outside the folder BLOOMIN8 Pull serves
   ```

5. Prepare that file the same way as any other picture (section 4) and save the result in `/media/bloomin8/portrait/`, replacing the one before. What does the preparation on the hub is still open: [eink-optimize](https://github.com/fwmone/eink-optimize) is the candidate.

Check these with the first picture:

- Whether the snapshot is a baseline JPEG, and what its pixel size is. The frame needs the size you settled on in section 4.
- Whether BLOOMIN8 Pull and the frame show a new picture when the file is replaced under the same name. If not, save under a new name each time and delete the old file.
- How long a picture takes to appear after you add it to the album. It can't be faster than the album refresh plus the wait for the next wake.

If the shared link stops working, or you don't want a link-shared album, the fallback is Google's [Ambient API](https://developers.google.com/photos/ambient/guides/get-started). You enable it in your own Google Cloud project, sign in once with a code, and choose the album in the Google Photos app. A script on the hub then lists the pictures and downloads each at the size it asks for. That script doesn't exist yet and would live in this repo under `scripts/`. Not confirmed: whether a personal project that Google hasn't verified can keep using the API without signing in again every week.

## Done when

- [ ] The frame shows a picture from the hub's folder
- [ ] The picture changes at the next scheduled wake
- [ ] A picture added to the Google Photos album reaches the frame with no copying by hand
- [ ] The battery sensor has a value
- [ ] A backup is taken

## Notes and limits

- BLOOMIN8 Pull is community software, in active development (its README says so), and configured in YAML only.
- It supports several frames since 0.2.0, each with its own orientation, schedule, pause switch and picture history.
- The picture is chosen at random from the folder, skipping recently shown ones (the code keeps a history of about half the files, at least 5 and at most 250). There is no album order.
- Each check-in clears the frame's published folder and copies the chosen picture in.
- With the switch off, no new picture is chosen. The frame gets its last picture again and its next wake time.
- Pictures published under `/local/` are not protected by Home Assistant's login. Home Assistant's docs say "if the URL is known, can be accessed by anybody without authentication". So anyone on your home network who knows the address can fetch the picture. Keep private photos in mind.
- The frame's download client is simple. Per the vendor document, the picture URL must give a `Content-Length`, no redirect, and no gzip or chunked encoding. Plain `http://` on the home network avoids the TLS problems it lists. Whether Home Assistant's `/local/` meets all of these hasn't been tested.
- Wake, render and refresh takes about 10 to 30 s, per the vendor document. The old "about 20 s" figure had no source, and the product page gives no refresh time.
- Battery life: the product page says "1-3 years on a daily refresh basis". It gives no figure for two wakes a day. The fewer wakes per day, the longer the battery lasts. Two a day (say 6:00 and 18:00) is a sensible start.
- If the hub ever answers a check-in with a bare HTTP 204, the frame may never wake again (vendor document). BLOOMIN8 Pull already avoids this. If you write your own endpoint, keep it in mind.
- Open question: whether the frame's button triggers an immediate check-in. None of the sources checked says so. The product page lists only a "Sleep button".

## Ideas to try next

- A low-battery notification: an [automation](https://www.home-assistant.io/docs/automation/trigger/) with a numeric state trigger on the battery sensor, sending a phone message through the [Companion app](https://companion.home-assistant.io/docs/notifications/notifications-basic/).
- A voice command to pause the frame, using a [custom sentence](https://www.home-assistant.io/voice_control/custom_sentences/) that turns the pause switch off.
- A dashboard card showing the current picture, using the `last_image_url` attribute with a [picture card](https://www.home-assistant.io/dashboards/picture/). The BLOOMIN8 Pull README has a full example.
- A generated picture, such as a calendar or weather image, made by a script ([shell command](https://www.home-assistant.io/integrations/shell_command/)) and saved into the picture folder. You write the script. There is no official recipe.
- Sync a favorites album from Immich with the author's [script](https://github.com/fwmone/home-assistant-gists). The script was not read or run for this page.

## References

- [BLOOMIN8 Pull integration](https://github.com/fwmone/bloomin8_pull) (README and CHANGELOG, version 0.2.3)
- [Vendor's Schedule Pull API document](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component/blob/main/docs/Schedule_Pull_API.md) and [Configure Schedule Pull](https://bloomin8.readme.io/reference/put_upstream-pull-settings.md)
- [BLOOMIN8 official Home Assistant integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) (push-based; not used here)
- [BLOOMIN8 E-Ink Canvas 13.3" product page](https://bloomin8.com/products/bloomin8-eink-canvas)
- [eink-optimize](https://github.com/fwmone/eink-optimize)
- [Home Assistant: Marketplace](https://www.home-assistant.io/integrations/marketplace/) (custom repositories, connecting GitHub) · [HACS and the Marketplace](https://www.hacs.xyz/docs/marketplace/)
- [Home Assistant HTTP integration](https://www.home-assistant.io/integrations/http/) (`/local/`)
- [Immich integration](https://www.home-assistant.io/integrations/immich/) · [Google Photos integration](https://www.home-assistant.io/integrations/google_photos/) (upload only) · [Google Photos API updates](https://developers.google.com/photos/support/updates)
- [Album Slideshow](https://github.com/eyalgal/album_slideshow): [provider setup](https://github.com/eyalgal/album_slideshow/blob/main/docs/provider-setup.md#google-photos) (shared album links, limits) and [reference](https://github.com/eyalgal/album_slideshow/blob/main/docs/reference.md) (settings, actions)
- [Google Photos Ambient API](https://developers.google.com/photos/ambient/guides/get-started) · [configuring an app for it](https://developers.google.com/photos/ambient/guides/configure-your-app)
- [Home Assistant: camera snapshot action](https://www.home-assistant.io/integrations/camera/)
