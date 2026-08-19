import os
import re
import tempfile

import streamlit as st
import yt_dlp

st.set_page_config(page_title="YouTube zu MP3 Konverter", page_icon="🎵", layout="centered")

YOUTUBE_URL_PATTERN = re.compile(
    r"^(https?://)?(www\.)?(youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/)[\w-]+"
)


def is_valid_youtube_url(url: str) -> bool:
    return bool(YOUTUBE_URL_PATTERN.match(url.strip()))


def download_as_mp3(url: str, output_dir: str, quality: str) -> str:
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": quality,
            }
        ],
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "extractor_args": {"youtube": {"player_client": ["android", "ios", "web"]}},
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        return os.path.splitext(filename)[0] + ".mp3"


st.title("🎵 YouTube zu MP3 Konverter")
st.write("Füge einen YouTube-Link ein und lade das Audio als MP3-Datei herunter.")

st.info(
    "Bitte nur Videos konvertieren, für die du die Rechte besitzt oder die eine "
    "entsprechende Nutzung erlauben. Beachte die Nutzungsbedingungen von YouTube "
    "und geltendes Urheberrecht."
)

url = st.text_input("YouTube-URL", placeholder="https://www.youtube.com/watch?v=...")

quality = st.select_slider(
    "MP3-Qualität (kbps)", options=["96", "128", "192", "256", "320"], value="192"
)

if st.button("In MP3 konvertieren", type="primary", use_container_width=True):
    if not url:
        st.warning("Bitte gib zuerst eine YouTube-URL ein.")
    elif not is_valid_youtube_url(url):
        st.error("Das sieht nicht nach einer gültigen YouTube-URL aus.")
    else:
        with st.spinner("Video wird heruntergeladen und in MP3 umgewandelt..."):
            try:
                with tempfile.TemporaryDirectory() as tmp_dir:
                    mp3_path = download_as_mp3(url, tmp_dir, quality)
                    with open(mp3_path, "rb") as f:
                        mp3_bytes = f.read()
                    filename = os.path.basename(mp3_path)

                st.success("Fertig! Deine MP3-Datei ist bereit.")
                st.audio(mp3_bytes, format="audio/mp3")
                st.download_button(
                    label="MP3 herunterladen",
                    data=mp3_bytes,
                    file_name=filename,
                    mime="audio/mpeg",
                    use_container_width=True,
                )
            except yt_dlp.utils.DownloadError as e:
                st.error(f"Download fehlgeschlagen: {e}")
            except FileNotFoundError:
                st.error(
                    "ffmpeg wurde nicht gefunden. Bitte installiere ffmpeg und stelle "
                    "sicher, dass es im PATH verfügbar ist."
                )
            except Exception as e:
                st.error(f"Es ist ein Fehler aufgetreten: {e}")
