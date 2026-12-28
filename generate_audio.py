import asyncio
import os
import re
import edge_tts

# Output directory matching your HTML pages
AUDIO_DIR = "audio"
os.makedirs(AUDIO_DIR, exist_ok=True)

# Neural voices
VOICES = {
    "1": ("British English", "en-GB-SoniaNeural", "en"),
    "2": ("Cantonese", "zh-HK-HiuMaanNeural", "yue"),
    "3": ("Mandarin", "zh-CN-XiaoxiaoNeural", "pth"),
}

# Slower rate for toddlers / learners
RATE = "-25%"


def sanitize_filename(text: str) -> str:
    """Create a safe base filename from input text."""
    cleaned = re.sub(r'[\\/:*?"<>|]+', "", text).strip()
    cleaned = re.sub(r"\s+", "_", cleaned)
    return cleaned or "clip"


def get_unique_filename(base_name: str, suffix: str) -> str:
    """Avoid overwriting existing files in AUDIO_DIR."""
    candidate = f"{base_name}_{suffix}.mp3"
    out_path = os.path.join(AUDIO_DIR, candidate)
    if not os.path.exists(out_path):
        return candidate

    counter = 2
    while True:
        candidate = f"{base_name}_{suffix}_{counter}.mp3"
        out_path = os.path.join(AUDIO_DIR, candidate)
        if not os.path.exists(out_path):
            return candidate
        counter += 1


async def save_mp3(text: str, voice: str, filename: str) -> None:
    """Generate and save a single MP3 file into the audio/ folder."""
    out_path = os.path.join(AUDIO_DIR, filename)
    communicate = edge_tts.Communicate(text, voice, rate=RATE)
    await communicate.save(out_path)
    print(f"Saved: {out_path}")


def parse_words(raw_input: str) -> list[str]:
    """Split input by commas or newlines into clean individual items."""
    parts = re.split(r"[,\n\r]+", raw_input)
    return [p.strip() for p in parts if p.strip()]


async def main() -> None:
    print("Select language:")
    print("1. British English")
    print("2. Cantonese")
    print("3. Mandarin")

    choice = input("\nLanguage (1/2/3): ").strip()
    if choice not in VOICES:
        print("Invalid choice. Please enter 1, 2, or 3.")
        return

    lang_name, voice, suffix = VOICES[choice]
    raw_text = input("Enter words/phrases (comma-separated, e.g. 寒冷, 炎熱, 天氣): ").strip()
    words = parse_words(raw_text)

    if not words:
        print("No text entered. Nothing generated.")
        return

    tasks = []
    for word in words:
        base_name = sanitize_filename(word)
        filename = get_unique_filename(base_name, suffix)
        tasks.append(save_mp3(word, voice, filename))

    await asyncio.gather(*tasks)
    print(f"\nDone! Generated {len(tasks)} MP3 file(s) in '{AUDIO_DIR}/' ({lang_name}).")


if __name__ == "__main__":
    asyncio.run(main())