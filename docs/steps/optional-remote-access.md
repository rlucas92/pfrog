# Optional: remote access with Tailscale

[Back to the guide](../guide.md) · Related: [Step 1: Build the hub](1-hub.md)

**Goal:** open Home Assistant from your phone or laptop when you're away from home, over an encrypted connection, with no open router port and no subscription.

**Needs:** step 1. A free Tailscale account. About 30 minutes.

**Checked:** against the Home Assistant docs (2026.12), the Tailscale app's documentation (v0.32.1), Tailscale's docs and pricing page, and NordVPN's Meshnet docs, on 18 Dec 2026. Nothing here has been run on the real hardware.

After step 1 the hub only answers at home, at `http://penguinfrog.local`. This page makes it reachable from anywhere, but only from your own devices. It uses Tailscale, a VPN that links your devices to each other directly. Voice, the lights and the frame don't change: they stay on the home network.

## Concepts

| Concept | What it means here | Read more |
| --- | --- | --- |
| Tailnet | Your private Tailscale network: the hub, your phone, your laptop. Only devices signed in to your account are in it | [How Tailscale works](https://tailscale.com/blog/how-tailscale-works) |
| End-to-end encryption | Traffic between your phone and the hub is encrypted with WireGuard. Tailscale's servers pass public keys around, and its relays forward traffic they can't read. In Tailscale's words, "the private key never, ever leaves its node" | [How Tailscale works](https://tailscale.com/blog/how-tailscale-works) |
| MagicDNS name | The name each device gets inside the tailnet: the machine name plus the tailnet name, such as `<hub tailnet name>` = `penguinfrog.<tailnet name>.ts.net`. It only resolves on your devices | [MagicDNS](https://tailscale.com/kb/1081/magicdns) |
| Serve and Funnel | Serve shares a service with the devices in your tailnet, over HTTPS. Funnel shares it with the whole internet. This page uses Serve | [Serve](https://tailscale.com/kb/1312/serve) · [Funnel](https://tailscale.com/kb/1223/funnel) |
| Trusted proxy | With Serve, requests reach Home Assistant through the Tailscale app on the hub, not straight from your phone. Home Assistant refuses forwarded requests unless you name the proxy it should trust | [HTTP integration](https://www.home-assistant.io/integrations/http/) |
| Key expiry | Tailscale signs a device out after 180 days by default. If the hub's key expires while you're away, you're locked out until you're home | [Key expiry](https://tailscale.com/kb/1028/key-expiry) |
| Internal and external URL | The phone app holds two addresses: one for your home Wi-Fi and one for everywhere else. It picks by the Wi-Fi network name | [Companion app: networking](https://companion.home-assistant.io/docs/troubleshooting/networking/) |
| Apps | Programs that run next to Home Assistant on the hub. Tailscale on the hub is one | [Quickstart](../home-assistant-quickstart.md#integrations-and-apps-are-different-things) |

## What you need

| Item | Notes | Spec / docs |
| --- | --- | --- |
| The hub from step 1 | Home Assistant OS, reachable at `http://penguinfrog.local` | [Step 1](1-hub.md) |
| A Tailscale account | The Personal plan is free: "Unlimited user devices", "Up to 6 users", for non-commercial use | [Tailscale pricing](https://tailscale.com/pricing) |
| The Tailscale app for Home Assistant | A community app from the Home Assistant Community Apps project, not an official Home Assistant one. v0.32.1 when this page was checked | [app-tailscale](https://github.com/hassio-addons/app-tailscale) · [its documentation](https://github.com/hassio-addons/app-tailscale/blob/main/tailscale/DOCS.md) |
| Tailscale on your phone and laptop | Free apps for phones and computers | [Tailscale downloads](https://tailscale.com/download) |
| A desktop browser | The app's sign-in step fails in some browsers. Its documentation recommends Chrome on a desktop | [App documentation](https://github.com/hassio-addons/app-tailscale/blob/main/tailscale/DOCS.md) |

## How it works

```mermaid
flowchart LR
    Phone["Your phone or laptop<br/>Tailscale app"]
    subgraph Hub["Hub: Pi 5, Home Assistant OS"]
        TS["Tailscale app<br/>Serve: HTTPS"] --> HA["Home Assistant"]
    end
    Phone <-- "WireGuard, encrypted<br/>end to end" --> TS
    Phone -. "sign-in and<br/>public keys" .-> Coord["Tailscale's servers"]
    TS -. "sign-in and<br/>public keys" .-> Coord
```

Both ends connect outwards, so your router needs no open port. Away from home, you open `https://<hub tailnet name>` and Tailscale carries it to the hub. At home, the phone app keeps using `http://penguinfrog.local`.

## Choices and alternatives

| Decision | Picked | Alternatives | Why |
| --- | --- | --- | --- |
| How to reach the hub | Tailscale | See the table below | Free, runs on the hub itself, and puts nothing on the public internet. Home Assistant's remote access page names it: "A secure way to remotely access your Home Assistant is to use a Virtual Private Network (VPN) service such as Tailscale or ZeroTier One" |
| Address away from home | `https://<hub tailnet name>`, through Tailscale Serve | Plain `http://<hub tailnet name>` | The plain address is already encrypted by Tailscale, and step 4 uses it as a test. Serve adds a real certificate, so browsers and the phone app treat it as a secure site |
| Who can reach it | Serve: your tailnet only | Funnel: anyone on the internet | Tailscale's own guide says: "You almost certainly do not want Funnel; that puts your Home Assistant setup on the public internet" |

The other ways to reach the hub, and why they weren't picked:

| Option | Cost | Why not |
| --- | --- | --- |
| [Home Assistant Link](https://www.home-assistant.io/link/) (formerly Home Assistant Cloud) | $6.50 or €7.50 a month, $65 or €75 a year, with a 31-day trial | It works, and Home Assistant calls it "the easiest and safest option for most people". The owner doesn't want the subscription |
| NordVPN, the regular service | Already paid for | It protects traffic leaving your devices. It doesn't give your phone a way in to a device at home. NordVPN's own page on this could not be read for this page, so this is not confirmed from NordVPN |
| [NordVPN Meshnet](https://meshnet.nordvpn.com/how-to/remote-access/home-assistant) | Already paid for | Meshnet links your devices the way Tailscale does, but NordVPN has no app for Home Assistant OS. Its Home Assistant guide covers Home Assistant in Docker on Windows, macOS and Linux only. You would need a Windows, macOS or Linux computer left on at home with traffic routing and the local network permission turned on, and your phone would reach the hub through it. NordVPN planned to end Meshnet on 1 Dec 2025 and then kept it, so its future is less certain |
| [WireGuard app](https://github.com/hassio-addons/app-wireguard) | Free | It runs a VPN server on the hub. Its documentation has you forward port `51820` (UDP) on your router and give it a public address or name |
| Reverse proxy or port forwarding | Free | Both put Home Assistant on the public internet. Home Assistant's page says: "Just putting a port up is not secure" |

## Steps

### 1. Lock the door first

Remote access makes your Home Assistant password matter more. Home Assistant's [securing checklist](https://www.home-assistant.io/docs/configuration/securing/) asks for these before anything else.

1. Check every Home Assistant account has a strong password that you use nowhere else, stored in your password manager.
2. Turn on multi-factor authentication: open your **User profile > Security**, and under **Multi-factor authentication modules** select **Enable**. Scan the code with an authenticator app.
3. Install any waiting updates under **Settings > System > Updates**.
4. Take a backup under **Settings > System > Backups**.

### 2. Create your tailnet

1. Go to [tailscale.com](https://tailscale.com) and sign up for the free Personal plan. Protect the account you sign up with as carefully as your Home Assistant one: anyone who gets into it can add a device to your tailnet.
2. Install Tailscale on your phone and sign in.
3. Open the [admin console](https://login.tailscale.com/admin). Your phone is listed on the **Machines** page.

### 3. Put the hub on the tailnet

1. At home, on a desktop computer with Chrome, open `http://penguinfrog.local`.
2. Go to **Settings > Apps > Install app**, search for **Tailscale** and select **Install**.
3. On the app's **Info** tab, select **Start**. Tailscale's guide also suggests turning on **Watchdog**.
4. Select **Open Web UI** and sign in to Tailscale with the same account.
5. Check the app's logs for errors.
6. In the Tailscale admin console, check the hub is on the **Machines** page. Open it and copy its full name. This page calls it `<hub tailnet name>`.

Don't write your real tailnet name in this repository. It's public.

### 4. Test the plain link

1. On your phone, turn Wi-Fi off so it's on mobile data, and turn Tailscale on.
2. In the phone's browser, open `http://<hub tailnet name>`. Home Assistant's sign-in page should load.
3. If it doesn't, try `http://<hub tailnet name>:8123`, then the hub's Tailscale address (it starts with `100.`) from the **Machines** page.

This link is already encrypted by Tailscale, even though the address says `http`. If it loads, you have working remote access and can stop here. The next step adds HTTPS.

### 5. Turn on HTTPS with Serve

Read the note about public certificate records under [Notes and limits](#notes-and-limits) before you do this.

1. In the Tailscale admin console, open the **DNS** page. Check **MagicDNS** is on. Under **HTTPS Certificates**, select **Enable HTTPS** and accept the notice.
2. In Home Assistant, go to **Settings > System > Network**, and in the **HTTP server** section open **Reverse proxy**. Turn on **Trust X-Forwarded-For**, add `127.0.0.1` to **Trusted proxies**, and select **Save**.
3. Restart Home Assistant.
4. Open the Tailscale app's **Configuration** tab and set **Share Home Assistant with Serve or Funnel** to Serve. Leave the port at `443`. The app's documentation doesn't list this option's values, so pick the Serve choice the page offers.
5. Restart the Tailscale app. Its documentation says to restart it whenever its configuration changes.
6. On your phone, still on mobile data, open `https://<hub tailnet name>` with no port. The app's documentation says the name can take up to 10 minutes to work.

Don't add an `http:` block to `configuration.yaml` for this. Since 2026.8 these settings live in the interface.

### 6. Set the address in Home Assistant and the phone app

1. In Home Assistant, go to **Settings > System > Network**. Under **Home Assistant URL**, set the **Internet** field to `https://<hub tailnet name>`. Leave **Use Home Assistant Link** off.
2. In the phone app, open **Settings > Companion App**, then your server's connection settings.
3. Set **External URL** to `https://<hub tailnet name>`.
4. Set **Internal URL** to `http://penguinfrog.local`, and add your home Wi-Fi name as the home network.
5. Give the app location access: **Always** on iOS, **Allow all the time** on Android. The phone only tells an app the Wi-Fi name with that permission, and the app needs the name to choose the address.

The companion app's own docs page was out of date when this was checked, so a label may differ. Look for the internal and external URL fields.

### 7. Keep the hub signed in

1. In the Tailscale admin console, open the **Machines** page.
2. Open the menu at the right of the hub's row and select **Disable Key Expiry**.

The app's documentation suggests this: "Consider disabling key expiry to avoid losing connection to your Home Assistant device." The trade-off is that the hub stays in your tailnet until you remove it. Leave expiry on for your phone and laptop.

## Done when

- [ ] Multi-factor authentication is on for your Home Assistant account
- [ ] The hub and your phone are both on the **Machines** page
- [ ] On mobile data with Tailscale on, `https://<hub tailnet name>` loads Home Assistant with no certificate warning
- [ ] With Tailscale off, that address doesn't load
- [ ] The phone app connects at home and away
- [ ] Key expiry is off for the hub

## Notes and limits

- **Your phone runs one VPN at a time.** Tailscale's docs say: "iOS and Android enforce a limit of running only one VPN at a time." So NordVPN and Tailscale can't both be on. Turn Tailscale on when you want the hub, and NordVPN on the rest of the time. While NordVPN is on, the phone app can't reach the hub from outside.
- **This adds a cloud service.** Tailscale's servers handle sign-in and pass public keys between your devices. Your traffic is encrypted end to end and Tailscale can't read it, but remote access now depends on Tailscale's service. At home, `http://penguinfrog.local` keeps working without it.
- **HTTPS puts the hub's name in a public record.** Every HTTPS certificate is listed in the public Certificate Transparency ledger, so `<hub tailnet name>` becomes visible to anyone who looks. Nobody outside your tailnet can connect to it. Tailscale warns: "Do not enable the HTTPS feature if any of your machine names contain sensitive information." If you'd rather not, stop after step 4.
- **Untested on this hub.** Nothing on this page has been run on the hardware. Two things to watch: whether the plain link in step 4 loads with the app's default settings, and whether Serve works with Home Assistant on port `80`. The app's documentation doesn't say which Home Assistant port Serve forwards to, and Tailscale's guide shows a hub on port `8123`. If step 5 gives an error, use the plain link from step 4 and check the app's documentation and issue list.
- **The Tailscale app is community software.** It comes from the Home Assistant Community Apps project. Read its [documentation](https://github.com/hassio-addons/app-tailscale/blob/main/tailscale/DOCS.md) for current options before you change any.
- **The Tailscale integration is a different thing.** Home Assistant's [Tailscale integration](https://www.home-assistant.io/integrations/tailscale/) only shows your tailnet's devices as entities. Its page says: "It does not make Home Assistant itself reachable over Tailscale." You need the app.
- **Voice and the frame are not affected.** The frame and any satellite still talk to the hub over home Wi-Fi.

## Troubleshooting

| Problem | Try |
| --- | --- |
| The app's sign-in page doesn't load | Use Chrome on a desktop computer. The app's documentation says some browsers don't work for this step |
| `http://<hub tailnet name>` doesn't load away from home | Check Tailscale is on and connected on the phone, and that NordVPN is off. Check the hub shows as connected on the **Machines** page |
| `https://<hub tailnet name>` shows an error, but the `http` address works | Wait 10 minutes. Then check **Enable HTTPS** is on in the admin console, **Trust X-Forwarded-For** is on with `127.0.0.1` trusted, and that you restarted both Home Assistant and the app. Read the app's logs |
| The phone app works away but not at home, or the other way round | Check the Wi-Fi name in the app's connection settings and the location permission |
| The hub drops off the tailnet after months | Its key expired. At home, open the app's Web UI and sign in again, then do step 7 |

## Ideas to try next

- **Use your home as a VPN exit.** The app has an `advertise_exit_node` option, off by default. An exit node lets your other devices send their internet traffic through the hub, and so through your home connection: [app documentation](https://github.com/hassio-addons/app-tailscale/blob/main/tailscale/DOCS.md).
- **Add your laptop.** Install Tailscale on it and open the same address: [Tailscale downloads](https://tailscale.com/download).
- **Watch the tailnet from Home Assistant.** The [Tailscale integration](https://www.home-assistant.io/integrations/tailscale/) shows each device's last-seen time and key expiry, so an automation can warn you before a key runs out.
- **Share with someone in your home.** The Personal plan allows up to 6 users: [Tailscale pricing](https://tailscale.com/pricing).

## References

- [Home Assistant: remote access](https://www.home-assistant.io/docs/configuration/remote/) · [securing checklist](https://www.home-assistant.io/docs/configuration/securing/) · [multi-factor authentication](https://www.home-assistant.io/docs/authentication/multi-factor-auth/)
- [Home Assistant: HTTP integration](https://www.home-assistant.io/integrations/http/) (reverse proxy settings in the interface since 2026.8)
- [Home Assistant Link](https://www.home-assistant.io/link/) (prices)
- [Tailscale app for Home Assistant](https://github.com/hassio-addons/app-tailscale) · [documentation](https://github.com/hassio-addons/app-tailscale/blob/main/tailscale/DOCS.md) (community)
- [Tailscale: remotely access Home Assistant](https://www.tailscale.com/blog/remotely-access-home-assistant) (updated 16 Jul 2026)
- [Tailscale: enabling HTTPS](https://tailscale.com/kb/1153/enabling-https) · [key expiry](https://tailscale.com/kb/1028/key-expiry) · [MagicDNS](https://tailscale.com/kb/1081/magicdns) · [Serve](https://tailscale.com/kb/1312/serve) · [Funnel](https://tailscale.com/kb/1223/funnel)
- [Tailscale: using other VPNs](https://tailscale.com/kb/1105/other-vpns) (one VPN at a time on iOS and Android)
- [Tailscale: how it works](https://tailscale.com/blog/how-tailscale-works) · [pricing](https://tailscale.com/pricing)
- [Home Assistant Companion app: networking](https://companion.home-assistant.io/docs/troubleshooting/networking/)
- [NordVPN Meshnet: Home Assistant guide](https://meshnet.nordvpn.com/how-to/remote-access/home-assistant) · [routing traffic](https://meshnet.nordvpn.com/features/routing-traffic-in-meshnet) · [NordVPN: Meshnet shutdown notice](https://nordvpn.com/blog/meshnet-shutdown/) and [Meshnet stays](https://nordvpn.com/en/blog/meshnet-stays/) (the two NordVPN blog posts would not load for this page; only their titles and search summaries were read)
- [WireGuard app for Home Assistant](https://github.com/hassio-addons/app-wireguard) (community)
