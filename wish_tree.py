"""Render the 2027 ASCII harbour film. See README.md for setup and examples."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import subprocess
import sys

BASE = Path(__file__).resolve().parent
FPS = 30


def compile_native():
    if sys.platform != "darwin":
        raise SystemExit("This project uses macOS fonts and macOS dynamic libraries.")
    for name in ("ink", "xhs_light"):
        source = BASE / (name + ".cpp")
        lib = source.with_suffix(".dylib")
        if not lib.exists() or lib.stat().st_mtime < source.stat().st_mtime:
            subprocess.run(
                ["c++", "-O3", "-std=c++17", "-dynamiclib", str(source), "-o", str(lib)], check=True
            )


def encoder(args, output):
    hlg = args.hdr
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "yuv420p10le" if hlg else "rgb24",
        "-s",
        "1080x1920",
        "-framerate",
        str(FPS),
        "-i",
        "-",
    ]
    if args.audio:
        cmd += [
            "-i",
            str(args.audio.resolve()),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-af",
            "apad",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-b:a",
            "192k",
        ]
    else:
        cmd += ["-an"]
    if hlg:
        cmd += [
            "-c:v",
            "libx265",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p10le",
            "-profile:v",
            "main10",
            "-crf",
            "15",
            "-tag:v",
            "hvc1",
            "-color_primaries",
            "bt2020",
            "-color_trc",
            "arib-std-b67",
            "-colorspace",
            "bt2020nc",
            "-x265-params",
            "log-level=error:open-gop=0:pools=6:frame-threads=3:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:chromaloc=0:keyint=60:aq-mode=3:repeat-headers=0",
            "-bsf:v",
            "hevc_metadata=colour_primaries=9:transfer_characteristics=18:matrix_coefficients=9",
        ]
    else:
        cmd += [
            "-vf",
            "scale=out_color_matrix=bt709,format=yuv420p",
            "-c:v",
            "libx264",
            "-threads",
            "5",
            "-crf",
            "15",
            "-preset",
            "fast",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-bsf:v",
            "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
        ]
    return cmd + [
        "-color_range",
        "tv",
        "-t",
        str(args.seconds),
        "-metadata",
        "title=Fireworks for You 2027",
        "-movflags",
        "+faststart+write_colr",
        str(output),
    ]


def finish_movie(src, dest, hdr):
    """Write matching bitstream and MP4 colour tags without re-encoding."""
    if hdr:
        tags = [
            "-tag:v",
            "hvc1",
            "-bsf:v",
            "hevc_metadata=colour_primaries=9:transfer_characteristics=18:matrix_coefficients=9",
            "-color_primaries",
            "bt2020",
            "-color_trc",
            "arib-std-b67",
            "-colorspace",
            "bt2020nc",
        ]
    else:
        tags = [
            "-bsf:v",
            "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
        ]
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(src),
            "-c",
            "copy",
            *tags,
            "-movflags",
            "+faststart+write_colr",
            str(dest),
        ],
        check=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--version",
        choices=["reels-en", "story-en", "reels-zh", "story-zh", "xhs"],
        default="reels-en",
    )
    parser.add_argument("--seconds", type=int, choices=[20, 22], default=20)
    parser.add_argument("--hdr", action="store_true", help="HEVC Main 10, BT.2100 HLG")
    parser.add_argument(
        "--audio", type=Path, help="Optional local audio or video with an audio stream"
    )
    parser.add_argument(
        "--preview", action="store_true", help="Write four PNG stills without encoding"
    )
    parser.add_argument("--out", type=Path, default=BASE / "output", help="Output folder")
    args = parser.parse_args()
    if args.audio and not args.audio.is_file():
        parser.error("Audio file does not exist.")
    if not args.preview and not shutil.which("ffmpeg"):
        parser.error("Install FFmpeg or use --preview.")
    compile_native()
    import continuous
    from PIL import Image

    if args.version == "xhs":
        render = continuous.pose
    else:
        if args.version.endswith("-en"):
            from instagram_en import ig
        else:
            import instagram as ig
        layout = 1 if args.version.startswith("story") else 0

        def render(n):
            return ig.prepare(n)[layout]

    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"WishTree_{args.version}_{args.seconds}s"
    if args.preview:
        for frame in (148, 342, 449, 570):
            path = args.out / f"{stem}_frame{frame:03}.png"
            Image.fromarray(render(frame)[0]).save(path)
            print(path)
        return
    output = args.out / (stem + ("_HLG.mp4" if args.hdr else "_SDR.mp4"))
    if args.audio and args.audio.resolve() == output.resolve():
        parser.error("Choose a different output directory.")
    count = FPS * args.seconds
    with TemporaryDirectory(dir=args.out) as workspace:
        temporary = Path(workspace) / "render.mp4"
        with (
            ThreadPoolExecutor(4) as pool,
            subprocess.Popen(encoder(args, temporary), stdin=subprocess.PIPE) as job,
        ):
            for start in range(0, count, 8):
                for rgb, hlg in pool.map(render, range(start, min(start + 8, count))):
                    job.stdin.write(hlg if args.hdr else rgb)
                if start % 120 == 0:
                    print(f"{start}/{count}", flush=True)
            job.stdin.close()
            if job.wait():
                raise SystemExit("FFmpeg encoding failed.")
        tagged = Path(workspace) / "tagged.mp4"
        finish_movie(temporary, tagged, args.hdr)
        tagged.replace(output)
    print(output)


if __name__ == "__main__":
    main()
