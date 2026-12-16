import argparse
import os
import sys
import yt_dlp
from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)

# ערכת צבעים - אפשר לשנות כאן כל צבע בקלות
THEME = {
    "border": "bright_magenta",
    "banner": "bold bright_yellow",
    "title": "bold bright_white",
    "mode": "bold bright_green",
    "folder": "bright_cyan",
    "spinner": "bright_magenta",
    "bar_bg": "grey23",
    "bar_active": "bright_magenta",
    "bar_done": "bright_green",
    "percent": "bold bright_yellow",
    "size": "bright_blue",
    "speed": "bold bright_green",
    "eta": "bright_cyan",
}

console = Console()


def download_media(url: str, output_dir: str, audio_only: bool) -> None:
    os.makedirs(output_dir, exist_ok=True)
    outtmpl = os.path.join(output_dir, "%(title)s.%(ext)s")

    progress = Progress(
        SpinnerColumn(style=THEME["spinner"]),
        TextColumn(f"[{THEME['banner']}]{{task.description}}[/]"),
        BarColumn(
            bar_width=32,
            style=THEME["bar_bg"],
            complete_style=THEME["bar_active"],
            finished_style=THEME["bar_done"],
            pulse_style=THEME["folder"],
        ),
        TextColumn(f"[{THEME['percent']}]{{task.percentage:>3.0f}}%[/]"),
        DownloadColumn(),
        TransferSpeedColumn(),
        TimeRemainingColumn(),
        console=console,
    )

    task_id = None

    def progress_hook(d: dict) -> None:
        nonlocal task_id
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            if task_id is None:
                task_id = progress.add_task("Downloading", total=total)
            progress.update(task_id, completed=downloaded, total=total)
        elif d["status"] == "finished" and task_id is not None:
            progress.update(
                task_id, description="[bold bright_green]Processing[/]")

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
        ydl_opts["format"] = "b[ext=mp4]/bv*[ext=mp4]+ba[ext=m4a]/best"
        ydl_opts["merge_output_format"] = "mp4"

    try:
        with console.status(
            f"[{THEME['folder']}]Fetching video info...[/]", spinner="dots"
        ):
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                title = info.get("title", "video")

        mode = "MP3 Audio" if audio_only else "MP4 Video"
        console.print(
            Panel(
                f"[{THEME['title']}]{title}[/]\n"
                f"[{THEME['mode']}]● {mode}[/]   "
                f"[{THEME['folder']}]📁 {os.path.abspath(output_dir)}[/]",
                title=f"[{THEME['banner']}]🎬 video-cli[/]",
                border_style=THEME["border"],
            )
        )

        with progress:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

        console.print(
            "[bold bright_green]✔ Done![/] [bright_white]Saved successfully.[/]\n"
        )

    except yt_dlp.utils.DownloadError as e:
        console.print(f"\n[bold bright_red]✖ Error:[/] [red]{e}[/]")
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="video",
        description="Download videos or YouTube Shorts directly from the terminal.",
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
