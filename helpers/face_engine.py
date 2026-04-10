import cv2
import os

CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml" # type: ignore
face_cascade = cv2.CascadeClassifier(CASCADE_PATH)


def analyze_image(image_path: str) -> dict:
 

    img = cv2.imread(image_path)
    if img is None:
        return {"category": "none", "faces": 0}

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60),
    )

    face_count = len(faces)

    if face_count == 0:
        return {"category": "none", "faces": 0}

    img_area = img.shape[0] * img.shape[1]
    largest_face = max(w * h for (_, _, w, h) in faces)
    ratio = largest_face / img_area

    if ratio > 0.10:
        return {"category": "clear", "faces": face_count}
    else:
        return {"category": "uncertain", "faces": face_count}
