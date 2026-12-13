<div align="center">

# ShadowAI

### A voice-enabled desktop assistant with local camera object detection

Ask questions through Groq, use speech input and output, open common websites, and request a one-frame camera scan to count people and common objects.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Quality checks](https://github.com/Ashish6001/ShadowAI/actions/workflows/quality.yml/badge.svg?branch=master)
![UI](https://img.shields.io/badge/UI-Tkinter-7C5CFF)
![Vision](https://img.shields.io/badge/Vision-YOLOv8-00A98F)

</div>

## Preview

![ShadowAI desktop app showing a sample chat and camera count](docs/images/shadowai-preview.png)

*The “What can you do?” reply is AI-generated and may mention actions that are not implemented. See the Features section for the commands ShadowAI currently supports.*

## Features

- **AI chat:** Groq hosted language model responses.
- **Voice:** continuous speech mode with a longer phrase window and Windows text-to-speech.
- **Camera scan:** capture one frame on request and identify/count people and common objects locally.
- **Quick actions:** open YouTube, Google, Wikipedia, and ChatGPT; ask for the time; clear or export the conversation.
- **Organized code:** interface, AI, voice, commands, and vision are separated into modules.

## Requirements

- Windows 10/11
- Python 3.12
- Webcam for camera scans; microphone/speakers for voice features
- Internet access for Groq chat and Google speech recognition
- A [Groq API key](https://console.groq.com/keys) for AI chat

## Setup in PowerShell

Clone the repository, then run these commands in PowerShell:

~~~powershell
git clone https://github.com/Ashish6001/ShadowAI.git
cd ShadowAI
~~~

Create an isolated environment and install the packages:

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
python main.py
~~~

Add your Groq key to the GROQ_API_KEY value in .env, save the file, and keep it private. ShadowAI loads this local file each time it starts. The .env file is ignored by Git; never commit or share it.

In PyCharm, open the repository folder and select .venv\Scripts\python.exe as the project interpreter.

## Camera scan

Press **Scan camera**, or type/say phrases such as:

- scan camera
- how many people are in front of me?
- what can you see?
- count objects

Press Start voice once to use continuous speech input; press Stop voice when finished. ShadowAI allows phrases up to 60 seconds and pauses listening while it speaks. The app briefly opens the default camera, captures a single frame, releases the camera, and runs YOLO object detection locally. The first scan downloads the yolov8n.pt model weights if they are not already present, so it needs internet and may take longer. The image is not saved or sent to Groq. Counts are estimates: the model can miss obscured, small, or unfamiliar items. Make sure Windows camera privacy settings allow desktop apps to use the camera.

## Project layout

~~~text
ShadowAI/
├── main.py                 # Application entry point
├── shadowai/
│   ├── app.py              # Tkinter window and UI events
│   ├── assistant.py        # Groq chat and transcript export
│   ├── commands.py         # Local commands and camera phrases
│   ├── config.py           # Model, prompt, links
│   ├── vision.py           # One-frame webcam object detection
│   └── voice.py            # Speech input and output
├── requirements.txt
└── README.md
~~~

## Dependencies and model license

Python dependencies are listed in requirements.txt. Ultralytics and its YOLO model weights are distributed under AGPL-3.0 by default; review the [Ultralytics licensing terms](https://www.ultralytics.com/license) before distributing or using this project commercially. An enterprise license may be required for some uses.

## Troubleshooting

- **No module named ...:** activate the .venv environment and install requirements with the commands above.
- **Camera unavailable:** close other camera apps and check Windows camera privacy permissions.
- **No AI response:** confirm GROQ_API_KEY is filled in within .env and the machine is online.
- **Speech recognition error:** check microphone selection and internet connectivity; Google recognition is online.
- **First camera scan is slow:** YOLO weights are being downloaded and loaded.

## Current limitations

This is a learning prototype. It uses a hosted service for chat and speech transcription, a fixed default camera index, and a general-purpose pretrained detector. It does not provide identity recognition, guarantee accurate counts, or continuously monitor video.
