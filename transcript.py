import re
import time
import random
import json
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url: str):
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11})",
        r"youtu\.be\/([0-9A-Za-z_-]{11})",
        r"embed\/([0-9A-Za-z_-]{11})",
        r"shorts\/([0-9A-Za-z_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_video_title(url: str):
    try:
        with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
            info = ydl.extract_info(url, download=False)
            return info.get("title", "YouTube Video")
    except Exception:
        return "YouTube Video"


def fetch_transcript_api(video_id: str):
    for _ in range(3):
        try:
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
            return " ".join([t["text"] for t in transcript_list])
        except Exception as e:
            if "429" in str(e):
                time.sleep(random.uniform(2, 5))
            else:
                break
    return None


def fetch_transcript_ytdlp(url: str):
    try:
        ydl_opts = {
            "quiet": True,
            "skip_download": True,
            "writesubtitles": True,
            "subtitleslangs": ["en"],
            "http_headers": {
                "User-Agent": "Mozilla/5.0"
            }
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            subtitles = info.get("subtitles") or info.get("automatic_captions")
            if not subtitles:
                return None

            chosen = subtitles.get("en") or next(iter(subtitles.values()), None)
            if not chosen:
                return None

            subtitle_url = next(
                (f["url"] for f in chosen if f.get("ext") == "json3"),
                chosen[0]["url"]
            )

            import urllib.request
            content = urllib.request.urlopen(subtitle_url).read().decode("utf-8")

            try:
                data = json.loads(content)
                events = data.get("events", [])

                texts = []
                for event in events:
                    for seg in event.get("segs", []):
                        word = seg.get("utf8", "").strip()
                        if word and word != "\n":
                            texts.append(word)

                transcript = " ".join(texts)
                transcript = re.sub(r"\s+", " ", transcript).strip()

                return transcript

            except Exception:
                # fallback if not json
                text = re.sub(r"<[^>]+>", "", content)
                text = re.sub(r"\s+", " ", text).strip()
                return text

    except Exception:
        return None


def get_transcript(url: str):
    video_id = extract_video_id(url)
    if not video_id:
        return "", "", "Invalid YouTube URL"

    video_title = get_video_title(url)

    # Try API
    transcript = fetch_transcript_api(video_id)
    if transcript:
        return transcript, video_title, None

    time.sleep(2)

    transcript = fetch_transcript_ytdlp(url)
    if transcript:
        return transcript, video_title, None

    return "", video_title, (
        "Could not fetch transcript. Try another video or wait a few minutes."
    )