# WishTree 2027 · 字符烟花与发财树

[English](README.md)

![五朵字符烟花汇聚成发财树，两岸灯光依次亮起](assets/wish-tree.gif)

真正生成画面的程序从 `wish_tree.py` 启动。烟花、树冠、红包、楼灯和文字均由代码绘制。视频下方滚动的简化示例单独存在 `onscreen_en.txt` 和 `onscreen_zh.txt`，仅供展示。

## 在 Mac 上运行

在终端进入解压后的 WishTree2027 文件夹。建议使用 Python 3.12。需要 C++17 编译器、FFmpeg（含 libx264 和 libx265）及系统字体 Menlo、Hiragino Sans GB、Songti SC、Georgia。若缺少编译器，可用 `xcode-select --install` 安装苹果命令行工具。使用 Homebrew 时可运行 `brew install python@3.12 ffmpeg`。

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python wish_tree.py --preview
python wish_tree.py
```

预览命令生成四张静帧。最后一条命令生成英文 Reels 的 20 秒无声 SDR 视频，输出到 `output/`。首次启动会从包内的两个 C++ 源文件编译本机动态库，无需下载图片、音频或模型。每次运行会覆盖同名输出。用 `--out` 可指定其他文件夹。

## 导出不同版本

```sh
python wish_tree.py --version reels-en --seconds 20 --hdr
python wish_tree.py --version story-en --seconds 20
python wish_tree.py --version reels-zh --seconds 22 --hdr
python wish_tree.py --version story-zh --preview
python wish_tree.py --version xhs --seconds 20
```

默认 1080 × 1920、30 fps。可选 20 或 22 秒。SDR 为 H.264，HDR 为 10-bit HEVC、BT.2020 / HLG。Story 不显示 Reels 的互动引导。预览图统一为 SDR。

## 配乐

源码包不含歌曲或成片。使用有权使用的音频文件，或从同长度的原成片取第一条音轨。把文件放在当前文件夹后运行下列命令。只读取声音，所有画面重新绘制。

```sh
python wish_tree.py --audio IG_EN_Reels_2027_20s_SDR.mp4 --hdr
python wish_tree.py --seconds 22 --audio music.wav
```

按原速度从头播放。长音轨截至片尾，短音轨末尾补静音。若要复用之前的音乐节奏，选择对应时长的成片。

## 改动位置

| 文件 | 内容 |
|---|---|
| wish_tree.py | 命令行入口、编译、渲染与音视频编码 |
| wish.py、ink.cpp | 字符图集、星空、水面、主烟花、树干和发光计算 |
| ensemble.py | 四朵副烟花、颜色、树冠、年份、中文祝福 |
| city_lights.py | 城市窗灯与水面倒影 |
| instagram_en.py | 英文祝福、分享语、点赞和收藏用词 |
| instagram.py | Reels 和 Story 构图、分享箭头与时间点 |
| continuous.py、share_cue.py、xhs.py | 小红书构图、时间线、图标和互动提示 |
| rolling_code.py、onscreen_*.txt | 代码栏的高亮、滚动及展示文字 |
| xhs_light.cpp | HDR 的 HLG 转换与 10-bit 输出 |

英文最终祝福在 instagram_en.py 的 greeting() 中。改文案后可先跑 --preview 检查。若修改滚动文本，保留足够的行数并避免单行过宽。画面默认使用固定随机种子，重跑可保持一致。
