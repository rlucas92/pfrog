# Scripts

Standalone scripts that run on the hub.

## `prepare_frame_picture.py`

Prepares one picture for the BLOOMIN8 frame. [Step 3](../docs/steps/3-frame.md#8-edit-pictures-automatically) uses it to edit every picture from the Google Photos album before the frame fetches it.

What it does:

1. Turns the picture the right way up, using the rotation the camera recorded.
2. Crops and resizes it to fill 1200 x 1600, keeping the middle.
3. Adjusts gamma, saturation and contrast, if you ask. At `1`, the default, each is left alone.
4. Saves a baseline JPEG (quality 90). The frame can't decode progressive JPEGs.

It writes to `<output>.part` first and then renames it. BLOOMIN8 Pull serves any `.jpg` in its folder, so the frame never gets a half-written file.

### Status

Run on a computer (Python 3.13, Pillow 13), not on the hub. Not confirmed: that `python3` in Home Assistant's container can load Pillow from a shell command. Home Assistant uses Pillow itself, so it should. The first test in step 3, section 8 checks it.

### Install on the hub

1. Copy `prepare_frame_picture.py` to `/config/scripts/` with the File editor or Samba.
2. Add a shell command to `configuration.yaml`. This is the one from step 3, with the color settings read from three number helpers:

   ```yaml
   shell_command:
     prepare_frame_picture: >-
       python3 /config/scripts/prepare_frame_picture.py
       /media/frame/album.jpg /media/bloomin8/portrait/album.jpg
       --saturation {{ states('input_number.frame_saturation') | float(1) }}
       --contrast {{ states('input_number.frame_contrast') | float(1) }}
       --gamma {{ states('input_number.frame_gamma') | float(1) }}
   ```

3. Restart Home Assistant, then perform `shell_command.prepare_frame_picture` under **Settings > Tools > Actions**. The response shows `returncode`, `stdout` and `stderr`.

Home Assistant stops a shell command after 60 seconds. One picture takes well under a second on a computer. It has not been timed on the hub.

### Settings

```sh
python3 prepare_frame_picture.py <input> <output.jpg> [options]
```

| Option | Default | Meaning |
| --- | --- | --- |
| `--saturation` | `1.0` | Above 1 gives stronger color, below 1 weaker |
| `--contrast` | `1.0` | Above 1 gives more contrast |
| `--gamma` | `1.0` | Below 1 brightens the midtones, above 1 darkens them |
| `--width`, `--height` | `1200`, `1600` | The output size. The frame's picture size is still an [open question](../docs/design.md#open-questions), so these can be changed |

A starting point, if the frame's own rendering turns out too dull: `--saturation 1.15 --gamma 0.85`, from the [eink-optimize](https://github.com/fwmone/eink-optimize) README's settings for this frame. They are that author's taste, not a vendor figure.

It doesn't rotate a picture for a frame hung landscape. The frame here hangs portrait.

### Check it

```sh
python3 prepare_frame_picture.py --self-test
```

It makes a test picture, prepares it, and checks the result is a 1200 x 1600 baseline JPEG. It prints `ok`. On a computer this needs Pillow (`pip install pillow`).
