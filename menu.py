"""
BH2 Mess Menu & Smart Search — CampusIQ (ABV-IIITM Gwalior)
Source: MESS MENU - BH2 ABV-IIITM (Weekly Hostel Mess Menu & Guidelines)
"""

import difflib
import re

# Timings: (display_text, start_minutes_from_midnight, end_minutes_from_midnight)
MESS_TIMINGS_DATA = {
    "breakfast": ("8:15 AM – 10:00 AM", 8 * 60 + 15, 10 * 60),
    "lunch": ("12:30 PM – 2:00 PM", 12 * 60 + 30, 14 * 60),
    "snacks": ("5:30 PM – 6:30 PM", 17 * 60 + 30, 18 * 60 + 30),
    "dinner": ("7:30 PM – 9:00 PM", 19 * 60 + 30, 21 * 60),
}

MESS_TIMINGS = {k: v[0] for k, v in MESS_TIMINGS_DATA.items()}
MEAL_ORDER = ["breakfast", "lunch", "snacks", "dinner"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# === COMPLETE BH2 MESS MENU (Mon - Sun) ===
MENU = {
    "Monday": {
        "Breakfast": "Poha, Namkeen, Jalebi, Omelette",
        "Lunch": "Mix Veg Dry, Moong Daal, Fryums",
        "Snacks": "Fry Idli, Tea",
        "Dinner": "Aloo Paratha, Curd, Veg Biryani, Tomato Chutney",
    },
    "Tuesday": {
        "Breakfast": "Paneer Bhurji, Paratha, Namkeen Daliya",
        "Lunch": "Bedai, Chole, Rice, Kaddu, Chaas, Papad",
        "Snacks": "Stuffed Sandwich (1Pc), Tea",
        "Dinner": "Arhar Dal, Seasonal Veg, Rice, Ice Cream",
    },
    "Wednesday": {
        "Breakfast": "Mendu Vada/Idli, Coconut Chutney, Sambar, Boiled Egg",
        "Lunch": "Kofta, Chana Daal, Fryums, Curd",
        "Snacks": "Noodles, Rooh Afza",
        "Dinner": "Butter Paneer Masala, Black Masoor, Rice",
    },
    "Thursday": {
        "Breakfast": "Uttapam, Sambhar, Nariyal Chutney",
        "Lunch": "Aloo Matar, Veg Raita, Mix Dal, Papad",
        "Snacks": "Samosa (1Pc), Tea",
        "Dinner": "Mix Veg, Dal Tadka, Jeera Rice, Boondi Ladoo",
    },
    "Friday": {
        "Breakfast": "Aloo Sabji, Egg Bhurji, Paratha, Sprouts",
        "Lunch": "Rajma Masala, Gobi Matar, Curd, Fryums",
        "Snacks": "Pav Bhaji (2Pc), Coffee",
        "Dinner": "Egg Masala, Kabuli Chana, Gulab Jamun",
    },
    "Saturday": {
        "Breakfast": "Dosa, Sambar, Coconut Chutney, Boiled Egg",
        "Lunch": "Kadi Pakoda, Aloo Chana, Papad",
        "Snacks": "Dhokla (2Pc), Tea",
        "Dinner": "Paneer Do Pyaaza, Arhar Dal / Sambhar, Gajar Halwa / Moong Dal Halwa",
    },
    "Sunday": {
        "Breakfast": "Moong Daal Chilla (3 Pieces), Coconut Chutney/Green Chutney, Sprouts, Boiled Egg, Ketchup",
        "Lunch": "Chhole Bhature, Aloo Jeera, Boondi Raita, Fryums",
        "Snacks": "Manchurian (4Pc), Nimbu Pani",
        "Dinner": "Aloo Soyabean / Masala Bhindi, Daal Fry, Jeera Rice",
    },
}

MESS_NOTES = [
    "Roti along with ghee/butter (Amul), Rice, and Salad will be given each day for Lunch and Dinner.",
    "In Salad, any two from Tamatar / Kheera / Pyaz / Chukandar / Gazar / Muli will be given.",
    "In Breakfast, daily tea/coffee, milk, cornflakes, butter (Amul), jam, and one seasonal fruit will be served.",
    "Tomato Ketchup and/or Chutney will be served along with Samosa, Paratha, Pakoda, etc.",
    "No student will take plates outside mess. They can take their own or with permission from mess manager.",
    "Sick Diet, Fasting food are available on demand with valid reasons.",
]

# Broad categories ("meetha kab hai", "anda", "south indian", "chai")
CATEGORY_KEYWORDS = {
    "sweet": {
        "triggers": ["sweet", "sweets", "meetha", "mithai", "dessert", "desserts"],
        "items": ["jalebi", "ice cream", "laddu", "gulab jamun", "halwa", "kheer", "rasgulla", "barfi", "custard"],
        "label": "Meetha / Sweets",
    },
    "egg": {
        "triggers": ["egg", "eggs", "anda", "ande", "nonveg", "non veg", "non-veg"],
        "items": ["egg", "eggs", "omelette"],
        "label": "Egg / Non-Veg",
    },
    "south": {
        "triggers": ["south", "south indian", "southindian"],
        "items": ["dosa", "idli", "vada", "uttapam", "sambar"],
        "label": "South Indian",
    },
    "drink": {
        "triggers": ["chai", "tea", "coffee", "drink", "drinks", "juice", "nimbu", "rooh afza", "roohafza"],
        "items": ["tea", "coffee", "nimbu pani", "rooh afza", "chaas", "lassi", "juice", "milk"],
        "label": "Chai / Coffee / Drinks",
    },
}

SPELL_MAP = {
    "chhole": "chole",
    "chhola": "chole",
    "chholay": "chole",
    "sambhar": "sambar",
    "kadhi": "kadi",
    "sabzi": "sabji",
    "parantha": "paratha",
    "parota": "paratha",
    "pratha": "paratha",
    "wada": "vada",
    "daal": "dal",
    "bhatura": "bhature",
    "mendu": "medu",
    "pyaaza": "pyaza",
    "pyaja": "pyaza",
    "aalu": "aloo",
    "alu": "aloo",
    "gobi": "gobhi",
    "ladoo": "laddu",
    "laddoo": "laddu",
    "chilla": "chila",
    "cheela": "chila",
    "panir": "paneer",
    "panner": "paneer",
    "omlet": "omelette",
    "omlette": "omelette",
    "dossa": "dosa",
    "idly": "idli",
    "sandwitch": "sandwich",
    "sanwich": "sandwich",
    "samosaa": "samosa",
    "biriyani": "biryani",
    "manchurain": "manchurian",
    "pohaa": "poha",
    "raitha": "raita",
    "utapam": "uttapam",
    "uttappam": "uttapam",
    "chutni": "chutney",
    "nariyal": "coconut",
    "pakora": "pakoda",
    "rajmaa": "rajma",
    "gazar": "gajar",
    "roohafza": "rooh afza",
    "ruafza": "rooh afza",
    "bedmi": "bedai",
    "dalia": "daliya",
    "chas": "chaas",
    "chach": "chaas",
    "soya": "soyabean",
    "pavbhaji": "pav bhaji",
}

DISH_STOP_WORDS = {
    "aaj", "kal", "parso", "today", "tomorrow", "yesterday", "abhi", "next",
    "mess", "menu", "khana", "food", "meal", "meals", "bh2", "kya", "hai", "hain",
    "kab", "milega", "milegi", "milta", "banega", "banegi", "banta", "mil", "raha",
    "rahi", "rahe", "me", "mein", "ka", "ki", "ke", "ko", "se", "for", "the", "in",
    "on", "at", "of", "and", "or", "with", "is", "are", "was", "what", "when",
    "which", "who", "dry", "mix", "plain", "pieces", "pcs", "pc", "day", "time", "timing",
    "timings", "batao", "bata", "dikhao", "show", "tell", "please", "ya", "aur",
    "chahiye", "pata", "mera", "meri", "hoti", "hota", "hote", "hua", "koi",
    "bhai", "yaar", "bro", "sir", "wala", "wali", "wale", "baje", "tak", "kitne",
    "nahi", "kar", "sakta", "sakte", "kha", "khane", "peene", "green", "seasonal",
    "breakfast", "nashta", "nasta", "nashte", "subah", "morning", "bf",
    "lunch", "dopahar", "doopar", "afternoon",
    "snacks", "snack", "snax", "shaam", "sham", "evening",
    "dinner", "raat", "rat", "night",
    "monday", "mon", "somwar", "somvaar", "tuesday", "tue", "tues", "mangalwar",
    "wednesday", "wed", "budhwar", "thursday", "thu", "thur", "thurs", "guruwar",
    "friday", "fri", "shukrawar", "saturday", "sat", "shaniwar", "sunday", "sun",
    "ravivar", "itwar", "itvaar",
}


def norm_text(text):
    words = re.findall(r"[a-z0-9]+", str(text or "").lower())
    return " ".join(SPELL_MAP.get(w, w) for w in words)


def _format_items(val):
    if isinstance(val, (list, tuple)):
        return ", ".join(str(x).strip() for x in val if str(x).strip())
    return str(val).strip()


# Pre-index MENU at import time for fast lookup
_NORMALIZED_MENU = {}
_DISH_VOCAB = set()

for _day_key, _meals in MENU.items():
    if not isinstance(_meals, dict):
        continue
    _entry = {}
    for _mk, _mv in _meals.items():
        _mkl = _mk.strip().lower()
        for _std_m in MEAL_ORDER:
            if _std_m in _mkl or (_std_m == "snacks" and "snack" in _mkl):
                _raw = _format_items(_mv)
                _norm = norm_text(_raw)
                _entry[_std_m] = (_raw, _norm)
                for _w in _norm.split():
                    if len(_w) >= 3:
                        _DISH_VOCAB.add(_w)
                break
    _NORMALIZED_MENU[_day_key.strip().lower()[:3]] = (_day_key.strip(), _entry)

_DISH_VOCAB_LIST = sorted(_DISH_VOCAB)


def get_day_label(day_name):
    entry = _NORMALIZED_MENU.get(day_name.strip().lower()[:3])
    return entry[0] if entry else day_name


def get_meal(day_name, meal_key):
    entry = _NORMALIZED_MENU.get(day_name.strip().lower()[:3])
    if not entry:
        return None
    pair = entry[1].get(meal_key.lower())
    return pair[0] if pair else None


def get_timing(meal_key):
    data = MESS_TIMINGS_DATA.get(meal_key.lower())
    return data[0] if data else ""


def get_current_or_next_meal(now_dt):
    """Returns (day_name, meal_key, status_label) for IST datetime."""
    mins = now_dt.hour * 60 + now_dt.minute
    day_idx = now_dt.weekday()
    today = DAYS[day_idx]

    for meal_key in MEAL_ORDER:
        _, start_m, end_m = MESS_TIMINGS_DATA[meal_key]
        if start_m <= mins <= end_m:
            return today, meal_key, "Abhi chal raha hai"
        if mins < start_m:
            return today, meal_key, "Next meal"

    return DAYS[(day_idx + 1) % 7], "breakfast", "Kal subah ka pehla meal"


def format_timings(meal_key=None):
    if meal_key and meal_key in MESS_TIMINGS_DATA:
        return f"🕒 *BH2 Mess {meal_key.title()} Timing:*\n{MESS_TIMINGS_DATA[meal_key][0]}"
    lines = ["🕒 *BH2 Mess Timings:*"]
    for m in MEAL_ORDER:
        lines.append(f"• *{m.title()}:* {MESS_TIMINGS_DATA[m][0]}")
    return "\n".join(lines)


def format_notes():
    lines = ["📌 *BH2 Mess Notes & Guidelines:*"]
    for i, note in enumerate(MESS_NOTES, start=1):
        lines.append(f"{i}. {note}")
    return "\n".join(lines)


def format_meal(day_name, meal_key, status_label=None):
    items = get_meal(day_name, meal_key)
    label = get_day_label(day_name)
    if not items:
        return f"Sorry, {label} {meal_key.title()} ka menu abhi available nahi hai."
    timing = get_timing(meal_key)
    head = (
        f"🍽️ *{status_label} — {label} {meal_key.title()}*"
        if status_label
        else f"🍽️ *BH2 Mess — {label} {meal_key.title()}*"
    )
    if timing:
        head += f" ({timing})"
    return f"{head}\n{items}"


def format_day_menu(day_name, compact=False):
    entry = _NORMALIZED_MENU.get(day_name.strip().lower()[:3])
    if not entry:
        return f"Sorry, {day_name} ka BH2 mess menu nahi mila."
    label, meals = entry
    lines = [f"🍽️ *BH2 Mess Menu — {label}*"]
    for m in MEAL_ORDER:
        pair = meals.get(m)
        if not pair:
            continue
        if compact:
            lines.append(f"• *{m.title()}:* {pair[0]}")
        else:
            timing = get_timing(m)
            t_txt = f" ({timing})" if timing else ""
            lines.append(f"\n*{m.title()}*{t_txt}:\n{pair[0]}")
    return "\n".join(lines)


def _match_tokens_in_menu(query_text):
    q_norm = norm_text(query_text)
    raw_tokens = [w for w in q_norm.split() if len(w) >= 3 and w not in DISH_STOP_WORDS]
    if not raw_tokens:
        return []

    valid = []
    for tok in raw_tokens:
        if any(vw == tok or vw.startswith(tok) for vw in _DISH_VOCAB_LIST):
            valid.append(tok)
            continue
        if len(tok) >= 4:
            close = difflib.get_close_matches(tok, _DISH_VOCAB_LIST, n=1, cutoff=0.80)
            if close:
                valid.append(close[0])
    return list(dict.fromkeys(valid))


def search_category(query_text):
    q_low = str(query_text or "").lower()
    for cat in CATEGORY_KEYWORDS.values():
        if any(re.search(rf"\b{re.escape(tr)}\b", q_low) for tr in cat["triggers"]):
            hits = []
            for day in DAYS:
                entry = _NORMALIZED_MENU.get(day.lower()[:3])
                if not entry:
                    continue
                label, meals = entry
                for m in MEAL_ORDER:
                    pair = meals.get(m)
                    if not pair:
                        continue
                    items_raw, items_norm = pair
                    if any(re.search(rf"\b{re.escape(it)}\b", items_norm) for it in cat["items"]):
                        hits.append(f"• *{label} ({m.title()}):* {items_raw}")
            if hits:
                return f"🍽️ *BH2 Mess me {cat['label']}:*\n" + "\n".join(hits)
    return None


def search_dish(query_text):
    valid_tokens = _match_tokens_in_menu(query_text)
    if not valid_tokens:
        return None

    phrase = " ".join(valid_tokens)
    hits_exact, hits_all = [], []

    for day in DAYS:
        entry = _NORMALIZED_MENU.get(day.lower()[:3])
        if not entry:
            continue
        label, meals = entry
        for m in MEAL_ORDER:
            pair = meals.get(m)
            if not pair:
                continue
            items_raw, items_norm = pair
            if len(valid_tokens) > 1 and re.search(rf"\b{re.escape(phrase)}\b", items_norm):
                hits_exact.append(f"• *{label} ({m.title()}):* {items_raw}")
            elif all(re.search(rf"\b{re.escape(t)}", items_norm) for t in valid_tokens):
                hits_all.append(f"• *{label} ({m.title()}):* {items_raw}")

    hits = hits_exact or hits_all
    if not hits:
        return None
    return f"🔍 *BH2 Mess me '{phrase.title()}':*\n" + "\n".join(hits)
