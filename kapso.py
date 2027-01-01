"""
CampusIQ WhatsApp Bot Server (Flask + Kapso Sandbox)
ABV-IIITM Gwalior — BH2 Mess Menu + Timetable + Smart Hinglish Router
"""

import json
import os
import re
from collections import OrderedDict
from datetime import datetime, timedelta, timezone

import requests
from flask import Flask, jsonify, request

import menu
import timetable as tt
from google import genai

app = Flask(__name__)

# ---- Config (Environment Variables) ----
KAPSO_KEY = os.getenv("KAPSO_KEY", "").strip()
DEFAULT_PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID", "").strip()
PORT = int(os.getenv("PORT", 5000))
KAPSO_API_BASE = "https://api.kapso.ai/meta/whatsapp/v24.0"
USER_PREFS_FILE = "user_batches.json"
MAX_WA_LEN = 3800

IST = timezone(timedelta(hours=5, minutes=30))
DAYS = menu.DAYS
session = requests.Session()
_SEEN_MSG_IDS = OrderedDict()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
gemini_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

def ask_gemini(user_msg):
    if not gemini_client:
        return "AI abhi configure nahi hai."
    prompt = (
        "Tum ABV-IIITM Gwalior ke BH2 hostel ke helpful WhatsApp assistant ho. "
        "Short, friendly aur Hinglish me jawab do.\n"
        f"User: {user_msg}"
    )
    try:
        response = gemini_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        print("Gemini Error:", e)
        return "Sorry, abhi jawab dene me dikkat aa rahi hai. Thodi der baad try karein."


