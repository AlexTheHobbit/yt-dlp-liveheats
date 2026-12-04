# yt-dlp-liveheats

A [yt-dlp](https://github.com/yt-dlp/yt-dlp) plugin for downloading heat replays from [LiveHeats](https://liveheats.com).

Paste a LiveHeats replay link straight into yt-dlp, or an app built on it such as Stacher, and get the replay in every quality available, up to 1080p, with a readable filename:

```
Australian Junior Surfing Titles 2026 - U16 Men - Round 4 Heat 3.mp4
```

Without this plugin, yt-dlp can't download LiveHeats links, because the page loads its video with JavaScript.

## Supported links

Any `liveheats.com` link with a `heatId` in it. This is what you get when you open a replay from an event's schedule or results:

```
https://liveheats.com/events/466238/schedule?watch=replay&heatId=3360622&replayId=88973
```

- With a `replayId`, that replay is downloaded.
- Without one, every replay for the heat is downloaded, as a playlist if there's more than one.

No LiveHeats account is needed for public replays.

## Installation

Requires yt-dlp `2025.01.15` or newer.

### pip

If you installed yt-dlp with pip:

```bash
python3 -m pip install -U https://github.com/AlexTheHobbit/yt-dlp-liveheats/archive/main.zip
```

### Standalone yt-dlp, Stacher and other apps

Standalone builds of yt-dlp can't use pip. Put the plugin zip in a plugin folder instead:

1. Download `yt-dlp-liveheats.zip` from the [latest release](https://github.com/AlexTheHobbit/yt-dlp-liveheats/releases/latest).
2. Make the folder for your system:
   - **macOS / Linux:** `~/.config/yt-dlp/plugins/`
   - **Windows:** `%APPDATA%\yt-dlp\plugins\`
3. Move the zip into that folder as it is. Don't unzip it.

GitHub's green **Code → Download ZIP** button works too, but you need to unzip that one inside the plugins folder. Used as a zip, it has an extra folder level that yt-dlp won't look inside.

To check it's loaded, run `yt-dlp -v <a LiveHeats link>`. The output should include `Extractor Plugins: LiveHeatsIE`. In Stacher, a LiveHeats link should download with the event and heat as its filename instead of `rendition.mp4`.

See [installing yt-dlp plugins](https://github.com/yt-dlp/yt-dlp#installing-plugins) for the other ways to install.

## Usage

```bash
yt-dlp "https://liveheats.com/events/466238/schedule?watch=replay&heatId=3360622&replayId=88973"
```

To list the available qualities, add `-F`. To choose one, add `-f`, for example `-f "bv*[height<=720]+ba/b[height<=720]"`.

Fields available for `-o` templates include `title`, `series` (the event name), `timestamp` (when the heat started) and `duration`.

## Development

```bash
python3 -m pip install yt-dlp pytest
python3 -m pytest tests
```

Set `LIVEHEATS_SKIP_NETWORK=1` to run only the offline tests. CI also runs weekly against the latest yt-dlp release and nightly, so changes on the LiveHeats side show up as a failing build.

## How it works

The plugin makes the same `getHeatReplays` request to `liveheats.com/api/graphql` that the LiveHeats web app makes. That returns the replay's master HLS playlist, hosted on Mux, and yt-dlp downloads from that playlist as usual.

## Disclaimer

This project isn't affiliated with or endorsed by LiveHeats. Use of the LiveHeats API is subject to [their terms](https://organiser.liveheats.com/for-developers). Replays belong to the event organisers: download them for personal viewing, and get permission before you redistribute them.

## Licence

[Unlicense](LICENSE): public domain.
