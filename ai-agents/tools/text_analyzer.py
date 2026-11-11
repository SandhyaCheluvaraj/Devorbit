

def text_analyzer(text: str) -> dict:
    """Analyze text and return basic statistics."""

    words = text.split()

    return {
        "word_count": len(words),
        "character_count": len(text),
        "sentence_count": sum(
            text.count(symbol) for symbol in ".!?"
        ),
    }
