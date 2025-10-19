from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

# Guṇa Sandhi rules
guna_sandhi_rules = {
    ('ಅ', 'ಇ'): 'ಎ',
    ('ಅ', 'ಈ'): 'ಏ',
    ('ಅ', 'ಉ'): 'ಒ',
    ('ಅ', 'ಊ'): 'ಓ',
    ('ಆ', 'ಇ'): 'ಎ',
    ('ಆ', 'ಈ'): 'ಏ',
    ('ಆ', 'ಉ'): 'ಒ',
    ('ಆ', 'ಊ'): 'ಓ'
}

reverse_map = {result: (v1, v2) for (v1, v2), result in guna_sandhi_rules.items()}

def is_kannada(text):
    return all('\u0C80' <= ch <= '\u0CFF' or ch.isspace() for ch in text)

def detect_guna_sandhi(word):
    word = word.strip()
    candidates = []

    for i in range(1, len(word)):
        ch = word[i]
        if ch in reverse_map:
            v1, v2 = reverse_map[ch]
            part1 = word[:i]
            part2 = word[i:]
            candidates.append({
                "split": f"{part1} + {part2}",
                "guna_combination": f"{v1} + {v2} → {ch}"
            })

    if not candidates:
        return f"❌ '{word}' does not appear to be formed by Guṇa Sandhi."

    response = f"✅ '{word}' **may** be a Guṇa Sandhi word:\n"
    for c in candidates:
        response += f"- Possible split: {c['split']} ({c['guna_combination']})\n"
    return response

# Manual fix for mis-transliterated characters
def fix_transliteration(word):
    word = word.replace('ಱ', 'ರ')  # Replace wrong 'ra' character
    return word

# Main program loop
while True:
    user_input = input("🔡 Enter a word (Kannada or English, or type 'exit'): ").strip()
    if user_input.lower() == 'exit':
        break

    try:
        if is_kannada(user_input):
            processed = user_input
        else:
            # Transliterate from IAST/ITRANS/DEVANAGARI-style Roman to Kannada
            processed = transliterate(user_input, sanscript.ITRANS, sanscript.KANNADA)
            print(f"🔤 Phonetic Transliteration to Kannada: {processed}")

        # Apply manual fix to transliterated word
        processed = fix_transliteration(processed)

        result = detect_guna_sandhi(processed)
        print(result)

    except Exception as e:
        print("⚠️ Error:", e)
    print("-" * 50)
