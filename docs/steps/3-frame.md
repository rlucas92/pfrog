# Step 3: Set up the frame

[Back to the guide](../guide.md) · Previous: [Step 2](2-voice.md) · Next: [Step 4: Lights](4-lights.md)

**Goal:** the frame wakes on a schedule, fetches a picture from the hub, and shows it, with its battery level visible in Home Assistant.

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| BLOOMIN8 E-Ink Canvas 13.3" (1st Gen) | 1200 x 1600 six-color (Spectra 6) e-ink, 10,000 mAh battery, 2.4 GHz Wi-Fi | [Product page](https://www.bloomin8.com/product/einkcanvas133) |
| USB-C charger | To charge the frame before setup | |
| BLOOMIN8 phone app | To wake the frame and join it to Wi-Fi | |
| A GitHub account | HACS uses it to download community integrations | |
| The hub's reserved address | From step 1 | |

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

## Steps

### 1. Charge and join the frame to Wi-Fi

1. Charge the frame fully.
2. Set it up with the BLOOMIN8 app and join it to your home Wi-Fi (2.4 GHz).
3. In your router, reserve the frame's address too. Note it here: `__________`.

### 2. Install HACS

HACS is the community store for custom integrations. It's community software, so take a backup first.

1. Follow the [HACS download instructions](https://hacs.xyz/docs/use/download/download/) for Home Assistant OS: add the HACS app repository, install the **Get HACS** app, start it, and follow its log.
2. Restart Home Assistant, then add the **HACS** integration under **Settings > Devices & services** and link your GitHub account.

### 3. Install BLOOMIN8 Pull

1. In HACS, add `https://github.com/fwmone/bloomin8_pull` as a custom repository (category: Integration).
2. Install **BLOOMIN8 Pull** and restart Home Assistant.
3. Add its settings to `configuration.yaml`. It has no setup screen yet. This is the example from the integration's README; check there for the current keys:

   ```yaml
   bloomin8_pull:
     access_token: !secret bloomin8_pull_token
     image_dir: /media/bloomin8          # your prepared pictures
     publish_dir: /config/www/bloomin8   # where the current picture is copied
     publish_webpath: /local/bloomin8    # the same folder as the frame sees it
     wake_up_hours: "6,18"
     orientation: P                      # P = portrait, L = landscape
   ```

4. Make up a long random token and add it to `secrets.yaml` as `bloomin8_pull_token: "<your token>"`. Never commit the real token to this repository.
5. Restart Home Assistant again.

### 4. Prepare pictures

The integration serves pictures from a folder on the hub as they are. They must be:

- **JPEG files** ending in `.jpg`
- **The panel's resolution.** BLOOMIN8 lists the panel as 1200 x 1600 (portrait), but the integration's README asks for 1600 x 1200 for the 13.3" frame and doesn't say how that relates to its `orientation` setting. Before preparing a whole album, test one picture at each size with your `orientation` setting, and keep whichever fills the screen the right way up
- **Color-adjusted for the e-ink panel**: boosted brightness and saturation, since Spectra 6 colors are muted compared with a screen

Start with a handful of test pictures copied into the folder. How to fill it long-term (a local folder, or albums synced from Google Photos or Immich) is an open question to settle here.

### 5. Point the frame at the hub

1. Wake the frame with the BLOOMIN8 app so it's reachable.
2. Send the frame its pull settings: the hub's address and port, the token, and the first wake time (in UTC). This is a single web request to the frame, shown here with `curl` from a computer on the same network:

   ```sh
   curl -X PUT "http://<frame address>/upstream/pull_settings" \
     -H "Content-Type: application/json" \
     -d '{"upstream_on": true, "upstream_url": "http://<hub address>:8123", "token": "<your token>", "cron_time": "2026-12-08T11:00:00Z"}'
   ```

   Set `cron_time` to a few minutes from now, in UTC. The frame adds the rest of the path itself.
3. Wait for the first scheduled wake, or test right away if the frame offers a manual sync.

### 6. Check it in Home Assistant

- `sensor.bloomin8_battery` shows the frame's battery.
- `binary_sensor.bloomin8_last_pull_success` shows whether the last check-in worked, with the picture's address.
- `switch.bloomin8_pull_enabled` pauses picture changes, for example while you're away.

## Done when

- [ ] The frame shows a picture from the hub's folder
- [ ] The picture changes at the next scheduled wake
- [ ] The battery sensor has a value
- [ ] A backup is taken

## Notes and limits

- BLOOMIN8 Pull is in early development and configured in YAML only. It supports one frame (several only if they share an orientation).
- Each check-in copies the chosen picture into the published folder, replacing what was there.
- The fewer wakes per day, the longer the battery lasts. Two a day (say 6:00 and 18:00) is a sensible start.
- Open question: whether the frame's button triggers an immediate check-in.

## References

- [BLOOMIN8 Pull integration](https://github.com/fwmone/bloomin8_pull)
- [BLOOMIN8 official Home Assistant integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component) (push-based; not used here, but useful for frame details)
- [HACS](https://hacs.xyz/)
