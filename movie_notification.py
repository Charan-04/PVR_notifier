import requests
import time
import os

# --- Config from Environment Variables ---
BOT_TOKEN = "7561800276:AAEI7pUKjTkSjP9kr54e16aw0UwxsoQ4Q2M" 
CHAT_ID = "-4984638774"
CHECK_INTERVAL = 300  # seconds

telegram_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

# --- Helper Functions ---
def send_telegram_message(text):
    """Send a Telegram message."""
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }
    res = requests.post(telegram_url, data=payload)
    if res.status_code == 200:
        print("📤 Telegram message sent successfully.")
    else:
        print(f"❌ Telegram error: {res.status_code} - {res.text}")


def fetch_movie_sessions():
    """Fetch movie session data from PVR API."""
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    url = "https://api3.pvrcinemas.com/api/v1/booking/content/csessions"
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "Origin": "https://www.pvrcinemas.com",
        "Authorization": "Bearer",
        "Appversion": "1.0",
        "Chain": "PVR",
        "City": "Bengaluru",
        "Country": "INDIA",
        "Platform": "WEBSITE"
    }
    payload = {
        "city": "Bengaluru",
        "cid": "507",
        "lat": "12.943494",
        "lng": "77.690897",
        "dated": time.strftime("%Y-%m-%d"),
        "qr": "NO",
        "cineType": "",
        "cineTypeQR": ""
    }

    try:
        response = requests.post(url, headers=headers, json=payload, verify=False)
        data = response.json()
        return data.get('output', {}).get('cinemaMovieSessions', [])
    except Exception as e:
        print(f"⚠️ Error fetching movie sessions: {e}")
        return []


def check_movie_and_notify():
    """Check movie availability and send Telegram notification."""
    MOVIE_NAME_KEYWORD = "they"  # Hardcoded keyword

    movie_sessions = fetch_movie_sessions()
    movie_found = False
    message_lines = []

    for session in movie_sessions:
        movie_info = session.get('movieRe', {})
        film_name = movie_info.get('n', '')

        if MOVIE_NAME_KEYWORD.lower() in film_name.lower():
            movie_found = True
            message_lines.append(f"🎬 Found movie: *{movie_info.get('filmName', film_name)}*")
            message_lines.append("Available shows:")

            experience_sessions = session.get('experienceSessions', [])
            for exp_session in experience_sessions:
                shows = exp_session.get('shows', [])
                for show in shows:
                    if show.get('statusTxt') == 'Available':
                        message_lines.append(
                            f"• Date: {show.get('showDate')}, "
                            f"Time: {show.get('showTime')}, "
                            f"Screen: {show.get('screenName')}, "
                            f"Seats: {show.get('availableSeats')}/{show.get('totalSeats')}"
                        )
            break

    if movie_found:
        send_telegram_message("\n".join(message_lines))

# --- Main Loop ---
if __name__ == "__main__":
    print("🎥 Movie Checker Bot Started")
    while True:
        try:
            print("🔄 Checking movie availability...")
            check_movie_and_notify()
            print(f"⏳ Waiting {CHECK_INTERVAL} seconds before next check...\n")
        except Exception as e:
            print(f"⚠️ Error: {e}")
        time.sleep(CHECK_INTERVAL)
