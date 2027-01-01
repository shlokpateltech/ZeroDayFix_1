import os
import re
from datetime import datetime, timedelta, timezone

import requests
from flask import Flask, request

app = Flask(__name__)
KEY = os.environ["KAPSO_KEY"]
session = requests.Session()
IST = timezone(timedelta(hours=5, minutes=30))

# User ka saved batch (in-memory; server restart par reset hoga)
USER_BATCH = {}

# ==========================================
# 1. MESS MENU (BH2 ABV-IIITM - 18/9/26)
# ==========================================
MENU = {
    "monday": """*MONDAY*

*Breakfast (8:15 AM - 10:00 AM)*
Poha, Namkeen, Jalebi, Omlette

*Lunch (12:30 PM - 2:00 PM)*
Mixveg Dry, Moong Daal, Fryums

*Evening Snacks (5:30 PM - 6:30 PM)*
Fry Idli, Tea

*Dinner (7:30 PM - 9:00 PM)*
Aloo Paratha, Curd, Veg Biryani, Tomato Chutney""",

    "tuesday": """*TUESDAY*

*Breakfast (8:15 AM - 10:00 AM)*
Paneer Bhurji, Paratha, Namkeen Daliya

*Lunch (12:30 PM - 2:00 PM)*
Bedai, Chole, Rice, Kaddu, Chaas, Papad

*Evening Snacks (5:30 PM - 6:30 PM)*
Stuffed Sandwich (1Pc), Tea

*Dinner (7:30 PM - 9:00 PM)*
Arhar Dal, Seasonal Veg, Rice, Ice Cream""",

    "wednesday": """*WEDNESDAY*

*Breakfast (8:15 AM - 10:00 AM)*
Mendu Vada/Idli, Coconut Chutney, Sambar, Boiled Egg

*Lunch (12:30 PM - 2:00 PM)*
Kofta, Chana Daal, Fryums, Curd

*Evening Snacks (5:30 PM - 6:30 PM)*
Noodles, Rooh Afza

*Dinner (7:30 PM - 9:00 PM)*
Butter Paneer Masala, Black Masoor, Rice""",

    "thursday": """*THURSDAY*

*Breakfast (8:15 AM - 10:00 AM)*
Uttapam, Sambhar, Nariyal Chutney

*Lunch (12:30 PM - 2:00 PM)*
Aloo Matar, Veg Raita, Mix Dal, Papad

*Evening Snacks (5:30 PM - 6:30 PM)*
Samosa (1Pc), Tea

*Dinner (7:30 PM - 9:00 PM)*
Mix Veg, Dal Tadka, Jeera Rice, Boondi Ladoo""",

    "friday": """*FRIDAY*

*Breakfast (8:15 AM - 10:00 AM)*
Aloo Sabji, Egg Bhurji, Paratha, Sprouts

*Lunch (12:30 PM - 2:00 PM)*
Rajma Masala, Gobi Matar, Curd, Fryums

*Evening Snacks (5:30 PM - 6:30 PM)*
Pav Bhaji (2Pc), Coffee

*Dinner (7:30 PM - 9:00 PM)*
Egg Masala, Kabuli Chana, Gulab Jamun""",

    "saturday": """*SATURDAY*

*Breakfast (8:15 AM - 10:00 AM)*
Dosa, Sambar, Coconut Chutney, Boiled Egg

*Lunch (12:30 PM - 2:00 PM)*
Kadi Pakoda, Aloo Chana, Papad

*Evening Snacks (5:30 PM - 6:30 PM)*
Dhokla (2Pc), Tea

*Dinner (7:30 PM - 9:00 PM)*
Paneer Do Pyaaza, Arhar Dal / Sambhar, Gajar Halwa / Moong Dal Halwa""",

    "sunday": """*SUNDAY*

*Breakfast (8:15 AM - 10:00 AM)*
Moong Daal Chilla (3 Pieces), Coconut Chutney / Green Chutney, Sprouts, Boiled Egg, Ketchup

*Lunch (12:30 PM - 2:00 PM)*
Chhole Bhature, Aloo Jeera, Boondi Raita, Fryums

*Evening Snacks (5:30 PM - 6:30 PM)*
Manchurian (4Pc), Nimbu Pani

*Dinner (7:30 PM - 9:00 PM)*
Aloo Soyabean / Masala Bhindi, Daal Fry, Jeera Rice"""
}

MESS_TIMINGS = """*BH2 Mess Timings:*
• *Breakfast:* 8:15 AM – 10:00 AM
• *Lunch:* 12:30 PM – 2:00 PM
• *Evening Snacks:* 5:30 PM – 6:30 PM
• *Dinner:* 7:30 PM – 9:00 PM"""

MESS_NOTES = """*Mess Notes & Guidelines:*
1. Roti with ghee/butter (Amul), Rice & Salad daily for Lunch & Dinner.
2. Salad: any 2 from Tamatar, Kheera, Pyaz, Chukandar, Gazar, Muli.
3. Breakfast daily: tea/coffee, milk, cornflakes, butter (Amul), jam & 1 seasonal fruit.
4. Tomato ketchup/chutney served with Samosa, Paratha, Pakoda etc.
5. No plates allowed outside mess without permission.
6. Sick diet / fasting food available on demand with valid reason."""

DAILY_DISHES = {
    "roti": "Roti (with ghee/Amul butter) roz *Lunch & Dinner* mein milti hai.",
    "chapati": "Roti (with ghee/Amul butter) roz *Lunch & Dinner* mein milti hai.",
    "salad": "Salad (any 2: Tamatar, Kheera, Pyaz, Chukandar, Gazar, Muli) roz *Lunch & Dinner* mein milta hai.",
    "rice": "Rice roz *Lunch & Dinner* mein milta hai (special: Mon Veg Biryani, Thu/Sun Jeera Rice).",
    "chawal": "Rice (chawal) roz *Lunch & Dinner* mein milta hai (special: Mon Veg Biryani, Thu/Sun Jeera Rice).",
    "milk": "Milk roz *Breakfast* mein milta hai.",
    "doodh": "Milk (doodh) roz *Breakfast* mein milta hai.",
    "dudh": "Milk (doodh) roz *Breakfast* mein milta hai.",
    "cornflakes": "Cornflakes roz *Breakfast* mein milte hain.",
    "jam": "Jam roz *Breakfast* mein milta hai.",
    "butter": "Amul Butter roz *Breakfast* (aur Roti par Lunch/Dinner) mein milta hai.",
    "fruit": "1 seasonal fruit roz *Breakfast* mein milta hai.",
    "kela": "1 seasonal fruit roz *Breakfast* mein milta hai.",
    "banana": "1 seasonal fruit roz *Breakfast* mein milta hai.",
}

