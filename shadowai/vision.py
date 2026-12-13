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
    people = counts.get("person", 0)
    other_objects = counts.copy()
    other_objects.pop("person", None)
    object_total = sum(other_objects.values())

    if not people and not object_total:
        return "I couldn't confidently identify any people or common objects in this frame."

    if object_total:
        summary = ", ".join(
            f"{name}: {count}" for name, count in sorted(other_objects.items())
        )
        object_label = "other common object" if object_total == 1 else "other common objects"
        if people:
            detected = (
                f"I detected about {people} {'person' if people == 1 else 'people'} "
                f"and {object_total} {object_label} ({summary})."
            )
        else:
            detected = f"I detected {object_total} common objects ({summary})."
    else:
        detected = (
            f"I detected about {people} {'person' if people == 1 else 'people'}; "
            "no other common objects were confidently identified."
        )

    return detected + " Counts are estimates; small, hidden, or unfamiliar items may be missed."
