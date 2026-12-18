# Skipper

Skipper is a penguin pilot with a scarf and brass goggles, featured in a pack of 26 wordless animated Telegram stickers. This repository contains the animation sources and the scripts that build the Telegram stickers, GIFs, videos, the pack icon and a landing page. [Browse and download the stickers](https://turbo87.github.io/skipper/) or [add them to Telegram](https://t.me/addstickers/penguin_skipper).

| | Sticker | Emoji |
|---|---|---|
| 01 | Idle | 🐧 🧍 |
| 02 | Waving | 👋 🙋 |
| 03 | Jumping | 🎉 🥳 🙌 |
| 04 | Failed | 😞 😔 😢 |
| 05 | Waiting | 🤷 🤷‍♀️ 🤷‍♂️ ⏳ |
| 06 | Working | 🤔 💭 🧑‍💻 |
| 07 | Reviewing | 🧐 🔎 ✅ |
| 08 | Running right | 🏃‍➡️ |
| 09 | Running left | 🏃 💨 |
| 10 | Looking around | 👀 |
| 11 | Frozen | 🥶 🧊 |
| 12 | Sneezing | 🤧 |
| 13 | Blizzard | 🌨️ |
| 14 | Snowman | ⛄ ☃️ |
| 15 | Cool | 😎 |
| 16 | Thank you | 🙏 |
| 17 | Thumbs up | 👍 |
| 18 | Skeptical | 🤨 |
| 19 | Crying | 😭 |
| 20 | Heart eyes | 😍 |
| 21 | Blowing a kiss | 😘 |
| 22 | Skywriting | ❤️ |
| 23 | Laughing | 😄 😁 😂 🤣 |
| 24 | Jackhammer | 👷 👷‍♀️ 👷‍♂️ 🔨 🛠️ |
| 25 | Road works | 🚧 🛑 ✋ |
| 26 | Nervous laugh | 😅 |

## Sources

The stickers are drawn and animated in Python. The drawing is traced from the sprites of the Skipper pet for Codex.

- `source/rig.py` contains the toolkit that turns shapes, strokes and keyframes into Lottie JSON.
- `source/faithful.py` contains the front-facing drawing of Skipper and the waving animation.
- `source/moods.py` contains the other poses and animations. The `V` list at the end defines the stickers and their order.

Every sticker is a 3-second loop of 180 frames at 60 fps. Use only the shape and animation features that [Telegram supports](https://core.telegram.org/stickers#animated-stickers-and-emoji).

## Build

The scripts run with [uv](https://docs.astral.sh/uv/) and write everything to `dist/`.

```sh
uv run build_tgs.py
uv run contact_sheet.py dist/tgs dist/contact-sheet.png
uv run export.py dist/tgs dist/gifs
uv run export_videos.py dist/tgs dist/videos
uv run export_icon.py dist/tgs dist/pack-icon.png
uv run build_site.py dist dist/site
```

`build_tgs.py` generates the Lottie JSON of each sticker and compresses it with gzip into a `.tgs` file. Run `gzip -dc dist/tgs/02-waving.tgs | python3 -m json.tool` to inspect one.

`contact_sheet.py` renders sample frames of every sticker into one image and prints the file sizes and canvas bounds. Use `--only waving` to check a single sticker.

`export.py` renders transparent 384 px GIFs for chat messages and documents.

`export_videos.py` needs FFmpeg and ffprobe with the libvpx-vp9 and libx264 encoders. It writes transparent VP9 video to `webm/` and H.264 video on a warm off-white background to `mp4/`. Use `--only waving` to render a single sticker and `--format mp4` to export a single format.

`export_icon.py` renders a static waving Skipper as a 100 × 100 PNG for the pack icon.

`build_site.py` assembles the landing page from the other exports, `stickers.json` and the page sources in `site/`. Preview it with `python3 -m http.server --directory dist/site`. Every push to `main` deploys the page to GitHub Pages. Pull requests run the same build without deploying it and provide the page as an artifact that can be downloaded for one day.

## Add a sticker

1. Add a function that returns the animation to `source/moods.py`, and add its short name, title and function to the end of the `V` list.
2. Add the short name, the display name and the emoji to `stickers.json`, such as `"wink": {"name": "Wink", "emoji": ["😉", "😜"]}`. List the best match first and do not use an emoji for more than one sticker. The landing page uses the middle frame as the thumbnail. Set `still` to a value from 0 up to 1 to choose another point in the loop.
3. Add the sticker to the table at the top of this README.

## Update the Telegram pack

`sync_telegram.py` builds the stickers from `source/` and lists the differences from the published pack. Add `--apply` to publish them. If the pack does not exist yet, `--apply` creates it. The pack uses the same order as the `V` list in `source/moods.py`.

```sh
uv run sync_telegram.py
uv run sync_telegram.py --apply
```

Telegram sometimes rejects valid stickers and limits how many can be uploaded in a row. The script uploads rejected stickers again and waits for the limit, so adding many stickers can take more than 15 minutes.

The script reads these environment variables:

- `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` are the values from [my.telegram.org](https://my.telegram.org/apps).
- `TELEGRAM_SESSION` is the login of the account that owns the pack. Set the other two variables and run `uv run sync_telegram.py --login` to log in and print it. Keep it secret, because it grants full access to the account.

## License

This project is dedicated to the public domain under [CC0 1.0](LICENSE).