# Dish query aliases -> search strings inside MENU (lowercase)
DISH_TERMS = {
    "paneer": ["paneer"],
    "poha": ["poha"],
    "namkeen": ["namkeen"],
    "jalebi": ["jalebi"],
    "omlette": ["omlette", "omelette"],
    "omelette": ["omlette", "omelette"],
    "omlet": ["omlette", "omelette"],
    "amlet": ["omlette", "omelette"],
    "egg": ["egg", "omlette"],
    "eggs": ["egg", "omlette"],
    "anda": ["egg", "omlette"],
    "ande": ["egg", "omlette"],
    "bhurji": ["bhurji"],
    "mixveg": ["mixveg", "mix veg"],
    "moong": ["moong"],
    "dal": ["dal", "daal"],
    "daal": ["dal", "daal"],
    "fryums": ["fryums"],
    "idli": ["idli"],
    "tea": ["tea"],
    "chai": ["tea"],
    "coffee": ["coffee"],
    "paratha": ["paratha"],
    "parantha": ["paratha"],
    "curd": ["curd"],
    "dahi": ["curd"],
    "biryani": ["biryani"],
    "chutney": ["chutney"],
    "chatni": ["chutney"],
    "daliya": ["daliya"],
    "dalia": ["daliya"],
    "bedai": ["bedai"],
    "bedmi": ["bedai"],
    "chole": ["chole", "chhole"],
    "chhole": ["chole", "chhole"],
    "kaddu": ["kaddu"],
    "chaas": ["chaas"],
    "chaach": ["chaas"],
    "buttermilk": ["chaas"],
    "papad": ["papad"],
    "sandwich": ["sandwich"],
    "arhar": ["arhar"],
    "icecream": ["ice cream"],
    "ice": ["ice cream"],
    "vada": ["vada"],
    "mendu": ["vada"],
    "medu": ["vada"],
    "sambar": ["sambar", "sambhar"],
    "sambhar": ["sambar", "sambhar"],
    "coconut": ["coconut", "nariyal"],
    "nariyal": ["coconut", "nariyal"],
    "kofta": ["kofta"],
    "chana": ["chana"],
    "channa": ["chana"],
    "noodles": ["noodles"],
    "chowmein": ["noodles"],
    "maggi": ["noodles"],
    "roohafza": ["rooh afza"],
    "rooh": ["rooh afza"],
    "masoor": ["masoor"],
    "uttapam": ["uttapam"],
    "utappam": ["uttapam"],
    "matar": ["matar"],
    "mutter": ["matar"],
    "raita": ["raita"],
    "rayta": ["raita"],
    "samosa": ["samosa"],
    "tadka": ["tadka"],
    "jeera": ["jeera"],
    "ladoo": ["ladoo"],
    "laddu": ["ladoo"],
    "boondi": ["boondi"],
    "sabji": ["sabji"],
    "sabzi": ["sabji"],
    "sprouts": ["sprouts"],
    "rajma": ["rajma"],
    "gobi": ["gobi"],
    "gobhi": ["gobi"],
    "pav": ["pav bhaji"],
    "bhaji": ["pav bhaji"],
    "kabuli": ["kabuli"],
    "gulab": ["gulab jamun"],
    "jamun": ["gulab jamun"],
    "dosa": ["dosa"],
    "kadi": ["kadi"],
    "kadhi": ["kadi"],
    "pakoda": ["pakoda"],
    "pakora": ["pakoda"],
    "dhokla": ["dhokla"],
    "halwa": ["halwa"],
    "gajar": ["gajar halwa"],
    "chilla": ["chilla"],
    "cheela": ["chilla"],
    "ketchup": ["ketchup"],
    "bhature": ["bhature"],
    "bhatura": ["bhature"],
    "manchurian": ["manchurian"],
    "nimbu": ["nimbu pani"],
    "shikanji": ["nimbu pani"],
    "soyabean": ["soyabean"],
    "soya": ["soyabean"],
    "bhindi": ["bhindi"],
    "aloo": ["aloo"],
    "sweet": ["jalebi", "ice cream", "boondi ladoo", "gulab jamun", "halwa"],
    "dessert": ["jalebi", "ice cream", "boondi ladoo", "gulab jamun", "halwa"],
    "mithai": ["jalebi", "ice cream", "boondi ladoo", "gulab jamun", "halwa"],
}

# ==========================================
# 2. TIMETABLE (Even Sem 2026-27, w.e.f Jan 1, 2027)
# ==========================================
BATCH_DISPLAY = {
    "imt-ii": "IMT-II",
    "bcs-ii": "BCS-II",
    "bee-ii": "BEE+IMG-II",
    "imt-iv": "IMT-IV",
    "imt-vi": "IMT-VI",
    "imt-viii": "IMT-VIII",
}

