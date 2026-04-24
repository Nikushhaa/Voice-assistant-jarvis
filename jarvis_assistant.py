"""
JARVIS ASSISTANT
================
Скажи "Джарвис" / "Jarvis" / "ჯარვისი" — и он сразу выполнит действия:
  - Открывает Google Chrome
  - Открывает Spotify (трек AC/DC - Back in Black)
"""

import speech_recognition as sr
import subprocess
import webbrowser
import time

# ─────────────────────────────────────────────
# НАСТРОЙКИ
# ─────────────────────────────────────────────

# Слова-активаторы (регистр не важен)
WAKE_WORDS = ["джарвис", "jarvis", "ჯარვისი", "jarvisi"]

# Ссылка на трек AC/DC - Back in Black в Spotify Web Player
SPOTIFY_TRACK_URL = "https://open.spotify.com/track/08mG3Y1vljYA6bvDt4Wqkj"

# Путь к Chrome (стандартный для Windows)
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


# ─────────────────────────────────────────────
# ФУНКЦИЯ: Открыть Chrome и Spotify
# ─────────────────────────────────────────────

def execute_actions():
    print("\n🎬 Выполняю действия...\n")

    # 1. Открыть Google Chrome
    print("  🌐 Открываю Google Chrome...")
    try:
        subprocess.Popen([CHROME_PATH])
        time.sleep(1.5)
    except FileNotFoundError:
        print("  ⚠️  Chrome не найден по стандартному пути, открываю через браузер по умолчанию...")
        webbrowser.open("https://www.google.com")

    # 2. Открыть Spotify с треком AC/DC - Back in Black
    print("  🎵 Открываю Spotify: AC/DC - Back in Black...")
    try:
        subprocess.Popen(["spotify", "--uri", "spotify:track:08mG3Y1vljYA6bvDt4Wqkj"])
    except FileNotFoundError:
        pass
    time.sleep(0.5)
    webbrowser.open(SPOTIFY_TRACK_URL)

    print("\n✅ Готово! Снова жду 'Джарвис'...\n")


# ─────────────────────────────────────────────
# ФУНКЦИЯ: Слушать слово-активатор
# ─────────────────────────────────────────────

def listen_for_wake_word():
    """
    Слушает микрофон и ждёт слово 'Джарвис'.
    Возвращает True если слово услышано.
    """
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True

    with sr.Microphone() as source:
        # Калибровка под шум окружения
        recognizer.adjust_for_ambient_noise(source, duration=0.5)

        print("  🎤 Слушаю...", end="", flush=True)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=4)
        except sr.WaitTimeoutError:
            print(" (тишина)", end="", flush=True)
            return False

    # Пробуем распознать на русском
    try:
        text_ru = recognizer.recognize_google(audio, language="ru-RU").lower()
        print(f" '{text_ru}'")
        if any(word in text_ru for word in WAKE_WORDS):
            return True
    except sr.UnknownValueError:
        pass
    except sr.RequestError:
        print("\n  ❌ Нет интернета или ошибка Google API")
        return False

    # Пробуем на английском
    try:
        text_en = recognizer.recognize_google(audio, language="en-US").lower()
        print(f" '{text_en}'")
        if any(word in text_en for word in WAKE_WORDS):
            return True
    except (sr.UnknownValueError, sr.RequestError):
        pass

    return False


# ─────────────────────────────────────────────
# ГЛАВНЫЙ ЦИКЛ
# ─────────────────────────────────────────────

def main():
    print("=" * 50)
    print("  🤖 JARVIS ASSISTANT запущен")
    print("=" * 50)
    print("  Скажи: 'Джарвис' | 'Jarvis' | 'ჯარვისი'")
    print("  И я сразу выполню действия!")
    print("=" * 50)
    print()

    while True:
        # Ждём слово-активатор
        activated = listen_for_wake_word()

        if activated:
            print("\n  🟢 ДЖАРВИС АКТИВИРОВАН!\n")
            execute_actions()


if __name__ == "__main__":
    main()
