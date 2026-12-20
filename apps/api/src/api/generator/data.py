"""Curated music-theory reference data for the prompt generator.

Every entry is fixed reference data, never model output: each raga carries its authentic
arohanam/avarochanam and gamaka notes, each tala its beat cycle. Sargam uses the Carnatic
note names (S R1 R2 G1 G2 G3 M1 M2 P D1 D2 N1 N2 N3 S); Hindustani ragas use Sa Re Ga Ma Pa
Dha Ni Sa with ``komal`` (flat) and `` tivra`` (sharp) markers inline.

Prompt scaffold labels, region names, mood names and language names are translated into the
three UI languages. Proper nouns (ragas, talas, genres, instruments, rasas, keys) keep their
standard transliteration in every language, as they appear on music platforms.
"""

from dataclasses import dataclass

LANGUAGES = ("English", "Malayalam", "Hindi")


@dataclass(frozen=True)
class Raga:
    name: str
    tradition: str  # Carnatic | Hindustani
    arohana: str
    avarohana: str
    gamaka: str  # the notes that carry gamakam, language-neutral


RAGAS = (
    Raga(
        name="Mohanam",
        tradition="Carnatic",
        arohana="S R2 G3 P S",
        avarohana="S P G3 R2 S",
        gamaka="R2, G3",
    ),
    Raga(
        name="Kalyani",
        tradition="Carnatic",
        arohana="S R2 G3 M2 P D2 N3 S",
        avarohana="S N3 D2 P M2 G3 R2 S",
        gamaka="N3, D2",
    ),
    Raga(
        name="Shankarabharanam",
        tradition="Carnatic",
        arohana="S R2 G3 M1 P D2 N3 S",
        avarohana="S N3 D2 P M1 G3 R2 S",
        gamaka="G3, N3",
    ),
    Raga(
        name="Bhairavi",
        tradition="Carnatic",
        arohana="S R2 G2 M1 P D1 N2 S",
        avarohana="S N2 D1 P M1 G2 R2 S",
        gamaka="N2, D1",
    ),
    Raga(
        name="Hindolam",
        tradition="Carnatic",
        arohana="S G2 M1 D1 N2 S",
        avarohana="S N2 D1 M1 G2 S",
        gamaka="D1",
    ),
    Raga(
        name="Madhyamavati",
        tradition="Carnatic",
        arohana="S R2 G3 M1 P N3 S",
        avarohana="S N3 P M1 G3 R2 S",
        gamaka="N3",
    ),
    Raga(
        name="Yaman",
        tradition="Hindustani",
        arohana="Sa Re Ga Ma(tivra) Pa Dha Ni Sa",
        avarohana="Sa Ni Dha Pa Ma(tivra) Ga Re Sa",
        gamaka="Ni, Ma(tivra)",
    ),
    Raga(
        name="Bhairava",
        tradition="Hindustani",
        arohana="Sa komal Re Ga Ma Pa komal Dha Ni Sa",
        avarohana="Sa Ni komal Dha Pa Ma Ga komal Re komal Sa",
        gamaka="komal Re, komal Dha",
    ),
    Raga(
        name="Todi",
        tradition="Hindustani",
        arohana="Sa komal Re komal Ga Ma(tivra) Pa komal Dha Ni Sa",
        avarohana="Sa Ni komal Dha Pa Ma(tivra) Ga komal Re komal Sa",
        gamaka="Ma(tivra), komal Re",
    ),
    Raga(
        name="Darbari Kanada",
        tradition="Hindustani",
        arohana="Sa komal Re Ga Ma Pa komal Dha Ni Sa",
        avarohana="Sa Ni komal Dha Pa Ma Ga komal Re komal Sa",
        gamaka="Pa, komal Dha",
    ),
    Raga(
        name="Kafi",
        tradition="Hindustani",
        arohana="Sa komal Re Ga Ma Pa Dha komal Ni Sa",
        avarohana="Sa komal Ni Dha Pa Ma Ga komal Re Sa",
        gamaka="komal Ni, komal Re",
    ),
)


@dataclass(frozen=True)
class Tala:
    name: str
    beats: int
    pattern: str


TALAS = (
    Tala(name="Adi", beats=8, pattern="4 + 2 + 2"),
    Tala(name="Misra Chapu", beats=7, pattern="3 + 4"),
    Tala(name="Khanda Chapu", beats=5, pattern="2 + 3"),
    Tala(name="Panchari", beats=6, pattern="6"),
)


@dataclass(frozen=True)
class Genre:
    name: str
    bpm_min: int
    bpm_max: int


GENRES = (
    Genre(name="House", bpm_min=118, bpm_max=126),
    Genre(name="EDM", bpm_min=128, bpm_max=140),
    Genre(name="Cyberpunk", bpm_min=100, bpm_max=118),
    Genre(name="Trap", bpm_min=130, bpm_max=150),
    Genre(name="Lo-Fi", bpm_min=70, bpm_max=90),
    Genre(name="Techno", bpm_min=128, bpm_max=135),
    Genre(name="Synthwave", bpm_min=100, bpm_max=115),
)

REGIONS = ("Kerala", "Tamil Nadu", "Karnataka", "North India", "Punjab", "Bengal", "Global")

MOODS = ("peaceful", "energetic", "intense", "dreamy", "mystical", "celebratory")

