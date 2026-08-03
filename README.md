# AutoSudokU

> [!NOTE]
> **Educational & Portfolio Disclaimer**  
> This project was developed as a freelance application for a student and is maintained here for **portfolio and educational purposes only**. It is not intended or configured for commercial production use. If you plan to deploy or adapt this application for production environments, please perform a comprehensive security audit, implement secure password hashing (e.g., bcrypt/Argon2) for the Tkinter database layer, and set up robust network session and server configurations.

AI-powered Sudoku solver that detects, parses, and solves Sudoku puzzles from image uploads or live camera feeds. The core engine is built using Computer Vision (OpenCV) for layout preprocessing/grid extraction, and a Convolutional Neural Network (CNN) trained in TensorFlow/Keras for OCR digit recognition.

This project offers two interface configurations:
1. **Tkinter Desktop App** (Windows GUI)
2. **Django Web Application** (Modern browser app using WebRTC)

---

## Features

- **Automated Grid Detection**: Leverages OpenCV perspective warps to isolate Sudoku grids.
- **CNN-Based Digit OCR**: Deep learning classifier model parses numbers with high confidence.
- **Backtracking Solver Algorithm**: Rapidly solves any valid Sudoku puzzle in milliseconds.
- **Visual Overlay**: Blends solved digits back onto the warped input perspective.
- **Hybrid Platform Support**: Access as a desktop tool or serve over localhost/web.

---

## How It Works (Execution Pipeline)

The solver uses a pipeline combining traditional computer vision and deep learning:

```mermaid
graph TD
    A[Input Frame / Image] --> B[Adaptive Thresholding & Blur]
    B --> C[Find Contours & Extract Biggest Quad]
    C --> D[Perspective Warp to Flat 450x450 Square]
    D --> E[Split into 81 Individual Cell Boxes]
    E --> F[CNN Digit Prediction model.predict]
    F --> G[Backtracking Sudoku Solver Engine]
    G --> H[Draw Solved Digits back on Warp Plane]
    H --> I[Inverse Perspective Warp back to Original Image]
    I --> J[Output Solved Image Overlay]
```

### Detailed Pipeline Steps:
1. **Preprocessing (`utlis.py -> preProcess`)**:
   - Converts the frame to grayscale.
   - Applies Gaussian Blur to reduce background noise.
   - Executes Adaptive Thresholding to separate grid line structures from background details.
2. **Grid Isolation (`utlis.py -> biggestContour` & `reorder`)**:
   - Locates all contours using outer boundaries.
   - Identifies the contour with the largest surface area (the outer Sudoku board box).
   - Reorders the four corner points to map top-left, top-right, bottom-left, and bottom-right corners consistently.
3. **Warp Transformation**:
   - Applies perspective projection (`cv2.getPerspectiveTransform` and `cv2.warpPerspective`) to flatten the skewed board layout into a square dimensions matrix ($450 \times 450$).
4. **Digit OCR Segmentation (`utlis.py -> splitBoxes` & `getPredection`)**:
   - Divides the flat grid evenly into 81 subset boxes ($50 \times 50$ pixels).
   - Trims boundary margins off each cell box to remove residual grid borders.
   - Resizes each cropped number to $28 \times 28$ pixels (MNIST format), scales pixel values to $[0, 1]$, and feeds them to the CNN prediction model (`myModel.h5`).
5. **Backtracking Solver Algorithm (`sudukoSolver.py`)**:
   - Converts prediction classes into a $9 \times 9$ nested matrix representing the puzzle board.
   - Employs a recursive backtracking algorithm: iterates empty cells, attempts to insert valid integers (checking constraints across rows, columns, and $3 \times 3$ sub-squares), and backtracks on dead-ends until the board resolves.
6. **Recomposition Overlay**:
   - Renders resolved digits onto a transparent overlay canvas.
   - Warps the canvas using the inverse transformation matrix to match the original photo perspective.
   - Superimposes the text layer onto the input frame using weighted transparency (`cv2.addWeighted`).

---

## Technology Stack & Libraries

- **Languages**: Python 3.8+
- **Computer Vision**: OpenCV (`opencv-python`)
- **Machine Learning**: TensorFlow (Keras API) for CNN model evaluation, Numpy for mathematical matrix operations
- **Desktop Front-end**: Tkinter (Standard Library GUI), SQLite3 (local credentials DB), Pillow (`PIL`) for Tkinter image processing
- **Web Front-end**: Django Web Framework, Javascript (HTML5 Canvas & mediaDevices WebRTC APIs for browser video streaming), Bootstrap & jQuery (legacy UI layout)

---

## Core Architecture

```
AutoSudokU/
├── tkinter app/           # Desktop GUI Application (Windows only)
│   ├── main.py            # Tkinter interface (Login/Register, Camera Feed, Upload)
│   ├── requirements.txt   # Desktop-focused Python dependencies
│   ├── resources/
│   │   ├── myModel.h5     # Trained TensorFlow CNN weights
│   │   └── AutoSudokuApp.db
│   └── SudokuMain/        # Processing Module
│       ├── sudukoMain.py  # Orchestrates image transformations
│       ├── sudukoSolver.py# Backtracking solver engine
│       └── utlis.py       # Helper preprocessing/classification scripts
│
└── web/                   # Web Application
    ├── manage.py          # Django entry script
    ├── AutoSudoku/        # Django settings and routing
    ├── main/              # Web application backend views, static assets, and templates
    └── requirements.txt   # Web-focused Python dependencies
```

---

## Installation & Setup

Ensure you have **Python 3.8+** installed.

### 1. Local Desktop App (Tkinter)

1. Navigate to the desktop application directory:
   ```bash
   cd "tkinter app"
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the desktop application:
   ```bash
   python main.py
   ```
   *Note: Registration and Login are done locally. A camera device is required for live solver capabilities.*

### 2. Web Application (Django)

1. Navigate to the web application directory:
   ```bash
   cd web
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a local environment variables file:
   ```bash
   copy .env.example .env
   ```
4. Perform database migrations (for Django session handling):
   ```bash
   python manage.py migrate
   ```
5. Launch the Django development server:
   ```bash
   python manage.py runserver
   ```
6. Open your browser to `http://127.0.0.1:8000/`. Allow camera permissions to solve Sudoku puzzles via WebRTC.

---

## Development Guide

### Environment Variables
Configure the web server parameters inside `web/.env`:
- `DJANGO_SECRET_KEY`: Custom secret key for Django session signing.
- `DEBUG`: Set to `True` for debug logging, `False` in production environments.
- `ALLOWED_HOSTS`: A comma-separated list of host/domain names that this Django site can serve.

### Digit Classification Model
The CNN model was built using TensorFlow and saved to `myModel.h5`. If you wish to update or train your own digit recognizer, replace `myModel.h5` inside `tkinter app/resources/` and `web/main/Resources/` directories.

---

## Troubleshooting

- **AttributeError: 'Sequential' object has no attribute 'predict_classes'**:
  TensorFlow 2.6+ removed the `predict_classes` method. The codebase has been standardized to use `np.argmax(model.predict(img), axis=-1)` for compatibility with modern versions.
- **django.core.exceptions.ImproperlyConfigured**:
  Make sure you have created your `.env` file under the `web/` directory with a valid `DJANGO_SECRET_KEY` value.
- **Camera Feed not showing up**:
  Verify that your hardware camera driver is not in use by another application. For browsers, check that HTTPS or localhost is being used, as WebRTC cameras require a secure context.
