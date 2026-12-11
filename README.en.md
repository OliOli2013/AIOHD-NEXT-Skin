# AIOHD NEXT 5.0 Meridian

**Receiver test build 5.0.0-r0** for OpenATV / Python 3, at 1920 × 1080.

![Meridian main menu with sample programme data](root/usr/share/enigma2/AIOHD/preview.png)

[Polski](README.md) · [Changelog](CHANGELOG.md) · [Testing](TESTING.md)

- The TV dock gives the programme title, time remaining and next programme the central column. The compact InfoBar Lite uses a single strip.
- The menu keeps the current programme visible alongside remote navigation. The channel list pairs a 528 × 297 TV preview with programme details and four upcoming broadcasts.
- Single-station and graphical EPG, programme details, playback, volume, plugin browser, setup and Live Center use the Meridian design. The orbital artwork and DejaVu Serif display font are bundled.
- Ten accent palettes work with Studio, OLED Black and Cinema Glass. The installer carries over the accent and surface from 4.0 and reads the saved channel-list size. Select **Meridian / Studio** for the look in the preview.

## Install

Copy the IPK to `/tmp` on an OpenATV receiver with `opkg`. Back up settings and wait for active recordings to finish.

```sh
opkg install /tmp/enigma2-plugin-skins-aiohd-next_5.0.0-r0_all.ipk
```

Select **AIOHD** in the skin selector and restart the GUI. If AIOHD is already active, just restart the GUI. **Plugins → AIOHD NEXT — Style** controls the accent, surface, typography and weather. Select **MetrixHD** to return to the base skin.

Dependencies are `enigma2`, `enigma2-plugin-skins-metrix-atv` and `python3-core`. Automated checks cover package and layout behaviour. Receiver testing is pending.

```sh
python3 -m unittest discover -s tests -v
python3 build.py
```

AIOHD NEXT modifications by Paweł Pawełek. Based on MetrixHD by iMaxxx and the OpenATV Team. [Licence and attribution](LICENSE)
