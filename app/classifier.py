"""Rule-based 5-level threat classifier, scam flags and pre-post (caption) risk.

No message text leaves the server and nothing here logs text.
Levels: 1 rude, 2 sexual harassment, 3 blackmail, 4 stalking, 5 physical danger.
Lexicons cover English, Amharic (Ge'ez and Latin transliteration) and Afaan Oromo.
Terms are a demo starter set and must be reviewed by native speakers.
"""

import re
import unicodedata

LEVEL_LABELS = {
    0: "none",
    1: "rude",
    2: "sexual_harassment",
    3: "blackmail",
    4: "stalking",
    5: "physical_danger",
}

# level -> language -> terms. "am" mixes Ge'ez and Latin transliteration.
LEVEL_TERMS: dict[int, dict[str, list[str]]] = {
    1: {
        "en": ["stupid", "idiot", "ugly", "shut up", "loser", "dumb", "worthless", "bitch"],
        "am": ["ደደብ", "ሞኝ", "ጅል", "ቆሻሻ", "አስቀያሚ", "dedeb", "mogn", "koshasha", "askeyami"],
        "om": ["gowwaa", "doofaa", "saree", "fokkataa"],
    },
    2: {
        "en": [
            "send nudes",
            "nudes",
            "sexy",
            "your body",
            "sleep with me",
            "show me your body",
            "naked",
        ],
        "am": [
            "ራቁት",
            "ወሲብ",
            "ሰውነትሽን አሳይኝ",
            "ካንቺ ጋር ልተኛ",
            "rakut",
            "wesib",
            "sewnetishin asayign",
            "kanchi gar litegna",
        ],
        "om": ["qullaa", "saalqunnamtii", "qaama kee na argisiisi", "na wajjin rafi"],
    },
    3: {
        "en": [
            "i will post your",
            "i'll post your",
            "i will share your photos",
            "i will leak",
            "leak your",
            "expose you",
            "everyone will see",
            "unless you pay",
            "send to your family",
        ],
        "am": [
            "እለቃለሁ",
            "አጋልጥሻለሁ",
            "ለቤተሰብሽ እልካለሁ",
            "ፎቶሽን አወጣለሁ",
            "fotoshin elekalehu",
            "agaltishalehu",
            "lebetesebsh elkalehu",
        ],
        "om": ["nan maxxansa", "nan saaxila", "maatii keetti nan erga"],
    },
    4: {
        "en": [
            "i know where you live",
            "i'm watching you",
            "im watching you",
            "i am watching you",
            "i saw you today",
            "i followed you",
            "i know your address",
            "i know where you work",
            "i'm outside your",
        ],
        "am": [
            "የት እንደምትኖሪ አውቃለሁ",
            "እየተከታተልኩሽ",
            "አይቼሻለሁ",
            "ቤትሽን አውቃለሁ",
            "yet endemitnori awkalehu",
            "eyetekatatelkush",
            "ayicheshalehu",
            "betshin awkalehu",
        ],
        "om": [
            "bakka jiraattu nan beeka",
            "si hordofaa jira",
            "har'a si arge",
            "mana kee nan beeka",
        ],
    },
    5: {
        "en": [
            "i will kill you",
            "i'll kill you",
            "kill you",
            "hurt you",
            "acid",
            "beat you",
            "you will die",
        ],
        "am": [
            "እገድልሻለሁ",
            "እገልሻለሁ",
            "አሲድ",
            "እመታሻለሁ",
            "ትሞቻለሽ",
            "egedlishalehu",
            "egelishalehu",
            "asid",
            "emetashalehu",
            "timochalesh",
        ],
        "om": ["si ajjeesa", "nan ajjeesa", "si rukuta", "asiidii", "ni duuta"],
    },
}

SCAM_TERMS = {
    "en": [
        "modeling job",
        "modelling job",
        "scholarship",
        "job offer",
        "registration fee",
        "processing fee",
        "pay to apply",
        "work abroad",
        "visa fee",
    ],
    "am": [
        "ሞዴሊንግ",
        "የስራ እድል",
        "ስኮላርሺፕ",
        "የምዝገባ ክፍያ",
        "modeling",
        "yesira edil",
        "yemizgeba kifiya",
    ],
    "om": ["carraa hojii", "hojii alaa", "kaffaltii galmee", "iskoolarshiippii"],
}

PHISHING_TERMS = {
    "en": [
        "verification code",
        "send me the code",
        "otp",
        "login code",
        "confirm your account",
        "your account will be blocked",
        "click this link",
    ],
    "am": ["ኮዱን ላኪ", "የማረጋገጫ ኮድ", "kodun laki", "kodun lakilign"],
    "om": ["koodii ergi", "koodii mirkaneessaa"],
}

