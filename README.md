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