TIMETABLE = {
    "imt-ii": {
        "monday": [
            "09:00-09:55AM: DE (PKS2) - LT-II-203",
            "10:00-10:55AM: P&S (SP) - LT-II-203",
            "11:00-11:55AM: DS (VSR) - LT-II-203",
            "12:00-12:55PM: OOPS (ANJ) - LT-II-203",
            "02:00-03:55PM: HWS LAB B1 (PKS2) G-002 | OOPS LAB B2 (ANJ) GEN-LAB-II",
            "04:00-05:55PM: OOPS LAB B1 (ANJ) GEN-LAB-II | DE LAB B2 (MSP) C-213",
        ],
        "tuesday": [
            "09:00-09:55AM: MAT TR B1 (RKL) - LT-II-203",
            "10:00-10:55AM: P&S TR B1 (SP) - LT-II-203",
            "11:00-11:55AM: HWS (PKS2) - LT-II-203",
            "12:00-12:55PM: EES (TT) - LT-II-008",
            "02:00-03:55PM: HWS LAB B2 (PR) G-002 | DS LAB B1 (VSR) GEN-LAB-II",
            "04:00-05:55PM: DE LAB B1 (PKS2) C-213 | DS LAB B2 (VSR) GEN-LAB-II",
        ],
        "wednesday": [
            "09:00-09:55AM: OOPS (ANJ) - LT-II-203",
            "10:00-10:55AM: P&S (SP) - LT-II-203",
            "11:00-11:55AM: DS (VSR) - LT-II-203",
            "02:00-03:55PM: MAT LAB B1 (RKL) - GEN-LAB-II",
            "04:00-04:55PM: DE (PKS2) - LT-II-008",
        ],
        "thursday": [
            "09:00-09:55AM: P&S TR B2 (SP) - LT-II-203",
            "11:00-11:55AM: HWS (PKS2) - LT-II-203",
            "12:00-12:55PM: EES (TT) - LT-II-008",
            "02:00-03:55PM: MAT LAB B2 (RKL) - GEN-LAB-II",
            "04:00-04:55PM: MAT TR B2 (RKL) - LT-II-203",
        ],
        "friday": [
            "10:00-10:55AM: OOPS (ANJ) - LT-II-203",
            "11:00-11:55AM: P&S (SP) - LT-II-203",
            "12:00-12:55PM: DS (VSR) - LT-II-203",
            "02:00-02:55PM: DE (PKS2) - LT-II-008",
        ],
    },
    "bcs-ii": {
        "monday": [
            "09:00-09:55AM: P&S (ANS) - LT-II-008",
            "10:00-10:55AM: DE (PSW) - LT-II-008",
            "11:00-11:55AM: OOPS (DS) - LT-II-008",
            "12:00-12:55PM: DS (CTS) - LT-II-008",
            "02:00-03:55PM: DE LAB B1 (PSW) C-213 | OOPS LAB B2 (AK4) GEN-LAB-I",
            "04:00-05:55PM: DS LAB B2 (CTS) GEN-LAB-I | HWS LAB B1 (NY) G-002",
        ],
        "tuesday": [
            "09:00-09:55AM: MAT TR B1 (RAM) - LT-II-008",
            "10:00-10:55AM: P&S TR B1 (ANS) - LT-II-008",
            "11:00-11:55AM: HWS (NY) - LT-II-008",
            "12:00-12:55PM: EES (TT) - LT-II-008",
            "02:00-03:55PM: DE LAB B2 (PSP) C-213 | OOPS LAB B1 (DS) GEN-LAB-I",
            "04:00-05:55PM: DS LAB B1 (CTS) GEN-LAB-I | HWS LAB B2 (VP) G-002",
        ],
        "wednesday": [
            "09:00-09:55AM: DE (PSW) - LT-II-008",
            "10:00-10:55AM: OOPS (DS) - LT-II-008",
            "11:00-11:55AM: P&S (ANS) - LT-II-008",
            "12:00-12:55PM: DS (CTS) - LT-II-008",
            "02:00-03:55PM: MAT LAB B1 (RAM) - GEN-LAB-I",
        ],
        "thursday": [
            "09:00-09:55AM: MAT TR B2 (RAM) | P&S TR B2 (ANS) - LT-II-008",
            "11:00-11:55AM: HWS (NY) - LT-II-008",
            "12:00-12:55PM: EES (TT) - LT-II-008",
            "02:00-03:55PM: MAT LAB B2 (RAM) - GEN-LAB-I",
        ],
        "friday": [
            "09:00-09:55AM: DE (PSW) - LT-II-008",
            "10:00-10:55AM: P&S (ANS) - LT-II-008",
            "11:00-11:55AM: OOPS (DS) - LT-II-008",
            "12:00-12:55PM: DS (CTS) - LT-II-008",
        ],
    },
    "bee-ii": {
        "monday": [
            "09:00-10:55AM: MAT LAB B2 (VSB) - GEN-LAB-I",
            "11:00-11:55AM: HWS (AK5) - LT-II-005",
            "12:00-12:55PM: EES (TT) - LT-II-005",
            "02:00-02:55PM: P&S TR B1 (KK) - LT-II-005",
            "04:00-04:55PM: MAT TR B1 (VSB) - LT-II-005",
        ],
        "tuesday": [
            "09:00-09:55AM: P&S (KK) - LT-II-005",
            "11:00-11:55AM: DS (ANL) - LT-II-005",
            "12:00-12:55PM: OOPS (ANJ) - LT-II-005",
            "02:00-02:55PM: DE (SK) - LT-II-005",
        ],
        "wednesday": [
            "09:00-09:55AM: EES (TT) - LT-II-005",
            "10:00-10:55AM: HWS (AK5) - LT-II-005",
            "11:00-12:55PM: MAT LAB B1 (VSB) - GEN-LAB-I",
            "02:00-02:55PM: MAT TR B2 (VSB) - LT-II-005",
            "03:00-03:55PM: P&S TR B2 (KK) - LT-II-005",
            "04:00-05:55PM: DE LAB B1 (SK) C-213 | OOPS LAB B2 (NKD) GEN-LAB-I",
        ],
        "thursday": [
            "09:00-09:55AM: P&S (KK) - LT-II-005",
            "11:00-11:55AM: DS (ANL) - LT-II-005",
            "12:00-12:55PM: OOPS (ANJ) - LT-II-005",
            "02:00-02:55PM: DE (SK) - LT-II-005",
            "04:00-05:55PM: DS LAB B2 (ANL) GEN-LAB-I | HWS LAB B1 (AK5) G-002",
        ],
        "friday": [
            "09:00-09:55AM: DE (SK) - LT-II-005",
            "10:00-10:55AM: P&S (KK) - LT-II-005",
            "11:00-11:55AM: DS (ANL) - LT-II-005",
            "12:00-12:55PM: OOPS (ANJ) - LT-II-005",
            "02:00-03:55PM: DE LAB B2 (SK) C-213 | OOPS LAB B1 (NKD) GEN-LAB-I",
            "04:00-05:55PM: DS LAB B1 (ANL) GEN-LAB-I | HWS LAB B2 (AK5) G-002",
        ],
    },
    "imt-iv": {
        "monday": [
            "09:00-09:55AM: OS (ANL/SWR) - LT-II-207",
            "11:00-12:55PM: OS LAB C3 (SWR) GEN-LAB-I | OS LAB C2 (GBC) GEN-LAB-II",
            "02:00-02:55PM: CN (VKS/LKD) - LT-II-207",
            "03:00-03:55PM: S&S (GS) - LT-II-207",
            "04:00-04:55PM: TOC (SWR) - LT-II-207",
        ],
        "tuesday": [
            "09:00-10:55AM: CN LAB C3 (LKD) GEN-LAB-II | GT LAB C2 (AKJ) GEN-LAB-I",
            "11:00-11:55AM: E&I (AKS) - LT-II-207",
            "12:00-12:55PM: GT (AKJ) - LT-II-207",
            "02:00-02:55PM: S&S TR C1 (GS) - LT-II-207",
        ],
        "wednesday": [
            "09:00-09:55AM: OS (ANL/SWR) - LT-II-207",
            "11:00-12:55PM: GT LAB C3 (AKJ) - GEN-LAB-I",
            "02:00-02:55PM: CN (VKS/LKD) - LT-II-207",
            "03:00-03:55PM: S&S (GS) - LT-II-207",
            "04:00-04:55PM: TOC (SWR) - LT-II-207",
        ],
        "thursday": [
            "11:00-11:55AM: GT (AKJ) - LT-II-207",
            "12:00-12:55PM: E&I (AKS) - LT-II-207",
            "02:00-02:55PM: S&S TR C3 (GS) - LT-II-207",
        ],
        "friday": [
            "09:00-09:55AM: TOC (SWR) - LT-II-207",
            "10:00-10:55AM: OS (ANL/SWR) - LT-II-207",
            "11:00-12:55PM: CN LAB C2 (LKD) - GEN-LAB-I",
            "02:00-02:55PM: GT (AKJ) - LT-II-207",
            "04:00-04:55PM: S&S (GS) - LT-II-207",
        ],
    },
    "imt-vi": {
        "monday": [
            "09:00-09:55AM: HCI (VKT) - LT-II-108",
            "11:00-11:55AM: WCT (MS) - LT-II-108",
            "12:00-12:55PM: ML (AT) - LT-II-108",
            "02:00-02:55PM: IIOTC (VKS) - LT-II-108",
            "04:00-04:55PM: GAT (VSB) - LT-II-108",
        ],
        "tuesday": [
            "11:00-11:55AM: PR (MB) - LT-II-108",
            "12:00-12:55PM: AER (VAD) - LT-II-108",
            "02:00-03:55PM: ML LAB G2 (AT) - IT DEPT",
            "04:00-04:55PM: IIOTC (VKS) - LT-II-108",
        ],
        "wednesday": [
            "09:00-09:55AM: HCI (VKT) - LT-II-108",
            "11:00-11:55AM: WCT (MS) - LT-II-108",
            "12:00-12:55PM: ML (AT) - LT-II-108",
            "02:00-03:55PM: WCT LAB G2 (MS) - IT DEPT",
            "04:00-04:55PM: GAT (VSB) - LT-II-108",
        ],
        "thursday": [
            "11:00-11:55AM: PR (MB) - LT-II-108",
            "12:00-12:55PM: AER (VAD) - LT-II-108",
            "02:00-03:55PM: ML LAB G3 (AT/VKT) - IT DEPT",
            "04:00-04:55PM: IIOTC (VKS) - LT-II-108",
        ],
        "friday": [
            "09:00-09:55AM: GAT (VSB) - LT-II-108",
            "10:00-10:55AM: HCI (VKT) - LT-II-108",
            "11:00-11:55AM: WCT (MS) - LT-II-108",
            "12:00-12:55PM: ML (AT) - LT-II-108",
            "02:00-03:55PM: WCT LAB G3 (MS) - IT DEPT",
            "04:00-04:55PM: PR (MB) - LT-II-108",
        ],
    },
    "imt-viii": {
        "monday": [
            "09:00-09:55AM: IOTA (GBC) - LT-II-204",
            "11:00-11:55AM: NIC (RT) - LT-II-106",
            "12:00-12:55PM: DM (RSC) - LT-II-204",
            "02:00-02:55PM: MCOM (VKT) - LT-II-204",
            "04:00-04:55PM: DL (RKL) - LT-II-204",
        ],
        "tuesday": [
            "11:00-11:55AM: SSD (VSR) - LT-II-204",
            "12:00-12:55PM: BT (NKD) - LT-II-204",
            "04:00-05:55PM: DM LAB B1 (RSC) - IT DEPT",
        ],
        "wednesday": [
            "09:00-09:55AM: NIC (RT) - LT-II-106",
            "11:00-11:55AM: IOTA (GBC) - LT-II-204",
            "12:00-12:55PM: DM (RSC) - LT-II-204",
            "02:00-02:55PM: MCOM (VKT) - LT-II-204",
            "04:00-04:55PM: DL (RKL) - LT-II-204",
        ],
        "thursday": [
            "11:00-11:55AM: BT (NKD) - LT-II-204",
            "12:00-12:55PM: SSD (VSR) - LT-II-204",
            "04:00-05:55PM: DM LAB B2 (RSC) - IT DEPT",
        ],
        "friday": [
            "10:00-10:55AM: DM (RSC) - LT-II-204",
            "11:00-11:55AM: BT (NKD) - LT-II-204",
            "12:00-12:55PM: IOTA (GBC) - LT-II-204",
            "02:00-02:55PM: MCOM (VKT) - LT-II-204",
            "04:00-04:55PM: DL (RKL) - LT-II-204",
        ],
    }
}

ALL_LTS = ["LT-II-005", "LT-II-008", "LT-II-106", "LT-II-108", "LT-II-203", "LT-II-204", "LT-II-207"]

SUBJECTS = {
    "P&S": "Probability and Statistics",
    "DE": "Digital Electronics",
    "DS": "Data Structures",
    "OOPS": "Object Oriented Programming",
    "MAT": "Mobile Application Technologies",
    "HWS": "Hardware Workshop",
    "EES": "Ecology and Environment Sciences",
    "OS": "Operating Systems",
    "CN": "Computer Networks",
    "TOC": "Theory of Computation",
    "S&S": "Signals and Systems",
    "GT": "Graph Theory",
    "E&I": "Entrepreneurship and Innovation",
    "HCI": "Human Computer Interaction",
    "WCT": "Wireless Communication Technologies",
    "ML": "Machine Learning",
    "PR": "Pattern Recognition",
    "AER": "Art of Engineering Research",
    "IIOTC": "Industrial IoT Communication",
    "GAT": "Game Theory",
    "IOTA": "IoT and Applications",
    "NIC": "Nature Inspired Computing",
    "DM": "Decision Modeling",
    "DL": "Deep Learning",
    "BT": "Blockchain Technology",
    "SSD": "Secure System Design",
    "MCOM": "Mobile Computing",
}

