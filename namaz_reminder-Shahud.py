"""
namaz_reminder.py  —  Ruhum AI
Islamic prayer reminders and daily guidance.
"""

import random
from datetime import datetime, timedelta

try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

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
    "The Prophet ﷺ said: 'The five daily prayers are like a river flowing by your door, in which you wash five times a day.'",
    "Allah does not look at your forms and possessions but He looks at your hearts and your deeds. — Hadith",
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
    "Remember death often — it purifies the heart.",
    "Smile at your brother — it is charity. — Hadith",
    "The strong person is not the one who can wrestle, but the one who controls himself in anger. — Hadith",
]


class NamazReminder:
    def get_reminder(self) -> dict:
        # Use explicit Asia/Kolkata timezone when available, otherwise use UTC+5:30 fallback
        now = None
        if ZoneInfo is not None:
            try:
                now = datetime.now(ZoneInfo("Asia/Kolkata"))
            except Exception:
                now = None
        if now is None:
            local_now = datetime.now().astimezone()
            if local_now.utcoffset() == timedelta(hours=5, minutes=30):
                now = local_now
            else:
                now = datetime.utcnow() + timedelta(hours=5, minutes=30)

        ist_hour = now.hour
        ist_minute = now.minute

        # Approximate prayer times in IST (adjustable)
        prayer_times = {
            "Fajr": (4, 30, 5, 45),      # early morning
            "Dhuhr": (12, 15, 13, 45),   # midday
            "Asr": (15, 30, 17, 45),     # afternoon
            "Maghrib": (18, 15, 19, 15), # sunset
            "Isha": (19, 45, 21, 0),     # night
        }

        current_prayer = None
        next_prayer = None

        for prayer, (start_h, start_m, end_h, end_m) in prayer_times.items():
            start_total = start_h * 60 + start_m
            end_total = end_h * 60 + end_m
            current_total = ist_hour * 60 + ist_minute

            if start_total <= current_total < end_total:
                current_prayer = prayer
                # Find next prayer
                prayers_list = list(prayer_times.keys())
                idx = prayers_list.index(prayer)
                next_prayer = prayers_list[(idx + 1) % len(prayers_list)]
                break

        # If no current prayer, find next one
        if not current_prayer:
            for prayer, (start_h, start_m, end_h, end_m) in prayer_times.items():
                start_total = start_h * 60 + start_m
                current_total = ist_hour * 60 + ist_minute
                if current_total < start_total:
                    next_prayer = prayer
                    break
            if not next_prayer:
                next_prayer = "Fajr"  # next day

        # Calculate time to next prayer (approximate)
        next_start = prayer_times[next_prayer][0] * 60 + prayer_times[next_prayer][1]
        current_total = ist_hour * 60 + ist_minute
        if current_total < next_start:
            minutes_to_next = next_start - current_total
        else:
            # Next day
            minutes_to_next = (24 * 60 - current_total) + next_start

        hours_to_next = minutes_to_next // 60
        mins_to_next = minutes_to_next % 60

        # Check for reminders
        reminders = []
        if minutes_to_next <= 30 and minutes_to_next > 15:
            reminders.append(f"{next_prayer} in 30 minutes")
        elif minutes_to_next <= 15 and minutes_to_next > 10:
            reminders.append(f"{next_prayer} in 15 minutes")
        elif minutes_to_next <= 10 and minutes_to_next > 0:
            reminders.append(f"{next_prayer} in {minutes_to_next} minutes")
        elif minutes_to_next == 0:
            reminders.append(f"{next_prayer} now — {prayer_times[next_prayer][0]:02d}:{prayer_times[next_prayer][1]:02d}")

        return {
            "current_prayer":   current_prayer or "Between prayers",
            "next_prayer":      next_prayer,
            "time_to_next":     f"{hours_to_next}h {mins_to_next}m" if hours_to_next > 0 else f"{mins_to_next}m",
            "ist_time":         f"{ist_hour:02d}:{ist_minute:02d}",
            "date":             now.strftime("%A, %d %B %Y"),
            "motivational":     random.choice(MOTIVATIONAL),
            "daily_reminder":   random.choice(DAILY_REMINDERS),
            "reminders":        reminders,
            "all_prayers":      PRAYERS,
        }
