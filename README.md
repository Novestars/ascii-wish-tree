# ASCII Wish Tree

Five fireworks bloom over a harbor. Their trails become branches, each spark settles into a blossom, and the city lights up one window at a time.

[中文说明](README.zh-CN.md) · [Download the source ZIP](https://github.com/Novestars/ascii-wish-tree/archive/refs/heads/main.zip)

![A silent animation of colored ASCII fireworks becoming a glowing wishing tree over the water](assets/wish-tree.gif)

## Make your own New Year greeting

This project renders on **macOS**. It uses Python 3.12, two small C++17 libraries and the Mac fonts Menlo, Hiragino Sans GB, Songti SC and Georgia. You'll need FFmpeg with libx264 for SDR and libx265 for HDR.

If you need the Apple command line tools, run `xcode-select --install`. With Homebrew, you can install Python and FFmpeg using `brew install python@3.12 ffmpeg`.

After you unzip the download, open Terminal in the folder that contains `wish_tree.py`. Alternatively, clone the repository.

```sh
git clone https://github.com/Novestars/ascii-wish-tree.git
cd ascii-wish-tree
```

Set up the environment and render four stills to check your layout.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python wish_tree.py --preview
```

The first run compiles the two C++ libraries locally. To render the full animation shown above, run this command.

```sh
python wish_tree.py --version story-en
```

Look for `output/WishTree_story-en_20s_SDR.mp4`. The default video is silent, 1080 × 1920, 30 fps. No music is bundled. Use `--audio music.wav` to add a soundtrack you have permission to use. The renderer trims long tracks or pads short ones with silence.

## Choose a layout

| Option | Result |
| --- | --- |
| `--version reels-en` | English Reels layout with a share cue. This is the default. |
| `--version story-en` | Centered English greeting with no social prompts. |
| `--version reels-zh` or `--version story-zh` | Chinese Reels or Story layout. |
| `--version xhs` | Chinese layout for Xiaohongshu. |
| `--seconds 22` | Holds the last scene for two extra seconds. |
| `--hdr` | Encodes 10-bit HEVC with BT.2020 primaries and HLG transfer. |
| `--out my_render` | Writes to a different folder so you can keep earlier renders. |

## How the animation works

- **Fireworks and branches** · [wish.py](wish.py) builds the glyph atlas and the particle paths. [ensemble.py](ensemble.py) assigns sparks to the four side bursts and guides them to nearby blossoms.
- **Windows and water** · [city_lights.py](city_lights.py) moves the light from the tree toward the edges of the harbor and animates the reflections.
- **Your message** · Edit `greeting()` in [instagram_en.py](instagram_en.py) for the English dedication or `Greeting` in [ensemble.py](ensemble.py) for Chinese. Run `--preview` after changing the length of the text.
- **Scrolling code** · [onscreen_en.txt](onscreen_en.txt) and [onscreen_zh.txt](onscreen_zh.txt) supply the decorative text. The executable entry point is [wish_tree.py](wish_tree.py).
