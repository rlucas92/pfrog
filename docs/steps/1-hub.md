# Step 1: Build the hub

[Back to the guide](../guide.md) · Next: [Step 2: Voice at the hub](2-voice.md)

**Goal:** Home Assistant OS running headless on the Pi 5, on Wi-Fi at a fixed address, reachable at `http://penguinfrog.local`, with automatic backups and a copy kept off the Pi.

**Time:** about an hour, most of it waiting for downloads.

**Checked:** against the Home Assistant docs and release notes (2026.12), the Raspberry Pi Imager releases page (v2.1.0) and the HAOS releases page (18.5) on 18 Dec 2026. Nothing here has been run on the real hardware.

## Concepts

The ideas this step relies on. Home Assistant's own terms are explained in the [quickstart](../home-assistant-quickstart.md).

| Concept | What it means here | Read more |
| --- | --- | --- |
| Install types | Home Assistant OS is a small operating system that runs Home Assistant and its apps on the Pi. Home Assistant Container is just Home Assistant in a container on a Linux system you manage yourself | [Installation](https://www.home-assistant.io/installation/) |
| `.local` names (mDNS) | A name your computer finds by asking the local network, with no DNS server involved. Some networks and some Android devices handle it badly, so keep the IP address as a fallback | [Network configuration](https://www.home-assistant.io/docs/configuration/network/) |
| DHCP reservation | A setting in your router that always gives the hub the same address. It's a router feature, so look in your router's manual; there is no Home Assistant page for it | Your router's manual |
| HTTP server and port | The web server that serves the Home Assistant page. A web address with no port means port `80`. Since 2026.8 it's set in the UI, not in `configuration.yaml` | [HTTP integration](https://www.home-assistant.io/integrations/http/) |
| Apps | Programs that run next to Home Assistant on Home Assistant OS (File editor, speech engines). Called add-ons before 2026.2 | [Quickstart](../home-assistant-quickstart.md#integrations-and-apps-are-different-things) |
| Backups and the encryption key | A backup is a file holding your setup. It's encrypted, and you need the key from the emergency kit to restore it | [Backups](https://www.home-assistant.io/common-tasks/general/backups/) |

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| Raspberry Pi 5, 8 GB | The hub | [Product brief](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008348-DS-10-raspberry-pi-5-product-brief.pdf) · [Documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html) |
| Official 27 W USB-C power supply | Phone chargers may not give the Pi enough power | [Product page](https://www.raspberrypi.com/products/27w-power-supply/) |
| Active Cooler and case | The hub runs around the clock. Fit the cooler before the case | [Active Cooler](https://www.raspberrypi.com/products/active-cooler/) |
| 64 GB high-endurance microSD card | Holds Home Assistant OS. Home Assistant asks for a card of at least 32 GB | [Raspberry Pi install page](https://www.home-assistant.io/installation/raspberrypi/) |
| SD card reader for your computer | To write the card | |
| Ethernet cable and a free router port | Home Assistant needs wired Ethernet for installation | [Raspberry Pi install page](https://www.home-assistant.io/installation/raspberrypi/) |

You don't need a monitor or keyboard. A monitor with a micro-HDMI cable only helps if the hub never shows up on your network.

## How it fits together

```mermaid
flowchart LR
    PC["Your computer"] -- "Raspberry Pi Imager<br/>writes the card" --> SD["microSD card"]
    SD --> Pi["Pi 5"]
    Pi -- "Ethernet (setup only)" --> Router
    Pi -. "Wi-Fi (afterwards)" .-> Router
    PC -- "browser:<br/>penguinfrog.local" --> Router
```

## Choices and alternatives

| Decision | Picked | Alternatives | Why |
| --- | --- | --- | --- |
| Install type | Home Assistant OS | Home Assistant Container | The build needs apps (speech engines, the Assist Satellite, an editor). Home Assistant calls OS "the recommended installation type". Container has no apps, and you look after the Linux system yourself |
| Storage | microSD card, as bought | Keep the card as the boot disk and move the data to an SSD or NVMe drive later | Home Assistant says: "We do recommend using an SD card as the boot medium" and suggests you "move most of the Home Assistant installation onto the NVMe" with the data disk feature (2024 post for the Pi 5). The data disk must be larger than the boot disk, and moving it erases the target disk. See [Ideas to try next](#ideas-to-try-next) |
| Network for the hub | Wi-Fi, as the design chooses | Stay on Ethernet | Wi-Fi lets the hub sit anywhere in the house. Ethernet avoids Wi-Fi dropouts and the `wlan0` setup, which matters most for an always-on hub that voice and the frame depend on. The Home Assistant docs give no figures on either, so this is a judgment, not a measurement. If the hub drops off Wi-Fi, plug the cable back in |
| Editor app | File editor | Studio Code Server | File editor is the official app: a browser editor for your files, with few settings. Studio Code Server runs VS Code in the browser with Home Assistant and YAML extensions pre-installed, and comes from the community apps project. For a few lines in `configuration.yaml`, File editor is enough. Pick Studio Code Server if you want autocompletion |

## Steps

### 1. Assemble the Pi

1. Fit the Active Cooler: peel the pads' film, push its two pins into the Pi's mounting holes, and plug its fan cable into the FAN socket.
2. Put the Pi in its case.

### 2. Write Home Assistant OS to the card

1. Install [Raspberry Pi Imager](https://www.raspberrypi.com/software/) on your computer and open it.
2. Choose the device **Raspberry Pi 5**.
3. Under the operating system, choose **Other specific-purpose OS > Home automation > Home Assistant**, and pick the RPi 5 version. This is the wording on Home Assistant's install page. The category label can differ slightly between Imager versions, so look for the home automation entry.
4. Choose the microSD card (it will be erased), then write it.
5. Skip Imager's Wi-Fi and hostname settings; they don't apply to Home Assistant OS.

### 3. First boot

1. Put the card in the Pi, connect Ethernet to your router, then connect power. There's no power button. The network needs internet access.
2. On your computer, open `http://homeassistant.local`. Since Home Assistant 2026.8, a new Home Assistant OS install uses port 80, so no port is needed. If that doesn't load, try `http://homeassistant.local:8123`, then find the Pi's IP address in your router's device list and use `http://<address>`, or `http://<address>:8123`.
3. Home Assistant says the page should be available within a minute on a Pi 5. If nothing loads after 5 minutes, the card may not have been written properly: write it again, or try another card.

### 4. Create your account

1. Select **Create my smart home**, then set a name, username and password. Store the password in a password manager; the phone app needs it too.
2. Set your home location. This sets the time zone and the units for weather and time answers.
3. Choose which analytics to share, then finish.
4. Install the Home Assistant app on your phone and sign in.

### 5. Move the hub to Wi-Fi

1. Go to **Settings > System > Network**, open the `wlan0` tab, expand **Wi-Fi**, select **Search networks**, pick your network and enter the password.
2. Reload the page, unplug the Ethernet cable, and check it still loads.
3. In your router, reserve the hub's Wi-Fi address (a DHCP reservation), so the frame and other devices can always find it. Note the address here: `_______________`.

The frame only uses 2.4 GHz Wi-Fi. If your router has separate 2.4 and 5 GHz network names, the hub and frame just need to be on the same home network.

### 6. Install an editor app

The frame page ([step 3](3-frame.md)) edits `configuration.yaml`, and later pages may too, so install an editor now.

1. In **Settings > Apps > Install app**, install **File editor** (or **Studio Code Server**, see [Choices and alternatives](#choices-and-alternatives)).
2. Start it. File editor can only be opened through Home Assistant, not by its own address.

### 7. Name the hub

By default the hub is `homeassistant.local`. Here you rename it `penguinfrog`.

1. Go to **Settings > System > Network**, and in the **Hostname** section enter `penguinfrog` and select **Save**.
2. Reboot so the change takes effect: on **Settings > System**, select the power icon at the top right, then **More options > Reboot system**.
3. Open `http://penguinfrog.local`. If it doesn't load, use `http://<hub address>`.
4. On **Settings > System > Network**, look at the **HTTP server** section. It should show port `80`. Leave it alone if it does. Only if it shows `8123`, change it to `80` there. Saving restarts Home Assistant, and you must confirm the change within 5 minutes, or Home Assistant puts the old setting back and restarts.
5. Don't add an `http:` block with `server_port` to `configuration.yaml`. Since 2026.8 the port lives in the UI, and an `http:` block there is ignored (Home Assistant shows a repair notice if one is left over).
6. The **Network** page also has the Home Assistant URL settings. Home Assistant's docs don't name the fields, so look for the local network address and set it to `http://penguinfrog.local`. Leave any internet address empty: a `.local` name only works at home.
7. In the phone app's server settings, change the address to `http://penguinfrog.local`. Home Assistant tells you to update the app's URL after a port change.

### 8. Updates and backups

1. Check for updates under **Settings > System > Updates** and install them.
2. Go to **Settings > System > Backups** and set up automatic backups. The **Recommended** option backs up daily and keeps the last 3. This matters because an automatic backup doesn't depend on you remembering.
3. Download the **emergency kit** when Home Assistant offers it, and store it in your password manager. Backups are encrypted, and you can't restore one without the key in the kit. Home Assistant keeps no copy of an old key if you change it.
4. Keep a copy off the Pi. Backups are stored on the Pi by default, so a dead card takes them with it. Download one to your computer now. A network share (NAS) can also be added as a backup location, and Home Assistant suggests a copy on another system and ideally one off-site.

## Done when

- [ ] `http://penguinfrog.local` (or `http://<hub address>`) loads over Wi-Fi with Ethernet unplugged, with no port
- [ ] The phone app connects
- [ ] The router shows a reserved address for the hub
- [ ] Automatic backups are on
- [ ] The emergency kit is saved in your password manager
- [ ] A backup is saved on your computer

## Troubleshooting

| Problem | Try |
| --- | --- |
| `homeassistant.local` doesn't load during setup | Try `:8123`, then the IP address from your router. Some networks block `.local` names, and some Android devices handle them badly |
| `penguinfrog.local` doesn't load | Use the reserved address, `http://<hub address>`. Check the **Hostname** under **Settings > System > Network**, and that you rebooted |
| Nothing loads after the port change | Try `http://<hub address>:8123`. If that loads, the new port didn't apply: check the **HTTP server** section under **Settings > System > Network**. One forum user lost access after switching to port 80 on 2026.8.0 and no cause was found, so keep a note of the IP address |
| Nothing after 5 minutes on first boot | Write the card again or try another card. Connect a monitor to see the console |
| Restarts or a lightning-bolt warning | Use the official 27 W supply |
| Lost access after switching to Wi-Fi | Plug Ethernet back in and check the `wlan0` settings |

## Ideas to try next

- **Backups to another machine.** Add a network share as a backup location so a copy lands off the Pi without you doing anything: [Backups](https://www.home-assistant.io/common-tasks/general/backups/).
- **Move the data to an SSD.** Keep the card as the boot disk and use the data disk feature: [Home Assistant OS common tasks](https://www.home-assistant.io/common-tasks/os/).
- **Watch the hub's health.** See processor use, memory and disk space as entities: [System Monitor](https://www.home-assistant.io/integrations/systemmonitor/) and [Hardware](https://www.home-assistant.io/integrations/hardware/).
- **Remote access, as a choice.** The design keeps the hub's interface, voice and light control on the home network with no cloud (only the frame's pictures are fetched from Google Photos). These options change that, so decide before turning one on: [Remote access](https://www.home-assistant.io/docs/configuration/remote/), [Home Assistant Link](https://www.home-assistant.io/link/) (the new name for Home Assistant Cloud), [Tailscale](https://www.home-assistant.io/integrations/tailscale/). These three pages were not read in detail for this page, so check them before you rely on them.

## References

- [Home Assistant: Raspberry Pi installation](https://www.home-assistant.io/installation/raspberrypi/)
- [Home Assistant: installation types](https://www.home-assistant.io/installation/)
- [Home Assistant: HTTP integration](https://www.home-assistant.io/integrations/http/)
- [Home Assistant 2026.8 release notes](https://www.home-assistant.io/blog/2026/08/05/release-20268/) (port 80 default, port settings in the UI)
- [Home Assistant: onboarding](https://www.home-assistant.io/getting-started/onboarding/)
- [Home Assistant: network configuration](https://www.home-assistant.io/docs/configuration/network/)
- [Home Assistant: backups](https://www.home-assistant.io/common-tasks/general/backups/)
- [Home Assistant OS common tasks](https://www.home-assistant.io/common-tasks/os/) (reboot, updates, data disk)
- [Home Assistant OS 12 and the Pi 5](https://www.home-assistant.io/blog/2024/02/26/home-assistant-os-12-support-for-raspberry-pi-5/) (SD card as boot medium)
- [Home Assistant: installing and managing apps](https://www.home-assistant.io/common-tasks/os/apps/)
- [File editor app](https://github.com/home-assistant/apps/blob/master/configurator/DOCS.md)
- [Studio Code Server app](https://github.com/hassio-addons/app-vscode)
- [Raspberry Pi Imager releases](https://github.com/raspberrypi/rpi-imager/releases)