# The nine rasas of the Natya Shastra.
RASAS = (
    "Sringara",
    "Hasya",
    "Karuna",
    "Raudra",
    "Veera",
    "Bhayanaka",
    "Bibhatsa",
    "Adbhuta",
    "Shanta",
)

KEYS = (
    "C Minor",
    "D Minor",
    "E Minor",
    "F Minor",
    "F# Minor",
    "G Minor",
    "A Minor",
    "B Minor",
    "C Major",
    "D Major",
    "E Major",
    "G Major",
    "A Major",
)

# Rule of Three: each arrangement layer blends one traditional and one electronic voice,
# mirroring how an Indian classical ensemble layers percussion, melodic lead and drone.
RHYTHM_TRADITIONAL = ("Chenda", "Mridangam", "Thavil", "Kanjira", "Ghatam", "Tabla")
RHYTHM_ELECTRONIC = ("808", "Drum Machine", "Glitch Percussion")
LEAD_TRADITIONAL = ("Veena", "Bansuri", "Nadaswaram", "Sarod", "Sitar", "Carnatic Violin")
LEAD_ELECTRONIC = ("Synth Lead", "Cyber Lead")
BED_TRADITIONAL = ("Tanpura", "Shruti Box", "Harmonium")
BED_ELECTRONIC = ("Ambient Pads", "Drone Texture")

LAYERS = {
    "rhythm": (RHYTHM_TRADITIONAL, RHYTHM_ELECTRONIC),
    "lead": (LEAD_TRADITIONAL, LEAD_ELECTRONIC),
    "bed": (BED_TRADITIONAL, BED_ELECTRONIC),
}

BPM_MIN, BPM_MAX = 40, 200

TEXT = {
    "English": {
        "fusion_instrumental": "fusion instrumental",
        "raga": "Raga",
        "tala": "Tala",
        "beats": "beats",
        "rhythm": "Rhythm",
        "lead": "Lead",
        "bed": "Bed",
        "mood": "Mood",
        "rasa": "Rasa",
        "language": "Language",
        "arohana": "Arohana",
        "avarohana": "Avarohana",
        "gamaka": "Gamaka",
    },
    "Malayalam": {
        "fusion_instrumental": "ഫ്യൂഷൻ ഇൻസ്ട്രുമെന്റൽ",
        "raga": "രാഗം",
        "tala": "താളം",
        "beats": "ബീറ്റ്സ്",
        "rhythm": "രിഥം",
        "lead": "ലീഡ്",
        "bed": "ബെഡ്",
        "mood": "മൂഡ്",
        "rasa": "രസം",
        "language": "ഭാഷ",
        "arohana": "ആരോഹണം",
        "avarohana": "അവരോഹണം",
        "gamaka": "ഗമകം",
    },
    "Hindi": {
        "fusion_instrumental": "फ्यूज़न इंस्ट्रुमेंटल",
        "raga": "राग",
        "tala": "ताल",
        "beats": "बीट्स",
        "rhythm": "रिदम",
        "lead": "लीड",
        "bed": "बेड",
        "mood": "मूड",
        "rasa": "रस",
        "language": "भाषा",
        "arohana": "आरोहण",
        "avarohana": "अवरोहण",
        "gamaka": "गमक",
    },
}

REGION_NAMES = {
    "English": {
        "Kerala": "Kerala",
        "Tamil Nadu": "Tamil Nadu",
        "Karnataka": "Karnataka",
        "North India": "North India",
        "Punjab": "Punjab",
        "Bengal": "Bengal",
        "Global": "Global",
    },
    "Malayalam": {
        "Kerala": "കേരളം",
        "Tamil Nadu": "തമിഴ്‌നാട്",
        "Karnataka": "കർണാടക",
        "North India": "ഉത്തര ഇന്ത്യ",
        "Punjab": "പഞ്ചാബ്",
        "Bengal": "ബംഗാൾ",
        "Global": "ആഗോളം",
    },
    "Hindi": {
        "Kerala": "केरल",
        "Tamil Nadu": "तमिलनाडु",
        "Karnataka": "कर्नाटक",
        "North India": "उत्तरी भारत",
        "Punjab": "पंजाब",
        "Bengal": "बंगाल",
        "Global": "वैश्विक",
    },
}

MOOD_NAMES = {
    "English": {
        "peaceful": "peaceful",
        "energetic": "energetic",
        "intense": "intense",
        "dreamy": "dreamy",
        "mystical": "mystical",
        "celebratory": "celebratory",
    },
    "Malayalam": {
        "peaceful": "ശാന്തമായ",
        "energetic": "ഊർജ്ജസ്വലമായ",
        "intense": "തീവ്രമായ",
        "dreamy": "സ്വപ്നതുല്യമായ",
        "mystical": "നിഗൂഢമായ",
        "celebratory": "ആഘോഷപരമായ",
    },
    "Hindi": {
        "peaceful": "शांत",
        "energetic": "ऊर्जावान",
        "intense": "तीव्र",
        "dreamy": "स्वप्निल",
        "mystical": "रहस्यमयी",
        "celebratory": "उत्सवपूर्ण",
    },
}

LANGUAGE_NAMES = {
    "English": {"English": "English", "Malayalam": "Malayalam", "Hindi": "Hindi"},
    "Malayalam": {"English": "ഇംഗ്ലീഷ്", "Malayalam": "മലയാളം", "Hindi": "ഹിന്ദി"},
    "Hindi": {"English": "अंग्रेज़ी", "Malayalam": "मलयालम", "Hindi": "हिन्दी"},
}
