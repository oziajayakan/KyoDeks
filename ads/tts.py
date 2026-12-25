import os, time
from gtts import gTTS

SEGMENTS = [
    ("01_hook", "Desktopmu gitu-gitu aja? Saatnya hidupkan suasananya!"),
    ("02_product", "Kenalin Kyodeks, wallpaper hidup untuk Windows. Video favoritmu jadi wallpaper bergerak yang mulus dan tanpa iklan."),
    ("03_feature", "Pilih dari koleksi pribadimu, ringan, dan tetap asyik saat kerja atau main game."),
    ("04_smart", "Hemat baterai, jeda otomatis saat layar penuh, dan mulai sendiri saat Windows menyala."),
    ("05_cta", "Kyodeks. Hidupkan desktopmu. Coba sekarang!"),
]

OUT = os.path.join(os.path.dirname(__file__), "audio")
os.makedirs(OUT, exist_ok=True)

for name, text in SEGMENTS:
    path = os.path.join(OUT, name + ".mp3")
    gTTS(text, lang="id", slow=False).save(path)
    print(name, os.path.getsize(path))
    time.sleep(0.3)
