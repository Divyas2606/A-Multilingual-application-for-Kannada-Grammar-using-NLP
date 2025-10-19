import spacy
from googletrans import Translator

# Load the pre-trained spaCy model
nlp = spacy.load("en_core_web_sm")
translator = Translator()

# POS Tag Translation Dictionary (English to Kannada)
pos_tag_translation = {
    "NOUN": "ನಾಮಪದ",
    "ADJ": "ವಿಶೇಷಣ",
    "VERB": "ಕ್ರಿಯಾಪದ",
    "ADV": "ಕ್ರಿಯಾ ವಿಶೇಷಣ",
    "DET": "ನಿರ್ಣಾಯಕ",
    "ADP": "ಸಂಪರ್ಕೋವಾಚಕ",
    "NUM": "ಸಂಖ್ಯಾಶಬ್ದ",
    "PRON": "ಸ್ತಾನವಾಚಕ",
    "AUX": "ಸಹಾಯಕ ಕ್ರಿಯಾಪದ",
    "CCONJ": "ಯೋಚನಾಪದ",
    "SCONJ": "ಅನುದಾನಪದ",
    "PUNCT": "ಪಂಕ್ಚುವೇಷಣ",
    "INTJ": "ವಿಸ್ಮಯ ಪದ"
}

# Function to identify compound words, determinatives, and POS tags
def identify_compounds_and_determiners(text):
    # Process the text using spaCy
    doc = nlp(text)
    
    # Initialize lists to store compound words, determinatives, and POS tags
    compound_words = []
    determinatives = []
    pos_tags = []
    
    # Iterate over each token in the doc
    for token in doc:
        # Add POS tag to list
        pos_tags.append((token.text, pos_tag_translation.get(token.pos_, token.pos_)))
        
        # Identify compound words (spaCy identifies compounds with dependency relations)
        if token.dep_ == "compound":
            compound_words.append(token.text)
        
        # Identify determinatives (articles, demonstratives, quantifiers, etc.)
        if token.pos_ == "DET":
            determinatives.append(token.text)
    
    return compound_words, determinatives, pos_tags

# Function to detect the language and translate to English if needed
def translate_to_english(text):
    # Detect language
    detected_lang = translator.detect(text).lang
    print(f"Detected Language: {detected_lang}")
    
    # Translate to English if the text is in Kannada
    if detected_lang == 'kn':
        translated_text = translator.translate(text, src='kn', dest='en').text
        print(f"Translated Kannada to English: {translated_text}")
    else:
        translated_text = text
    
    return translated_text, detected_lang

# Function to translate the output back to Kannada
def translate_to_kannada(text):
    translated_text = translator.translate(text, src='en', dest='kn').text
    return translated_text

# Function to translate the compound words and determinatives to Kannada
def translate_to_kannada_list(word_list):
    translated_list = [translate_to_kannada(word) for word in word_list]
    return translated_list

# Main function to process input and give results
def process_input(text):
    # Step 1: Detect the language and translate to English if necessary
    translated_text, detected_lang = translate_to_english(text)
    
    # Step 2: Process the text for POS tags, compound words, and determinatives
    compound_words, determinatives, pos_tags = identify_compounds_and_determiners(translated_text)
    
    # Step 3: Prepare results in English
    result = {
        "compound_words": compound_words,
        "determinatives": determinatives,
        "pos_tags": pos_tags
    }
    
    # Step 4: Translate the result back to Kannada
    result_in_kannada = {
        "compound_words": translate_to_kannada_list(compound_words),
        "determinatives": translate_to_kannada_list(determinatives),
        "pos_tags": [(translate_to_kannada(word), pos_tag_translation.get(tag, tag)) for word, tag in pos_tags]
    }

    return result, result_in_kannada

# Example input
text = "ಕನ್ನಡವು ಭಾರತೀಯ ಭಾಷೆಗಳನ್ನು ಒಳಗೊಂಡಿದೆ"

# Process the input
result, result_in_kannada = process_input(text)

# Print the results
print("\nEnglish Results:")
print("Compound Words:", result["compound_words"])
print("Determinatives:", result["determinatives"])
print("POS Tags:")
for word, pos in result["pos_tags"]:
    print(f"{word}: {pos}")

print("\nKannada Translated Results:")
print("Compound Words:", result_in_kannada["compound_words"])
print("Determinatives:", result_in_kannada["determinatives"])
print("POS Tags:")
for word, pos in result_in_kannada["pos_tags"]:
    print(f"{word}: {pos}")