SUBJECT_ALIASES = {
    "industrial iot communication": "IIOTC",
    "industrial iot": "IIOTC",
    "iiot": "IIOTC",
    "iot and applications": "IOTA",
    "iot": "IOTA",
    "probability and statistics": "P&S",
    "probability": "P&S",
    "statistics": "P&S",
    "stats": "P&S",
    "prob": "P&S",
    "p and s": "P&S",
    "pns": "P&S",
    "signals and systems": "S&S",
    "signals": "S&S",
    "s and s": "S&S",
    "sns": "S&S",
    "entrepreneurship and innovation": "E&I",
    "entrepreneurship": "E&I",
    "e and i": "E&I",
    "eni": "E&I",
    "digital electronics": "DE",
    "data structures": "DS",
    "data structure": "DS",
    "dsa": "DS",
    "object oriented programming": "OOPS",
    "object oriented": "OOPS",
    "oop": "OOPS",
    "mobile application technologies": "MAT",
    "mobile application": "MAT",
    "mobile app": "MAT",
    "hardware workshop": "HWS",
    "hardware": "HWS",
    "ecology and environment sciences": "EES",
    "ecology": "EES",
    "environment": "EES",
    "operating systems": "OS",
    "operating system": "OS",
    "computer networks": "CN",
    "computer network": "CN",
    "theory of computation": "TOC",
    "automata": "TOC",
    "graph theory": "GT",
    "human computer interaction": "HCI",
    "human computer": "HCI",
    "wireless communication technologies": "WCT",
    "wireless": "WCT",
    "machine learning": "ML",
    "pattern recognition": "PR",
    "art of engineering research": "AER",
    "engineering research": "AER",
    "game theory": "GAT",
    "nature inspired computing": "NIC",
    "nature inspired": "NIC",
    "decision modeling": "DM",
    "decision modelling": "DM",
    "deep learning": "DL",
    "blockchain technology": "BT",
    "blockchain": "BT",
    "secure system design": "SSD",
    "secure system": "SSD",
    "mobile computing": "MCOM",
}

FACULTY = {
    "PKS2": "Dr. Praveen Kumar Singya",
    "SP": "Dr. Sanku Paul",
    "VSR": "Dr. Vijaypal Singh Rathor",
    "ANJ": "Dr. Anjali",
    "RKL": "Dr. Rahul Kala",
    "TT": "Dr. Tsering Thargay",
    "PR": "Dr. Pinku Ranjan",
    "MSP": "Dr. Manoj Singh Parihar",
    "ANS": "Dr. Anuwedita Singh",
    "PSW": "Dr. Pragya Swami",
    "DS": "Dr. Debanjan Sadhya",
    "CTS": "Dr. Chittaranjan Swain",
    "RAM": "Dr. V Ramanjaneyulu Yannam",
    "NY": "Dr. Neelesh Yadav",
    "AK4": "Dr. Avadh Kishor",
    "AK5": "Dr. Alok Kumar Kamal",
    "KK": "Dr. Kapil Kant",
    "SK": "Dr. Somesh Kumar",
    "PSP": "Dr. Purnendu Shekhar Pandey",
    "VP": "Dr. Vinal Patel",
    "ANL": "Dr. Anshul",
    "SWR": "Dr. Saswata Roy",
    "GBC": "Dr. G. Bhanu Chander",
    "VKS": "Dr. Vivek Kumar Singh",
    "LKD": "Dr. Lokendra Chouhan",
    "GS": "Dr. Gaurav Sharma",
    "AKJ": "Dr. Ankur Jaiswal",
    "AKS": "Dr. Akanksha Sirohi",
    "VKT": "Dr. Venkata Phanikrishna B.",
    "MS": "Dr. Mahendra Kumar Shukla",
    "AT": "Prof. Aditya Trivedi",
    "VSB": "Dr. Vivek Singh Baghel",
    "MB": "Prof. Mahua Bhattacharya",
    "VAD": "Dr. Veena Anand",
    "RT": "Prof. Ritu Tiwari",
    "RSC": "Dr. Roshni Chakraborty",
    "NKD": "Dr. Narendra Kumar Dewangan",
}

# Words that appear in multiple faculty names (single-word match avoid karo)
AMBIGUOUS_NAME_PARTS = {"dr", "prof", "kumar", "singh", "vivek"}

# ==========================================
# 3. KEYWORDS & ALIASES
# ==========================================
DAYS = list(MENU)
DAY_ALIASES = {
    "mon": "monday", "mondy": "monday", "somwar": "monday", "somvaar": "monday",
    "tue": "tuesday", "tues": "tuesday", "tuesdy": "tuesday", "mangalwar": "tuesday", "mangalvaar": "tuesday",
    "wed": "wednesday", "wednsday": "wednesday", "wednes": "wednesday", "budhwar": "wednesday", "budhvaar": "wednesday",
    "thu": "thursday", "thur": "thursday", "thurs": "thursday", "thrsday": "thursday",
    "guruwar": "thursday", "guruvaar": "thursday", "veerwar": "thursday",
    "fri": "friday", "frid": "friday", "shukrawar": "friday", "shukravaar": "friday",
    "sat": "saturday", "satday": "saturday", "shaniwar": "saturday", "shanivaar": "saturday",
    "sun": "sunday", "sund": "sunday", "raviwar": "sunday", "ravivaar": "sunday", "itwar": "sunday",
}
TODAY_WORDS = {"aaj", "aj", "today", "tdy"}
TOMORROW_WORDS = {"kal", "kl", "tomorrow", "tmrw", "tmr", "tomorow", "tommorow"}
PARSO_WORDS = {"parson", "parso", "prso"}

MEALS = {
    "breakfast": 1, "brekfast": 1, "brkfst": 1, "bf": 1,
    "nashta": 1, "naashta": 1, "nasta": 1, "subah": 1, "morning": 1,
    "lunch": 2, "luch": 2, "lun": 2, "dopahar": 2, "afternoon": 2,
    "snacks": 3, "snack": 3, "snax": 3, "shaam": 3, "sham": 3, "evening": 3, "eve": 3,
    "dinner": 4, "diner": 4, "dinr": 4, "supper": 4, "raat": 4, "rat": 4, "night": 4, "tonight": 4,
}
STRONG_MEAL_WORDS = {
    "breakfast", "brekfast", "brkfst", "bf", "nashta", "naashta", "nasta",
    "lunch", "luch", "lun", "snacks", "snack", "snax", "dinner", "diner", "dinr", "supper",
}
TIME_OF_DAY_WORDS = {"subah", "morning", "dopahar", "afternoon", "shaam", "sham", "evening", "eve", "raat", "rat", "night", "tonight"}

MENU_WORDS = {
    "mess", "menu", "khana", "khane", "khaana", "khaane", "khna", "khhana",
    "food", "meal", "meals", "diet", "bhojan", "bhookh", "bhukh", "hungry",
    "banega", "banaya", "bna", "banta", "khilayenge",
} | STRONG_MEAL_WORDS

TIMETABLE_WORDS = {"timetable", "tt", "schedule", "sched", "class", "classes", "cls", "lecture", "lectures", "lec", "period", "periods", "routine"}
PROF_WORDS = {"prof", "professor", "dr", "sir", "mam", "maam", "faculty", "teacher"}
SUBJ_INTENT_WORDS = {"full", "form", "meaning", "matlab", "abbreviation", "stand", "stands"}
WHO_TEACHES_WORDS = {"kaun", "kon", "who", "padhata", "padhati", "padhate", "padha", "teaches", "teach", "teacher", "prof", "professor", "faculty"}
GREETING_WORDS = {"hi", "hii", "hiii", "hello", "helo", "hey", "heyy", "hlo", "namaste", "start", "help", "commands", "features", "guide"}

# Valid batch regexes (longest/specific first!)
SUPPORTED_BATCH_PATTERNS = [
    (r"\bimt[\s-]*(?:viii|8(?:th)?)\b|\bimt[\s-]*4(?:th)?\s*year\b", "imt-viii"),
    (r"\bimt[\s-]*(?:vi|6(?:th)?)\b|\bimt[\s-]*3(?:rd)?\s*year\b", "imt-vi"),
    (r"\bimt[\s-]*(?:iv|4(?:th)?)\b|\bimt[\s-]*2(?:nd)?\s*year\b", "imt-iv"),
    (r"\bimt[\s-]*(?:ii|2(?:nd)?)\b|\bimt[\s-]*1(?:st)?\s*year\b", "imt-ii"),
    (r"\bbcs[\s-]*(?:ii|2(?:nd)?)\b|\bbcs[\s-]*1(?:st)?\s*year\b", "bcs-ii"),
    (r"\b(?:bee|img)(?:[\s+]+(?:bee|img))?[\s-]*(?:ii|2(?:nd)?)\b|\b(?:bee|img)[\s-]*1(?:st)?\s*year\b", "bee-ii"),
]

