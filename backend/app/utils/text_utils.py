"""Text utilities: word-count enforcement, script checks, and URL fetching helpers."""

from __future__ import annotations

import re
import unicodedata
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup


def count_words(text: str) -> int:
    tokens = [t for t in re.split(r"\s+", text.strip()) if t]
    return len(tokens)


def truncate_to_max_words(text: str, max_words: int = 12) -> str:
    tokens = [t for t in re.split(r"\s+", text.strip()) if t]
    if len(tokens) <= max_words:
        return " ".join(tokens)
    trimmed = " ".join(tokens[:max_words]).rstrip(",;:-")
    return trimmed


def validate_script_integrity(text: str, language: str) -> tuple[bool, str]:
    """Verify text has no replacement characters or broken control sequences."""
    if "\ufffd" in text:
        return False, "Contains replacement character (U+FFFD)"
    if language == "hi":
        devanagari_chars = sum(1 for ch in text if "\u0900" <= ch <= "\u097F")
        if devanagari_chars == 0:
            return False, "Hindi selected but no Devanagari characters detected"
        # Check for isolated leading/broken combining marks at word start
        for word in text.split():
            if word and unicodedata.category(word[0]) in ("Mn", "Mc"):
                return False, f"Broken Devanagari combining mark at start of '{word}'"
        return True, f"Valid Devanagari Unicode ({devanagari_chars} chars)"
    if language == "ta":
        tamil_chars = sum(1 for ch in text if "\u0B80" <= ch <= "\u0BFF")
        if tamil_chars == 0:
            return False, "Tamil selected but no Tamil characters detected"
        return True, f"Valid Tamil Unicode ({tamil_chars} chars)"
    return True, "Valid UTF-8 English text"


def extract_article_text_from_url(url: str) -> tuple[bool, str, str]:
    """
    Safely fetch public article text via HTTP GET (no browser JS execution).
    Returns (success, extracted_text, message).
    """
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False, "", "Please provide a valid http:// or https:// news/advisory URL."

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; EnfoldAI-ScamStudio/1.0; +https://enfold.ai)"
        }
        with httpx.Client(timeout=10.0, follow_redirects=True, max_redirects=3) as client:
            resp = client.get(url, headers=headers)
            resp.raise_for_status()
            content_type = resp.headers.get("content-type", "").lower()
            if "text/html" not in content_type and "text/plain" not in content_type:
                return False, "", "URL did not return readable article text. Please paste the article text directly."

            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "noscript", "iframe", "svg", "nav", "footer"]):
                tag.decompose()
            title = soup.title.string.strip() if soup.title and soup.title.string else ""
            paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all(["h1", "h2", "p", "li"])]
            cleaned = "\n".join(line for line in paragraphs if len(line) > 20)
            combined = f"{title}\n\n{cleaned}".strip() if title else cleaned.strip()
            if len(combined) < 40:
                return False, "", "Could not extract enough readable text from this URL. Please paste the article text directly."
            return True, combined[:8000], "Article text extracted safely."
    except Exception as exc:
        return False, "", f"Could not fetch URL safely ({type(exc).__name__}). Please paste the article text instead."
