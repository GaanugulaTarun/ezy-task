import re
from typing import Dict, Any, List
from backend.utils.helpers import normalize_text

NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
    "ఒకటి": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "ఐదు": 5,
    "ఆరు": 6, "ఏడు": 7, "ఎనిమిది": 8, "తొమ్మిది": 9, "పది": 10,
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5,
    "छह": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10
}

BUSINESS_ALIASES = [
    ("Grocery shop", ["grocery", "kirana", "కిరాణా", "किराना", "shop"]),
    ("Food shop", ["food shop", "restaurant", "hotel", "ఆహార దుకాణం", "खाने की दुकान"]),
    ("Rice or flour mill", ["rice mill", "flour mill", "రైస్ మిల్", "పిండి మిల్లు", "రాఇస్ మిల్", "आटा मिल"]),
    ("Workshop", ["workshop", "వర్క్‌షాప్", "वर्कशॉप"]),
    ("Farm or dairy", ["farm", "dairy", "వ్యవసాయం", "డెయిరీ", "डेयरी", "फार्म"]),
    ("Other", ["other", "ఇతర", "अन्य"])
]

ROOF_ALIASES = [
    ("Good roof space", ["good roof", "large roof", "plenty of roof", "మంచి పైకప్పు", "अच्छी छत"]),
    ("Some roof space", ["some roof", "medium roof", "కొంత పైకప్పు", "कुछ छत"]),
    ("Very little roof space", ["very little roof", "small roof", "చాలా తక్కువ", "बहुत कम"]),
    ("Not sure", ["not sure", "don t know", "తెలియదు", "पता नहीं"])
]

def extract_number(text: str) -> float:
    """Extract numeric digit or number word from text transcript."""
    norm = normalize_text(text)
    match = re.search(r'\b\d+(?:\.\d+)?\b', norm)
    if match:
        return float(match.group(0))

    for word, val in NUMBER_WORDS.items():
        if word in norm:
            return float(val)

    return None

def process_voice_input(transcript: str, question_type: str, lang: str = "en-IN") -> Dict[str, Any]:
    norm = normalize_text(transcript)
    if not norm:
        return {"success": False, "question_type": question_type, "extracted_value": None, "message": "Empty voice transcript."}

    if question_type == "business":
        for biz_name, aliases in BUSINESS_ALIASES:
            if any(alias in norm for alias in aliases):
                return {"success": True, "question_type": question_type, "extracted_value": biz_name, "message": f"Recognized business: {biz_name}"}
        return {"success": False, "question_type": question_type, "extracted_value": None, "message": "Business type not matched."}

    elif question_type == "bill":
        num = extract_number(norm)
        if num is not None:
            return {"success": True, "question_type": question_type, "extracted_value": num, "message": f"Recognized monthly bill: Rs.{num}"}
        return {"success": False, "question_type": question_type, "extracted_value": None, "message": "Bill amount not detected."}

    elif question_type == "solar":
        yes_words = ["yes", "yeah", "have solar", "solar ఉంది", "ఉంది", "అవును", "हाँ", "हां", "है"]
        no_words = ["no", "don t have", "లేదు", "లేవు", "కాదు", "नहीं", "नहीं है"]
        if any(w in norm for w in yes_words):
            return {"success": True, "question_type": question_type, "extracted_value": "yes", "message": "Solar choice: Yes"}
        elif any(w in norm for w in no_words):
            return {"success": True, "question_type": question_type, "extracted_value": "no", "message": "Solar choice: No"}
        return {"success": False, "question_type": question_type, "extracted_value": None, "message": "Solar choice not recognized."}

    elif question_type == "roof":
        for roof_val, aliases in ROOF_ALIASES:
            if any(alias in norm for alias in aliases):
                return {"success": True, "question_type": question_type, "extracted_value": roof_val, "message": f"Recognized roof space: {roof_val}"}
        return {"success": False, "question_type": question_type, "extracted_value": None, "message": "Roof space option not matched."}

    return {"success": True, "question_type": question_type, "extracted_value": norm, "message": "Processed transcript text."}