def _load_user_batches():
    if os.path.exists(USER_PREFS_FILE):
        try:
            with open(USER_PREFS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except Exception:
            return {}
    return {}


def _save_user_batches():
    try:
        with open(USER_PREFS_FILE, "w", encoding="utf-8") as f:
            json.dump(USER_BATCHES, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


USER_BATCHES = _load_user_batches()

# ---- Hinglish / SMS Shortcuts ----
SMS_NORMALIZE = {
    "aj": "aaj", "kl": "kal", "prso": "parso",
    "h": "hai", "hn": "hai", "k": "kya", "kb": "kab",
    "m": "me", "mn": "me", "nhi": "nahi",
    "rha": "raha", "rhi": "rahi", "rhe": "rahe",
    "kr": "kar", "skta": "sakta", "skte": "sakte",
    "btao": "batao", "bta": "bata", "dkhao": "dikhao",
    "konsi": "kaunsi", "kiski": "kisko",
    "bf": "breakfast", "bkfst": "breakfast", "mrng": "morning",
    "lnch": "lunch", "snx": "snacks", "snak": "snacks", "evng": "evening",
    "dnr": "dinner", "dinr": "dinner",
    "lec": "class", "cls": "class", "clss": "class",
    "chhutti": "chutti", "plz": "", "pls": "", "yr": "",
}

GREETING_WORDS = r"(?:hi+|hello|hlo|hey+|yo|oi|bhai|bro|namaste|help|start|commands|menu options|\?)"

DAY_ALIASES = {
    "Monday": ["monday", "mon", "monda", "somwar", "somvaar", "som"],
    "Tuesday": ["tuesday", "tue", "tues", "tuesdy", "mangalwar", "mangalvaar", "mangal"],
    "Wednesday": ["wednesday", "wed", "wednsday", "budhwar", "budhvaar", "budh"],
    "Thursday": ["thursday", "thu", "thur", "thurs", "guruwar", "guruvaar", "veerwar", "brihaspativar"],
    "Friday": ["friday", "fri", "frid", "shukrawar", "shukravaar", "shukra"],
    "Saturday": ["saturday", "sat", "shaniwar", "shanivaar", "shani"],
    "Sunday": ["sunday", "sun", "sund", "ravivar", "ravivaar", "itwar", "itvaar"],
}

MEAL_ALIASES = {
    "breakfast": ["breakfast", "nashta", "nasta", "nashte", "subah", "morning"],
    "lunch": ["lunch", "dopahar", "doopar", "afternoon"],
    "snacks": ["snacks", "snack", "snax", "shaam", "sham", "evening"],
    "dinner": ["dinner", "raat", "rat", "night"],
}


def now_ist():
    return datetime.now(IST)


def expand_sms(text):
    tokens = re.findall(r"[a-zA-Z0-9-]+|\?", text)
    out = []
    for t in tokens:
        repl = SMS_NORMALIZE.get(t.lower(), t)
        if repl:
            out.append(repl)
    return " ".join(out)


def parse_day(low):
    now = now_ist()
    if re.search(r"\b(parso|day after tomorrow)\b", low):
        return DAYS[(now.weekday() + 2) % 7], True
    if re.search(r"\b(kal|tomorrow)\b", low):
        return DAYS[(now.weekday() + 1) % 7], True
    if re.search(r"\b(aaj|today)\b", low):
        return DAYS[now.weekday()], True
    for day, aliases in DAY_ALIASES.items():
        for a in aliases:
            if re.search(rf"\b{re.escape(a)}\b", low):
                return day, True
    return DAYS[now.weekday()], False


def parse_meal(low):
    for meal_k, aliases in MEAL_ALIASES.items():
        for a in aliases:
            if re.search(rf"\b{re.escape(a)}\b", low):
                return meal_k
    return None


def help_text():
    samples = tt.get_sample_batches(2)
    ex_b = samples[0] if samples else "IMT - II"
    return (
        "👋 *CampusIQ — ABV-IIITM Gwalior*\n"
        "Simple English ya Hinglish me kuch bhi pooch lo:\n\n"
        "🍽️ *BH2 Mess*\n"
        "• `aaj` / `kal` / `abhi` / `next`\n"
        "• `lunch` / `dinner` / `nashta` / `snacks`\n"
        "• `paneer` / `chole bhature` / `meetha` / `egg`\n"
        "• `timing` (mess timings)\n\n"
        "📅 *Timetable*\n"
        f"• `{ex_b}` (1 baar bhejo, bot save kar lega!)\n"
        "• `class` / `next class` / `kal class`\n"
        "• `RKL` / `Rahul Kala` / `DL` / `204`\n"
        "• `reset batch` (batch change karne ke liye)\n\n"
        "📖 *Library:* `lrc`"
    )


def get_reply(user_text, sender="default"):
    raw = (user_text or "").strip()
    if not raw:
        return help_text()

    text = expand_sms(raw)
    low = text.lower()
    now = now_ist()
    day_name, has_day = parse_day(low)
    meal = parse_meal(low)
    saved_batch = USER_BATCHES.get(sender)

    is_now = bool(re.search(r"\b(abhi|now|currently|chal raha|chal rahi)\b", low))
    is_next = bool(re.search(r"\b(next|agla|agli|baad)\b", low))
    has_tt_word = bool(re.search(r"\b(class|classes|timetable|tt|schedule|lecture|lab|tut|tutorial|period|chutti|holiday|free)\b", low))
    has_mess_word = bool(re.search(r"\b(mess|bh2|khana|food|menu|meal|meals|kha)\b", low))
    has_timing_word = bool(re.search(r"\b(timing|timings|time|hours|baje|khulta|khula|khuli|band|tak)\b", low))

    # 1. Greeting / help ("hi", "hlo bhai", "yo", "?", "kya kar sakta hai")
    if re.fullmatch(rf"{GREETING_WORDS}(?:[\s!.?]+{GREETING_WORDS})*[\s!.?]*", low):
        return help_text()
    if re.search(r"\b(kya kar sakta|what can you do|how to use|features)\b", low):
        return help_text()

    # 2. Reset or explicitly set saved batch
    if re.search(r"\b(reset|clear|forget|hatao)\s+batch\b", low):
        USER_BATCHES.pop(sender, None)
        _save_user_batches()
        return "✅ Saved batch hata diya. Naya batch bhej do (jaise `IMT-2`)."

    batch_in_msg = tt.detect_batch(raw) or tt.detect_batch(text)
    if re.search(r"\b(mera batch|my batch|set batch|change batch|i am from|i am in)\b", low) and batch_in_msg:
        USER_BATCHES[sender] = batch_in_msg
        _save_user_batches()
        return (
            f"✅ Batch save ho gaya: *{batch_in_msg}*\n"
            f"Ab seedha `class`, `next class`, `kal` ya `aaj` likh dena!\n\n"
            + tt.format_batch_day(batch_in_msg, day_name)
        )

    # 3. LRC / Library
    if re.search(r"\b(lrc|library|reading room|kitab|books)\b", low):
        return "📖 *LRC Timings:*\nAbhi exact LRC timings confirm/update nahi hue hain. Update milte hi yahan add ho jayenge."

    # 4. Mess timings shortcut ("timing", "mess timing", "lunch kab tak", "breakfast kitne baje")
    if has_timing_word and not has_tt_word and not batch_in_msg:
        if meal or has_mess_word or re.fullmatch(r"(timing|timings|time|mess time|kitne baje|kab khulta hai|kab band hota hai)", low):
            return menu.format_timings(meal)

    # 5. "abhi class" / "next class"
    if (is_now or is_next) and has_tt_word and not has_mess_word:
        target = batch_in_msg or saved_batch
        if target:
            return tt.format_current_or_next_class(target, now)
        samples = ", ".join(tt.get_sample_batches(3))
        return f"📅 Next class dekhne ke liye ek baar apna batch bhej do (jaise `{samples}`)."

    # 6. Room lookup ("204", "LT-II-204", "gen lab", "203 abhi khali hai kya")
    room = tt.detect_room(raw) or tt.detect_room(text)
    if room and not meal:
        if is_now or re.search(r"\b(khali|empty|free|occupied|busy)\b", low):
            return tt.format_room(room, check_now_dt=now)
        return tt.format_room(room, day_filter=day_name if has_day else None)

    # 7. Faculty lookup ("rkl", "rahul kala", "kala sir", "rkl aaj")
    fac = tt.detect_faculty(raw) or tt.detect_faculty(text)
    if fac and not batch_in_msg and not meal:
        return tt.format_faculty(fac, day_filter=day_name if has_day else None)

    # 8. Explicit batch in message ("imt2", "imt 6 mon", "imt2 next class", "imt2 mat")
    if batch_in_msg:
        note = ""
        if not saved_batch:
            USER_BATCHES[sender] = batch_in_msg
            _save_user_batches()
            note = "\n\n_(Save kar liya! Ab seedha `class` ya `next class` bhi likh sakte ho.)_"

        subj_in_b = tt.detect_subject(raw)
        if is_now or is_next:
            return tt.format_current_or_next_class(batch_in_msg, now) + note
        if subj_in_b:
            return tt.format_subject(subj_in_b, batch_filter=batch_in_msg) + note
        return tt.format_batch_day(batch_in_msg, day_name) + note

    # 9. Subject lookup ("dl", "dl kab hai", "deep learning", "mat kiski hai")
    subj = tt.detect_subject(raw)
    if subj and not meal:
        use_saved = saved_batch if re.search(r"\b(mera|meri|my|hamaari|hamari)\b", low) else None
        return tt.format_subject(subj, batch_filter=use_saved)

    # 10. Bare "abhi" / "next" / "abhi kya hai" -> current/next meal (+ saved batch class hint)
    if (is_now or is_next) and not meal:
        d, m, status = menu.get_current_or_next_meal(now)
        reply = menu.format_meal(d, m, status_label=status)
        if saved_batch and not has_mess_word:
            reply += "\n\n" + tt.format_current_or_next_class(saved_batch, now)
        return reply

    # 11. Category & dish search ("meetha", "egg", "paneer", "chole bhature", "panner")
    if not has_tt_word:
        if not (meal and has_day):
            cat_reply = menu.search_category(raw)
            if cat_reply:
                if not (re.search(r"\b(chai|tea|coffee)\b", low) and meal):
                    return cat_reply

        dish_reply = menu.search_dish(text)
        if dish_reply:
            return dish_reply

    # 12. Specific mess meal ("lunch", "kal dinner", "nashta", "sunday breakfast")
    if meal:
        return menu.format_meal(day_name, meal)

    # 13. General timetable intent ("tt", "class", "aaj class", "kal class", "chutti")
    if has_tt_word:
        if saved_batch:
            return tt.format_batch_day(saved_batch, day_name)
        samples = ", ".join(tt.get_sample_batches(3))
        return f"📅 Apna batch ek baar bhej do (jaise `{samples}`). Uske baad sirf `class` likhne se bhi chalega!"

    # 14. Bare "mess" / "menu" / "khana"
    if has_mess_word:
        if has_day:
            return menu.format_day_menu(day_name)
        d, m, status = menu.get_current_or_next_meal(now)
        return menu.format_meal(d, m, status_label=status) + "\n\n" + menu.format_day_menu(day_name, compact=True)

    # 15. Bare day word ("aaj", "kal", "parso", "monday", "sunday")
    if has_day:
        parts = [menu.format_day_menu(day_name, compact=bool(saved_batch))]
        if saved_batch:
            parts.append(tt.format_batch_day(saved_batch, day_name, compact=True))
        return "\n\n".join(parts)

    # 16. Food item not found in BH2 menu
    if re.search(r"\b(kab|milega|milegi|banega|banegi|kya hai|menu)\b", low) and not has_tt_word:
        return "Yeh item abhi BH2 weekly mess menu me nahi mila 😅\nSpelling check karo ya `aaj` / `menu` likh ke poora menu dekh lo."

    return ask_gemini(raw)


# ---- Kapso Webhook Parser & Sender ----
def _is_duplicate(msg_id):
    if not msg_id:
        return False
    if msg_id in _SEEN_MSG_IDS:
        return True
    _SEEN_MSG_IDS[msg_id] = True
    while len(_SEEN_MSG_IDS) > 500:
        _SEEN_MSG_IDS.popitem(last=False)
    return False


def extract_webhook_data(data):
    if not isinstance(data, dict):
        return "", "", "", "", "", False

    entry_val = {}
    entries = data.get("entry")
    if isinstance(entries, list) and entries and isinstance(entries[0], dict):
        changes = entries[0].get("changes")
        if isinstance(changes, list) and changes and isinstance(changes[0], dict):
            entry_val = changes[0].get("value") or {}

    metadata = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
    conv = data.get("conversation") if isinstance(data.get("conversation"), dict) else {}
    conv_wa = conv.get("whatsapp") if isinstance(conv.get("whatsapp"), dict) else {}
    entry_meta = entry_val.get("metadata") if isinstance(entry_val.get("metadata"), dict) else {}

    number_id = (
        data.get("phone_number_id")
        or metadata.get("phone_number_id")
        or conv.get("phone_number_id")
        or conv_wa.get("phone_number_id")
        or entry_meta.get("phone_number_id")
        or DEFAULT_PHONE_NUMBER_ID
        or ""
    )

    msg = data.get("message")
    if not isinstance(msg, dict):
        msgs = data.get("messages") or entry_val.get("messages")
        msg = msgs[0] if isinstance(msgs, list) and msgs and isinstance(msgs[0], dict) else {}

    from_me = bool(msg.get("from_me") or data.get("direction") == "outbound")
    msg_id = str(msg.get("id") or data.get("message_id") or "").strip()
    sender = str(msg.get("from") or conv.get("phone_number") or data.get("from") or "").strip()
    msg_type = str(msg.get("type") or "text").strip()

    text_body = ""
    if isinstance(msg.get("text"), dict):
        text_body = msg["text"].get("body", "")
    elif isinstance(msg.get("text"), str):
        text_body = msg["text"]
    elif isinstance(msg.get("body"), str):
        text_body = msg["body"]
    elif msg_type == "interactive" and isinstance(msg.get("interactive"), dict):
        inter = msg["interactive"]
        reply_obj = inter.get("button_reply") or inter.get("list_reply") or {}
        text_body = reply_obj.get("title") or reply_obj.get("id") or ""
        msg_type = "text"

    return str(number_id).strip(), sender, str(text_body).strip(), msg_type, msg_id, from_me


def _split_message(text, limit=MAX_WA_LEN):
    if len(text) <= limit:
        return [text]
    chunks, buf = [], ""
    for line in text.splitlines(keepends=True):
        if len(buf) + len(line) > limit and buf:
            chunks.append(buf.rstrip())
            buf = line
        else:
            buf += line
    if buf:
        chunks.append(buf.rstrip())
    return chunks


def send_whatsapp(number_id, to_number, reply_text):
    if not KAPSO_KEY:
        print("ERROR: KAPSO_KEY env variable missing!")
        return False
    if not number_id:
        print("ERROR: phone_number_id missing!")
        return False

    url = f"{KAPSO_API_BASE}/{number_id}/messages"
    headers = {"X-API-Key": KAPSO_KEY, "Content-Type": "application/json"}
    all_ok = True
    for part in _split_message(reply_text):
        payload = {
            "messaging_product": "whatsapp",
            "to": to_number,
            "type": "text",
            "text": {"body": part},
        }
        try:
            resp = session.post(url, headers=headers, json=payload, timeout=15)
            if not resp.ok:
                print(f"Send failed [{resp.status_code}]: {resp.text}")
                all_ok = False
        except requests.RequestException as exc:
            print(f"Network error: {exc}")
            all_ok = False
    return all_ok


@app.route("/whatsapp", methods=["POST"])
def whatsapp():
    event = request.headers.get("X-Webhook-Event", "")
    if event and event != "whatsapp.message.received":
        return jsonify({"ok": True, "ignored": event}), 200

    data = request.get_json(silent=True) or {}
    number_id, sender, text_body, msg_type, msg_id, from_me = extract_webhook_data(data)

    if from_me or not sender:
        return jsonify({"ok": True, "ignored": "self/no sender"}), 200
    if _is_duplicate(msg_id):
        return jsonify({"ok": True, "ignored": "duplicate"}), 200
    if not number_id:
        print("DEBUG incoming JSON (number_id nahi mila):", data)
        return jsonify({"ok": False, "error": "missing phone_number_id"}), 200

    if msg_type != "text" or not text_body:
        reply = "Abhi main sirf text messages padh sakta hoon (PDF/circular summary jaldi aa raha hai!)."
    else:
        reply = get_reply(text_body, sender=sender)

    sent = send_whatsapp(number_id, sender, reply)
    return jsonify({"ok": sent}), 200


@app.route("/test", methods=["GET"])
def test_route():
    """Browser se instant test: http://localhost:5000/test?q=aj+kya+h"""
    q = request.args.get("q", "hi")
    user = request.args.get("user", "demo")
    return get_reply(q, sender=user), 200, {"Content-Type": "text/plain; charset=utf-8"}


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "CampusIQ running",
        "batches_loaded": len(tt.TIMETABLE),
        "subjects_loaded": len(tt.SUBJECTS),
        "faculty_loaded": len(tt.FACULTY),
        "menu_days_loaded": len(menu.MENU),
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=True)
