# Step 3: Set up the frame

[Back to the guide](../guide.md) · Previous: [Step 2](2-voice.md) · Next: [Step 4: Lights](4-lights.md)

**Goal:** the frame keeps a gallery of pictures from your Google Photos album on itself and changes the picture on its own timer, with the battery in mind. The hub refills the gallery now and then, in one short wake. "Penguin Frog, next picture" changes the picture when you ask, and a dashboard shows the picture, the next change and the settings. Your phone works both ways: "Penguin Frog, send me the frame picture" puts the frame's picture on your phone, and a picture you share from your phone goes on the frame.

**Needs:** the hub from step 1. Step 2 for the voice commands. The Home Assistant app on your phone for sections 14 and 15.

**Checked:** against the vendor's device API reference (pages dated May 2026), the vendor's Home Assistant integration 1.7.0 (README and code), the vendor's cloud API help page (1.1.0), the BLOOMIN8 product page and FAQ, the Album Slideshow 1.19.1 docs and code, the curl manual (8.24.1), and the Home Assistant 2026.12 docs (Marketplace, Bluetooth, shell command, RESTful command, scripts, sentence trigger, helpers), on 19 Dec 2026. The owner's frame runs firmware 1.8.46. Section 3's test was run on the owner's frame on 19 Dec 2026: the picture changed by itself after 10 minutes, the frame joined Wi-Fi when it did, and it went on to the second picture. Sections 4 and 5 were run on the owner's hub the same day: the entity IDs are read from it, and the Bluetooth wake worked once the address was saved with colons. Section 13 was built on the owner's hub on 20 Dec 2026 (Home Assistant 2026.12.2): the camera, the sensor, the automation and the dashboard are read from it. The requests behind "previous picture" and section 12's test were sent to the frame by hand the same day. The refill in section 8 was run on the owner's hub and frame on 20 Dec 2026 as written, with the `originals` folder and the color settings: the frame reported `001.jpg` afterwards, and that file matched the hub's copy. The scripts **Frame: previous picture** and **Frame: test the picture settings** have not been run. The other steps have not been run on the frame or the hub as written. Sections 14 and 15 were checked on 20 Dec 2026 against the Home Assistant app's docs (notifications, attachments, sharing), the Folder Watcher docs, Home Assistant's code for the media upload and for shell commands (dev branch), the HTTP Shortcuts docs and Apple's Shortcuts User Guide. On the owner's hub (2026.12.3) and frame that day: section 14's script and automation were created, the script was run, and its sentences matched in Assist's sentence test. Section 15 was run as written, with a picture uploaded from a computer by the command in its item 7: the frame woke, the picture took slot `002` after `001.jpg`, and the frame reported `002.jpg` in the `album` gallery afterwards. A file that could not be read and a `.gif` were both refused as that section says. On 21 Dec 2026 the owner shared a photo from a Pixel 10 Pro with the HTTP Shortcuts shortcut, and the frame showed it: the hub read `002.jpg` and the photo took slot `003`. **Frame: back to the album** was run the same day with the frame on a picture from the BLOOMIN8 app, and brought it back to `004.jpg`. Not run: the upload from the Home Assistant app's media browser, and the iPhone steps. The script in [`scripts/`](../../scripts/README.md) was run on a computer only.

## Battery rules

Everything on this page follows these. They come from the vendor's docs and from the findings in [Frame battery](../frame-battery.md).