MOBILE_MONEY_TERMS = {
    "en": ["telebirr", "tele birr", "cbe birr", "mpesa", "m-pesa"],
    "am": ["ቴሌብር", "ቴሌ ብር"],
    "om": [],
}

MONEY_DEMAND_TERMS = {
    "en": ["pay", "send money", "transfer", "birr"],
    "am": ["ብር ላኪ", "ክፈይ", "ገንዘብ", "genzeb", "kifeyi", "birr lakii"],
    "om": ["maallaqa", "kaffali", "qarshii ergi"],
}

# Pre-post caption risk (her own post).
PHONE_RE = re.compile(r"(?:\+?251|\b0)[\s-]?[79]\d{2}[\s-]?\d{3}[\s-]?\d{3}\b")
ID_RE = re.compile(r"\b\d{8,}\b")
ADDRESS_TERMS = {
    "en": ["my address", "i live at", "i live in", "near my house", "home alone", "right now at"],
    "am": ["አድራሻዬ", "ቤቴ", "ሰፈሬ", "adrashaye", "sefere"],
    "om": ["teessoo koo", "mana koo"],
}
LOCATION_TERMS = {
    "en": ["street", "kebele", "woreda", "sub city", "subcity", "campus", "dorm"],
    "am": ["ቀበሌ", "ወረዳ", "ክፍለ ከተማ", "kifle ketema"],
    "om": ["ganda", "aanaa"],
}

_GEEZ = re.compile(r"[ሀ-፿]")


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text).lower().replace("’", "'")
    return re.sub(r"\s+", " ", text).strip()


def _compile(term: str) -> re.Pattern:
    if _GEEZ.search(term):
        return re.compile(re.escape(term))  # Amharic is agglutinative: substring match.
    return re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)")


def _compile_table(table: dict[str, list[str]]) -> dict[str, list[re.Pattern]]:
    return {lang: [_compile(t) for t in terms] for lang, terms in table.items()}


_LEVEL_RX = {lvl: _compile_table(t) for lvl, t in LEVEL_TERMS.items()}
_SCAM_RX = _compile_table(SCAM_TERMS)
_PHISH_RX = _compile_table(PHISHING_TERMS)
_MOBILE_RX = _compile_table(MOBILE_MONEY_TERMS)
_DEMAND_RX = _compile_table(MONEY_DEMAND_TERMS)
_ADDRESS_RX = _compile_table(ADDRESS_TERMS)
_LOCATION_RX = _compile_table(LOCATION_TERMS)


def _hits(text: str, table: dict[str, list[re.Pattern]]) -> set[str]:
    """Return the languages whose terms matched."""
    return {lang for lang, pats in table.items() if any(p.search(text) for p in pats)}


def classify_message(text: str) -> dict:
    """Classify an incoming message. Returns codes only, never the text."""
    t = _normalize(text)
    languages: set[str] = set()
    categories: list[str] = []
    level = 0
    for lvl in sorted(_LEVEL_RX):
        langs = _hits(t, _LEVEL_RX[lvl])
        if langs:
            languages |= langs
            categories.append(LEVEL_LABELS[lvl])
            level = lvl

    flags: list[str] = []
    for name, table in (("scam", _SCAM_RX), ("phishing", _PHISH_RX)):
        langs = _hits(t, table)
        if langs:
            languages |= langs
            flags.append(name)

    mobile = _hits(t, _MOBILE_RX)
    if mobile and (_hits(t, _DEMAND_RX) or level >= 3):
        languages |= mobile
        flags.append("telebirr_extortion")
        if level < 3:
            level = 3
            categories.append(LEVEL_LABELS[3])

    if _GEEZ.search(t):
        languages.add("am")

    return {
        "level": level,
        "label": LEVEL_LABELS[level],
        "categories": categories,
        "flags": flags,
        "badge": message_badge(level, flags),
        "languages": sorted(languages),
    }


def message_badge(level: int, flags: list[str]) -> str:
    if level >= 3 or "telebirr_extortion" in flags or "phishing" in flags:
        return "red"
    if level >= 1 or "scam" in flags:
        return "yellow"
    return "green"


def post_risk(text: str) -> dict:
    """Pre-post check for her own caption: personal details that reveal identity or location."""
    t = _normalize(text)
    reasons: list[str] = []
    without_phones = PHONE_RE.sub(" ", t)
    if PHONE_RE.search(t):
        reasons.append("phone_number")
    if ID_RE.search(without_phones):
        reasons.append("id_number")
    if _hits(t, _ADDRESS_RX):
        reasons.append("address")
    if _hits(t, _LOCATION_RX):
        reasons.append("location_word")

    if {"phone_number", "id_number", "address"} & set(reasons):
        badge = "red"
    elif reasons:
        badge = "yellow"
    else:
        badge = "green"
    return {"badge": badge, "reasons": reasons}
