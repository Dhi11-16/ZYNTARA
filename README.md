# Smart City AI 🏙️

A Python and Streamlit prototype that brings nearby assistance and civic issue reporting into one dashboard.

## Features
- OpenStreetMap with a selected location
- Nearby mechanics, hospitals, police stations, restaurants and hotels
- Vehicle breakdown request form
- Emergency services directory and India emergency number 112
- Civic issue reporting with severity levels
- SQLite database with report reference numbers
- Optional email notification to a verified official contact
- Voice playback for entered text
- User-controlled feature ON/OFF switches

## Requirements
- Python 3.10 or newer
- Internet connection for map/place search and text-to-speech

## Run in VS Code

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install packages and run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Location
The default map is centered on Puducherry for demonstration. Change the latitude and longitude in the sidebar to search another area.

## Optional official email notification
Set the SMTP environment variables shown in `.env.example` in your local environment. Use only official contact details verified with the relevant authority. Do not commit credentials to GitHub.

Reports are saved in a local SQLite database. Email forwarding is optional and is not a direct police or government integration.

## Important limitations
This is an educational prototype, not an emergency dispatch service. Nearby place information comes from OpenStreetMap and may be incomplete or outdated. In immediate danger in India, call **112** directly. Add secure authentication, authorization, privacy controls, monitoring and deployment hardening before public use.

## Upload to GitHub

Create an empty repository named `Smart-City-AI`, then run these commands from this folder:

```bash
git init
git add .
git commit -m "Initial Smart City AI project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/Smart-City-AI.git
git push -u origin main
```