# Unsupported batch detector (e.g., BCS-IV, IMT-X, IMT-1st sem, MBA, MTech, PhD)
UNSUPPORTED_BATCH_RE = re.compile(
    r"\b(?:"
    r"imt[\s-]*(?:iii|vii|ix|x|3|5|7|9|10)(?:st|nd|rd|th)?|"
    r"imt[\s-]*(?:v|i|1)(?![iv])(?!(?:st)?\s*year)|"
    r"(?:bcs|bee|img)[\s-]*(?:iii|iv|v|vi|vii|viii|ix|x|3|4|5|6|7|8|9|10)(?:st|nd|rd|th)?|"
    r"(?:bcs|bee|img)[\s-]*(?:i|1)(?![iv])(?!(?:st)?\s*year)|"
    r"mba|mtech|phd"
    r")\b"
)


# ==========================================
# 4. HELPER FUNCTIONS
# ==========================================
def now_ist():
    return datetime.now(IST)


def batch_label(batch_key):
    return BATCH_DISPLAY.get(batch_key, batch_key.upper())


def find_day(lower, words):
    for day in DAYS:
        if day in words:
            return day
    for alias, day in DAY_ALIASES.items():
        if alias in words:
            return day
    date = now_ist()
    if "day after tomorrow" in lower or (words & PARSO_WORDS):
        date += timedelta(days=2)
    elif words & TOMORROW_WORDS:
        date += timedelta(days=1)
    return DAYS[date.weekday()]


def has_explicit_day(lower, words):
    return bool(
        any(d in words for d in DAYS)
        or any(a in words for a in DAY_ALIASES)
        or "day after tomorrow" in lower
        or (words & (TODAY_WORDS | TOMORROW_WORDS | PARSO_WORDS))
    )


def parse_slot_minutes(slot_str):
    m = re.match(r"(\d{1,2}):(\d{2})-(\d{1,2}):(\d{2})\s*(AM|PM)", slot_str.strip(), re.I)
    if not m:
        return None, None
    sh, sm, eh, em, mer = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5).upper()
    if mer == "PM" and eh != 12:
        eh += 12
    if mer == "AM" and eh == 12:
        eh = 0
    if mer == "PM" and 1 <= sh <= 7:
        sh += 12
    return sh * 60 + sm, eh * 60 + em


def detect_explicit_batch(lower, words):
    """Returns (batch_key, is_unsupported). batch_key is None if no batch mentioned."""
    for pat, key in SUPPORTED_BATCH_PATTERNS:
        if re.search(pat, lower):
            return key, False
    if UNSUPPORTED_BATCH_RE.search(lower):
        return None, True
    if "bee" in words or "img" in words:
        return "bee-ii", False
    if "bcs" in words:
        return "bcs-ii", False
    return None, False


def unsupported_batch_msg():
    available = ", ".join(BATCH_DISPLAY.values())
    return f"Is batch/semester ka timetable abhi added nahi hai.\n*Available batches:* {available}"


def resolve_batch_for_query(lower, words, sender):
    b, is_unsup = detect_explicit_batch(lower, words)
    if is_unsup:
        return None, unsupported_batch_msg()
    return (b if b else USER_BATCH.get(sender, "imt-ii")), None


def get_current_or_next_class(batch):
    now = now_ist()
    day = DAYS[now.weekday()]
    lbl = batch_label(batch)
    if day in ("saturday", "sunday"):
        mon_first = TIMETABLE[batch]["monday"][0]
        return f"*{lbl} ({day.title()})*\nAaj weekend hai, koi class nahi hai! 🎉\n\nAgli class *Monday*:\n{mon_first}"
    cur_min = now.hour * 60 + now.minute
    classes = TIMETABLE[batch].get(day, [])
    for c in classes:
        start, end = parse_slot_minutes(c)
        if start is None:
            continue
        if start <= cur_min <= end:
            return f"*{lbl} – Abhi chal rahi hai:*\n{c}"
        if cur_min < start:
            return f"*{lbl} – Next class:*\n{c}"
    next_idx = (now.weekday() + 1) % 7
    while DAYS[next_idx] in ("saturday", "sunday"):
        next_idx = (next_idx + 1) % 7
    nxt_day = DAYS[next_idx]
    nxt_first = TIMETABLE[batch][nxt_day][0]
    return f"*{lbl} ({day.title()})*\nAaj ki saari classes khatam ho gayi hain! ✅\n\nAgli class *{nxt_day.title()}*:\n{nxt_first}"


def get_current_meal():
    now = now_ist()
    day = DAYS[now.weekday()]
    parts = MENU[day].split("\n\n")
    cur_min = now.hour * 60 + now.minute
    if cur_min <= 10 * 60:
        idx, label = 1, "Breakfast"
    elif cur_min <= 14 * 60:
        idx, label = 2, "Lunch"
    elif cur_min <= 18 * 60 + 30:
        idx, label = 3, "Evening Snacks"
    elif cur_min <= 21 * 60:
        idx, label = 4, "Dinner"
    else:
        tmr_day = DAYS[(now.weekday() + 1) % 7]
        tmr_bf = MENU[tmr_day].split("\n\n")[1]
        return f"*Mess Band Hai*\nAbhi 9 PM se zyada ho gaya hai.\n\n*Kal ({tmr_day.title()}) ka next meal:*\n{tmr_bf}"
    return f"*Abhi/Next ({label} – {day.title()}):*\n\n{parts[idx]}"


def get_free_slots(batch, day):
    lbl = batch_label(batch)
    if day in ("saturday", "sunday"):
        return f"*{lbl} ({day.title()})*\nPoora din free hai (weekend)!"
    all_hours = [(9, 10), (10, 11), (11, 12), (12, 13), (14, 15), (15, 16), (16, 17), (17, 18)]
    busy = []
    for c in TIMETABLE[batch].get(day, []):
        s, e = parse_slot_minutes(c)
        if s is not None:
            busy.append((s, e))
    free = []
    for hs, he in all_hours:
        sm, em = hs * 60, he * 60
        if not any(bs < em and be > sm for bs, be in busy):
            def fmt(h):
                return f"{h if h <= 12 else h-12}:00 {'AM' if h < 12 else 'PM'}"
            free.append(f"• {fmt(hs)} – {fmt(he)}")
    if not free:
        return f"*{lbl} – {day.title()}*\nIs din koi free slot nahi hai (lunch 1-2 PM ke alawa)."
    return f"*{lbl} Free Slots ({day.title()}):*\n" + "\n".join(free)


def get_free_rooms_now():
    now = now_ist()
    day = DAYS[now.weekday()]
    if day in ("saturday", "sunday"):
        return f"*{day.title()} (Weekend):*\nSaare lecture theatres free hain!\n" + ", ".join(ALL_LTS)
    cur_min = now.hour * 60 + now.minute
    if cur_min < 9 * 60 or cur_min >= 18 * 60:
        return "Abhi class hours (9 AM – 6 PM) nahi hain, saare LTs free hain!"
    busy = set()
    for sched in TIMETABLE.values():
        for c in sched.get(day, []):
            s, e = parse_slot_minutes(c)
            if s is not None and s <= cur_min <= e:
                for lt in ALL_LTS:
                    if re.search(rf"(?<![A-Z0-9-]){re.escape(lt)}(?![A-Z0-9-])", c.upper()):
                        busy.add(lt)
    free = [lt for lt in ALL_LTS if lt not in busy]
    if not free:
        return "Abhi koi bhi LT free nahi hai."
    return f"*Abhi Free LTs ({day.title()}, {now.strftime('%I:%M %p')}):*\n" + "\n".join(f"• {lt}" for lt in free)


