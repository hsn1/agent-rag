import re
import nltk

# First run once (only if not installed locally):
# nltk.download("punkt")

from nltk.tokenize import word_tokenize

def clean_answer(text: str) -> str:
    # Remove duplicate spaces
    text = re.sub(r"\s+", " ", text)

    # Force spaces between lowercase-uppercase, digits-letters, etc.
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    text = re.sub(r"([a-zA-Z])(\d)", r"\1 \2", text)
    text = re.sub(r"(\d)([a-zA-Z])", r"\1 \2", text)

    # Tokenize into words
    tokens = word_tokenize(text)

    # Join back properly spaced
    return " ".join(tokens)

# Example
bad = "Tower , awrought-ironlatticetower , isagloballyrecognizedsymbolof Parir , itsthetheworldfor41years . Itfeaturesthetaurantsantheworldfor41year"
print(clean_answer(bad))
