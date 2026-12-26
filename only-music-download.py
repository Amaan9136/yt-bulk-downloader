import os
import re
import shutil

from yt_dlp import YoutubeDL

# Leave as None first. If you still get the "not a bot" error, set to "firefox".
COOKIES_FROM_BROWSER = None

SONGS = [  # (title, YouTube video ID)
    # ("Perfect", "_k1ltTbCfKE"),
]


def clean_filename(title):
    title = re.sub(r'[<>:"/\\|?*%]', '', title)
    return re.sub(r'\s+', ' ', title).strip()[:80]


def download_audio_batch(songs, output_folder="music",
                         log_file="failed_downloads.txt"):
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg not found. Run: winget install Gyan.FFmpeg")
    if not shutil.which("deno"):
        raise SystemExit("Deno not found. Run: winget install DenoLand.Deno")

    os.makedirs(output_folder, exist_ok=True)
    total = len(songs)
    done = skipped = 0
    failed = []

    for number, (title, video_id) in enumerate(songs, 1):
        url = f"https://www.youtube.com/watch?v={video_id}"
        base = os.path.join(output_folder, f"{number:02d} - {clean_filename(title)}")

        if os.path.exists(base + ".mp3"):
            print(f"[{number}/{total}] Skipped: {title}")
            skipped += 1
            continue

        options = {
            "format": "bestaudio/best",
            "outtmpl": base + ".%(ext)s",
            "noplaylist": True,
            "quiet": True,
            "sleep_interval": 5,       # pause between songs to avoid flags
            "max_sleep_interval": 10,
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        }
        if COOKIES_FROM_BROWSER:
            options["cookiesfrombrowser"] = (COOKIES_FROM_BROWSER,)

        print(f"[{number}/{total}] Downloading: {title}")
        try:
            with YoutubeDL(options) as ydl:
                ydl.download([url])
            done += 1
        except Exception as e:
            failed.append(f"{number}. {title}\n{url}\n{e}\n")

    print(f"\nNew: {done} | Skipped: {skipped} | Failed: {len(failed)}")
    if failed:
        with open(log_file, "w", encoding="utf-8") as f:
            f.write("\n".join(failed))
        print(f"Details saved to {log_file}")


if __name__ == "__main__":
    download_audio_batch(SONGS)