def find_dish_reply(lower, words, explicit_day):
    # Daily staple check
    for w in words:
        if w in DAILY_DISHES:
            extra = ""
            if w in ("rice", "chawal"):
                extra = ""
            return f"*{w.title()}:* {DAILY_DISHES[w]}"

    matched_terms = []
    matched_label = None
    for w in words:
        if w in DISH_TERMS:
            matched_terms.extend(DISH_TERMS[w])
            matched_label = w
            break
    if not matched_terms and "ice cream" in lower:
        matched_terms = ["ice cream"]
        matched_label = "ice cream"
    if not matched_terms and "pav bhaji" in lower:
        matched_terms = ["pav bhaji"]
        matched_label = "pav bhaji"
    if not matched_terms and "gulab jamun" in lower:
        matched_terms = ["gulab jamun"]
        matched_label = "gulab jamun"
    if not matched_terms and "rooh afza" in lower:
        matched_terms = ["rooh afza"]
        matched_label = "rooh afza"
    if not matched_terms and "nimbu pani" in lower:
        matched_terms = ["nimbu pani"]
        matched_label = "nimbu pani"
    if not matched_terms:
        return None

    matched_terms = list(dict.fromkeys(matched_terms))
    hits_by_day = {}
    for day, text in MENU.items():
        day_hits = []
        for section in text.split("\n\n")[1:]:
            sec_lower = section.lower()
            if any(t in sec_lower for t in matched_terms):
                lines = section.splitlines()
                meal_title = lines[0].replace("*", "")
                items = lines[1] if len(lines) > 1 else ""
                day_hits.append(f"• *{day.title()}* ({meal_title}) → {items}")
        if day_hits:
            hits_by_day[day] = day_hits

    if not hits_by_day:
        return f"*{matched_label.title()}* is week ke BH2 mess menu mein nahi mila."

    if explicit_day:
        if explicit_day in hits_by_day:
            return f"Haan! *{explicit_day.title()}* ko *{matched_label.title()}* milega:\n" + "\n".join(hits_by_day[explicit_day])
        all_hits = [line for lines in hits_by_day.values() for line in lines]
        return f"Nahi, *{explicit_day.title()}* ko *{matched_label.title()}* nahi hai.\n\n*Baaki din jab milega:*\n" + "\n".join(all_hits)

    all_hits = [line for lines in hits_by_day.values() for line in lines]
    return f"*{matched_label.title()} kab milega:*\n" + "\n".join(all_hits)


def detect_subject_code(raw, lower, words):
    # 1. Check multi-word/alias matches (longest first!)
    for alias in sorted(SUBJECT_ALIASES, key=len, reverse=True):
        if re.search(rf"\b{re.escape(alias)}\b", lower):
            return SUBJECT_ALIASES[alias]

    # 2. Check exact subject codes
    for code in SUBJECTS:
        if not re.search(rf"\b{re.escape(code.lower())}\b", lower):
            continue
        # Guard: Hinglish verb "de" ("timetable de", "menu bata de", "lrc timing de")
        if code == "DE":
            is_verb_de = bool(re.search(
                r"\b(?:bata|bta|bhej|dikha|kar|timetable|schedule|menu|list|timing|timings|number|info|details|notes|naam|class|classes|labs|slots|slot)\s+de\b",
                lower
            ))
            has_de_signal = (
                bool(re.search(r"\bDE\b", raw))
                or "digital electronics" in lower
                or bool(words & (SUBJ_INTENT_WORDS | WHO_TEACHES_WORDS | {"subject", "sub", "lecture"}))
                or bool(re.search(r"\bde\s+(?:ka|ki|ke|kab|kb|kon|kaun|kya|lab|labs|class|lecture|prof|sir|mam|maam|full|me|mein|bata|bta)\b", lower))
            )
            if is_verb_de and not has_de_signal:
                continue
        return code
    return None


def find_faculty_codes(raw, lower, words):
    """Returns list of best matching faculty codes (empty if none)."""
    has_prof_intent = bool(words & PROF_WORDS) or ("ma'am" in lower)

    # 1. Exact full name match
    exact_hits = []
    for code, full_name in FACULTY.items():
        clean = full_name.lower().replace("dr.", "").replace("prof.", "").strip()
        if re.search(rf"\b{re.escape(clean)}\b", lower):
            exact_hits.append(code)
    if exact_hits:
        return exact_hits

    # 2. Token overlap scoring (fixes "vijaypal singh" -> VSR, "somesh kumar" -> SK)
    best_score = 0
    best_codes = []
    for code, full_name in FACULTY.items():
        tokens = [t for t in re.findall(r"[a-z]+", full_name.lower()) if t not in ("dr", "prof") and len(t) >= 4]
        matched = [t for t in tokens if t in words]
        if len(matched) >= 2:
            if len(matched) > best_score:
                best_score = len(matched)
                best_codes = [code]
            elif len(matched) == best_score:
                best_codes.append(code)
        elif len(matched) == 1 and matched[0] not in AMBIGUOUS_NAME_PARTS:
            if best_score < 1:
                best_score = 1
                best_codes = [code]
            elif best_score == 1 and code not in best_codes:
                best_codes.append(code)
    if best_codes:
        return best_codes

    # 3. Exact faculty code match (with safe guards for AT, TT, DS, PR)
    code_hits = []
    for code in FACULTY:
        if not re.search(rf"\b{re.escape(code.lower())}\b", lower):
            continue
        if code == "AT":
            if not (re.search(r"\bAT\b", raw) or has_prof_intent):
                continue
        if code == "TT":
            if not has_prof_intent and "ees" not in words:
                continue
        if code in ("DS", "PR"):
            if not has_prof_intent:
                continue
        code_hits.append(code)
    return code_hits


def format_faculty_reply(codes, batch_filter=None, day_filter=None):
    blocks = []
    for code in codes:
        pat = rf"\((?:[^)]*/)?{re.escape(code)}(?:/[^)]*)?\)"
        results = []
        for batch, sched in TIMETABLE.items():
            if batch_filter and batch != batch_filter:
                continue
            for day, classes in sched.items():
                if day_filter and day != day_filter:
                    continue
                for c in classes:
                    if re.search(pat, c):
                        results.append(f"• *{batch_label(batch)}* | {day.title()} → {c}")
        header = f"*{FACULTY[code]} ({code})*"
        if batch_filter:
            header += f" – {batch_label(batch_filter)}"
        if day_filter:
            header += f" – {day_filter.title()}"
        if results:
            blocks.append(header + "\n\n" + "\n".join(results))
        else:
            blocks.append(f"{header}\nIs filter ke liye koi class nahi mili.")
    return "\n\n".join(blocks)


def detect_room(lower):
    m = re.search(r"\blt[\s-]*(?:ii|2)?[\s-]*(\d{3})\b", lower)
    if m:
        return f"LT-II-{m.group(1)}"
    if re.search(r"\bgen[\s-]*lab[\s-]*(?:ii|2)\b", lower):
        return "GEN-LAB-II"
    if re.search(r"\bgen[\s-]*lab[\s-]*(?:i|1)\b", lower):
        return "GEN-LAB-I"
    m = re.search(r"\b(c|g)[\s-]*(\d{3})\b", lower)
    if m:
        return f"{m.group(1).upper()}-{m.group(2)}"
    if re.search(r"\bit[\s-]+(?:dept|department)\b", lower):
        return "IT DEPT"
    return None


def find_room_classes(room, day_filter=None):
    pat = rf"(?<![A-Z0-9-]){re.escape(room)}(?![A-Z0-9-])"
    hits = []
    for batch, schedule in TIMETABLE.items():
        for day, classes in schedule.items():
            if day_filter and day != day_filter:
                continue
            for c in classes:
                if any(re.search(pat, seg.upper()) for seg in c.split("|")):
                    hits.append(f"• *{batch_label(batch)}* | {day.title()} → {c}")
    header = f"*{room} Schedule" + (f" ({day_filter.title()})" if day_filter else "") + ":*"
    return header + "\n\n" + "\n".join(hits) if hits else f"*{room}* mein koi class nahi mili."


def get_batch_subjects(batch):
    codes = set()
    for classes in TIMETABLE[batch].values():
        for c in classes:
            for seg in c.split("|"):
                seg_clean = re.sub(r"\([^)]*\)", "", seg)
                for code in SUBJECTS:
                    if re.search(rf"\b{re.escape(code)}\b", seg_clean):
                        codes.add(code)
    lines = [f"• *{c}* – {SUBJECTS[c]}" for c in sorted(codes)]
    return f"*{batch_label(batch)} Subjects:*\n" + "\n".join(lines)


def get_weekly_timetable(batch):
    lbl = batch_label(batch)
    sections = [f"*{lbl} – Full Weekly Timetable*"]
    for day in ("monday", "tuesday", "wednesday", "thursday", "friday"):
        classes = TIMETABLE[batch].get(day, [])
        sections.append(f"\n*{day.upper()}*\n" + "\n".join(classes))
    return "\n".join(sections)


def help_message():
    return (
        "Hi! Main *CampusIQ* (ABV-IIITM Gwalior) hoon. Ye sab pooch sakte ho:\n"
        "• *Mess:* 'aaj ka menu', 'aaj khane me kya milega', 'abhi mess mein kya milega', 'kal dinner', 'weekly menu', 'mess timings', 'mess notes', 'aaj paneer hai kya', 'chole kab hai'\n"
        "• *Timetable:* 'aaj ki class', 'aaj ka tt', 'abhi konsi class hai', 'next class', 'kal ki pehli class', 'last class', 'kitni class hai', 'aaj ka lab', 'saari labs', 'free slot', 'weekly timetable'\n"
        "• *Batch Save/Check:* 'I am from IMT-VIII', 'I'm from IMG', 'my batch is imt-vi', 'mera batch kya hai', 'all batches'\n"
        "• *Subject:* 'BEE 2nd sem me OOPS kon padhata h', 'IMG me OOPS kon padhata h', 'DS kaun padhata hai', 'OOPS kab hai', 'P&S full form', 'subjects list'\n"
        "• *Professor / Room:* 'rahul kala monday', 'vijaypal singh', 'RKL', 'LT-II-203', 'gen lab 1', 'khali room'\n"
        "• *Campus:* 'lrc timings', 'medical centre', 'holidays', 'complaint: fan not working'"
    )