| Rule | Why |
| --- | --- |
| No scheduled check-ins | A check-in means waking, joining Wi-Fi and waiting for the hub to answer. The frame changes pictures from its own gallery instead. It still joins Wi-Fi at each change (seen in [section 3](#3-test-the-frames-own-slideshow)'s test), so every change has a cost |
| One wake per refill | The hub prepares every picture while the frame is asleep, then uploads them back to back |
| Every exchange ends with sleep | Left alone, the frame stays on Wi-Fi until its max idle time runs out |
| A short max idle time | It limits the cost of a wake that nothing ends. The frame's own picture changes don't seem to wait for it: one timed change kept the frame on Wi-Fi for about 40 seconds |
| Only this page's scripts wake the frame | The refill, and the things you ask for: next or previous picture, back to the album, a test of the color settings, a new change rate, a picture sent from your phone. The integration's auto wake stays off, so nothing else can |
| The battery is read during wakes that happen anyway | A reading needs the frame awake, so never wake it just to look |
| Stay out of the BLOOMIN8 app | Opening the frame there wakes it |

The vendor gives one battery figure: "1-3 years on a daily refresh basis". It gives none for a wake, a Wi-Fi join or a minute awake. So this page removes the wakes it can, and [section 11](#11-measure-the-battery) measures the rest.

## Concepts

This step leans on a few ideas. Skim the table first, then follow the links when a step doesn't make sense.

| Concept | What it means here | Read more |
| --- | --- | --- |
| Gallery | A folder of pictures stored on the frame. The frame can play one as a slideshow, changing the picture every so many seconds | [Show](https://bloomin8.readme.io/reference/post_show.md), [Upload](https://bloomin8.readme.io/reference/post_upload.md) |
| Deep sleep and max idle time | The frame is asleep nearly all the time and can't be reached over Wi-Fi then. Once awake, it goes back to sleep after the max idle time with no requests, or at once when told to | [Device info](https://bloomin8.readme.io/reference/get_deviceinfo.md), [Sleep](https://bloomin8.readme.io/reference/post_sleep.md) |
| Bluetooth wake | The hub sends the sleeping frame a short Bluetooth signal, and the frame joins Wi-Fi. The integration calls it best effort | [Vendor integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component), [Bluetooth in Home Assistant](https://www.home-assistant.io/connectivity/bluetooth/) |
| Custom integration and the Marketplace | The vendor's integration doesn't ship with Home Assistant. From Home Assistant 2026.11 the HACS store is built in as the **Marketplace** | [Integrations and apps](../home-assistant-quickstart.md#integrations-and-apps-are-different-things), [Marketplace](https://www.home-assistant.io/integrations/marketplace/) |
| Helper | A value you create inside Home Assistant, with no device behind it. Here: how many times a day the picture changes, how many pictures the gallery holds, when it was last refilled, and three color settings | [Core concepts](../home-assistant-quickstart.md#core-concepts), [Number](https://www.home-assistant.io/integrations/input_number/), [Date and time](https://www.home-assistant.io/integrations/input_datetime/) |
| Shell command | An action that runs a command inside Home Assistant's own container. Here it edits each picture and uploads it with `curl` | [Shell command](https://www.home-assistant.io/integrations/shell_command/) |
| RESTful command | An action that sends one web request. Here it starts the gallery slideshow | [RESTful command](https://www.home-assistant.io/integrations/rest_command/) |
| Script | A named list of actions you can run from the interface, an automation or another script | [Scripts](https://www.home-assistant.io/integrations/script/) |
| Local file camera | A camera entity that shows one picture file on the hub. Here: the hub's copy of the picture on the frame, so a dashboard can show it without asking the frame | [Local file](https://www.home-assistant.io/integrations/local_file/) |
| Template sensor | A sensor whose value Home Assistant works out from other entities. Here: when the frame next changes the picture | [Template](https://www.home-assistant.io/integrations/template/) |
| Sentence trigger | An automation that starts when you say or type a sentence | [Adding a command](../home-assistant-quickstart.md#adding-a-command) |
| Notification attachment | The Home Assistant app can show a picture in a notification. The phone fetches it from the hub with the app's own login. Here: the picture on the frame, sent to your phone | [Attachments](https://companion.home-assistant.io/docs/notifications/notification-attachments/) |
| Media upload | Home Assistant can take a picture file into its media folder, from the media browser or over its API. Only admin users may. Here: how a picture from your phone reaches the hub | [Media source](https://www.home-assistant.io/integrations/media_source/) |
| Folder Watcher | A built-in integration that reports when a file in a folder is created, changed or closed. Here: it starts the work when a picture lands in `/media/frame/from-phone/` | [Folder Watcher](https://www.home-assistant.io/integrations/folder_watcher/) |
| Long-lived access token | A long string that lets an app act as one Home Assistant user, like a password. Here: the shortcut on your phone uploads with one | [Authentication](https://www.home-assistant.io/docs/authentication/) |
| `configuration.yaml` | Where the shell and RESTful commands are set | [Interface or YAML](../home-assistant-quickstart.md#interface-or-yaml) |
| Why e-ink color needs prepared pictures | Spectra 6 shows six colors and makes the rest by dithering, so a picture has to be the right size, and may need more color | [E Ink Spectra 6](https://www.eink.com/brand/detail/Spectra6), [BLOOMIN8 product page](https://bloomin8.com/products/bloomin8-eink-canvas) |

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| BLOOMIN8 E-Ink Canvas 13.3" (1st Gen) | 1200 x 1600 six-color (Spectra 6) e-ink, 10,000 mAh battery, 32 GB of storage, 2.4 GHz Wi-Fi, Bluetooth 5.2 LE | [Product page](https://bloomin8.com/products/bloomin8-eink-canvas) |
| USB-C charger | To charge the frame before setup | |
| BLOOMIN8 phone app | To join the frame to Wi-Fi, and to wake it during setup. After setup, leave it closed | |
| The hub's Bluetooth, in range of the frame | The hub wakes the frame over Bluetooth. Home Assistant OS sets up Bluetooth by itself. Home Assistant's Bluetooth page lists the built-in adapters of the Pi 3B+ and 4B and says they "may limit their performance". It doesn't name the Pi 5. [Section 5](#5-test-the-bluetooth-wake) tests it | [Bluetooth](https://www.home-assistant.io/connectivity/bluetooth/) |
| The Home Assistant Marketplace (formerly HACS) | Built in from Home Assistant 2026.11, under **Settings > Marketplace** | [Marketplace](https://www.home-assistant.io/integrations/marketplace/) |
| A GitHub account | Only if the integration isn't in the Marketplace catalog and you add it by link | [Marketplace](https://www.home-assistant.io/integrations/marketplace/) |
| A computer on the same network | To run the commands below. It needs `curl`, Python 3 with Pillow (`pip install pillow`), and a copy of this repository | |
| A Google Photos album shared by link | Anyone with the link can see it | [Album Slideshow: Google Photos](https://github.com/eyalgal/album_slideshow/blob/main/docs/provider-setup.md#google-photos) |
| `prepare_frame_picture.py` | This repo's script that fits each picture to the frame. You copy it to the hub in section 7 | [`scripts/`](../../scripts/README.md) |
| The Home Assistant app on your phone | For sections 14 and 15. The picture and the messages arrive as its notifications | [Companion app](https://companion.home-assistant.io/) |
| HTTP Shortcuts, on an Android phone | For section 15. A free, open-source app (community software) that adds a shortcut to Android's share sheet. On an iPhone, Apple's own Shortcuts app does this job | [HTTP Shortcuts](https://http-shortcuts.rmy.ch/) |

### Shell variables

Every command on this page runs as you paste it, from the root of this repository, once these variables are set. Put your own values in once. Don't commit them. The last two are only for the test in section 15.

```sh
export BLOOMIN8_FRAME_HOST="<frame address>"
export BLOOMIN8_TEST_PICTURES="<folder with three or more .jpg photos>"
export HA_HUB_HOST="<hub address>"
export HA_ADMIN_TOKEN="<your token>"
```

| Variable | Holds |
| --- | --- |
| `BLOOMIN8_FRAME_HOST` | The frame's reserved address on your network, from section 1 |
| `BLOOMIN8_TEST_PICTURES` | A folder on your computer with at least three photos whose names end in `.jpg`. Section 3 uses the first three |
| `HA_HUB_HOST` | The hub's address, such as `penguinfrog.local` |
| `HA_ADMIN_TOKEN` | A long-lived access token for an admin user. Section 15 says how to make one |

Home Assistant's YAML can't read shell variables. In the YAML blocks, replace `<frame address>` by hand.

## How it works

```mermaid
sequenceDiagram
    participant Album as Google Photos album
    participant Hub as Hub
    participant Frame as BLOOMIN8 frame
    participant Phone as Your phone
    Note over Frame: Asleep, with a gallery of 30 pictures
    Hub->>Album: Refill, about every 15 days. Takes 30 pictures
    Note over Hub: Edits each picture for the frame.<br/>The frame is still asleep
    Hub->>Frame: Bluetooth wake
    Hub->>Frame: Uploads 30 pictures and starts the gallery slideshow
    Hub->>Frame: Reads the battery, then says sleep
    loop Twice a day, with no hub
        Note over Frame: Wakes itself, shows the next picture, sleeps
    end
    Hub->>Frame: When you say next picture. Bluetooth wake, show next, sleep
    Hub->>Phone: When you say send me the frame picture. The hub's own copy, no wake
    Phone->>Hub: When you share a picture
    Hub->>Frame: Bluetooth wake, upload that picture, show it, sleep
```

The pictures are queued on the frame. Between refills the hub and the frame don't talk, unless you ask for the next picture or send one from your phone. "Next picture" sends no picture: it only tells the frame to move on to the next one it already holds. A picture from your phone is the one upload between refills.

What wakes the frame, and how often:

| What | How often | Kept small by |
| --- | --- | --- |
| The frame's own picture change | **Frame changes per day**, 2 to start | You choose the number. Each change is one screen refresh |
| A refill | Every gallery size ÷ changes per day days: 15 days to start | Pictures are prepared first, and the wake ends with sleep |
| "Next picture", "previous picture", "back to the album" and a test of the color settings | When you ask | One wake, ended by sleep about 45 seconds later |
| A picture from your phone | When you share one | One wake for each picture, ended by sleep about 45 seconds later |
| "Send me the frame picture" | When you ask | It never wakes the frame. The hub sends its own copy |
| A new change rate | When you change the setting | One wake |
| The BLOOMIN8 app | When you open the frame in it | Not opening it |
| Scheduled pull, remote push | Never | Turned off in section 2 |
| Home Assistant reading the frame | Never | The integration doesn't poll, and auto wake is off |

## Choices and alternatives

| Decision | Picked | Alternatives | Why |
| --- | --- | --- | --- |
| Where the slideshow runs | **On the frame.** The hub uploads a batch of pictures into a gallery, starts a gallery slideshow, and the frame changes pictures itself | **Scheduled pull** with [BLOOMIN8 Pull](https://github.com/fwmone/bloomin8_pull): the frame wakes on a schedule and asks the hub for one picture. **The vendor's cloud** (remote push): the frame wakes every 10 minutes to 6 hours to ask the cloud. **The BLOOMIN8 app** | The gallery is the only route with a stock of pictures on the frame and no check-ins. Pull hands over one picture per check-in, so every change costs a Wi-Fi exchange, and "next picture" would wait for the next wake. Pull is the fallback if the test in [section 3](#3-test-the-frames-own-slideshow) fails: the earlier version of this page, in this repo's history, has its steps |
| How the hub talks to the frame | The vendor's [integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) (1.7.0), plus `curl` for uploads | `curl` alone | The integration has the Bluetooth wake, and actions for next picture, sleep and settings. Its upload actions take a web address or encoded data, not a file on the hub, so `curl` uploads the files |
| How the hub reaches a sleeping frame | Bluetooth wake from the hub's own adapter | An ESPHome Bluetooth proxy near the frame. Waking the frame by hand | Nothing to buy. Home Assistant's docs recommend a proxy over a built-in adapter, "because you can place the proxy close to the devices", so that is the next thing to try if section 5 fails |
| What wakes the frame | Two scripts, by a button press on **Wake (Bluetooth)** | The integration's **Auto wake via BLE before API calls** option | With auto wake on, every action wakes a sleeping frame, and so does showing the frame's picture on a dashboard. With it off, a stray action does nothing |
| How the slideshow is started | The frame API's `POST /show` with `play_type: 1`, sent by a RESTful command | A playlist, with the integration's `put_playlist` and `show_playlist` actions | The integration has no action for a gallery slideshow. A playlist needs a list of every picture, and the units of its times aren't documented. It is the fallback if the gallery slideshow doesn't advance by itself |
| Where pictures come from | **A Google Photos album**, read through its shared link by [Album Slideshow](https://github.com/eyalgal/album_slideshow) (community, 1.19.1). The owner's requirement: add a picture to the album and it joins the rotation | Google's [Ambient API](https://developers.google.com/photos/ambient/guides/get-started) (official, but needs a script written for this project). **Immich** | Google's [update notice](https://developers.google.com/photos/support/updates) says "You can now only list, search, and retrieve albums and media items that were created by your app." since 31 Mar 2025, and Home Assistant's [Google Photos integration](https://www.home-assistant.io/integrations/google_photos/) only uploads. The shared link works today with an integration that is already written. Its costs: anyone with the link can see the album, and it "relies on Google's public web endpoints", so it can break until the integration is updated |
| How pictures are edited | This repo's [`prepare_frame_picture.py`](../../scripts/README.md), run by a shell command. It fits the picture to the frame and saves a baseline JPEG | The integration's own processing. The BLOOMIN8 app's editing. The [eink-optimize](https://github.com/fwmone/eink-optimize) service | The script needs nothing installed: it uses Pillow, which Home Assistant already ships. The integration's processing only works on pictures it uploads itself, and it letterboxes a landscape picture on a portrait frame. eink-optimize needs Docker or systemd, which Home Assistant OS doesn't give you |
| How the frame's picture reaches your phone | A notification from the Home Assistant app with the picture attached. The hub sends the copy it holds of the picture it works out the frame is showing | **Telegram**, with Home Assistant's [`telegram_bot`](https://www.home-assistant.io/integrations/telegram_bot/) integration. **Waking the frame** to read which picture it shows | The app is already on the phone, and the picture stays behind the hub's login. Telegram needs a bot account. The battery rules say never to wake the frame just to look, and section 13 already works the picture out |
| How a picture gets from your phone to the hub | **The share sheet.** A shortcut uploads the picture to Home Assistant's media folder: [HTTP Shortcuts](https://http-shortcuts.rmy.ch/) on Android (community software), Apple's Shortcuts on an iPhone | **The Home Assistant app's own share target.** **The app's media browser**: works with nothing to install, but you start in Home Assistant, not at the picture. **The album**: add the picture there and have the hub fetch it early | The app's [sharing](https://companion.home-assistant.io/docs/integrations/sharing/) only carries a link or text, so a picture can't go that way. The media upload is the one built-in way to hand Home Assistant a file, and the shortcut and the media browser both use it, so both work. The album is slow: Album Slideshow reads it again every 24 hours |
| Where a phone picture goes in the gallery | **The slot after the picture on the screen**, shown at once. It takes the place of the album picture that was next | The slot on the screen. A new file after the last one | Two pictures sent one after the other land in two slots. The file names stay `001.jpg` up to the gallery size, so "previous picture", the dashboard and the refill work as before |

## Steps

### 1. Charge the frame, join it to Wi-Fi, set the variables

1. Charge the frame fully.
2. Set it up with the BLOOMIN8 app and join it to your home Wi-Fi (2.4 GHz).
3. In your router, reserve the frame's address.
4. In the app, go to **Devices**, open your frame, tap the cogwheel, then **About canvas**. Note the Bluetooth address. You need it in section 4.
5. On your computer, set the two [shell variables](#shell-variables).

Keep the frame's address, serial number and Bluetooth address out of this repository.

### 2. Stop the check-ins

The frame may be set to check in with a server on a schedule, either with the hub (scheduled pull) or with the vendor's cloud (remote push, the app's API Token feature). Both use the same setting on the frame. Turn it off.

1. Wake the frame by opening it in the BLOOMIN8 app. It stays reachable until its max idle time passes with no requests.
2. Read its settings:

   ```sh
   curl -sS "http://${BLOOMIN8_FRAME_HOST}/deviceInfo"
   ```

   Write down `battery`, `max_idle` (seconds awake with no requests), `sleep_duration` (seconds), `gamma` and `saturation`.
3. Read the check-in setting:

   ```sh
   curl -sS "http://${BLOOMIN8_FRAME_HOST}/upstream/pull_settings"
   ```

   Write down `upstream_on` and `upstream_url`, in case you want them back.
4. Turn it off:

   ```sh
   curl -sS -X PUT "http://${BLOOMIN8_FRAME_HOST}/upstream/pull_settings" \
     -H "Content-Type: application/json" \
     -d '{"upstream_on": false}'
   ```

5. Run the command from item 3 again. `upstream_on` should be `false`.

With this off, pictures pushed through the vendor's cloud API no longer reach the frame. Not confirmed: that the request works with only `upstream_on` in it. The vendor's page says "Set `false` to stop." If the frame refuses it, send the other values you wrote down along with it.

### 3. Test the frame's own slideshow

The whole page rests on one thing the vendor doesn't document: that a gallery slideshow moves on by itself while the frame sleeps. Test it by hand with three pictures before building anything on the hub. It takes about 15 minutes.

On the owner's frame (firmware 1.8.46) it worked on 19 Dec 2026: with a 10 minute interval, the frame woke by itself after 10 minutes, joined Wi-Fi and drew a gallery picture, then went on to the second picture. At one change timed with `ping`, it stayed on Wi-Fi for about 40 seconds, well under its 2 minute max idle time.

1. Prepare three pictures on your computer:

   ```sh
   mkdir -p /tmp/frame-test
   n=0
   for picture in "${BLOOMIN8_TEST_PICTURES}"/*.jpg; do
     n=$((n + 1))
     python3 scripts/prepare_frame_picture.py "$picture" "/tmp/frame-test/00${n}.jpg"
     [ "$n" -ge 3 ] && break
   done
   ls -l /tmp/frame-test
   ```

   You should see `001.jpg`, `002.jpg` and `003.jpg`.
2. Wake the frame with the app. Create the gallery and upload the three pictures. The gallery is named `album`, and the refill in section 8 uses the same one:

   ```sh
   curl -sS -X PUT "http://${BLOOMIN8_FRAME_HOST}/gallery?name=album"
   for name in 001 002 003; do
     curl -sS -F "image=@/tmp/frame-test/${name}.jpg" \
       "http://${BLOOMIN8_FRAME_HOST}/upload?filename=${name}.jpg&gallery=album&show_now=0"
   done
   curl -sS "http://${BLOOMIN8_FRAME_HOST}/gallery?gallery_name=album&offset=0&limit=10"
   ```

   The last command lists the gallery. It should show the three files.
3. Start a gallery slideshow that changes every 10 minutes, then read the frame's state:

   ```sh
   curl -sS -X POST "http://${BLOOMIN8_FRAME_HOST}/show" \
     -H "Content-Type: application/json" \
     -d '{"play_type": 1, "gallery": "album", "duration": 600}'
   curl -sS "http://${BLOOMIN8_FRAME_HOST}/deviceInfo"
   ```

   In the reply, `play_type` should be `1`, `gallery` should be `album`, and `play_duration` should be `600`. Subtract `time` from `next_time`: that is how many seconds until the frame next wakes. If the frame refuses the first command, add `"image": "001.jpg"` to it. The vendor's page says the image is optional.
4. Put the frame to sleep, then watch for it on the network:

   ```sh
   curl -sS -X POST "http://${BLOOMIN8_FRAME_HOST}/sleep"
   ping "${BLOOMIN8_FRAME_HOST}"
   ```

   Leave `ping` running and watch the frame. A sleeping frame doesn't answer. Stop `ping` with Ctrl+C when you are done.
5. Wait for the time you worked out in item 3, and write down what happens:

   | Question | What you see | What it means |
   | --- | --- | --- |
   | Does the picture change by itself? | The screen redraws with another picture | The design works. If it doesn't change, see below |
   | Does the frame join Wi-Fi when it changes? | `ping` gets answers for a while | If it does, each change costs more battery than a redraw alone. Section 11 measures how much |
   | How long is it awake? | How long `ping` keeps answering | Compare with the max idle time from section 2 |
   | In what order does it show the pictures? | 001, 002, 003, or another order | The vendor doesn't say |

6. Test "show next". Wake the frame with the app, then:

   ```sh
   curl -sS -X POST "http://${BLOOMIN8_FRAME_HOST}/showNext"
   ```

   The picture should change within about 30 seconds. The vendor says a wake, render and display takes 10 to 30 seconds.
7. When the screen has finished, set the slideshow to 12 hours and put the frame to sleep. Don't skip this, or the frame keeps changing every 10 minutes:

   ```sh
   curl -sS -X POST "http://${BLOOMIN8_FRAME_HOST}/show" \
     -H "Content-Type: application/json" \
     -d '{"play_type": 1, "gallery": "album", "duration": 43200}'
   curl -sS "http://${BLOOMIN8_FRAME_HOST}/deviceInfo"
   curl -sS -X POST "http://${BLOOMIN8_FRAME_HOST}/sleep"
   ```

   Write down whether sending `/show` again redraws the screen, and whether it starts again from the first picture. Subtract `time` from `next_time` again. If the answer is nearer the `sleep_duration` from section 2 than 43200, the frame's sleep setting is deciding the wake, not the slideshow. Record that.

Also check the pictures themselves: each fills the screen with no bars, is the right way up, and nothing is stretched or cut off. The frame's picture size is not fully settled. BLOOMIN8 lists the panel as 1200 x 1600, its device info reports that size, and the vendor's integration sends 1200 x 1600 for a portrait frame (read from its code). This is the test.

Write the results into the [open questions](../design.md#open-questions).

**If the picture doesn't change by itself**, stop here. Two things to try, in order:

- A playlist in place of a gallery slideshow. The integration's `put_playlist` action makes one from a list of pictures, each with a `duration`, and `show_playlist` starts it. The units of `duration` aren't documented, so test with a small number.
- Scheduled pull, once a day. The frame asks the hub for one picture at each wake. It can't keep a stock of pictures or change early, but it is documented. The earlier version of this page has the steps: see this file's history.

### 4. Add the frame to Home Assistant

The vendor's integration is custom software, so take a backup first.

1. Go to **Settings > Marketplace** and search for `BLOOMIN8`. Open **BLOOMIN8 E-Ink Canvas**, select **Install**, check the version, and select **Install** again. If it isn't in the catalog, select **Add from link** and enter `https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component`. That route asks you to connect a GitHub account. Restart Home Assistant if it asks.
2. Wake the frame with the app. Setup reads the frame, so it must be awake.
3. Go to **Settings > Devices & services > Add Integration**, choose **BLOOMIN8 E-Ink Canvas**, then **Manual setup (IP)**:

   | Field | Value | Why |
   | --- | --- | --- |
   | **IP Address** | The frame's address | |
   | **Display Name** | Leave it as `BLOOMIN8 E-Ink Canvas` | With that name, and the frame put in the area **Living Room** when setup ends, the entity IDs start with `living_room_bloomin8_e_ink_canvas_`, as on this page. With another name or area, replace that part in every entity ID below |
   | **Bluetooth MAC Address (optional)** | The frame's Bluetooth address, in capitals with colons: `AA:BB:CC:DD:EE:FF`. If the form offers a list of Bluetooth devices, pick the frame there and leave this field empty | Without it there is no **Wake (Bluetooth)** button. The frame's device info gives the address as `bt_mac` with no colons. Entered that way, it is saved, the wake fails every time, and Home Assistant offers the frame as a new device each time it wakes |
   | **Auto wake via BLE before API calls** | Off | See the [battery rules](#battery-rules) |
   | **Display Orientation** | Portrait | |

4. Open the frame's device page and check these entities exist. The page uses them:

   | Entity | Used for |
   | --- | --- |
   | `media_player.living_room_bloomin8_e_ink_canvas_media_player` | The target of the integration's actions |
   | `button.living_room_bloomin8_e_ink_canvas_wake_bluetooth` | Waking the frame. It is only created when a Bluetooth address is set and the hub has working Bluetooth at setup |
   | `sensor.living_room_bloomin8_e_ink_canvas_battery` | The battery at the last time the frame was read. It keeps that value while the frame sleeps |
   | `select.living_room_bloomin8_e_ink_canvas_max_idle_time` | How long the frame stays awake with no requests |

   The IDs are read from the owner's hub. Check yours under **Settings > Tools > States**.
5. While the frame is still awake, set **Max Idle Time** to **1 minute**. The integration's notes say a very low value can make the frame fall asleep between actions, so don't go lower.
6. If BLOOMIN8 Pull is installed from an earlier version of this page, remove it: delete the `bloomin8_pull:` block from `configuration.yaml` and its token from `secrets.yaml`, uninstall it in the Marketplace, and restart.

Things to know about the integration:

- Its actions don't fail loudly. If the frame is asleep, `sleep`, `show_next` and the others write a line to the frame's **Logs** sensor and return as if nothing happened (read from its code). So the scripts below check the frame is awake themselves.
- It never reads the frame on a timer. Its sensors change only when something reads the frame while it's awake.
- Don't put the frame's media player on a dashboard. Any request to an awake frame restarts its idle timer.

### 5. Test the Bluetooth wake

The refill on a schedule and "next picture" both need the hub to wake the frame. Test this before building on it.

On the owner's hub (a Pi 5 using its own Bluetooth) it works: on 19 Dec 2026 the frame answered 8 seconds after the press, from sleep. The earlier attempts had all failed with "not found in HA Bluetooth cache or not connectable", because the Bluetooth address was saved without colons. That was two wakes in a row. On 20 Dec 2026 one press failed with a Bluetooth error in the log (`WriteValue ... doesn't exist`) and the next press, a minute later, worked. So how often it works over weeks is still to be seen.

1. Make sure the frame is asleep: leave it alone for a few minutes with the app closed.
2. On the frame's device page, press **Wake (Bluetooth)**. The press sends the signal, waits 4 seconds, then tries to read the frame up to three times. It can take about 25 seconds. On the owner's hub it returned after 7.
3. From your computer, check the frame answers:

   ```sh
   curl -sS -m 5 "http://${BLOOMIN8_FRAME_HOST}/deviceInfo"
   ```

4. Press **Sleep**.
5. Repeat a few times. Write down how often it works and how long the frame takes to answer after the press.

If it fails:

1. Check how the Bluetooth address is saved. On the integration's entry, select **Reconfigure**. The address must be in capitals with colons, like the one in the list of Bluetooth devices on that form. If it isn't, correct it and submit. This is the cause if the log says "not found in HA Bluetooth cache or not connectable", or if Home Assistant keeps offering the frame as a new device. Dismiss the leftover **Discovered** card afterwards.
2. Go to **Settings > Connectivity > Bluetooth** and check the hub's adapter is listed.
3. Open the **Bluetooth Advertisement Monitor** from that page and look for the frame's Bluetooth address. If it isn't there, the hub doesn't hear the frame.
4. Move the hub and the frame closer for one test. Home Assistant's docs say to keep an adapter away from USB 3 devices, Wi-Fi access points and metal cases, and that a connection can take "thirty seconds or more".
5. If it works up close but not in place, add an ESPHome Bluetooth proxy near the frame. See [Ideas to try next](#ideas-to-try-next).

Without a Bluetooth wake, the gallery still works and the frame still changes pictures by itself. The refill needs you to wake the frame with the app and run the script by hand. "Next picture" by voice does not work.

### 6. Assign a Google Photos album

1. In Google Photos, make an album for the frame and turn on link sharing for it. **Anyone who has the link can see the album.** Treat the link like a password: put only pictures you'd be happy to share in it, and never paste the link into this repository.
2. In **Settings > Marketplace**, install [Album Slideshow](https://github.com/eyalgal/album_slideshow) and restart. It is community software, so take a backup first.
3. Go to **Settings > Devices & services > Add Integration**, choose Album Slideshow, and paste the link. Name the slideshow after the album, for example `Family`. It makes a camera entity that shows one picture from the album at a time, plus the settings below.
4. Open the slideshow's device page and set it up for a portrait frame:

   | Setting | Value | Why |
   | --- | --- | --- |
   | **Pause slideshow** | On | Left alone, the slideshow moves on every 60 seconds. Paused, it only moves when the refill says. Its docs say "Next slide" still works while paused |
   | **Aspect ratio** | `3:4` | The frame's shape, hung portrait |
   | **Fill mode** | `cover` | "Crop to fill canvas", so there are no bars |
   | **Orientation mismatch** | `single` or `avoid` | What to do with a landscape picture. `single` crops it to portrait. `avoid` skips it. The default, `pair`, shows two side by side |
   | **Max resolution** | `1440p` | The short edge, so above the 1200 the frame needs. There is no 1200 option. The script brings it down to the exact size |
   | **Order mode** | Your choice | Which pictures a refill takes: `random`, `album_order`, `newest_added` and others |

5. On the hub, create the folder `/media/frame/gallery/`, with the File editor or Samba. The script doesn't make folders. The refill makes `/media/frame/originals/` itself: on the owner's hub the camera snapshot action created it.

### 7. Edit pictures on the hub

Each picture from the album has to become a 1200 x 1600 baseline JPEG. This repo's script does that. See its [README](../../scripts/README.md) for the details.

1. Copy [`prepare_frame_picture.py`](../../scripts/prepare_frame_picture.py) to `/config/scripts/` on the hub.
2. Add these to `configuration.yaml`, with your frame's address in the four places:

   ```yaml
   shell_command:
     prepare_frame_picture: >-
       python3 /config/scripts/prepare_frame_picture.py
       "{{ src | default('/media/frame/originals/' ~ name ~ '.jpg') }}" /media/frame/gallery/{{ name }}.jpg
       --saturation {{ states('input_number.frame_saturation') | float(1) }}
       --contrast {{ states('input_number.frame_contrast') | float(1) }}
       --gamma {{ states('input_number.frame_gamma') | float(1) }}
     frame_take_phone_picture: >-
       mv "/media/frame/from-phone/{{ file }}" "/media/frame/originals/{{ name }}.jpg"
     upload_frame_picture: >-
       curl -sS --fail -m 50 --connect-timeout 5
       -F "image=@/media/frame/gallery/{{ name }}.jpg"
       "http://<frame address>/upload?filename={{ name }}.jpg&gallery=album&show_now=0"
     frame_wait_awake: >-
       curl -sS --fail -o /dev/null --connect-timeout 3 -m 5
       --retry 10 --retry-delay 3 --retry-all-errors --retry-max-time 45
       "http://<frame address>/deviceInfo"

   rest_command:
     frame_start_slideshow:
       url: "http://<frame address>/show"
       method: post
       content_type: "application/json"
       payload: >-
         {"play_type": 1, "gallery": "album",
         "duration": {{ (86400 / (states('input_number.frame_changes_per_day') | int(2))) | int }}}
     frame_show_picture:
       url: "http://<frame address>/show"
       method: post
       content_type: "application/json"
       payload: >-
         {"play_type": 1, "gallery": "album", "image": "/gallerys/album/{{ name }}",
         "duration": {{ (86400 / (states('input_number.frame_changes_per_day') | int(2))) | int }}}
   ```

   | Command | What it does |
   | --- | --- |
   | `prepare_frame_picture` | Fits the picture in `/media/frame/originals/` with the name it is given to the frame, and saves it in the gallery folder under the same name. Given a `src` as well, it reads that file instead: section 15 uses this for a picture from your phone. It reads the three color helpers from section 8, and leaves the color alone until they exist |
   | `frame_take_phone_picture` | Moves a picture out of `/media/frame/from-phone/` into `/media/frame/originals/`, under the gallery name it is given. Section 15 uses it |
   | `upload_frame_picture` | Uploads one prepared picture into the frame's `album` gallery. One file per call keeps each call inside the 60 seconds Home Assistant allows a shell command |
   | `frame_wait_awake` | Asks the frame for its device info, and keeps trying for up to 45 seconds. It is how the scripts know the frame is really awake |
   | `frame_start_slideshow` | Sends the frame the time between pictures, worked out from **Frame changes per day**. It names no picture. Section 9 uses it |
   | `frame_show_picture` | Shows the gallery picture it is given, and keeps the slideshow going from there. The refill in section 8 ends with it, and "previous picture" in section 10 uses it |

3. Restart Home Assistant.
4. Test the first command. Copy any photo to `/media/frame/originals/test.jpg`, making the folder first. Go to **Settings > Tools > Actions**, choose `shell_command.prepare_frame_picture`, give it the data `name: test`, and perform it. `returncode: 0` means it worked, and `/media/frame/gallery/test.jpg` now exists. Delete both files afterwards. Anything else, read `stderr`.

Not confirmed, so treat these as part of the test:

- That `python3` in Home Assistant's container can load Pillow from a shell command. It should, since Home Assistant itself uses Pillow.
- That the container's `curl` is version 7.71 or newer, which `--retry-all-errors` needs.
- That a failed command only shows as a `returncode` other than `0`. The docs' own example reads the `returncode`, but they don't say a failure never stops a script.

**Color.** The script can also change saturation, contrast and gamma. The command takes them from three helpers, which start at 1, meaning no change. The frame dithers every picture itself, and its device info reports a `gamma` and a `saturation` "applied during rendering". [Section 12](#12-adjust-the-color) has how to change the settings and test them on the frame.

### 8. Fill the gallery

1. Create six helpers under **Settings > Devices & services > Helpers > Create helper**. After you create each number, set its value: a new number may start at its minimum.

   | Helper type | Name | Entity | Settings | Start value |
   | --- | --- | --- | --- | --- |
   | **Number** | Frame changes per day | `input_number.frame_changes_per_day` | Minimum 1, maximum 24, step 1 | 2 |
   | **Number** | Frame gallery size | `input_number.frame_gallery_size` | Minimum 5, maximum 100, step 1 | 30 |
   | **Date and/or time** | Frame last refill | `input_datetime.frame_last_refill` | Date and time | Leave it |
   | **Number** | Frame saturation | `input_number.frame_saturation` | Minimum 0.5, maximum 2, step 0.05 | 1 |
   | **Number** | Frame contrast | `input_number.frame_contrast` | Minimum 0.5, maximum 2, step 0.05 | 1 |
   | **Number** | Frame gamma | `input_number.frame_gamma` | Minimum 0.5, maximum 1.5, step 0.05 | 1 |

2. Add the two scripts to `scripts.yaml`, with your slideshow's camera in place of `camera.<your slideshow camera>`. Home Assistant's default `configuration.yaml` loads that file.

   ```yaml
   frame_wake:
     alias: "Frame: wake"
     mode: queued
     sequence:
       - action: button.press
         continue_on_error: true
         target:
           entity_id: button.living_room_bloomin8_e_ink_canvas_wake_bluetooth
       - action: shell_command.frame_wait_awake
         response_variable: probe
       - variables:
           result:
             awake: "{{ probe.returncode == 0 }}"
       - stop: "Checked whether the frame answers"
         response_variable: result

   frame_refill_gallery:
     alias: "Frame: refill the gallery"
     mode: single
     variables:
       camera: camera.<your slideshow camera>
       size: "{{ states('input_number.frame_gallery_size') | int(30) }}"
     sequence:
       # 1. Prepare every picture. The frame is asleep.
       - repeat:
           count: "{{ size }}"
           sequence:
             - action: album_slideshow.next_slide
               data:
                 entry_id: "{{ state_attr(camera, 'entry_id') }}"
             - delay: "00:00:30"
             - action: camera.snapshot
               target:
                 entity_id: "{{ camera }}"
               data:
                 filename: "/media/frame/originals/{{ '%03d' | format(repeat.index) }}.jpg"
             - action: shell_command.prepare_frame_picture
               data:
                 name: "{{ '%03d' | format(repeat.index) }}"
               response_variable: prepared
             - if: "{{ prepared.returncode != 0 }}"
               then:
                 - stop: "A picture could not be prepared"
                   error: true
       # 2. Wake the frame once.
       - action: script.frame_wake
         response_variable: wake
       - if: "{{ not wake.awake }}"
         then:
           - stop: "The frame did not wake"
             error: true
       # 3. Upload, start the slideshow, read the battery, sleep.
       - repeat:
           count: "{{ size }}"
           sequence:
             - action: shell_command.upload_frame_picture
               data:
                 name: "{{ '%03d' | format(repeat.index) }}"
               response_variable: uploaded
             - if: "{{ uploaded.returncode != 0 }}"
               then:
                 - stop: "An upload failed"
                   error: true
       - action: rest_command.frame_show_picture
         data:
           name: "001.jpg"
       - action: input_datetime.set_datetime
         target:
           entity_id: input_datetime.frame_last_refill
         data:
           timestamp: "{{ now().timestamp() }}"
       - delay: "00:00:45"
       - action: bloomin8_eink_canvas.refresh_device_info
         target:
           entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
       - action: bloomin8_eink_canvas.sleep
         target:
           entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
   ```

3. Add the automation to `automations.yaml`. It looks once a night, and refills when the frame has shown the whole gallery:

   ```yaml
   - id: frame_refill_when_used_up
     alias: "Frame: refill the gallery when it is used up"
     triggers:
       - trigger: time
         at: "03:00:00"
     conditions:
       - condition: template
         value_template: >-
           {% set last = state_attr('input_datetime.frame_last_refill', 'timestamp') | float(0) %}
           {% set days = (states('input_number.frame_gallery_size') | float(30))
                         / (states('input_number.frame_changes_per_day') | float(2)) %}
           {{ now().timestamp() - last >= days * 86400 }}
     actions:
       - action: script.frame_refill_gallery
   ```

4. Reload **Scripts** and **Automations** under **Settings > Tools > YAML**.
5. Run it once by hand: go to **Settings > Automations & scenes > Scripts** and run **Frame: refill the gallery**. With 30 pictures the first part takes about 16 minutes on the hub, because it waits 30 seconds for each picture to load. Then it wakes the frame and uploads.

How it behaves:

- **`script.frame_wake` is the only thing that wakes the frame.** It presses **Wake (Bluetooth)**, then waits until the frame answers. If you woke the frame with the app first, the press does no harm.
- **The wake fails:** the script stops before any upload and the frame keeps playing its old gallery. A sleeping frame spends nothing on that. **Frame last refill** isn't set, so the automation tries again the next night.
- **An upload fails part way:** the frame is left awake with a mix of old and new pictures, and falls asleep after its max idle time. Run the script again.
- **A refill ends on `001.jpg`.** Its last request names that picture, so the frame starts the new gallery from the top, and comes back to the album if a picture sent from the BLOOMIN8 app took it off. The 45 second wait lets the screen finish before the hub reads the frame.
- **The file names are `001.jpg` up to the gallery size,** and each refill replaces them. So the frame's storage doesn't grow.
- **If you lower the gallery size,** the higher-numbered pictures stay on the frame. Clear the gallery once, with the frame awake: under **Settings > Tools > Actions**, perform `bloomin8_eink_canvas.delete_gallery` and then `bloomin8_eink_canvas.create_gallery`, each with the target `media_player.living_room_bloomin8_e_ink_canvas_media_player` and the data `name: album`. Then run the refill. On the owner's frame on 20 Dec 2026 the two actions emptied the gallery while its slideshow was set, and the frame took the uploads and showed `001.jpg` afterwards.
- **A picture you add to the album** reaches the frame at the next refill. Run the script by hand to get it sooner. That costs one wake.

Check these the first time:

- The size of the files in `/media/frame/originals/`. They should be 1440 x 1920. The script copes with any size, but a different one means a setting in section 6 is off.
- The files in `/media/frame/gallery/` are 30 different pictures. If some repeat, 30 seconds isn't long enough for Album Slideshow to load the next one: raise the delay.
- The reply to each upload. The vendor's page says `"status": 100` "indicates success". On the owner's frame the replies don't match that: on 20 Dec 2026 all 30 uploads of a refill answered `"status": 0` with HTTP 200, over existing file names and into an empty gallery alike, and the pictures were stored. `001.jpg` read back from the frame was the same file, byte for byte, as the hub's copy. So 0 is not a failure. What sets 100 apart is an [open question](../design.md#open-questions), and `curl --fail` only sees the HTTP code.
- The 45 seconds `frame_wait_awake` waits is a first value. Set it from the times you wrote down in section 5, and keep it under 60.
- Not confirmed: what the RESTful command does to the script when the frame doesn't answer. The docs don't say.

### 9. Change how often the picture changes

The frame holds the time between pictures, so a new rate has to be sent to it. This automation does that when you change **Frame changes per day**. Add it to `automations.yaml`:

```yaml
- id: frame_apply_change_rate
  alias: "Frame: apply a new change rate"
  triggers:
    - trigger: state
      entity_id: input_number.frame_changes_per_day
      for: "00:01:00"
  conditions:
    - condition: template
      value_template: >-
        {{ trigger.from_state is not none
           and trigger.from_state.state not in ['unknown', 'unavailable'] }}
  actions:
    - action: script.frame_wake
      response_variable: wake
    - if: "{{ wake.awake }}"
      then:
        - action: rest_command.frame_start_slideshow
        - delay: "00:00:45"
        - action: bloomin8_eink_canvas.refresh_device_info
          target:
            entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
        - action: bloomin8_eink_canvas.sleep
          target:
            entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
```

It waits a minute after your last change, so dragging a slider sends one request, not ten. The condition keeps it from waking the frame when the helper only gets its value back after a restart.

| Frame changes per day | Time between pictures | A gallery of 30 lasts |
| --- | --- | --- |
| 1 | 24 hours | 30 days |
| 2 | 12 hours | 15 days |
| 4 | 6 hours | 7.5 days |
| 6 | 4 hours | 5 days |
| 12 | 2 hours | 2.5 days |

More changes a day cost more battery: each one is a wake and a screen refresh, and the gallery runs out sooner, so refills come more often too. The vendor's battery figure is for one change a day. Raise **Frame gallery size** along with the rate if you want fewer refills. Section 11 gives you the real cost.

Not confirmed: whether sending `/show` again redraws the screen or starts the gallery from its first picture. Section 3, item 7 is where you find out. If the wake fails, the new rate is not sent, and the next refill sends it.

To change the rate, set **Frame changes per day**: find it under **Settings > Devices & services > Helpers**, or add it to a dashboard. A minute later the hub wakes the frame and sends the new time between pictures.

To change it by voice as well, add this automation. It only sets the helper, and the automation above does the rest. On the owner's hub the sentence was tried typed into Assist, not spoken:

```yaml
- id: frame_change_rate_by_voice
  alias: "Frame: change rate by voice"
  triggers:
    - trigger: conversation
      command: "change the (picture|photo) once a day"
      id: "1"
    - trigger: conversation
      command: "change the (picture|photo) twice a day"
      id: "2"
    - trigger: conversation
      command: "change the (picture|photo) four times a day"
      id: "4"
    - trigger: conversation
      command: "change the (picture|photo) six times a day"
      id: "6"
  actions:
    - action: input_number.set_value
      target:
        entity_id: input_number.frame_changes_per_day
      data:
        value: "{{ trigger.id | int }}"
    - set_conversation_response: "Okay. I'll tell the frame in a minute."
```

Each rate is its own fixed sentence, because Speech-to-Phrase only knows sentences it has been trained on. Add a trigger for any other rate you want. Then "Penguin Frog, change the picture twice a day" works.

### 10. Next picture by voice

The pictures are already on the frame, so this sends none. It wakes the frame, tells it to show the next picture in its gallery, and puts it back to sleep. It works at any time, ahead of the frame's own next change.

1. Add the script to `scripts.yaml`:

   ```yaml
   frame_next_picture:
     alias: "Frame: next picture"
     mode: single
     sequence:
       - action: script.frame_wake
         response_variable: wake
       - if: "{{ not wake.awake }}"
         then:
           - stop: "The frame did not wake"
             error: true
       - action: bloomin8_eink_canvas.show_next
         target:
           entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
       - delay: "00:00:45"
       - action: bloomin8_eink_canvas.refresh_device_info
         target:
           entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
       - action: bloomin8_eink_canvas.sleep
         target:
           entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
   ```

2. Add the automation to `automations.yaml`:

   ```yaml
   - id: frame_next_picture_by_voice
     alias: "Frame: next picture by voice"
     triggers:
       - trigger: conversation
         command:
           - "(next|new) (picture|photo) [on the frame]"
           - "(change|switch) the [frame] (picture|photo)"
     actions:
       - action: script.turn_on
         target:
           entity_id: script.frame_next_picture
       - set_conversation_response: "On it. I'm waking the frame, so give me a minute."
   ```

3. Reload **Scripts** and **Automations**, then type `next picture` into Assist. If it works typed but not spoken, Speech-to-Phrase has to learn the sentence: see [Adding a command](../home-assistant-quickstart.md#adding-a-command).

Now "Penguin Frog, next picture" works. You can also run **Frame: next picture** from the interface.

Why it is built this way:

- Assist speaks the reply when the automation finishes, not when the reply is set. The work takes about a minute, so the automation starts the script with `script.turn_on`, which doesn't wait, and replies at once.
- So Penguin Frog says "on it" even when the wake then fails. Look at the script's last run under **Settings > Automations & scenes > Scripts** if the picture doesn't change.
- The 45 second wait lets the screen finish before the frame is told to sleep. Not confirmed: that telling it to sleep sooner would cut the redraw short. Try a shorter wait once it works: the less time awake, the better.
- The frame counts again from the change you asked for. On the owner's frame, `next_time` was the time between pictures after each "show next" and each `/show` (19 and 20 Dec 2026).

**Previous picture.** The frame's API has "show next" and no "show previous". So this script reads which picture the frame is showing, works out the file name before it, and asks for that one with `rest_command.frame_show_picture` from section 7. Add it to `scripts.yaml`:

```yaml
frame_previous_picture:
  alias: "Frame: previous picture"
  mode: single
  sequence:
    - action: script.frame_wake
      response_variable: wake
    - if: "{{ not wake.awake }}"
      then:
        - stop: "The frame did not wake"
          error: true
    - action: bloomin8_eink_canvas.refresh_device_info
      target:
        entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
    - delay: "00:00:02"
    - variables:
        read: "{{ states('sensor.living_room_bloomin8_e_ink_canvas_current_image') }}"
        size: "{{ states('input_number.frame_gallery_size') | int(30) }}"
    - if: "{{ not read is match('^\\d{3}\\.jpg$') }}"
      then:
        - stop: "The frame is not showing a gallery picture"
          error: true
    - action: rest_command.frame_show_picture
      data:
        name: "{{ '%03d' | format((read[:3] | int - 2) % size + 1) }}.jpg"
    - delay: "00:00:45"
    - action: bloomin8_eink_canvas.refresh_device_info
      target:
        entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
    - action: bloomin8_eink_canvas.sleep
      target:
        entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
```

On the owner's frame, the same `/show` request sent by hand on 20 Dec 2026 put `003.jpg` on the screen while the frame was showing `004.jpg`, and the frame stayed in gallery mode. The vendor's page only says `image` is a "path to an image to display immediately". Not confirmed: that the slideshow carries on from that picture, and that the script runs as written. Before `001.jpg` the script goes to the last picture.

**Back to the album.** A picture sent from the BLOOMIN8 app takes the frame off the album: see [section 13](#13-a-dashboard-for-the-frame). This script brings it back in one wake. It asks for the album picture the hub last knew the frame was on, with `rest_command.frame_show_picture`, and the slideshow carries on from there. Add it to `scripts.yaml`:

```yaml
frame_back_to_album:
  alias: "Frame: back to the album"
  mode: single
  icon: mdi:image-album
  sequence:
    - action: script.frame_wake
      response_variable: wake
    - if: "{{ not wake.awake }}"
      then:
        - stop: "The frame did not wake"
          error: true
    - action: rest_command.frame_show_picture
      data:
        name: >-
          {% set last = (state_attr('camera.frame_current_picture', 'file_path') or '').split('/') | last %}
          {{ last if last is match('^\d{3}\.jpg$') else '001.jpg' }}
    - delay: "00:00:45"
    - action: bloomin8_eink_canvas.refresh_device_info
      target:
        entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
    - action: bloomin8_eink_canvas.sleep
      target:
        entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
```

The camera from section 13 keeps pointing at the last album picture while the frame is off the album, so that is the picture the frame returns to. Without that camera, the script asks for `001.jpg`. On the owner's frame on 21 Dec 2026 it worked: the frame was showing a picture sent from the BLOOMIN8 app, the hub's last album picture was `004.jpg`, and after the script the frame reported `004.jpg`. A "next picture" then went on to `005.jpg`.

### 11. Measure the battery

The page removes the wakes it can. What is left has to be measured, because the vendor gives no figures.

- **Ignore readings taken on the charger.** On 19 Dec 2026 the frame read 55%, then 100% while charging, then 55% again 34 minutes later. It probably reports 100% whenever it's plugged in.
- **Don't wake the frame to read the battery.** `sensor.living_room_bloomin8_e_ink_canvas_battery` updates at each refill and each "next picture", because both read the frame before it sleeps. Look at the sensor's history after two refills.
- **The reading is a whole percent.** One percent is about 100 mAh, so a single refresh won't show. Measure over many.

[Frame battery](../frame-battery.md) has the findings so far, the tests that give a cost per refresh and per hour awake, and the sum for days per charge.

### 12. Adjust the color

Three helpers from section 8 set how every picture is prepared:

| Helper | What it does |
| --- | --- |
| **Frame saturation** | Above 1 gives stronger color, below 1 weaker |
| **Frame contrast** | Above 1 gives more contrast |
| **Frame gamma** | Below 1 brightens the midtones, above 1 darkens them |

A new value is used the next time a picture is prepared, so the whole gallery gets it at the next refill. To see it sooner, test it on the picture the frame is showing. This script prepares that one picture again from its original, uploads it under the same name, and has the frame redraw it. Add it to `scripts.yaml`:

```yaml
frame_test_picture_settings:
  alias: "Frame: test the picture settings"
  mode: single
  sequence:
    - action: script.frame_wake
      response_variable: wake
    - if: "{{ not wake.awake }}"
      then:
        - stop: "The frame did not wake"
          error: true
    - action: bloomin8_eink_canvas.refresh_device_info
      target:
        entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
    - delay: "00:00:02"
    - variables:
        read: "{{ states('sensor.living_room_bloomin8_e_ink_canvas_current_image') }}"
    - if: "{{ not read is match('^\\d{3}\\.jpg$') }}"
      then:
        - stop: "The frame is not showing a gallery picture"
          error: true
    - action: shell_command.prepare_frame_picture
      data:
        name: "{{ read[:3] }}"
      response_variable: prepared
    - if: "{{ prepared.returncode != 0 }}"
      then:
        - stop: "The picture could not be prepared"
          error: true
    - action: shell_command.upload_frame_picture
      data:
        name: "{{ read[:3] }}"
      response_variable: uploaded
    - if: "{{ uploaded.returncode != 0 }}"
      then:
        - stop: "The upload failed"
          error: true
    - action: rest_command.frame_show_picture
      data:
        name: "{{ read }}"
    - delay: "00:00:45"
    - action: bloomin8_eink_canvas.refresh_device_info
      target:
        entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
    - action: bloomin8_eink_canvas.sleep
      target:
        entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
```

To find your settings:

1. Change one helper a little, for example **Frame saturation** to 1.15.
2. Run **Frame: test the picture settings** and look at the frame about a minute later.
3. Repeat until the picture looks right. Each test is one wake and one screen refresh, so change one thing at a time.
4. Run **Frame: refill the gallery** to give every picture the new settings, or leave it to the next refill.

How it behaves:

- **Only the picture on the frame changes.** The other pictures keep the settings they were prepared with until a refill.
- **The frame counts its next change from the test,** as it does after "next picture".
- **If a step fails after the wake,** the frame is left awake and falls asleep after its max idle time.
- A starting point if the pictures look dull: saturation 1.15 and gamma 0.85, from the [eink-optimize](https://github.com/fwmone/eink-optimize) README's settings for this frame. They are that author's taste, not a vendor figure.

On the owner's frame the same three requests were sent by hand on 20 Dec 2026, with a copy of `003.jpg` prepared at saturation 1.3 and contrast 1.1 on a computer. The frame answered each one. Not confirmed: that the screen showed the new copy, because that upload was the one that answered `"status": 0` (see section 8), and that the script runs as written.

### 13. A dashboard for the frame

The dashboard shows the picture on the frame, buttons for wake, previous and next, a link to every picture in the gallery, a button that sends the picture to your phone (section 14), a button that brings the frame back to the album (section 10), when the picture next changes, the schedule and color settings, and the frame's battery and log as of the last read. Nothing on it asks the frame for anything, so opening it costs no battery. Only the buttons and a new **Frame changes per day** wake the frame.

The picture is the hub's own copy, from `/media/frame/gallery/`. The hub only learns which picture is showing when it reads the frame during a wake. In between, it works the picture out: the frame changes every 24 ÷ **Frame changes per day** hours, in file-name order. On the owner's frame that held on 20 Dec 2026: the hub expected `004.jpg` one change after reading `003.jpg`, and the frame was showing it.

1. Add the camera. Go to **Settings > Devices & services > Add Integration**, choose **Local file**, and give it `/media/frame/gallery/001.jpg`. Rename the entity to `camera.frame_current_picture`.
2. Add the sensor. Go to **Settings > Devices & services > Helpers > Create helper > Template > Sensor**. Name it `Frame next picture`, set the device class to **Timestamp**, and use this state template:

   ```jinja
   {% set nt = state_attr('sensor.living_room_bloomin8_e_ink_canvas_current_image', 'next_time') | int(0) %}
   {% set step = (86400 / (states('input_number.frame_changes_per_day') | int(2))) | int %}
   {% set n = now().timestamp() %}
   {% if nt > 0 %}{{ (nt if nt > n else nt + ((n - nt) // step + 1) * step) | int | as_datetime }}{% else %}{{ none }}{% endif %}
   ```

   `next_time` is the frame's own next change, as of the last read. Once that time has passed, the template adds the time between pictures until it is in the future again.
3. Add the automation to `automations.yaml`. It points the camera at the picture the frame should be showing:

   ```yaml
   - id: frame_update_dashboard_picture
     alias: "Frame: update the dashboard picture"
     mode: queued
     triggers:
       - trigger: state
         entity_id: sensor.living_room_bloomin8_e_ink_canvas_current_image
       - trigger: state
         entity_id: sensor.frame_next_picture
       - trigger: homeassistant
         event: start
     variables:
       read: "{{ states('sensor.living_room_bloomin8_e_ink_canvas_current_image') }}"
       changes: >-
         {% set nt = state_attr('sensor.living_room_bloomin8_e_ink_canvas_current_image', 'next_time') | int(0) %}
         {% set step = (86400 / (states('input_number.frame_changes_per_day') | int(2))) | int %}
         {% set n = now().timestamp() %}
         {{ 0 if nt == 0 or n < nt else ((n - nt) // step + 1) | int }}
       size: "{{ states('input_number.frame_gallery_size') | int(30) }}"
       path: >-
         {% if read is match('^\d{3}\.jpg$') %}/media/frame/gallery/{{ '%03d' | format((read[:3] | int - 1 + changes) % size + 1) }}.jpg{% else %}/media/frame/gallery/{{ read }}{% endif %}
     conditions:
       - condition: template
         value_template: >-
           {{ read not in ['unknown', 'unavailable']
              and path != state_attr('camera.frame_current_picture', 'file_path') }}
     actions:
       - action: local_file.update_file_path
         target:
           entity_id: camera.frame_current_picture
         data:
           file_path: "{{ path }}"
   ```

4. Make the dashboard. Go to **Settings > Dashboards > Add dashboard**, name it `Frame Control`, open it, and choose **Edit dashboard > Raw configuration editor** from the menu. Paste:

   ```yaml
   views:
     - type: sections
       title: Frame
       path: frame
       icon: mdi:image-frame
       max_columns: 3
       sections:
         - type: grid
           cards:
             - type: heading
               heading: On the frame
               icon: mdi:image-frame
             - type: picture-entity
               entity: camera.frame_current_picture
               show_name: false
               show_state: false
               camera_view: auto
               aspect_ratio: "3:4"
               grid_options:
                 columns: full
                 rows: auto
             - type: markdown
               text_only: true
               grid_options:
                 columns: full
               content: >-
                 {% set shown = (state_attr('camera.frame_current_picture', 'file_path') or '').split('/') | last %}
                 {% set s = states.sensor.living_room_bloomin8_e_ink_canvas_current_image %}
                 {% if is_state('script.frame_refill_gallery', 'on') %}A refill is running. The picture above may be a new one that is not on the frame yet.
                 {% elif not s.state is match('^\d{3}\.jpg$') %}The frame is **not showing an album picture**. The hub last read it {{ relative_time(s.last_updated) }} ago, when it showed `{{ s.state }}`, which the hub has no copy of. The picture above is the last album picture.
                 {% elif s.state == shown %}`{{ shown }}`, read from the frame {{ relative_time(s.last_updated) }} ago.
                 {% else %}`{{ shown }}`, estimated. The hub last read the frame {{ relative_time(s.last_updated) }} ago, when it showed `{{ s.state }}`.{% endif %}
             - type: button
               entity: script.frame_wake
               name: Wake
               icon: mdi:bluetooth-connect
               show_state: false
               tap_action:
                 action: perform-action
                 perform_action: script.turn_on
                 target:
                   entity_id: script.frame_wake
               grid_options:
                 columns: 4
                 rows: 2
             - type: button
               entity: script.frame_previous_picture
               name: Previous
               icon: mdi:skip-previous
               show_state: false
               tap_action:
                 action: perform-action
                 perform_action: script.turn_on
                 target:
                   entity_id: script.frame_previous_picture
               grid_options:
                 columns: 4
                 rows: 2
             - type: button
               entity: script.frame_next_picture
               name: Next
               icon: mdi:skip-next
               show_state: false
               tap_action:
                 action: perform-action
                 perform_action: script.turn_on
                 target:
                   entity_id: script.frame_next_picture
               grid_options:
                 columns: 4
                 rows: 2
             - type: button
               name: All pictures in the gallery
               icon: mdi:image-multiple
               icon_height: 28px
               tap_action:
                 action: navigate
                 navigation_path: /media-browser/browser/app%2Cmedia-source%3A%2F%2Fmedia_source/%2Cmedia-source%3A%2F%2Fmedia_source%2Flocal%2Fframe%2Fgallery
               grid_options:
                 columns: 6
                 rows: 2
             - type: button
               entity: script.frame_send_picture_to_phone
               name: Send to my phone
               icon: mdi:cellphone-arrow-down
               icon_height: 28px
               show_state: false
               tap_action:
                 action: perform-action
                 perform_action: script.turn_on
                 target:
                   entity_id: script.frame_send_picture_to_phone
               grid_options:
                 columns: 6
                 rows: 2
             - type: button
               entity: script.frame_back_to_album
               name: Back to the album
               icon: mdi:image-album
               icon_height: 28px
               show_state: false
               tap_action:
                 action: perform-action
                 perform_action: script.turn_on
                 target:
                   entity_id: script.frame_back_to_album
               grid_options:
                 columns: full
                 rows: 2
         - type: grid
           cards:
             - type: heading
               heading: Schedule
               icon: mdi:calendar-clock
             - type: tile
               entity: sensor.frame_next_picture
               name: Next picture
               icon: mdi:timer-sand
               grid_options:
                 columns: full
             - type: tile
               entity: input_number.frame_changes_per_day
               name: Changes per day
               features:
                 - type: numeric-input
                   style: buttons
               features_position: inline
               grid_options:
                 columns: full
             - type: tile
               entity: input_number.frame_gallery_size
               name: Gallery size
               features:
                 - type: numeric-input
                   style: buttons
               features_position: inline
               grid_options:
                 columns: full
             - type: tile
               entity: input_datetime.frame_last_refill
               name: Last refill
               icon: mdi:image-sync
               grid_options:
                 columns: full
             - type: markdown
               text_only: true
               grid_options:
                 columns: full
               content: >-
                 {% set rate = states('input_number.frame_changes_per_day') | int(2) %}
                 {% set size = states('input_number.frame_gallery_size') | int(30) %}
                 {% set last = state_attr('input_datetime.frame_last_refill', 'timestamp') | float(0) %}
                 A new picture every **{{ (24 / rate) | round(1) | replace('.0', '') }} hours**.
                 A gallery of {{ size }} lasts **{{ (size / rate) | round(1) | replace('.0', '') }} days**,
                 so this one runs out on {{ (last + size / rate * 86400) | timestamp_custom('%A %-d %B') }}.
                 The hub refills it at 3 AM the night after.


                 A new *Changes per day* wakes the frame a minute later to send it the new time.
                 A new *Gallery size* applies at the next refill.
         - type: grid
           cards:
             - type: heading
               heading: Adjust and debug
               icon: mdi:tune-variant
             - type: tile
               entity: input_number.frame_saturation
               name: Saturation
               features:
                 - type: numeric-input
                   style: buttons
               features_position: inline
               grid_options:
                 columns: full
             - type: tile
               entity: input_number.frame_contrast
               name: Contrast
               features:
                 - type: numeric-input
                   style: buttons
               features_position: inline
               grid_options:
                 columns: full
             - type: tile
               entity: input_number.frame_gamma
               name: Gamma
               features:
                 - type: numeric-input
                   style: buttons
               features_position: inline
               grid_options:
                 columns: full
             - type: markdown
               text_only: true
               grid_options:
                 columns: full
               content: >-
                 **1** leaves a picture as it is. Above 1 adds saturation or contrast.
                 A gamma below 1 brightens the picture.


                 **Test on the frame** prepares the picture on the frame again with these
                 settings and redraws it. It takes about a minute and wakes the frame once.
                 The other pictures get the settings at the next refill.
             - type: button
               entity: script.frame_test_picture_settings
               name: Test on the frame
               icon: mdi:image-check
               icon_height: 28px
               show_state: false
               tap_action:
                 action: perform-action
                 perform_action: script.turn_on
                 target:
                   entity_id: script.frame_test_picture_settings
               grid_options:
                 columns: 6
                 rows: 2
             - type: button
               entity: script.frame_refill_gallery
               name: Refill now
               icon: mdi:image-sync
               icon_height: 28px
               show_state: false
               tap_action:
                 action: perform-action
                 perform_action: script.turn_on
                 target:
                   entity_id: script.frame_refill_gallery
                 confirmation:
                   text: >-
                     Take a new set of pictures from the album and send them to the frame?
                     It takes about 20 minutes and wakes the frame once.
               grid_options:
                 columns: 6
                 rows: 2
             - type: tile
               entity: sensor.living_room_bloomin8_e_ink_canvas_battery
               name: Battery at the last read
               grid_options:
                 columns: full
             - type: tile
               entity: sensor.living_room_bloomin8_e_ink_canvas_logs
               name: Frame log
               icon: mdi:text-box-outline
               grid_options:
                 columns: full
   ```

How it behaves:

- **A button stays lit while its script runs.** Next, previous and the test take about a minute, and a refill about 20. Wake only wakes the frame, which falls asleep again after its max idle time.
- **The line under the picture says whether it is a reading or an estimate.** After a next, a previous or a refill, the hub has just read the frame. After the frame's own changes, it is worked out. It also says when a refill is running, and when the frame's last reading was not an album picture.
- **The estimate is wrong** if the frame missed a change, if you changed the picture with the BLOOMIN8 app, or once the frame passes the last picture in the gallery: what it shows after that is still an open question. The next read puts it right.
- **All pictures in the gallery** opens Home Assistant's media browser on `/media/frame/gallery/`, the hub's copy of what is on the frame. The link's address is built by hand from the folder's media source ID. Not confirmed in a browser.
- **The battery and the log are from the last read,** not live. Reading them live would mean asking the frame.
- **A picture that is not in `/media/frame/gallery/`,** such as one sent from the app, can't be shown. The automation logs an error and the camera keeps its last picture.
- **While a refill runs, the hub's copy is ahead of the frame.** The refill replaces the files in `/media/frame/gallery/` for about 17 minutes before it wakes the frame, so the dashboard can show a new picture that the frame doesn't hold yet.
- **A picture sent from the BLOOMIN8 app takes the frame off the album.** The app saves it in the frame's `default` gallery. On the owner's frame on 20 Dec 2026, "next picture" then showed the next picture in `default`, and so did a `frame_start_slideshow`, which names no picture: afterwards the frame reported `gallery: album` while showing a `default` picture. A `/show` request that names an album picture brought it back, which is why the refill ends with one. So **Refill now** puts it right, and so does a picture shared from your phone (section 15). For a quicker way back that keeps the pictures, press **Back to the album**: it wakes the frame once and asks for the album picture the hub last knew it was on. Not confirmed: whether the frame returns to the album by itself at its next change. To take such a picture off the frame, delete it in the app, or with the frame awake perform `bloomin8_eink_canvas.delete_image` with the same target and the data `filename` and `gallery: default`. That worked on the owner's frame for all 13 pictures in `default`.

### 14. Send the frame's picture to your phone

The hub holds a copy of every picture in the gallery, and section 13 already works out which one the frame is showing. So this wakes nothing: the hub sends its copy to your phone, as a notification from the Home Assistant app.

1. Find your phone's notify action. Go to **Settings > Tools > Actions** and type `notify.mobile_app`. The action is named after your phone. Use it in place of `notify.mobile_app_<your phone>` below.
2. Add the script to `scripts.yaml`:

   ```yaml
   frame_send_picture_to_phone:
     alias: "Frame: send the picture to my phone"
     mode: single
     icon: mdi:cellphone-arrow-down
     sequence:
       - action: notify.mobile_app_<your phone>
         data:
           title: "On the frame"
           message: >-
             {% set shown = (state_attr('camera.frame_current_picture', 'file_path') or '').split('/') | last %}
             {% set read = states('sensor.living_room_bloomin8_e_ink_canvas_current_image') %}
             {% if not read is match('^\d{3}\.jpg$') %}The frame is not showing an album picture. This is the last album picture, {{ shown }}.
             {% elif read == shown %}{{ shown }}, read from the frame.
             {% else %}{{ shown }}, estimated. The hub has not read the frame since it showed {{ read }}.{% endif %}
           data:
             image: "{{ state_attr('camera.frame_current_picture', 'file_path') | replace('/media/', '/media/local/', 1) }}"
             clickAction: /frame-control/frame
   ```

3. Add the automation to `automations.yaml`:

   ```yaml
   - id: frame_send_picture_by_voice
     alias: "Frame: send the picture to my phone by voice"
     triggers:
       - trigger: conversation
         command:
           - "send me the [frame] (picture|photo)"
           - "send the [frame] (picture|photo) to my phone"
     actions:
       - action: script.frame_send_picture_to_phone
       - set_conversation_response: "Sent. Have a look at your phone."
   ```

4. Reload **Scripts** and **Automations**, then type `send me the frame picture` into Assist. If it works typed but not spoken, Speech-to-Phrase has to learn the sentence: see [Adding a command](../home-assistant-quickstart.md#adding-a-command).

Now "Penguin Frog, send me the frame picture" works, and so does the **Send to my phone** button on the dashboard from section 13.

How it behaves:

- **The frame stays asleep.** The picture is the hub's copy in `/media/frame/gallery/`, the same one the dashboard shows.
- **It is the prepared copy:** 1200 x 1600, cropped to the frame and with your color settings. It is what the frame shows, not the full picture from the album.
- **The message says whether the hub read the picture from the frame or worked it out,** as the dashboard does. An estimate is wrong in the same cases as there.
- **The phone fetches the picture from the hub when the notification arrives,** with the app's own login. Away from home, that needs a way to reach the hub, such as [remote access with Tailscale](optional-remote-access.md). The app's limit for a picture is 10 MB, and a prepared picture is well under 1 MB.
- **Tapping the notification opens the dashboard.** `clickAction` is the dashboard's address. Change it if yours isn't `frame-control`.
- **It goes to one phone,** the one the script names. For another phone, add a second notify action.
- **The action's name follows the phone's name in Home Assistant.** If you rename the phone there, or sign the app out and in again under another name, the action gets a new name, and Home Assistant reports the old one as an unknown action. Put the new name in this script and in section 15's automation. That happened on the owner's hub on 21 Dec 2026.

### 15. Send a picture from your phone to the frame

You open a picture on your phone, share it, and about a minute later it is on the frame. The album slideshow carries on from it.

How it works: the phone uploads the picture into a folder on the hub, `/media/frame/from-phone/`. Folder Watcher sees the file, and an automation starts a script. The script wakes the frame, reads which picture it is showing, prepares the new picture under the next file name, uploads it, shows it, and puts the frame to sleep. Then your phone gets a message that says how it went.

This costs one wake and one screen refresh for each picture you send.

1. Check your commands. The script needs `frame_take_phone_picture` and the `src` option of `prepare_frame_picture`, both in [section 7](#7-edit-pictures-on-the-hub)'s block. If your `configuration.yaml` has an earlier version of that block, copy it again, then reload **Shell commands** under **Settings > Tools > YAML**.
2. Create the folder `/media/frame/from-phone/` on the hub, with the File editor or Samba.
3. Add Folder Watcher. Go to **Settings > Devices & services > Add Integration**, choose **Folder Watcher**, and enter the folder `/media/frame/from-phone`. Leave the patterns as they are. Home Assistant must be allowed to read the folder: on the owner's hub `/media` already was. If it refuses yours, see `allowlist_external_dirs` in its [docs](https://www.home-assistant.io/integrations/folder_watcher/).
4. Add the script to `scripts.yaml`:

   ```yaml
   frame_show_phone_picture:
     alias: "Frame: show a picture from the phone"
     mode: queued
     max: 10
     fields:
       file:
         description: "The picture's file name in /media/frame/from-phone/"
     sequence:
       - wait_template: "{{ not is_state('script.frame_refill_gallery', 'on') }}"
         timeout: "00:40:00"
       - action: script.frame_wake
         response_variable: wake
       - if: "{{ not wake.awake }}"
         then:
           - variables:
               result:
                 shown: false
                 why: "The frame didn't wake. Share the picture again in a minute."
           - stop: "The frame did not wake"
             response_variable: result
       - action: bloomin8_eink_canvas.refresh_device_info
         target:
           entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
       - delay: "00:00:02"
       - variables:
           read: "{{ states('sensor.living_room_bloomin8_e_ink_canvas_current_image') }}"
           size: "{{ states('input_number.frame_gallery_size') | int(30) }}"
           name: "{{ '%03d' | format((read[:3] | int(0)) % size + 1) }}"
       - action: shell_command.prepare_frame_picture
         data:
           name: "{{ name }}"
           src: "/media/frame/from-phone/{{ file }}"
         response_variable: prepared
       - if: "{{ prepared.returncode != 0 }}"
         then:
           - action: bloomin8_eink_canvas.sleep
             target:
               entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
           - variables:
               result:
                 shown: false
                 why: "I couldn't read that picture."
           - stop: "The picture could not be prepared"
             response_variable: result
       - action: shell_command.upload_frame_picture
         data:
           name: "{{ name }}"
         response_variable: uploaded
       - if: "{{ uploaded.returncode != 0 }}"
         then:
           - action: bloomin8_eink_canvas.sleep
             target:
               entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
           - variables:
               result:
                 shown: false
                 why: "The upload to the frame failed. Share the picture again."
           - stop: "The upload failed"
             response_variable: result
       - action: rest_command.frame_show_picture
         continue_on_error: true
         data:
           name: "{{ name }}.jpg"
       - delay: "00:00:45"
       - action: bloomin8_eink_canvas.refresh_device_info
         target:
           entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
       - action: bloomin8_eink_canvas.sleep
         target:
           entity_id: media_player.living_room_bloomin8_e_ink_canvas_media_player
       - action: shell_command.frame_take_phone_picture
         data:
           file: "{{ file }}"
           name: "{{ name }}"
       - variables:
           result:
             shown: true
       - stop: "Shown"
         response_variable: result
   ```

5. Add the automation to `automations.yaml`, with your phone's notify action from section 14:

   ```yaml
   - id: frame_picture_from_phone
     alias: "Frame: a picture arrives from the phone"
     mode: queued
     max: 10
     triggers:
       - trigger: event
         event_type: folder_watcher
         event_data:
           event_type: closed
           folder: /media/frame/from-phone
     variables:
       file: "{{ trigger.event.data.file }}"
       ok: >-
         {{ file is match('^[\w .()~+-]+\.(jpe?g|png|webp)$', ignorecase=True) }}
     actions:
       - if: "{{ ok }}"
         then:
           - action: script.frame_show_phone_picture
             continue_on_error: true
             data:
               file: "{{ file }}"
             response_variable: result
       - action: notify.mobile_app_<your phone>
         data:
           title: "Frame"
           message: >-
             {% if not ok %}I can't put {{ file }} on the frame. Send a JPEG, PNG or WebP with a plain file name.
             {% elif result is not defined %}Something went wrong on the hub. Look at the last run of "Frame: show a picture from the phone".
             {% elif not result.shown %}{{ result.why }}
             {% else %}Your picture is on the frame.{% endif %}
   ```

6. Reload **Scripts** and **Automations**.
7. Test it from your computer, before you set up the phone. Set `HA_HUB_HOST` and `HA_ADMIN_TOKEN` from the [shell variables](#shell-variables): item 8 says how to make a token. This uploads the first test picture, the same way the phone will:

   ```sh
   set -- "${BLOOMIN8_TEST_PICTURES}"/*.jpg
   curl -sS -H "Authorization: Bearer ${HA_ADMIN_TOKEN}" \
     -F "media_content_id=media-source://media_source/local/frame/from-phone" \
     -F "file=@$1" \
     "http://${HA_HUB_HOST}/api/media_source/local_source/upload"
   ```

   The reply names the file. Within about a minute the frame shows the picture and your phone gets a message.
8. Make a token for the phone. In Home Assistant, signed in as an admin user, open your profile, then **Security**, and under **Long-lived access tokens** select **Create token**. Copy it: it is shown once. It goes into the phone's shortcut and nowhere else.
9. On an Android phone, install [HTTP Shortcuts](https://http-shortcuts.rmy.ch/) and create a shortcut:

   | Where in the app | What to set |
   | --- | --- |
   | The **+** button | **Regular HTTP Shortcut**, then **Create from scratch**. Name it `Penguin Frog frame` |
   | **Basic Request Settings** | The method `POST`, and the URL: the address your Home Assistant app uses, then `/api/media_source/local_source/upload` |
   | Authentication | Bearer authentication, with the token. The app's README lists it as a feature. Its documentation doesn't describe that screen |
   | **Request Body / Parameters** | **Request Body Type**: **Parameters (form-data)**. Add a text parameter named `media_content_id` with the value `media-source://media_source/local/frame/from-phone`, and a **Single File** parameter named `file` |

   The app is community software and its screens change: its [documentation](https://http-shortcuts.rmy.ch/advanced) has the current labels, under "Share files into a shortcut". Its [FAQ](https://http-shortcuts.rmy.ch/faq) says that on Android 17, an app that reaches devices on your home network needs a permission, granted from the app's **Troubleshooting** screen.
10. Open a picture in your photos app, tap **Share**, choose HTTP Shortcuts (its docs call the option "Send to..."), then the shortcut.

**Without the shortcut.** In the Home Assistant app, signed in as an admin user, open **Media > My media > frame > from-phone** and use the upload button there. The picture goes into the same folder, so the hub does the same thing. Not tried on the owner's hub.

**On an iPhone (not tested).** Apple's Shortcuts app can do what HTTP Shortcuts does. Make a shortcut, turn on **Show in Share Sheet** in its details, and have it accept images. Give it two actions: one that converts the image to JPEG, because iPhone photos are usually HEIC and the hub only takes JPEG, PNG and WebP, then **Get Contents of URL** with the same address, the method `POST`, a header `Authorization` with the value `Bearer` and your token, and a request body of type **Form** with the text field `media_content_id` and a file field `file` that holds the converted image. Apple's [guide](https://support.apple.com/guide/shortcuts/request-your-first-api-apd58d46713f/ios) confirms the share sheet and that this action can send a form. It doesn't describe the file field or the header, and none of this was run. Treat it as a starting point.

What the messages mean:

| Message | What happened |
| --- | --- |
| Your picture is on the frame. | It was uploaded and shown |
| The frame didn't wake. | The Bluetooth wake failed. Nothing has changed and the picture is still in the folder. Share it again |
| I couldn't read that picture. | The file isn't a picture the script can open. The frame was put back to sleep |
| The upload to the frame failed. | The frame was awake but refused the picture or stopped answering. It was put back to sleep. Share it again |
| I can't put ... on the frame. | The file's name didn't pass the check below. The frame was not woken |
| Something went wrong on the hub. | The script stopped on an error. Look at its last run under **Settings > Automations & scenes > Scripts** |

How it behaves:

- **The picture takes the slot after the one on the screen.** If the frame shows `003.jpg`, your picture becomes `004.jpg` on the frame and on the hub, in both `gallery` and `originals`. The album picture that was there is gone until a refill brings it back.
- **It is shown at once,** and the frame counts its next change from then, as after "next picture". Then the slideshow moves on to the picture after it.
- **The next refill replaces it,** like every picture in the gallery. To keep a picture in the rotation for good, add it to the album too.
- **One wake for each picture.** Five pictures are five wakes, one after the other. Wait for the message before you share the next one: the file stays in the folder for about a minute, and a second file with the same name would replace it.
- **A landscape picture is cropped to portrait,** keeping the middle.
- **It takes JPEG, PNG and WebP,** up to 20 MB, which is Home Assistant's limit for an upload.
- **Only plain file names pass:** letters, digits, spaces and `. ( ) ~ + -`. The name comes from the phone and goes into a shell command. Home Assistant runs a shell command that has a template without a shell (read from its code), and this check keeps quotes and backslashes out of it as well. A file that doesn't pass stays in the folder: delete it in the media browser.
- **It waits for a refill.** If a refill is running, the picture is held until it is done, for up to 40 minutes.
- **A frame that a BLOOMIN8 app picture took off the album comes back.** The script then uses `001.jpg`, and its request names an album picture.
- **The wake comes before the picture is prepared.** That is the other way round from the refill, and on purpose: the wake is the step most likely to fail, and the hub only knows the slot once it has read the frame. Preparing one picture takes about a second.
- **If the upload fails,** the hub's `gallery` copy of that slot is your picture and the frame's is not. Sharing the picture again puts it right, and so does the next refill.

On the owner's hub and frame on 20 Dec 2026, with a picture uploaded from a computer by the command in item 7: the frame woke 7 seconds after the upload and reported `001.jpg`, the picture was prepared as `002.jpg` and uploaded in about a second, and the frame was told to sleep 57 seconds after the upload. Read just before that, it reported `002.jpg`, the `album` gallery, and a next change 12 hours later. The file's name had spaces in it. The upload answered `"status": 0`, as the refill's uploads do. A text file named `broken.jpg` cost a wake of about 11 seconds: the frame was told to sleep as soon as the picture could not be read. A `.gif` never woke it. Each upload started the automation once.

On 21 Dec 2026 the owner shared a photo from a Pixel 10 Pro through the shortcut. HTTP Shortcuts sent it under the photo's own file name, which passed the name check. The hub read `002.jpg`, the photo became `003.jpg`, and it was on the screen about 12 seconds after the share.

## Where pictures are stored

| Place | What it holds |
| --- | --- |
| Google Photos | The album itself |
| Album Slideshow, on the hub | The list of the album's pictures, kept on disk. Pictures are downloaded as they are shown and kept in memory, up to its **Image cache size** setting |
| `/media/frame/originals/` | The pictures from the last refill as they came from the album, before editing, `001.jpg` up to the gallery size. A picture sent from your phone replaces one of them. Section 12's test prepares a picture again from here |
| `/media/frame/from-phone/` | A picture shared from your phone, for the minute or so until the frame has it. A file the hub refused stays here |
| `/media/frame/gallery/` | The prepared pictures from the last refill, `001.jpg` up to the gallery size |
| The frame's `album` gallery | The same pictures. The frame plays these |

A prepared picture is well under 1 MB and the frame has 32 GB, so storage is not a concern. To check, wake the frame and read `free_size` in its device info.

## Done when

- [ ] Scheduled pull is off on the frame
- [ ] The test in section 3 is done, and its results are written into the open questions
- [ ] **Wake (Bluetooth)** wakes the frame from the hub, or you know it doesn't
- [ ] **Frame: refill the gallery** puts 30 pictures from the album on the frame and ends with the frame asleep
- [ ] The picture changes by itself, twice a day
- [ ] "Penguin Frog, next picture" changes the picture within about a minute
- [ ] Changing **Frame changes per day** changes how often the picture changes
- [ ] The dashboard shows the picture on the frame and the time of the next change
- [ ] **Frame: test the picture settings** redraws the frame's picture with a new color setting
- [ ] "Penguin Frog, send me the frame picture" puts the frame's picture on your phone
- [ ] A picture shared from your phone is on the frame about a minute later, and the slideshow carries on
- [ ] The battery sensor has a value taken off the charger
- [ ] A backup is taken

## Notes and limits

- The vendor's integration and Album Slideshow are both custom software. Read each project's README for current settings.
- Album Slideshow reads Google's public web pages, not a documented API, so its docs warn that "album refreshes fail until the integration is updated" if Google changes them. Videos in the album are skipped.
- The hub doesn't know which picture the frame is showing. The frame chooses, and the hub only finds out when it reads the frame during a wake. [Section 13](#13-a-dashboard-for-the-frame) works it out in between.
- The frame's API has no login. Anyone on your home network can upload to it or read its gallery.
- The token in the phone's shortcut is an admin's. Home Assistant only lets admin users upload media, and a token can do everything its user can. Keep it in the shortcut only. If the phone is lost, delete the token under your profile's **Security** page.
- HTTP Shortcuts is community software. Read its documentation for current settings.
- Open question: whether the frame's own button wakes it. The product page lists only a "Sleep button".
- The frame's `sleep_duration` setting ("deep sleep duration in seconds between scheduled wake-ups") was 3 days on the owner's frame. How it combines with a slideshow's interval isn't documented. Section 3, item 7 checks it.
- A wake, render and display takes about 10 to 30 seconds, per the vendor's pull document. The product page gives no refresh time.

## Ideas to try next

- **An ESPHome Bluetooth proxy near the frame.** A small ESP32 board that passes the hub's Bluetooth wake on. Home Assistant recommends one over a built-in adapter. [Bluetooth proxy](https://esphome.io/components/bluetooth_proxy/)
- **A low-battery message.** An automation with a numeric state trigger on `sensor.living_room_bloomin8_e_ink_canvas_battery`, sending a phone message through the [Companion app](https://companion.home-assistant.io/docs/notifications/notifications-basic/).
- **Refill by voice.** A sentence trigger that starts `script.frame_refill_gallery`, for when you've just added pictures to the album. It costs one wake.
- **Switch albums.** One Album Slideshow entry per album, a dropdown helper that picks the camera, and a refill after each switch. Each switch costs one wake.
- **Keep phone pictures across refills.** A folder of pictures that every refill puts in the first slots, before it takes the rest from the album. A repeat over that folder in the refill script would do it. [Script syntax](https://www.home-assistant.io/docs/scripts/)
- **Several phone pictures in one wake.** Today each picture wakes the frame by itself. One script that takes every file in `/media/frame/from-phone/` could upload them all in a single wake, as the refill does. [Folder Watcher](https://www.home-assistant.io/integrations/folder_watcher/)
- **A generated picture**, such as a calendar or weather image, made by a script and uploaded with the frame API's `show_now=1`. You write the script.
- **Albums outside Google.** Album Slideshow also reads Immich, iCloud shared albums, a local folder and others. See its [provider setup](https://github.com/eyalgal/album_slideshow/blob/main/docs/provider-setup.md).

## References

- Vendor's device API reference: [device info](https://bloomin8.readme.io/reference/get_deviceinfo.md) · [show](https://bloomin8.readme.io/reference/post_show.md) · [show next](https://bloomin8.readme.io/reference/post_shownext.md) · [sleep](https://bloomin8.readme.io/reference/post_sleep.md) · [settings](https://bloomin8.readme.io/reference/post_settings.md) · [upload](https://bloomin8.readme.io/reference/post_upload.md) · [create a gallery](https://bloomin8.readme.io/reference/put_gallery.md) · [list a gallery](https://bloomin8.readme.io/reference/get_gallery.md) · [playlists](https://bloomin8.readme.io/reference/put_playlist.md) · [scheduled pull settings](https://bloomin8.readme.io/reference/put_upstream-pull-settings.md)
- [BLOOMIN8 Home Assistant integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) (version 1.7.0, README and code) · its [Schedule Pull API document](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component/blob/main/docs/Schedule_Pull_API.md)
- [BLOOMIN8 E-Ink Canvas 13.3" product page](https://bloomin8.com/products/bloomin8-eink-canvas) · [FAQ](https://bloomin8.com/pages/faq)
- [BLOOMIN8 Pull](https://github.com/fwmone/bloomin8_pull) (community; the fallback, not used here)
- [`prepare_frame_picture.py`](../../scripts/README.md) (this repo) · [eink-optimize](https://github.com/fwmone/eink-optimize) (its settings for this frame)
- [Album Slideshow](https://github.com/eyalgal/album_slideshow): [provider setup](https://github.com/eyalgal/album_slideshow/blob/main/docs/provider-setup.md#google-photos) and [reference](https://github.com/eyalgal/album_slideshow/blob/main/docs/reference.md)
- [Google Photos API updates](https://developers.google.com/photos/support/updates) · [Google Photos integration](https://www.home-assistant.io/integrations/google_photos/) (upload only) · [Ambient API](https://developers.google.com/photos/ambient/guides/get-started)
- Home Assistant: [Marketplace](https://www.home-assistant.io/integrations/marketplace/) · [Bluetooth](https://www.home-assistant.io/connectivity/bluetooth/) · [shell command](https://www.home-assistant.io/integrations/shell_command/) · [RESTful command](https://www.home-assistant.io/integrations/rest_command/) · [scripts](https://www.home-assistant.io/integrations/script/) · [stop](https://www.home-assistant.io/building-blocks/stop/) · [sentence trigger](https://www.home-assistant.io/triggers/conversation/) · [set conversation response](https://www.home-assistant.io/actions/set_conversation_response/) · [number helper](https://www.home-assistant.io/integrations/input_number/) · [date and time helper](https://www.home-assistant.io/integrations/input_datetime/) · [camera snapshot](https://www.home-assistant.io/actions/camera.snapshot/) · [local file](https://www.home-assistant.io/integrations/local_file/) · [template](https://www.home-assistant.io/integrations/template/) · [sections view](https://www.home-assistant.io/dashboards/sections/) · [picture entity card](https://www.home-assistant.io/dashboards/picture-entity/) · [tile card](https://www.home-assistant.io/dashboards/tile/)
- [curl manual](https://curl.se/docs/manpage.html) (`--retry`, `--retry-all-errors`, `--retry-max-time`)
- Home Assistant app: [notifications](https://companion.home-assistant.io/docs/notifications/notifications-basic/) · [attachments](https://companion.home-assistant.io/docs/notifications/notification-attachments/) · [sharing](https://companion.home-assistant.io/docs/integrations/sharing/) (text and links only)
- Home Assistant: [Folder Watcher](https://www.home-assistant.io/integrations/folder_watcher/) · [media source](https://www.home-assistant.io/integrations/media_source/) · the media upload, in [`local_source.py`](https://github.com/home-assistant/core/blob/dev/homeassistant/components/media_source/local_source.py) (admin only, 20 MB) · how a shell command with a template is run, in [`services.py`](https://github.com/home-assistant/core/blob/dev/homeassistant/components/shell_command/services.py) · [authentication](https://www.home-assistant.io/docs/authentication/) (long-lived access tokens)
- [HTTP Shortcuts](https://http-shortcuts.rmy.ch/) (community): [sharing files into a shortcut](https://http-shortcuts.rmy.ch/advanced) · [source](https://github.com/Waboodoo/HTTP-Shortcuts)
- Apple's Shortcuts User Guide: [request your first API](https://support.apple.com/guide/shortcuts/request-your-first-api-apd58d46713f/ios) · [launch a shortcut from another app](https://support.apple.com/guide/shortcuts/launch-a-shortcut-from-another-app-apd163eb9f95/ios)
- [Frame battery](../frame-battery.md) (this repo): findings and tests
