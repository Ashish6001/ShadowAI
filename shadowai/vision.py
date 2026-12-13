from collections import Counter
import sys
from .config import CAMERA_MODEL

class CameraUnavailable(RuntimeError):
    pass

def inspect_camera():
    """Capture one frame, detect common objects locally, and release the camera."""
    try:
        import cv2
    except ImportError as exc:
        raise CameraUnavailable(
            "OpenCV is missing from the Python running this app. Install with: "
            f'"{sys.executable}" -m pip install -r requirements.txt'
        ) from exc
    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    try:
        if not camera.isOpened():
            raise CameraUnavailable("I couldn't open a camera. Check that it is connected and allowed.")
        frame = None
        for _ in range(5):
            ok, candidate = camera.read()
            if ok:
                frame = candidate
        if frame is None:
            raise CameraUnavailable("The camera opened, but no image was received.")
    finally:
        camera.release()
    try:
        from ultralytics import YOLO
        result = YOLO(CAMERA_MODEL).predict(frame, verbose=False, conf=0.35)[0]
    except Exception as exc:
        raise RuntimeError(
            "Object detection could not start. Confirm ultralytics is installed in "
            f"{sys.executable}. Details: {exc}"
        ) from exc
    counts = Counter(result.names[int(box.cls[0])] for box in result.boxes)
    people, total = counts.get("person", 0), sum(counts.values())
    if not total:
        return "I couldn't confidently identify any people or common objects in this frame."
    summary = ", ".join(f"{n} {name}{'' if n == 1 else 's'}" for name, n in sorted(counts.items()))
    return (f"I detected about {people} {'person' if people == 1 else 'people'} and "
            f"{total} object{'s' if total != 1 else ''}: {summary}. "
            "This is an estimate; small, hidden, or unfamiliar items may be missed.")
