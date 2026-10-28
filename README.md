# Face Analyzer

#### Video Demo: <URL HERE>

#### Description:

Face Analyzer is a web application built with Flask and OpenCV that allows a user to upload an image and automatically detect whether it contains a face, and if so, how prominent that face is within the frame.

The motivation behind this project was to explore computer vision in a practical, approachable way — combining a simple web interface with a classic face-detection algorithm (Haar Cascade classifiers) to produce a tool that's genuinely useful for quickly checking whether a photo is suitable as a clear headshot or profile picture.

## How it works

1. The user selects an image file through the web interface and clicks "Analyze."
2. The Flask backend (`app.py`) receives the uploaded file and passes it to the image analysis engine.
3. `helpers/face_engine.py` uses OpenCV's pre-trained Haar Cascade classifier (`haarcascade_frontalface_default.xml`) to detect faces in the image.
4. The detected face(s) are evaluated based on how much of the total image area the largest face occupies:
   - **No face detected** → category: `none`
   - **Face detected, occupying more than 10% of the image area** → category: `clear` (a close-up, usable headshot)
   - **Face detected, but small relative to the image** → category: `uncertain` (a distant or partial face)
5. The result page groups the images into the three categories and shows how many faces were found in each image. Each analysis is logged with a timestamp in the History panel, where past results can be reopened or deleted.

## File structure

- **`app.py`** — The main Flask application. Defines the routes for the home page, file upload/analysis endpoint, and history management (view/delete past analyses).
- **`helpers/face_engine.py`** — Contains the core computer vision logic. Loads OpenCV's Haar Cascade face detector and exposes the `analyze_image()` function, which takes an image path and returns a dictionary with the detected face count and classification category.
- **`templates/`** — HTML templates rendered by Flask (the upload form, results display, and history page), styled to give the app a clean, minimal interface.
- **`static/css/`** — Stylesheet(s) controlling the visual design of the app.
- **`data/`** — Stores analysis history and/or uploaded image records so past results can be revisited.
- **`requirements.txt`** — Lists the Python dependencies needed to run the project: `flask`, `opencv-python`, and `numpy`. OpenCV is pinned below version 5, because OpenCV 5 removed the Haar Cascade face detector from the main package.

## Design choices

I chose Haar Cascade classifiers over a deep-learning-based face detector (like a CNN model) because they are lightweight, require no GPU, and are fast enough to run in real time within a simple Flask app — appropriate for the scope of this project while still demonstrating a real computer vision pipeline from image upload to classification.

I also chose to classify results into three categories (`none`, `uncertain`, `clear`) rather than a simple yes/no face detection, since this makes the tool more practically useful — for example, helping someone quickly judge whether a photo would work well as a profile picture, rather than just confirming a face exists somewhere in the frame.

## Challenges

One challenge was deciding how to tell a "good" face photo from a weak one. Haar Cascades only return rectangles, not a quality score, so I used the size of the largest face compared with the size of the whole image. After testing many photos, 10% of the image area was a simple threshold that separated close-up portraits from group photos and distant shots.

Another challenge was keeping the history simple without a database. I store every attempt in `data/history.json` with a unique ID, a timestamp, the images in each category, and the face count for each image. Uploaded files are renamed with a random UUID, so two files with the same name never overwrite each other, and `secure_filename` plus an extension whitelist (png, jpg, jpeg, webp) protect the server from unsafe file names.

## Future improvements

In the future I would like to add a deep-learning face detector for side faces, draw boxes around the faces found, and let the user download only the "clear" photos.

## How to run it

1. Clone the repository and navigate into the project folder.

2. Create a virtual environment and activate it:
        python -m venv venv
        source venv/bin/activate
   
3. Install dependencies:
        pip install -r requirements.txt
   
4. Run the app:
        python app.py

5. Open `http://127.0.0.1:5000` in your browser, upload an image, and click "Analyze."
