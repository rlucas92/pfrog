# Step 1: Build the hub

[Back to the guide](../guide.md) · Next: [Step 2: Voice at the hub](2-voice.md)

**Goal:** Home Assistant OS running headless on the Pi 5, on Wi-Fi at a fixed address, with a first backup.

**Time:** about an hour, most of it waiting for downloads.

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| Raspberry Pi 5, 8 GB | The hub | [Product brief](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-product-brief.pdf) · [Documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html) |
| Official 27 W USB-C power supply | Phone chargers may not give the Pi enough power | [Product page](https://www.raspberrypi.com/products/27w-power-supply/) |
| Active Cooler and case | The hub runs around the clock. Fit the cooler before the case | [Active Cooler](https://www.raspberrypi.com/products/active-cooler/) |
| 64 GB high-endurance microSD card | Holds Home Assistant OS | |
| SD card reader for your computer | To write the card | |
| Ethernet cable and a free router port | Home Assistant needs wired Ethernet for installation | |

You don't need a monitor or keyboard. A monitor with a micro-HDMI cable only helps if the hub never shows up on your network.

## How it fits together

```mermaid
flowchart LR
    PC["Your computer"] -- "Raspberry Pi Imager<br/>writes the card" --> SD["microSD card"]
    SD --> Pi["Pi 5"]
    Pi -- "Ethernet (setup only)" --> Router
    Pi -. "Wi-Fi (afterwards)" .-> Router
    PC -- "browser:<br/>homeassistant.local:8123" --> Router
```

## Steps

### 1. Assemble the Pi

1. Fit the Active Cooler: peel the pads' film, push its two pins into the Pi's mounting holes, and plug its fan cable into the FAN socket.
2. Put the Pi in its case.

### 2. Write Home Assistant OS to the card

1. Install [Raspberry Pi Imager](https://www.raspberrypi.com/software/) on your computer and open it.
2. Choose the device **Raspberry Pi 5**.
3. Under the operating system, choose **Other specific-purpose OS > Home assistants and home automation > Home Assistant**, and pick the RPi 5 version.
4. Choose the microSD card (it will be erased), then write it.
5. Skip Imager's Wi-Fi and hostname settings; they don't apply to Home Assistant OS.

### 3. First boot

1. Put the card in the Pi, connect Ethernet to your router, then connect power. There's no power button.
2. On your computer, open `http://homeassistant.local:8123`. If that doesn't load within a few minutes, find the Pi's IP address in your router's device list and use `http://<address>:8123`.
3. A "Preparing" screen can take 20 minutes or more while Home Assistant downloads its latest version. Leave it alone.

### 4. Create your account

1. Select **Create my smart home**, then set a name, username and password. Store the password in a password manager; the phone app needs it too.
2. Set your home location. This sets the time zone and the units for weather and time answers.
3. Choose which analytics to share, then finish.
4. Install the Home Assistant app on your phone and sign in.

### 5. Move the hub to Wi-Fi

1. Go to **Settings > System > Network**, open the `wlan0` tab, search for your network and join it.
2. Reload the page, unplug the Ethernet cable, and check it still loads.
3. In your router, reserve the hub's Wi-Fi address (a DHCP reservation), so the frame and other devices can always find it. Note the address here: `__________`.

The frame only uses 2.4 GHz Wi-Fi. If your router has separate 2.4 and 5 GHz network names, the hub and frame just need to be on the same home network.

### 6. Useful apps and a backup

1. In **Settings > Apps**, install **File editor** or **Studio Code Server**. Step 3 needs you to edit configuration files, and later steps may too.
2. Check for updates under **Settings > System > Updates** and install them.
3. Take a backup under **Settings > System > Backups**, and download it to your computer.

## Done when

- [ ] `http://homeassistant.local:8123` (or the reserved address) loads over Wi-Fi with Ethernet unplugged
- [ ] The phone app connects
- [ ] The router shows a reserved address for the hub
- [ ] A backup is saved on your computer

## Troubleshooting

| Problem | Try |
| --- | --- |
| `homeassistant.local` doesn't load | Use the IP address from your router, with `:8123`. Some networks block `.local` names |
| Nothing after 5 minutes | Write the card again or try another card. Connect a monitor to see the console |
| Stuck on "Preparing" | Wait up to 20 minutes or more, and check the router has internet |
| Restarts or a lightning-bolt warning | Use the official 27 W supply |
| Lost access after switching to Wi-Fi | Plug Ethernet back in and check the `wlan0` settings |

## References

- [Home Assistant: Raspberry Pi installation](https://www.home-assistant.io/installation/raspberrypi/)
- [Home Assistant: onboarding](https://www.home-assistant.io/getting-started/onboarding/)
- [Home Assistant: network configuration](https://www.home-assistant.io/docs/configuration/network/)
- [Home Assistant: installing and managing apps](https://www.home-assistant.io/common-tasks/os/apps/)