# ==========================================
# 5. MAIN REPLY ROUTER
# ==========================================
def get_reply(text, sender="default"):
    raw = text.strip()
    if not raw:
        return help_message()
    lower = raw.lower()
    words = set(re.findall(r"[a-z]+", lower))
    explicit_day = find_day(lower, words) if has_explicit_day(lower, words) else None
    has_prof_intent = bool(words & PROF_WORDS) or ("ma'am" in lower)

    # 1. Check Saved Batch ("mera batch kya hai", "my batch")
    if ("batch" in words) and (words & {"kya", "which", "saved", "current", "konsa", "kaunsa"}) and not (words & {"class", "classes", "timetable", "tt", "lab", "labs", "subject", "subjects"}):
        cur = USER_BATCH.get(sender, "imt-ii")
        return f"Tumhara saved default batch *{batch_label(cur)}* hai.\nChange karne ke liye likho: 'I am from IMT-VIII' ya 'my batch is bee-ii'."

    # 2. Save User's Default Batch
    is_save_batch = (
        ("batch" in words and bool(words & {"my", "mera", "meri", "set", "save", "change", "switch", "update"}))
        or ("from" in words and bool(re.search(r"\b(?:i\s+am|i'?m|main|mai|hum)\b", lower)))
        or ("in" in words and bool(re.search(r"\b(?:i\s+am|i'?m|main|mai|hum)\b", lower)))
        or bool(re.search(r"\b(?:main|mai|hum)\s+.+\s+se\s+(?:hu|hun|hoon|hai|hain)\b", lower))
        or bool(words & {"set", "save"} and bool(re.search(r"\b(?:imt|bcs|bee|img)\b", lower)))
    )
    if is_save_batch and not (words & {"class", "classes", "timetable", "tt", "lab", "labs", "menu", "khana", "padhata", "kon", "kaun"}):
        b, is_unsup = detect_explicit_batch(lower, words)
        if is_unsup:
            return unsupported_batch_msg()
        if b:
            USER_BATCH[sender] = b
            return f"Done! Tumhara default batch *{batch_label(b)}* save kar liya hai. Ab seedha 'aaj ki class', 'next class' ya 'free slot' pooch sakte ho."

    # 3. Feedback / Complaint Logger
    if re.match(r"^(?:complaint|complain|feedback|shikayat|bug|suggestion|suggest)\s*[:\- ]", lower) or lower.startswith("issue:"):
        with open("complaints.txt", "a", encoding="utf-8") as f:
            f.write(f"[{now_ist().strftime('%Y-%m-%d %H:%M')}] {sender}: {raw}\n")
        return "Shukriya! Tumhari feedback/complaint log ho gayi hai. ✅"

    # 4. All Batches / Supported List
    if ("batch" in words or "batches" in words) and (words & {"all", "list", "available", "supported", "kitne", "saare", "sare", "konse", "kaunse"}):
        return "*Available Batches:*\n" + "\n".join(f"• {v}" for v in BATCH_DISPLAY.values())

    # 5. Campus Info Placeholders (before Subject lookup so "lrc timing de" won't hit DE!)
    if words & {"lrc", "library", "lib"}:
        return "*LRC (Library) Timings:*\nAbhi placeholder hai—official timings yahan update kar dena."
    if words & {"medical", "hospital", "ambulance", "doctor", "dispensary", "emergency"}:
        return "*Medical Centre / Emergency:*\nAbhi placeholder hai—campus emergency number yahan update kar dena."
    if words & {"holiday", "holidays", "chhutti", "chutti", "calendar", "exam", "exams", "midsem", "endsem", "fee", "fees", "deadline"}:
        return "*Academic Calendar / Deadlines:*\nAbhi placeholder hai—official dates yahan update kar dena."

    # 6. Mess Timings & Guidelines
    if (words & {"timing", "timings", "time", "baje", "open", "close", "band", "khula"}) and (words & MENU_WORDS):
        if words & {"band", "khula", "open", "close"} and not (words & {"timing", "timings", "baje"}):
            return get_current_meal()
        return MESS_TIMINGS
    if (words & {"notes", "guidelines", "guideline", "rules", "rule", "sick", "fasting", "upvas"}) and (words & {"mess", "khana", "food", "diet", "sick", "fasting", "upvas"}):
        return MESS_NOTES

    # 7. Current / Next Meal in Mess
    if (words & {"abhi", "now", "next", "agla", "agli", "current"}) and (words & (MENU_WORDS | {"milega"})) and not (words & TIMETABLE_WORDS):
        if words & STRONG_MEAL_WORDS and not (words & {"abhi", "now", "next", "agla", "agli", "current"} - {"abhi", "now"}):
            day = find_day(lower, words)
            parts = MENU[day].split("\n\n")
            chosen = [parts[i] for m, i in MEALS.items() if m in words and m in STRONG_MEAL_WORDS]
            if chosen:
                return "\n\n".join([parts[0]] + list(dict.fromkeys(chosen)))
        return get_current_meal()

    # 8. Dish Search (check before general menu so "aaj paneer hai kya" answers directly!)
    is_dish_query = (
        any(w in DISH_TERMS or w in DAILY_DISHES for w in words)
        or any(phrase in lower for phrase in ("ice cream", "pav bhaji", "gulab jamun", "rooh afza", "nimbu pani"))
    )
    if is_dish_query and not (words & TIMETABLE_WORDS):
        dish_reply = find_dish_reply(lower, words, explicit_day)
        if dish_reply:
            return dish_reply

    # 9. Mess Menu (weekly / day / meal / time-of-day with "kya"/"milega")
    is_time_food_query = bool(words & TIME_OF_DAY_WORDS) and bool(words & {"kya", "milega", "khana", "khane", "hai", "menu", "mess"}) and not (words & TIMETABLE_WORDS) and not (words & {"pehli", "first", "last", "aakhri"})
    if ((words & MENU_WORDS) or is_time_food_query or ("milega" in words and not (words & TIMETABLE_WORDS))):
        if words & {"week", "weekly", "all", "full", "saare", "sare", "poora", "pure", "pura", "hafte", "hafta"}:
            return "\n\n".join(MENU.values())
        day = find_day(lower, words)
        parts = MENU[day].split("\n\n")
        chosen = []
        for meal_word, idx in MEALS.items():
            if meal_word in words:
                chosen.append(parts[idx])
        if chosen:
            return "\n\n".join([parts[0]] + list(dict.fromkeys(chosen)))
        return "\n\n".join(parts)

    # 10. Free / Empty Rooms Now
    if (words & {"free", "khali", "empty"}) and (words & {"room", "rooms", "lt", "lts", "hall"}):
        return get_free_rooms_now()

    # 11. Subjects List (batch-wise)
    if words & {"subjects", "subject"} and (words & {"all", "list", "saare", "sare", "konse", "kaunse", "kya", "hain", "hai", "kitne"}):
        batch, err = resolve_batch_for_query(lower, words, sender)
        if err:
            return err
        return get_batch_subjects(batch)

    # 12. Current / Next Class
    if (words & {"abhi", "now", "next", "agli", "agla", "current", "currently", "ongoing", "running"}) and (words & (TIMETABLE_WORDS | {"konsi", "kaunsi", "konsa", "kaunsa", "kya"})):
        batch, err = resolve_batch_for_query(lower, words, sender)
        if err:
            return err
        return get_current_or_next_class(batch)

    # 13. First / Last Class / Total Classes Count
    if (words & {"first", "pehli", "pahli", "start"}) and (words & TIMETABLE_WORDS):
        batch, err = resolve_batch_for_query(lower, words, sender)
        if err:
            return err
        day = find_day(lower, words)
        lbl = batch_label(batch)
        if day in ("saturday", "sunday"):
            return f"*{lbl} ({day.title()})*\nIs din weekend hai, koi class nahi hai!"
        classes = TIMETABLE[batch].get(day, [])
        return f"*{lbl} – Pehli class ({day.title()}):*\n{classes[0]}" if classes else "Koi class nahi hai."

    if (words & {"last", "aakhri", "akhri", "final", "khatam", "end"}) and (words & TIMETABLE_WORDS):
        batch, err = resolve_batch_for_query(lower, words, sender)
        if err:
            return err
        day = find_day(lower, words)
        lbl = batch_label(batch)
        if day in ("saturday", "sunday"):
            return f"*{lbl} ({day.title()})*\nIs din weekend hai, koi class nahi hai!"
        classes = TIMETABLE[batch].get(day, [])
        return f"*{lbl} – Last class ({day.title()}):*\n{classes[-1]}" if classes else "Koi class nahi hai."

    if (words & {"kitni", "kitne", "total", "count", "how"}) and (words & TIMETABLE_WORDS):
        batch, err = resolve_batch_for_query(lower, words, sender)
        if err:
            return err
        day = find_day(lower, words)
        lbl = batch_label(batch)
        if day in ("saturday", "sunday"):
            return f"*{lbl} ({day.title()})*\nIs din weekend hai — 0 classes!"
        classes = TIMETABLE[batch].get(day, [])
        return f"*{lbl} ({day.title()}):* Total *{len(classes)}* slots hain.\n\n" + "\n".join(classes)

    # 14. Only Labs Filter (day-wise or full week)
    if (words & {"lab", "labs", "practical", "practicals"}) and not detect_room(lower):
        subj_check = detect_subject_code(raw, lower, words)
        if not (subj_check and (words & (WHO_TEACHES_WORDS | SUBJ_INTENT_WORDS))):
            batch, err = resolve_batch_for_query(lower, words, sender)
            if err:
                return err
            lbl = batch_label(batch)
            if (words & {"all", "week", "weekly", "saari", "saare", "sare", "hafte", "hafta"}) and not explicit_day:
                labs_week = []
                for d, cls_list in TIMETABLE[batch].items():
                    for c in cls_list:
                        if "LAB" in c.upper():
                            labs_week.append(f"• {d.title()} → {c}")
                return f"*{lbl} Weekly Labs:*\n" + "\n".join(labs_week) if labs_week else f"*{lbl}* mein koi lab nahi hai."
            day = find_day(lower, words)
            if day in ("saturday", "sunday"):
                return f"*{lbl} ({day.title()})*\nWeekend hai, koi lab nahi hai!"
            labs = [c for c in TIMETABLE[batch].get(day, []) if "LAB" in c.upper()]
            return f"*{lbl} Labs ({day.title()}):*\n" + "\n".join(labs) if labs else f"*{lbl} ({day.title()})*\nIs din koi lab nahi hai!"

    # 15. Free Slots
    if (words & {"free", "khali", "gap", "gaps", "bunk"}) and (words & {"slot", "slots", "hour", "hours", "time", "hai", "kab", "kb", "hu", "hoon", "period", "class", "classes"}):
        batch, err = resolve_batch_for_query(lower, words, sender)
        if err:
            return err
        return get_free_slots(batch, find_day(lower, words))

    # 16. Faculty Lookup FIRST if explicit prof/sir/mam/dr intent (and NOT "who teaches <subject>")
    subj_code = detect_subject_code(raw, lower, words)
    fac_codes = find_faculty_codes(raw, lower, words)
    if fac_codes and has_prof_intent and not (subj_code and (words & {"kaun", "kon", "who", "padhata", "padhati", "padhate", "teaches", "teach"})):
        b_filter, is_unsup = detect_explicit_batch(lower, words)
        if is_unsup:
            return unsupported_batch_msg()
        return format_faculty_reply(fac_codes, b_filter, explicit_day)

    # 17. Subject Lookup (exact segment split & strips parens so (DS)/(PR) never falsely match!)
    if subj_code:
        full = SUBJECTS[subj_code]
        if words & SUBJ_INTENT_WORDS:
            return f"*{subj_code}* = {full}"

        b_filter, is_unsup = detect_explicit_batch(lower, words)
        if is_unsup:
            return unsupported_batch_msg()

        if words & WHO_TEACHES_WORDS:
            profs = set()
            for batch, sched in TIMETABLE.items():
                if b_filter and batch != b_filter:
                    continue
                for day, classes in sched.items():
                    for c in classes:
                        for seg in c.split("|"):
                            seg_no_paren = re.sub(r"\([^)]*\)", "", seg)
                            if re.search(rf"\b{re.escape(subj_code)}\b", seg_no_paren):
                                for fc in re.findall(r"\(([A-Z0-9/]+)\)", seg):
                                    for part in fc.split("/"):
                                        if part in FACULTY:
                                            profs.add(f"• {FACULTY[part]} ({part}) – {batch_label(batch)}")
            if profs:
                title = f"*{subj_code} ({full})*"
                if b_filter:
                    title += f" – {batch_label(b_filter)}"
                return f"{title} padhate hain:\n" + "\n".join(sorted(profs))
            return f"*{subj_code} ({full})* ke faculty is filter ke liye nahi mile."

        # Schedule lookup for subject
        hits = []
        for batch, sched in TIMETABLE.items():
            if b_filter and batch != b_filter:
                continue
            for day, classes in sched.items():
                if explicit_day and day != explicit_day:
                    continue
                for c in classes:
                    if any(re.search(rf"\b{re.escape(subj_code)}\b", re.sub(r"\([^)]*\)", "", seg)) for seg in c.split("|")):
                        hits.append(f"• *{batch_label(batch)}* | {day.title()} → {c}")
        if hits:
            header = f"*{subj_code} ({full})*"
            if b_filter:
                header += f" – {batch_label(b_filter)}"
            if explicit_day:
                header += f" – {explicit_day.title()}"
            return header + "\n\n" + "\n".join(hits[:15])
        return f"*{subj_code}* = {full}\n(Is filter ke liye koi class nahi mili.)"

    # 18. Room Lookup
    room = detect_room(lower)
    if room:
        return find_room_classes(room, explicit_day)

    # 19. Faculty Lookup (without explicit sir/mam/prof intent)
    if fac_codes:
        b_filter, is_unsup = detect_explicit_batch(lower, words)
        if is_unsup:
            return unsupported_batch_msg()
        return format_faculty_reply(fac_codes, b_filter, explicit_day)

    # 20. Batch Timetable Lookup (day-wise or weekly)
    exp_b, is_unsup = detect_explicit_batch(lower, words)
    if is_unsup:
        return unsupported_batch_msg()
    if (words & TIMETABLE_WORDS) or exp_b:
        batch = exp_b if exp_b else USER_BATCH.get(sender, "imt-ii")
        if words & {"week", "weekly", "all", "full", "poora", "pure", "pura", "hafte", "hafta"} and not explicit_day:
            return get_weekly_timetable(batch)
        day = find_day(lower, words)
        lbl = batch_label(batch)
        if day in ("saturday", "sunday"):
            return f"*{lbl} ({day.title()})*\nIs din weekend hai, koi class nahi hai!"
        classes = TIMETABLE[batch].get(day, [])
        return f"*{lbl} – {day.title()}*\n\n" + "\n".join(classes)

    # 21. Greetings / Help
    if words & GREETING_WORDS or "kya kar sakte" in lower:
        return help_message()

    return help_message()


