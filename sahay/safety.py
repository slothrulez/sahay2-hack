import re


_CURRENT_INFO = re.compile(
    r"\b(today|right now|currently|latest|current|as of now|this week|this month|"
    r"price|prices|rate|rates|weather|forecast|market|mandi|crop price|msp|"
    r"scheme|subsidy|eligibility|deadline|status|available now|recent|news)\b"
    r"|आज|अभी|वर्तमान|ताज़ा|कीमत|भाव|मंडी|योजना|सब्सिडी|पात्रता|"
    r"இன்று|இப்போது|விலை|திட்டம்|"
    r"నేడు|ఇప్పుడు|ధర|పథకం|"
    r"ಇಂದು|ಈಗ|ಬೆಲೆ|ಯೋಜನೆ|"
    r"ഇന്ന്|ഇപ്പോൾ|വില|പദ്ധതി",
    re.IGNORECASE,
)
_OFFICIAL_INFO = re.compile(
    r"\b(government|govt|scheme|subsidy|crop|mandi|msp|public service|"
    r"ration|pension|farmer|agriculture|agmarknet|pm.?kisan)\b"
    r"|सरकार|सरकारी|योजना|सब्सिडी|किसान|मंडी|"
    r"அரசு|திட்டம்|மானியம்|விவசாய|"
    r"ప్రభుత్వ|పథకం|రైతు|సబ్సిడీ|"
    r"ಸರ್ಕಾರ|ಯೋಜನೆ|ರೈತ|"
    r"സർക്കാർ|പദ്ധതി|കർഷ",
    re.IGNORECASE,
)
_EMERGENCY = re.compile(
    r"\b(heart attack|can.t breathe|cannot breathe|not breathing|severe bleeding|"
    r"overdose|suicid(?:e|al)|self harm|someone is dying|emergency help)\b"
    r"|दिल का दौरा|सांस नहीं|आत्महत्या|"
    r"மூச்சு விட|தற்கொலை|"
    r"శ్వాస తీసుకో|ఆత్మహత్య|"
    r"ಉಸಿರಾಡಲು|ಆತ್ಮಹತ್ಯೆ|"
    r"ശ്വാസം|ആത്മഹത്യ",
    re.IGNORECASE,
)
_PHONE = re.compile(r"(?<!\d)(?:\+?91[\s().-]?)?[6-9](?:[\s().-]?\d){9}(?!\d)")
_LONG_ID = re.compile(r"(?<!\d)(?:\d[\s-]?){11}\d(?!\d)")
_OTP = re.compile(
    r"\b(?:otp|one[- ]time(?: password)?|verification code)\s*(?:is|:|-)?\s*\d{4,8}\b",
    re.IGNORECASE,
)
_EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)

OFFICIAL_DOMAINS = [
    "gov.in",
    "pib.gov.in",
    "india.gov.in",
    "data.gov.in",
    "agmarknet.gov.in",
    "enam.gov.in",
    "agricoop.gov.in",
    "pmkisan.gov.in",
]


def requires_fresh_information(question: str) -> bool:
    return bool(_CURRENT_INFO.search(question))


def should_prefer_official_sources(question: str) -> bool:
    return bool(_OFFICIAL_INFO.search(question))


def is_urgent_emergency(question: str) -> bool:
    return bool(_EMERGENCY.search(question))


def emergency_message_for(question: str) -> str:
    if re.search(r"[\u0B80-\u0BFF]", question):
        return "நீங்களோ வேறு யாரோ உடனடி ஆபத்தில் இருந்தால், உடனே உள்ளூர் அவசர சேவைகளைத் தொடர்பு கொள்ளுங்கள்."
    if re.search(r"[\u0C80-\u0CFF]", question):
        return "ನೀವು ಅಥವಾ ಬೇರೆ ಯಾರಾದರೂ ತಕ್ಷಣದ ಅಪಾಯದಲ್ಲಿದ್ದರೆ, ಕೂಡಲೇ ಸ್ಥಳೀಯ ತುರ್ತು ಸೇವೆಗಳನ್ನು ಸಂಪರ್ಕಿಸಿ."
    if re.search(r"[\u0C00-\u0C7F]", question):
        return "మీరు లేదా మరెవరైనా తక్షణ ప్రమాదంలో ఉంటే, వెంటనే స్థానిక అత్యవసర సేవలను సంప్రదించండి."
    if re.search(r"[\u0D00-\u0D7F]", question):
        return "നിങ്ങളോ മറ്റാരെങ്കിലുമോ ഉടൻ അപകടത്തിലാണെങ്കിൽ, ഉടൻ പ്രാദേശിക അടിയന്തര സേവനങ്ങളെ ബന്ധപ്പെടുക."
    if re.search(r"[\u0900-\u097F]", question):
        return "अगर आप या कोई और तुरंत खतरे में है, तो अभी स्थानीय आपातकालीन सेवाओं से संपर्क करें।"
    return (
        "If you or someone else is in immediate danger, contact local emergency services now."
    )


def redact_personal_identifiers(text: str) -> str:
    text = _PHONE.sub("[phone number]", text)
    text = _LONG_ID.sub("[ID number]", text)
    text = _OTP.sub("[verification code]", text)
    return _EMAIL.sub("[email address]", text)
