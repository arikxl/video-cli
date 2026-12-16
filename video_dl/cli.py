import argparse
import os
import sys
import yt_dlp


def progress_hook(d: dict) -> None:
    if d["status"] == "downloading":
        percent = d.get("_percent_str", "").strip()
        speed = d.get("_speed_str", "").strip()
        print(f"\rDownloading: {percent} ({speed})", end="", flush=True)
    elif d["status"] == "finished":
        print("\nProcessing file...")


def download_media(url: str, output_dir: str, audio_only: bool) -> None:
    os.makedirs(output_dir, exist_ok=True)
    outtmpl = os.path.join(output_dir, "%(title)s.%(ext)s")

    ydl_opts = {
        "outtmpl": outtmpl,
        "progress_hooks": [progress_hook],
        "quiet": True,
        "no_warnings": True,
    }

    if audio_only:
        ydl_opts["format"] = "bestaudio/best"
        ydl_opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
    else:
        # Prefers ready-to-play MP4 so it works even without ffmpeg installed
        ydl_opts["format"] = "b[ext=mp4]/bv*[ext=mp4]+ba[ext=m4a]/best"
        ydl_opts["merge_output_format"] = "mp4"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get("title", "video")
            print(f"Done! Saved: {title}")
    except yt_dlp.utils.DownloadError as e:
        print(f"\nError downloading video: {e}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="video",
        description="Download videos or Shorts directly from the terminal.",
    )
    parser.add_argument("url", help="Video or YouTube Shorts URL")
    parser.add_argument(
        "-o",
        "--output",
        default=".",
        help="Destination folder (default: current directory)",
    )
    parser.add_argument(
        "-a",
        "--audio",
        action="store_true",
        help="Download audio only (MP3)",
    )

    args = parser.parse_args()
    download_media(args.url, args.output, args.audio)


if __name__ == "__main__":
    main()