# ==========================================
# 6. KAPSO WHATSAPP WEBHOOK & HEALTH CHECK
# ==========================================
@app.route("/", methods=["GET"])
def health():
    return "CampusIQ is running!"


@app.route("/whatsapp", methods=["POST"])
def whatsapp():
    event = request.headers.get("X-Webhook-Event", "whatsapp.message.received")
    if event != "whatsapp.message.received":
        return "OK"

    data = request.get_json(silent=True) or {}
    if "entry" in data:
        value = data["entry"][0]["changes"][0]["value"]
        items = [(value["metadata"]["phone_number_id"], m) for m in value.get("messages", [])]
    else:
        events = data.get("data", [data])
        items = [(e["phone_number_id"], e["message"]) for e in events if "message" in e and "phone_number_id" in e]

    for number_id, msg in items:
        sender = msg.get("from", "default")
        if msg.get("type", "text") != "text":
            reply_text = "Abhi main sirf text messages padh sakta hoon. PDF summary feature jald aa raha hai!"
        else:
            text = msg.get("text", {}).get("body", "")
            reply_text = get_reply(text, sender)

        url = f"https://api.kapso.ai/meta/whatsapp/v24.0/{number_id}/messages"
        body = {
            "messaging_product": "whatsapp",
            "to": sender,
            "type": "text",
            "text": {"body": reply_text},
        }
        try:
            r = session.post(url, headers={"X-API-Key": KEY}, json=body, timeout=10)
            print("Reply status:", r.status_code, r.text)
        except requests.RequestException as e:
            print("Kapso send error:", e)

    return "OK"


if __name__ == "__main__":
    app.run(port=5000)