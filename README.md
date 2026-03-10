# Revert Into Islam — Live Learning Platform

A 3D Islamic learning web app built for new Muslims (reverts). Built with Python/Flask.

## Features
- 🕌 3D animated background (Three.js) with gold star particles
- 📖 Live rotating Quran verses & Hadiths via Server-Sent Events (SSE)
- 🕋 Embedded Mecca live stream (YouTube)
- 📰 Real-time Muslim world news (Al Jazeera, Muslim Matters, About Islam, 5Pillars UK)
- 🎓 9 interactive lesson flip-cards with popup modals
- 🎮 Islamic Wordle game (Easy/Medium/Hard)
- 🧩 Islamic Knowledge Puzzle quiz (Beginner/Intermediate/Advanced)
- 🗓️ Live Hijri date display
- 🎵 Warm ambient welcome sound

## Setup

```bash
pip install flask feedparser
python app.py
```

Then open http://127.0.0.1:5000

## Routes

| Route | Description |
|-------|-------------|
| `/` | Main homepage |
| `/games` | Wordle + Puzzle games |
| `/live-update` | SSE stream (verse, hadith, news) |
| `/api/news` | JSON news feed |
| `/api/random-verse` | Random Quran verse |
| `/api/random-hadith` | Random Hadith |
