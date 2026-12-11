"""
test_keys.py - Verify all translation keys exist in every supported language.
"""

import sys

from translations import SUPPORTED_LANGUAGES, translations

missing = 0
for key, values in translations.items():
    for lang in SUPPORTED_LANGUAGES:
        if lang not in values or not values[lang].strip():
            print(f"Missing or empty translation for lang '{lang}' in key '{key}'")
            missing += 1

if missing == 0:
    print(f"OK: all {len(translations)} keys verified across {', '.join(SUPPORTED_LANGUAGES)}.")
    sys.exit(0)
else:
    print(f"Found {missing} missing translations.")
    sys.exit(1)
