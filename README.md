# Face Analyzer

> Flask + OpenCV web app that checks uploaded photos for faces and sorts them into clear, uncertain or no face. My final project for Harvard's CS50x.

**Live demo:** https://huthifa-alomari.github.io/Face-Analyzer-CS50x-final-project/

The live demo is a browser version of the app, published with GitHub Pages. It runs the same OpenCV Haar Cascade detector and the same rules with OpenCV.js, so photos never leave the user's device. The full Flask version is in this repository and runs locally (see Installation).

## Description

**Face Analyzer** is a web application built with **Python, Flask, and OpenCV** that checks uploaded photos for human faces and sorts each photo by how usable it is as a portrait. A user uploads one or more images, and the app places every image into one of three groups: **clear** (a large, well-framed face), **uncertain** (a small or distant face), or **no face**. It also shows how many faces were found in each image. Every analysis is saved with a date and time, so the user can reopen or delete past results from the History panel.

This is my final project for **CS50x: Harvard's Introduction to Computer Science**.

| | |
|---|---|
| **Author** | Huthifa Alomari |
| **GitHub** | [Huthifa-Alomari](https://github.com/Huthifa-Alomari) |
| **edX** | huthifa_8 |
| **Location** | Irbid, Jordan |
| **Tech stack** | Python 3, Flask, OpenCV, Jinja2, HTML, CSS, JSON |

---

## Motivation

Many websites and forms ask for a "clear photo of your face": job applications, ID cards, university portals, and profile pictures. People often upload photos where the face is too small, missing, or mixed with other people. I wanted to build a simple tool that checks this automatically, and I also wanted a practical way to learn computer vision. Face Analyzer combines a clean web interface with a classic face-detection algorithm to solve a real, everyday problem.

## Features

- **Multiple-image upload:** analyze several photos in one attempt.
- **Automatic face detection** with OpenCV's pre-trained Haar Cascade classifier.
- **Three-level classification:** `clear`, `uncertain`, or `none`.
- **Face count** for every image.
- **Persistent history:** each attempt is saved with a timestamp and can be reopened or deleted later.
- **Safe file handling:** an extension whitelist, `secure_filename`, and unique UUID file names.
- **Clean, responsive interface** built with Jinja2 templates and custom CSS.

## How It Works

1. The user selects one or more images on the home page and clicks **Analyze**.
2. Flask (`app.py`) receives the files, checks each extension (`png`, `jpg`, `jpeg`, `webp`), and saves each file under a random UUID name in `static/uploads/`.
3. Each saved image is passed to `analyze_image()` in `helpers/face_engine.py`, which:
   - converts the image to grayscale,
   - runs the Haar Cascade detector (`scaleFactor=1.1`, `minNeighbors=5`, `minSize=60×60`),
   - measures how much of the image the **largest** detected face covers.
4. The image is classified:

   | Result | Rule | Meaning |
   |---|---|---|
   | `none` | No face detected | Not usable as a portrait |
   | `clear` | Largest face covers **more than 10%** of the image | A close-up, usable headshot |
   | `uncertain` | Face found, but it covers 10% or less | A distant, small, or group photo |

5. The attempt (ID, timestamp, images per category, face counts, and total) is saved to `data/history.json`, and the user is redirected to the results page.

## Project Structure

```
Face-Analyzer-CS50x-final-project/
├── app.py                  # Flask app: routes, uploads, history storage
├── helpers/
│   └── face_engine.py      # OpenCV face detection and classification
├── templates/
│   ├── base.html           # Shared layout (header, navigation, stylesheet)
│   ├── index.html          # Upload form and History panel
│   ├── attempt.html        # Results of one attempt, grouped by category
│   └── results.html        # Simple results view (earlier version)
├── static/
│   ├── css/style.css       # All styling
│   └── uploads/            # Uploaded images (ignored by Git)
├── data/
│   └── history.json        # Saved history of all attempts
├── docs/                   # Browser version for GitHub Pages (HTML, CSS, OpenCV.js)
├── requirements.txt        # Python dependencies
└── README.md
```

### File details

- **`app.py`**: The main Flask application. It defines four routes: `/` shows the upload form and history; `/analyze` (POST) validates, saves, and analyzes the uploaded files and stores a new attempt; `/attempt/<id>` shows the results of one attempt; `/history/delete/<id>` (POST) deletes an attempt. It also contains small helpers to load and save the JSON history file.
- **`helpers/face_engine.py`**: The computer-vision core. It loads OpenCV's `haarcascade_frontalface_default.xml` once when the app starts and exposes `analyze_image(path)`, which returns a dictionary such as `{"category": "clear", "faces": 1}`. Keeping this logic separate from Flask makes it easy to test and to replace with a different detector later.
- **`templates/`**: Jinja2 templates. `base.html` holds the shared layout, and the other pages extend it. `attempt.html` shows each image as a card with its file name and face count, grouped under colored badges.
- **`static/css/style.css`**: Defines a consistent look with CSS variables for colors, rounded panels, image cards, and green, yellow, and red badges for the three categories.
- **`data/history.json`**: A simple JSON "database" that stores every attempt.

## Design Decisions

**Haar Cascades instead of deep learning.** I chose OpenCV's Haar Cascade classifier over a neural-network detector because it is lightweight, needs no GPU or large model download, and is fast enough to respond instantly in a web request. For frontal portrait photos, which are the main use case, it works well. The trade-off is weaker detection of side profiles and faces in poor lighting.

**Three categories instead of yes/no.** Knowing only that "a face exists" is not very useful. A group photo and a passport-style photo both contain faces, but only one is a good portrait. Comparing the size of the largest face with the size of the whole image gives a simple, explainable measure of how prominent the face is. After testing many photos, **10%** worked well to separate close-ups from distant shots.

**JSON file instead of a SQL database.** The data is small and has a simple nested shape (attempts → categories → images), so a JSON file keeps the project easy to run with no database setup. For many users, SQLite would be the next step.

**Security and robustness.** Uploaded file names are cleaned with Werkzeug's `secure_filename`, only image extensions are accepted, and every file gets a random UUID name, so uploads can never overwrite each other or escape the uploads folder. An upload with no valid images is ignored instead of creating an empty history entry.

**Pinned OpenCV version.** `requirements.txt` uses `opencv-python<5`, because OpenCV 5 moved the Haar Cascade classifier out of the main package.

## Installation and Usage

**Requirements:** Python 3.10 or newer.

```bash
# 1. Clone the repository
git clone https://github.com/Huthifa-Alomari/Face-Analyzer-CS50x-final-project.git
cd Face-Analyzer-CS50x-final-project

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Then open **http://127.0.0.1:5000** in your browser, choose one or more images, and click **Analyze**.

## Challenges

The hardest part was turning detection into a judgment of quality. A Haar Cascade returns only rectangles, not a confidence score, so I had to design my own rule. I tested selfies, group photos, and landscapes to find a face-to-image ratio that matched what a person would call a "clear" photo. Another challenge was storing history without a database while keeping every attempt linked to its images. I solved this with UUIDs for both attempts and file names.

## Future Improvements

- Use a deep-learning detector (for example OpenCV's DNN or YuNet) for side faces and difficult lighting.
- Draw boxes around detected faces on the result images.
- Let users download only the "clear" photos as a ZIP file.
- Move history to SQLite and add user accounts.
- Add automated tests for `face_engine.py`.

## Acknowledgements

- [CS50x](https://cs50.harvard.edu/x/) by Harvard University, for the course and the inspiration.
- [OpenCV](https://opencv.org/), for the pre-trained Haar Cascade face detector.
- [Flask](https://flask.palletsprojects.com/), for the web framework.
