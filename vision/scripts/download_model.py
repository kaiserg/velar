"""Downloads the MediaPipe pose model into models/ (about 6 MB, one time)."""

from pathlib import Path
from urllib.request import urlretrieve

URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_lite/float16/latest/pose_landmarker_lite.task"
)
TARGET = Path(__file__).resolve().parents[2] / "models" / "pose_landmarker_lite.task"

if __name__ == "__main__":
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    print(f"Descargando modelo a {TARGET} ...")
    urlretrieve(URL, TARGET)
    print("Listo.")
