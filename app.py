from flask import Flask, render_template, Response, jsonify
import json
import time
import re
import random
import threading
from datetime import datetime, date

try:
    import feedparser
    HAS_FEEDPARSER = True
except ImportError:
    HAS_FEEDPARSER = False

app = Flask(__name__)

VERSES = [
    {"arabic": "بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ",
     "translation": "In the name of Allah, the Most Gracious, the Most Merciful.",
     "reference": "Quran 1:1 – Al-Fatiha"},
    {"arabic": "قُلْ هُوَ اللَّهُ أَحَدٌ",
     "translation": "Say: He is Allah, the One.",
     "reference": "Quran 112:1 – Al-Ikhlas"},
    {"arabic": "وَإِذَا سَأَلَكَ عِبَادِي عَنِّي فَإِنِّي قَرِيبٌ",
     "translation": "When My servants ask about Me – indeed I am near.",
     "reference": "Quran 2:186 – Al-Baqarah"},
    {"arabic": "إِنَّ مَعَ الْعُسْرِ يُسْرًا",
     "translation": "Indeed, with hardship comes ease.",
     "reference": "Quran 94:6 – Ash-Sharh"},
    {"arabic": "وَلَا تَقْنَطُوا مِن رَّحْمَةِ اللَّهِ",
     "translation": "Do not despair of the mercy of Allah.",
     "reference": "Quran 39:53 – Az-Zumar"},
    {"arabic": "إِنَّ اللَّهَ مَعَ الصَّابِرِينَ",
     "translation": "Indeed, Allah is with the patient.",
     "reference": "Quran 2:153 – Al-Baqarah"},
    {"arabic": "رَبِّ اشْرَحْ لِي صَدْرِي",
     "translation": "My Lord, expand for me my chest with assurance.",
     "reference": "Quran 20:25 – Ta-Ha"},
    {"arabic": "حَسْبُنَا اللَّهُ وَنِعْمَ الْوَكِيلُ",
     "translation": "Allah is sufficient for us, and He is the best Disposer of affairs.",
     "reference": "Quran 3:173 – Al-Imran"},
]

HADITHS = [
    {"text": "Islam is built on five: the Shahada, prayer, Zakat, fasting Ramadan, and Hajj.",
     "source": "Bukhari & Muslim"},
    {"text": "Every new Muslim has their past sins wiped away. Islam erases what came before it.",
     "source": "Sahih Muslim"},
    {"text": "The best among you are those who learn the Quran and teach it.",
     "source": "Sahih Bukhari"},
    {"text": "A smile in the face of your brother is an act of charity.",
     "source": "Tirmidhi"},
    {"text": "Make things easy, do not make them difficult; give glad tidings, do not push people away.",
     "source": "Sahih Bukhari"},
    {"text": "Seeking knowledge is an obligation upon every Muslim.",
     "source": "Ibn Majah"},
    {"text": "The strong believer is more beloved to Allah than the weak, but there is good in both.",
     "source": "Sahih Muslim"},
    {"text": "None of you truly believes until he loves for his brother what he loves for himself.",
     "source": "Bukhari & Muslim"},
]

LESSONS = [
    {"title": "Shahada – The Declaration of Faith", "icon": "☝️",
     "short": "The first and most important pillar of Islam.",
     "content": "The Shahada is: 'Ash-hadu an la ilaha ill-Allah, wa ash-hadu anna Muhammadan rasul-Allah' — I bear witness that there is no god but Allah, and that Muhammad is His messenger. Saying this with sincerity makes you Muslim. All past sins are forgiven at this moment."},
    {"title": "Salah – The 5 Daily Prayers", "icon": "🕌",
     "short": "5 prayers a day: your direct line to Allah.",
     "content": "Fajr (before sunrise), Dhuhr (midday), Asr (afternoon), Maghrib (after sunset), Isha (night). Each prayer takes 5–10 minutes. Face Mecca using a Qibla app, make wudu first, and follow the prayer steps. Start by memorizing Surah Al-Fatiha."},
    {"title": "Wudu – Ritual Purification", "icon": "💧",
     "short": "Clean yourself before connecting with Allah.",
     "content": "Steps: 1) Wash hands 3x. 2) Rinse mouth 3x. 3) Sniff water into nose 3x. 4) Wash face 3x. 5) Wash arms to elbows 3x. 6) Wipe head once. 7) Wash feet to ankles 3x. Wudu is broken by using the toilet, passing gas, or sleeping deeply."},
    {"title": "Quran – Where to Start", "icon": "📖",
     "short": "The word of Allah — your guide for all of life.",
     "content": "Begin with Al-Fatiha (Chapter 1) — memorize it as it is recited in every prayer. Then learn Al-Ikhlas (112), Al-Falaq (113), An-Nas (114) — short but powerful. Read a translation in your language daily. Use apps like Quran.com or iQuran."},
    {"title": "Halal & Haram Basics", "icon": "✅",
     "short": "Understanding what is permitted and forbidden.",
     "content": "Halal = permissible. Haram = forbidden. No pork or pork by-products. No alcohol. Eat meat slaughtered in Allah's name (zabiha halal). Check food labels. Apps like 'Is It Halal?' can help you scan products while shopping."},
    {"title": "Islamic Greetings & Phrases", "icon": "🤝",
     "short": "Simple phrases that connect you to the ummah.",
     "content": "'As-salamu alaykum' = Peace be upon you. Reply: 'Wa alaykum as-salam'. Say 'Bismillah' before eating. Say 'Alhamdulillah' when thankful or after sneezing. Say 'Inshallah' for future plans. 'Mashallah' to praise something beautiful."},
    {"title": "Ramadan – Month of Fasting", "icon": "🌙",
     "short": "The holiest month — fasting, prayer, and reflection.",
     "content": "Fast from Fajr (dawn) to Maghrib (sunset) — no food, water, or smoking. The night prayer Tarawih is highly recommended. Give Sadaqah generously. The last 10 nights are especially blessed — Laylat al-Qadr (Night of Power) is among them."},
    {"title": "Dua – Asking Allah Directly", "icon": "🤲",
     "short": "Your personal, private conversation with your Creator.",
     "content": "Dua is supplication — speak to Allah in any language, anywhere, any time. Raise your hands, begin with Alhamdulillah and blessings on the Prophet (ﷺ), then ask for what you need. Best times: the last third of the night, after Fajr, between adhan and iqamah."},
    {"title": "Finding a Muslim Community", "icon": "🕋",
     "short": "You are never alone — the ummah welcomes you.",
     "content": "Visit your local mosque — most have new Muslim classes and a welcoming community. Look up ISNA, ICNA, or Yaqeen Institute online. Use 'Muslim Pro' app for prayer times and Qibla direction. You are now part of 1.8 billion Muslims worldwide."},
]

