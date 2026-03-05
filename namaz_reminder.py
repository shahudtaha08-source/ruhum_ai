"""
namaz_reminder.py  —  Ruhum AI
Islamic prayer reminders and daily guidance.
"""

import random
from datetime import datetime


PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]

MOTIVATIONAL = [
    "Prayer is the pillar of religion. May Allah accept your prayers. 🤲",
    "Every salah is a conversation with Allah. Make it count.",
    "The best rows for men are the first rows, and the worst are the last rows. — Prophet Muhammad ﷺ",
    "Guard strictly your prayers, especially the middle prayer. (Quran 2:238)",
    "Whoever prays the dawn prayer is under the protection of Allah. — Hadith",
    "Prayer prevents from indecency and evil. (Quran 29:45)",
    "Make dua after every salah — it is the time when duas are most accepted.",
    "Purify your heart before you pray, for Allah sees the heart.",
    "JazakAllahu Khayran for every good deed you do today. 🌙",
    "Start your day with Bismillah and it will be blessed.",
]

DAILY_REMINDERS = [
    "Read at least one verse of the Quran today. 📖",
    "Say SubhanAllah 33 times, Alhamdulillah 33 times, Allahu Akbar 34 times after each prayer.",
    "Make dhikr throughout your day — it keeps the heart soft.",
    "Be kind to your parents today. Paradise lies at their feet.",
    "Give even a small sadaqah today — it extinguishes sins like water extinguishes fire.",
    "Fast on Mondays and Thursdays if you can. The Prophet ﷺ loved these days.",
    "Seek forgiveness (Istighfar) 100 times today.",
    "Send salawat upon the Prophet ﷺ throughout your day.",
]


class NamazReminder:
    def get_reminder(self) -> dict:
        now    = datetime.now()
        hour   = now.hour
        minute = now.minute

        # determine current/next prayer
        if 4 <= hour < 12:
            current_prayer = "Fajr" if hour < 6 else "Dhuhr"
            next_prayer    = "Dhuhr" if current_prayer == "Fajr" else "Asr"
        elif 12 <= hour < 15:
            current_prayer = "Dhuhr"
            next_prayer    = "Asr"
        elif 15 <= hour < 18:
            current_prayer = "Asr"
            next_prayer    = "Maghrib"
        elif 18 <= hour < 20:
            current_prayer = "Maghrib"
            next_prayer    = "Isha"
        else:
            current_prayer = "Isha"
            next_prayer    = "Fajr"

        return {
            "current_prayer":   current_prayer,
            "next_prayer":      next_prayer,
            "time":             now.strftime("%I:%M %p"),
            "date":             now.strftime("%A, %d %B %Y"),
            "motivational":     random.choice(MOTIVATIONAL),
            "daily_reminder":   random.choice(DAILY_REMINDERS),
            "all_prayers":      PRAYERS,
        }
