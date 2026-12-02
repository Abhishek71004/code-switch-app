from typing import Optional

DEVANAGARI = {
    "aaj": "आज", "paani": "पानी", "mera": "मेरा", "mujhe": "मुझे",
    "bahut": "बहुत", "hai": "है", "kal": "कल", "college": "कॉलेज",
}
BENGALI = {"ami": "আমি", "amar": "আমার", "tomorrow": "আগামীকাল"}


def transliterate_word(word: str) -> Optional[str]:
    lower = word.lower()
    if lower in DEVANAGARI:
        return DEVANAGARI[lower]
    if lower in BENGALI:
        return BENGALI[lower]
    return None
