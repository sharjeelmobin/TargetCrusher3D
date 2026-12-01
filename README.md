# Target Crusher 3D

### Real-Time Markerless Motion-Controlled Arcade Game Using Python

Target Crusher 3D is an interactive 3D arcade game that allows players to control a virtual robotic character using physical arm movements captured through a standard webcam.

The project combines real-time computer vision, procedural 3D graphics, hierarchical character animation, mathematical collision detection and interactive gameplay.

Developed as a Computer Graphics and Animation laboratory project.

## Features

- Real-time markerless human motion tracking
- Webcam-based left and right punch recognition
- Procedurally generated 3D humanoid robot
- Futuristic interactive training arena
- Hierarchical skeletal joint transformations
- Quaternion-based motion interpolation
- Enhanced combat animations
- Direction-based aim assistance
- Interactive floating targets
- Swept sphere collision detection
- Scoring, accuracy and combo multipliers
- Particle explosions and impact shockwaves
- 60-second arcade sessions
- Easy, Medium and Hard difficulty levels
- Unlimited target practice
- Keyboard fallback controls
- Main menu, settings, pause and results screens
- Persistent local high scores

## Technologies

| Technology | Purpose |
|---|---|
| Python 3.12 | Application programming |
| Panda3D | Real-time 3D graphics and rendering |
| MediaPipe | Human pose estimation |
| OpenCV | Webcam capture and image processing |
| NumPy | Numerical calculations |
| Pillow | Application icon generation |
| PyInstaller | Windows executable distribution |

## Download and Play

Open the Releases section of this GitHub repository and download the latest Windows build.

For the portable ZIP version:

1. Download the Windows portable ZIP file.
2. Extract the complete archive.
3. Open TargetCrusher3D.exe.
4. Select your preferred control mode and difficulty.
5. Start playing.

Python installation is not required for the packaged Windows version.

## System Requirements

- Windows 10 or Windows 11 (64-bit)
- Compatible integrated or dedicated graphics
- Webcam for motion-controlled gameplay
- Keyboard for alternative gameplay
- 8 GB RAM recommended

## Keyboard Controls

| Key | Action |
|---|---|
| A | Left punch |
| D | Right punch |
| F | Double punch |
| G | Start or finish practice |
| M | Switch control mode during practice |
| J | Toggle aim assistance |
| N | Restart session |
| P | Toggle webcam preview |
| C | Change camera view |
| R | Reset camera |
| H | Toggle interface |
| Arrow keys | Rotate camera |
| Mouse wheel | Zoom camera |
| Space | Pause or resume |
| ESC | Pause, return to menu or exit |

## Running from Source

Install Python 3.12 (64-bit).

Clone this repository and open its directory in a terminal.

    py -3.12 -m venv .venv
    .venv\Scripts\activate.bat
    python -m pip install -r requirements.txt
    python main.py

## Building the Windows Executable

Install the build dependencies:

    python -m pip install -r requirements-build.txt

Generate the application icon:

    python generate_icon.py

Build the portable application:

    python build_game.py

Build a standalone single-file executable:

    python build_game.py --onefile

The generated application will be available in the dist directory.

## Computer Graphics Concepts

- Procedural mesh generation
- Hierarchical transformations
- Local and world coordinate systems
- Rotation matrices and quaternions
- Vector projection
- Dot and cross products
- Swept sphere collision detection
- Numerical physics integration
- Particle animation
- Alpha blending
- Camera transformations
- Real-time rendering optimization

## Privacy

Webcam processing is performed locally using the MediaPipe pose estimation model. The game does not require a cloud-based pose detection service.

## Project Version

Version 1.0.0 — Windows Release

## Project Purpose

This project demonstrates the practical integration of computer graphics, real-time animation, artificial intelligence and human-computer interaction in an interactive arcade gaming environment.