NEWS_FEEDS = [
    ("Al Jazeera",     "https://www.aljazeera.com/xml/rss/all.xml"),
    ("Muslim Matters", "https://muslimmatters.org/feed/"),
    ("About Islam",    "https://aboutislam.net/feed/"),
    ("5Pillars UK",    "https://5pillarsuk.com/feed/"),
]

_news_cache = {"articles": [], "ts": 0}
_NEWS_TTL = 600

def _strip_html(text):
    return re.sub(r"<[^>]+>", "", text or "").strip()

def _fetch_news():
    if not HAS_FEEDPARSER:
        return []
    articles = []
    for source_name, url in NEWS_FEEDS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:5]:
                summary = _strip_html(entry.get("summary", ""))
                if len(summary) > 220:
                    summary = summary[:220] + "…"
                image = ""
                if hasattr(entry, "media_content") and entry.media_content:
                    image = entry.media_content[0].get("url", "")
                elif hasattr(entry, "media_thumbnail") and entry.media_thumbnail:
                    image = entry.media_thumbnail[0].get("url", "")
                articles.append({
                    "title":     _strip_html(entry.get("title", "No title")),
                    "summary":   summary,
                    "link":      entry.get("link", "#"),
                    "published": entry.get("published", ""),
                    "source":    source_name,
                    "image":     image,
                })
        except Exception:
            pass
    _news_cache["articles"] = articles
    _news_cache["ts"] = time.time()
    return articles

def get_news():
    if time.time() - _news_cache["ts"] > _NEWS_TTL or not _news_cache["articles"]:
        if not _news_cache["articles"]:
            return _fetch_news()
        threading.Thread(target=_fetch_news, daemon=True).start()
    return _news_cache["articles"]

threading.Thread(target=_fetch_news, daemon=True).start()

HIJRI_MONTHS = [
    "Muharram","Safar","Rabi al-Awwal","Rabi al-Thani",
    "Jumada al-Ula","Jumada al-Thani","Rajab","Sha'ban",
    "Ramadan","Shawwal","Dhul Qi'dah","Dhul Hijjah",
]

def get_hijri():
    try:
        g = date.today()
        jd = (367*g.year - int(7*(g.year+int((g.month+9)/12))/4)
              + int(275*g.month/9) + g.day + 1721013.5)
        n  = jd - 2415020.5
        ih = int(n / 354.367056) + 1
        ir = int((ih - 1) * 354.367056 + 0.5)
        di = int(n) - ir + 1
        im = min(int((di - 1) / 29.5) + 1, 12)
        id_ = di - int((im - 1) * 29.5)
        return f"{id_} {HIJRI_MONTHS[im-1]} {ih} AH"
    except Exception:
        return ""

@app.route("/")
def index():
    return render_template(
        "index.html",
        verse=random.choice(VERSES),
        hadith=random.choice(HADITHS),
        lessons=LESSONS,
        hijri=get_hijri(),
        gregorian=datetime.now().strftime("%A, %B %d, %Y"),
        news=get_news()[:12],
    )

@app.route("/live-update")
def live_update():
    def generate():
        while True:
            payload = {
                "verse":           random.choice(VERSES),
                "hadith":          random.choice(HADITHS),
                "time":            datetime.now().strftime("%H:%M:%S"),
                "hijri":           get_hijri(),
                "news_headlines":  [a["title"] for a in get_news()[:5]],
            }
            yield f"data: {json.dumps(payload)}\n\n"
            time.sleep(30)
    return Response(generate(), mimetype="text/event-stream",
                    headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})

@app.route("/api/news")
def api_news():
    return jsonify(get_news())

@app.route("/api/random-verse")
def api_verse():
    return jsonify(random.choice(VERSES))

@app.route("/api/random-hadith")
def api_hadith():
    return jsonify(random.choice(HADITHS))

@app.route("/games")
def games():
    return render_template("games.html")

if __name__ == "__main__":
    print("\n🕌  Revert Into Islam — 3D Live Platform")
    print("   http://127.0.0.1:5000\n")
    app.run(debug=True, threaded=True)
