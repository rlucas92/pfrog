# Frame battery: findings and test plan

[Back to the guide](guide.md) · Related: [Step 3: the frame](steps/3-frame.md)

**Goal:** find out what a picture change, a refill, a minute awake and a day asleep each cost the BLOOMIN8 frame, and how long a charge lasts at the rate you chose.

**Checked:** on 2026-12-19, by reading the hub (Home Assistant 2026.12.2) over its API, and the code of the vendor's integration (1.7.0) and BLOOMIN8 Pull (0.2.3). The findings are from that day, before [step 3](steps/3-frame.md) was redone around a gallery on the frame. The tests below have not been run. Times are Eastern.

## Summary

- There is no usable battery data yet. The readings so far look wrong while the frame is charging, so the sharp drop seen on 19 Dec may not be real.
- Nothing was waking the frame on a schedule that day. Remote push was off and the frame had never checked in with the hub.
- The vendor gives no cost for a wake or a minute awake. Step 3 now removes the wakes it can, and the tests here measure what is left.
- The hub can be read from a computer on the home network, so the battery can be logged and the tests run from there.

## What the hub showed

| What | Found | What it means |
| --- | --- | --- |
| Hub | Running on port 80, Supervisor healthy, every integration loaded, none of its 100 entities unavailable | Nothing wrong on the hub itself |
| Access | The API gives entity states, history and the logs. SSH and Samba are off | Enough for these tests |
| Frame settings | Sleep duration 3 days, max idle time 2 minutes, firmware 1.8.46 | Left alone, the frame sleeps for days at a time. Each wake keeps it on Wi-Fi for up to 2 minutes unless it is told to sleep |
| Next wake | December 22, about 15:46, reported by the frame | This matches the 3-day sleep setting, not a schedule from the hub |
| BLOOMIN8 Pull | No battery value, no last check-in | The frame never asked the hub for a picture. Step 3 no longer uses BLOOMIN8 Pull |
| BLOOMIN8 remote push | Off | The "Interval: 10m" in the vendor's token email was not waking the frame |
| Bluetooth wake | The only attempt in the log, at 15:03, reported a failure: "not found in HA Bluetooth cache or not connectable". The frame came online five seconds later | Explained later that day: the Bluetooth address was saved without colons, so the hub never found the frame and sent nothing. Something else woke it. With the address corrected the wake works, and the frame answers in about 8 seconds. See [step 3, section 5](steps/3-frame.md#5-test-the-bluetooth-wake) |

## Battery readings so far

| Time on December 19 | Battery |
| --- | --- |
| 14:39 | 55% |
| 15:03 | 100% |
| 15:21 | 100% |
| 15:55 | 55% |

The frame was charged once that day. A 10,000 mAh battery can't realistically gain 45% in 24 minutes and lose it again in 34. The likely reason is that the frame reports 100% while it's on the charger. This isn't confirmed: the frame was asleep when checked on the charger later.

Two limits affect every test:

- **The reading is a whole percent.** One percent is about 100 mAh, probably far more than one refresh uses. So repeat an action many times and divide.
- **The battery sensor doesn't update by itself.** The vendor's integration doesn't poll. `sensor.living_room_bloomin8_e_ink_canvas_battery` changes only when something reads the frame while it's awake. A steady value may just be an old one. In step 3, every script that wakes the frame reads it before it sleeps: the refill, "next picture" and the other things you ask for, such as a picture sent from your phone. Those are the moments it updates.

## Battery life so far: only the vendor's claim

The [product page](https://bloomin8.com/products/bloomin8-eink-canvas) says "1-3 years on a daily refresh basis". That works out to about 0.09% to 0.27% of the battery per day, for one refresh and a day asleep together.

At two changes a day, expect somewhere between half that life and all of it. It is near half if changes use most of the power, and nearer the full figure if sleep does. The tests will show which.

## What step 3 does about it

Step 3 is built so that the hub wakes the frame as little as possible. Its [battery rules](steps/3-frame.md#battery-rules) have the reasons.

| What used to cost | What step 3 does now |
| --- | --- |
| A Wi-Fi check-in for every picture | The frame keeps a gallery and changes pictures itself. It still joins Wi-Fi at each change (seen on 19 Dec 2026), but asks the hub for nothing |
| Up to 2 minutes awake after every wake | Every exchange ends with sleep, and the max idle time is cut to 1 minute |
| Waking the frame from the app to look at it | The battery is read during wakes that happen anyway |
| Anything on the hub waking the frame | Only the refill does by itself. The rest are things you ask for: "next picture" and the other picture buttons, a new change rate, a picture sent from your phone. Auto wake is off |

What it can't remove: the frame's own wake for each picture change, one wake per refill, and one for each thing you ask for, such as "next picture" or a picture sent from your phone.

## Suggested next steps

### 1. Check the charging theory

1. With the frame on the charger, wake it with the BLOOMIN8 app.
2. Press **Refresh Info** on the frame's device page and note the battery.
3. Unplug it, press **Refresh Info** again within a minute, and note the battery.
4. Press **Sleep**.

If the first is 100% and the second is lower, ignore every reading taken on the charger.

### 2. Run the two awake tests

Do these after [step 3, section 3](steps/3-frame.md#3-test-the-frames-own-slideshow), so the frame has a gallery to step through. Charge the frame fully and unplug it. Wake it with the app or the **Wake (Bluetooth)** button. Run each test until the battery drops about 10%, then press **Sleep**.

| Test | How | Gives |
| --- | --- | --- |
| A. Awake, no refresh | Keep the frame awake with the `bloomin8_eink_canvas.whistle` action, more often than the max idle time. Read the battery every 10 minutes with **Refresh Info** | Percent per hour awake |
| B. Awake, with refreshes | The same, plus a new picture every few minutes with `bloomin8_eink_canvas.show_next`. Count the refreshes | Cost of one refresh |

**Cost of one refresh** = (drop in B − hours in B × percent per hour from A) ÷ number of refreshes

By the vendor's claim, 10% covers 37 to 110 daily refreshes, so test B could need that many. A 10% drop read in whole percents is good to about one part in ten.

Stay near the frame for the first few refreshes, to check that the screen really redraws.

### 3. Measure the gallery slideshow

1. Finish step 3 up to the refill, so the frame is playing its gallery at your rate.
2. Leave it for at least two refills, with no app use. At the starting values that is about a month.
3. Read the history of `sensor.living_room_bloomin8_e_ink_canvas_battery`. Each refill adds one reading, taken off the charger.

This includes what the awake tests miss: starting up from sleep, and the Wi-Fi join at each change. Step 3's test on 19 Dec 2026 showed the frame does join Wi-Fi each time it changes the picture.

**Cost per day** = drop between two refills ÷ days between them

**Days per charge** = 100 ÷ cost per day

To see what a faster rate would cost before you try it, split the cost per day:

**Cost per day** = sleep per day + changes per day × cost of one change + cost of one refill ÷ days between refills

Run the slideshow at two different rates for the same number of days. The difference in cost per day, divided by the difference in changes per day, is the cost of one change.

## Open questions

- Does the frame report 100% whenever it's charging?
- Does the hub's Bluetooth wake keep working over weeks? It worked twice in a row on 19 Dec 2026.
- How long does the frame stay on Wi-Fi each time it changes the picture by itself? It does join. One change timed with `ping` on 19 Dec 2026 took about 40 seconds, with the max idle time at 2 minutes. Is that the same every time?
- How much does one refill of 30 pictures cost?

## References

- [BLOOMIN8 E-Ink Canvas product page](https://bloomin8.com/products/bloomin8-eink-canvas)
- [BLOOMIN8 Home Assistant integration](https://github.com/ARPOBOT-BLOOMIN8/eink_canvas_home_assistant_component)
- [BLOOMIN8 device API reference](https://bloomin8.readme.io/reference/get_deviceinfo.md)
- [BLOOMIN8 Pull](https://github.com/fwmone/bloomin8_pull) (read for the findings; no longer used)
