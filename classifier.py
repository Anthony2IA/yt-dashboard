"""
Channel classifier — keyword patterns + manual overrides.
"""
import re
import json
import os

OVERRIDES_PATH = os.path.join(os.path.dirname(__file__), 'channel_overrides.json')

KEYWORD_PATTERNS = {
    'Pub/Marque': [
        r'(samsung|huawei|xiaomi|oppo|orange\b|sfr|bouygues|free mobile)',
        r'(coca.cola|pepsi|nestlé|danone|loreal|nike\s|adidas\s)',
        r'(playstation\s+france|xbox\s+france|nintendo\s+france)',
        r'(booking|mcdonald|amazon|adobe|cadillac|mutti)',
    ],
    'Musique': [
        r'(music|records|vevo$|karaoke|lyrics|beats|prod\.|remix)',
        r'(officiel|clip officiel|topic$)',
    ],
    'Gaming': [
        r'(gaming|gamer|plays|gameplay|esport|speedrun|twitch)',
        r'(minecraft|fortnite|tarkov|valorant|league of legends)',
    ],
    'Science': [
        r'(science|physics|chemistry|biolog|astro|quantum|lab\b)',
        r'(scientifique|physique|chimie|spatial|cosmos)',
    ],
    'Tech': [
        r'(tech|coding|programming|developer|devops|startup)',
        r'(informatique|développeur|numérique)',
    ],
    'Éducation': [
        r'(education|tutorial|cours|maths|learn|professor|university)',
        r'(formation|école|prépa|licence|master|examen)',
    ],
    'Actualités': [
        r'(news|journal|actu|presse|info\b|média|report)',
        r'(politique|élection|présidentiel|débat)',
    ],
    'Sport': [
        r'(sport|football|soccer|basket|tennis|rugby|f1\b|moto\b)',
        r'(fitness|musculation|crossfit|running)',
    ],
    'Lifestyle': [
        r'(lifestyle|fashion|mode|cuisine|recette|voyage|travel)',
        r'(sneaker|streetwear|beauty|food)',
    ],
    'Finance': [
        r'(finance|invest|trading|bourse|crypto|argent|patrimoine)',
        r'(immobilier|épargne|banque)',
    ],
}

CATEGORIES = [
    'Divertissement', 'Science', 'Tech', 'Gaming', 'Éducation',
    'Musique', 'Actualités', 'Finance', 'Culture & Société',
    'Sport', 'Lifestyle', 'Pub/Marque'
]

CATEGORY_COLORS = {
    'Divertissement': '#6366f1',
    'Science': '#06b6d4',
    'Tech': '#8b5cf6',
    'Gaming': '#ef4444',
    'Éducation': '#f59e0b',
    'Musique': '#ec4899',
    'Actualités': '#3b82f6',
    'Finance': '#10b981',
    'Culture & Société': '#f97316',
    'Sport': '#14b8a6',
    'Lifestyle': '#a855f7',
    'Pub/Marque': '#6b7280',
}


def load_overrides():
    """Load manual channel overrides from JSON."""
    if os.path.exists(OVERRIDES_PATH):
        with open(OVERRIDES_PATH, 'r') as f:
            return json.load(f)
    return {}


def save_overrides(overrides):
    """Save manual overrides to JSON."""
    with open(OVERRIDES_PATH, 'w') as f:
        json.dump(overrides, f, ensure_ascii=False, indent=2)


def classify_channel(channel_name, overrides=None):
    """Classify a single channel. Priority: override > keyword > Divertissement."""
    if overrides and channel_name in overrides:
        return overrides[channel_name]

    name_lower = channel_name.lower()
    for category, patterns in KEYWORD_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, name_lower, re.IGNORECASE):
                return category

    return 'Divertissement'


def classify_all(channel_names):
    """Classify a list of channel names. Returns dict {channel: category}."""
    overrides = load_overrides()
    result = {}
    for name in channel_names:
        result[name] = classify_channel(name, overrides)
    return result
