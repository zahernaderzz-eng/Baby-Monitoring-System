# utils.py
import re
import json

def normalize_arabic(text):
    text = re.sub("[إأآا]", "ا", text)
    text = re.sub("ى", "ي", text)
    text = re.sub("ؤ", "و", text)
    text = re.sub("ئ", "ي", text)
    text = re.sub("ة", "ه", text)
    text = re.sub("گ", "ك", text)
    return text

def clean_text(text):
    text = text.lower()
    text = normalize_arabic(text)
    text = re.sub(r'[^\w\s]', '', text)
    return text

def tokenize(text):
    text = clean_text(text)
    return text.split()

def load_vocab():
    with open("data/vocab.json", "r", encoding="utf-8") as f:
        return json.load(f)
