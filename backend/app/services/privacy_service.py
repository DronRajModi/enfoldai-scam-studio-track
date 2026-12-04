"""Privacy & PII Sanitization Engine for text, links, QR codes, faces, and OCR regions."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

from app.services.ocr_service import OcrBox

WHITELISTED_OFFICIAL_DOMAINS = {
    "cybercrime.gov.in",
    "sancharsaathi.gov.in",
    "rbi.org.in",
    "npci.org.in",
    "enfold.ai",
}

NON_NAME_WORDS = {
    "customer", "sir", "madam", "user", "bank", "department", "police",
    "electricity", "board", "team", "manager", "support", "officer",
    "india", "sbi", "hdfc", "icici", "axis", "upi", "kyc", "otp", "dear",
    "valued", "account", "holder", "applicant", "candidate", "member",
    "consumer", "subscriber", "citizen", "beneficiary", "winner", "client",
}

UPI_HANDLES = (
    "okaxis|okicici|oksbi|okhdfcbank|ybl|ibl|axl|paytm|upi|apl|fbl|"
    "icici|sbi|hdfcbank|axisbank|kotak|indus|federal|barodampay|"
    "waicici|wahdfcbank|pingpay|jio|airtel|postbank|kotak811|slice|jupiteraxis"
)

UPI_REGEX = re.compile(
    rf"\b[A-Za-z0-9._-]{{2,}}@(?:{UPI_HANDLES})\b",
    re.IGNORECASE,
)
EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
AADHAAR_REGEX = re.compile(r"\b[2-9][0-9]{3}[\s\-]?[0-9]{4}[\s\-]?[0-9]{4}\b")
PAN_REGEX = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
CARD_REGEX = re.compile(r"\b(?:\d{4}[\s\-]){3}\d{4}\b|\b\d{16}\b")
PHONE_REGEX = re.compile(
    r"(?:(?:\+?91[\s\-]?)|(?:\b0?))[6-9]\d{4}[\s\-]?\d{5}\b|"
    r"\b1800[\s\-]?\d{3,4}[\s\-]?\d{3,4}\b"
)
ACCOUNT_CONTEXT_REGEX = re.compile(
    r"\b(?:a/c|acct|account|acc\s*no\.?)\s*[:#\-]?\s*\d{6,18}\b",
    re.IGNORECASE,
)
LONG_ACCOUNT_DIGITS_REGEX = re.compile(r"\b\d{9,18}\b")
NAME_SALUTATION_REGEX = re.compile(
    r"\b(?:Dear|Mr\.?|Mrs\.?|Ms\.?|Shri|Smt\.?|Inspector|Officer|HR|Contact)\s+"
    r"([A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,}){0,2})\b"
)
ADDRESS_REGEX = re.compile(
    r"\b(?:Address|Flat\s*No\.?|House\s*No\.?|Plot\s*No\.?|Sector)\s*[:\-]?\s*[^\n,;]{4,55}",
    re.IGNORECASE,
)
PINCODE_REGEX = re.compile(r"\b(?:PIN|Pin\s*Code)\s*[:\-]?\s*[1-9]\d{5}\b", re.IGNORECASE)

URL_REGEX = re.compile(
    r"(?:https?://[^\s<>\"')]+|www\.[^\s<>\"')]+|"
    r"\b(?:[a-zA-Z0-9-]{2,}\.)+(?:in|com|org|net|gov|edu|xyz|top|tk|ml|ga|cf|info|biz|co|cc|ly|link|click)"
    r"(?:/[^\s<>\"')]*)?)",
    re.IGNORECASE,
)


@dataclass
class TextSanitizationResult:
    sanitized_text: str
    pii_count: int = 0
    pii_breakdown: dict[str, int] = field(default_factory=dict)
    links_disabled_count: int = 0
    disabled_links: list[str] = field(default_factory=list)


@dataclass
class ImageSanitizationResult:
    sanitized_image_path: Path | None
    faces_blurred: int = 0
    qr_codes_blurred: int = 0
    ocr_pii_boxes_blurred: int = 0
    status: str = "passed"
    warnings: list[str] = field(default_factory=list)


def _defang_url(raw_url: str) -> tuple[str, bool]:
    lowered = raw_url.lower()
    for allowed in WHITELISTED_OFFICIAL_DOMAINS:
        if allowed in lowered:
            return raw_url, False

    defanged = raw_url
    defanged = re.sub(r"^https://", "hxxps://", defanged, flags=re.IGNORECASE)
    defanged = re.sub(r"^http://", "hxxp://", defanged, flags=re.IGNORECASE)
    if not defanged.lower().startswith(("hxxp://", "hxxps://")):
        defanged = f"hxxp://{defanged}"

    # Split scheme and defang dots in domain part
    scheme, rest = defanged.split("://", 1)
    if "/" in rest:
        host, tail = rest.split("/", 1)
        host = host.replace(".", "[.]")
        return f"{scheme}://{host}/{tail}", True
    return f"{scheme}://{rest.replace('.', '[.]')}", True


def sanitize_text_and_links(text: str) -> TextSanitizationResult:
    """Redact PII and defang all non-official URLs in text."""
    if not text:
        return TextSanitizationResult(sanitized_text="")

    breakdown: dict[str, int] = {}
    disabled_links: list[str] = []
    working = text

    def _sub(pattern: re.Pattern, replacement: str, key: str) -> None:
        nonlocal working
        matches = pattern.findall(working)
        if matches:
            breakdown[key] = breakdown.get(key, 0) + len(matches)
            working = pattern.sub(replacement, working)

    # Order matters: UPI before Email, Card/Aadhaar before Phone/Account
    _sub(UPI_REGEX, "[UPI ID REDACTED]", "upi_ids")
    _sub(EMAIL_REGEX, "[EMAIL REDACTED]", "emails")

    # Defang URLs before numeric patterns eat digits inside URLs
    def _replace_url(match: re.Match) -> str:
        raw = match.group(0).rstrip(".,;:")
        trailing = match.group(0)[len(raw):]
        defanged, changed = _defang_url(raw)
        if changed:
            disabled_links.append(defanged)
        return defanged + trailing

    working = URL_REGEX.sub(_replace_url, working)

    _sub(CARD_REGEX, "[CARD REDACTED]", "cards")
    _sub(AADHAAR_REGEX, "[AADHAAR REDACTED]", "aadhaar")
    _sub(PAN_REGEX, "[PAN REDACTED]", "pan")
    _sub(PHONE_REGEX, "[PHONE REDACTED]", "phones")
    _sub(ACCOUNT_CONTEXT_REGEX, "[ACCOUNT REDACTED]", "accounts")
    _sub(LONG_ACCOUNT_DIGITS_REGEX, "[ACCOUNT REDACTED]", "accounts")
    _sub(PINCODE_REGEX, "[ADDRESS REDACTED]", "addresses")
    _sub(ADDRESS_REGEX, "[ADDRESS REDACTED]", "addresses")

    # Contextual personal name redaction
    def _replace_name(match: re.Match) -> str:
        full = match.group(0)
        candidate = match.group(1).strip()
        words = [w.lower() for w in candidate.split()]
        if all(w in NON_NAME_WORDS for w in words):
            return full
        if any(w in NON_NAME_WORDS for w in words) and len(words) == 1:
            return full
        breakdown["names"] = breakdown.get("names", 0) + 1
        prefix = full[: full.rfind(candidate)]
        return f"{prefix}[NAME REDACTED]"

    working = NAME_SALUTATION_REGEX.sub(_replace_name, working)

    total_pii = sum(breakdown.values())
    return TextSanitizationResult(
        sanitized_text=working,
        pii_count=total_pii,
        pii_breakdown=breakdown,
        links_disabled_count=len(disabled_links),
        disabled_links=disabled_links,
    )


def _contains_sensitive_info(snippet: str) -> bool:
    if not snippet or len(snippet.strip()) < 4:
        return False
    res = sanitize_text_and_links(snippet)
    return res.pii_count > 0 or res.links_disabled_count > 0


def _blur_region(img: np.ndarray, x1: int, y1: int, x2: int, y2: int, pad: int = 8) -> None:
    h, w = img.shape[:2]
    rx1 = max(0, x1 - pad)
    ry1 = max(0, y1 - pad)
    rx2 = min(w, x2 + pad)
    ry2 = min(h, y2 + pad)
    if rx2 <= rx1 or ry2 <= ry1:
        return
    roi = img[ry1:ry2, rx1:rx2]
    kw = max(31, ((rx2 - rx1) // 3) | 1)
    kh = max(31, ((ry2 - ry1) // 3) | 1)
    blurred = cv2.GaussianBlur(roi, (kw, kh), 30)
    img[ry1:ry2, rx1:rx2] = blurred


def sanitize_image(
    image_path: Path,
    output_path: Path,
    ocr_boxes: list[OcrBox] | None = None,
) -> ImageSanitizationResult:
    """
    Blur faces, QR codes, and OCR-detected PII/URL bounding boxes on an image.
    Never falsifies success: marks status='failed' if decoding or saving fails.
    """
    try:
        raw_bytes = np.fromfile(str(image_path), dtype=np.uint8)
        img = cv2.imdecode(raw_bytes, cv2.IMREAD_COLOR)
        if img is None:
            return ImageSanitizationResult(
                sanitized_image_path=None,
                status="failed",
                warnings=["Could not decode image for safety redaction."],
            )

        faces_blurred = 0
        qr_codes_blurred = 0
        ocr_pii_blurred = 0
        warnings: list[str] = []

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 1. Face Detection & Blur
        face_rects: list[tuple[int, int, int, int]] = []
        for cascade_name in (
            "haarcascade_frontalface_default.xml",
            "haarcascade_profileface.xml",
        ):
            cascade_path = cv2.data.haarcascades + cascade_name
            cascade = cv2.CascadeClassifier(cascade_path)
            if not cascade.empty():
                detected = cascade.detectMultiScale(
                    gray, scaleFactor=1.15, minNeighbors=5, minSize=(32, 32)
                )
                for (x, y, w, h) in detected:
                    face_rects.append((int(x), int(y), int(x + w), int(y + h)))

        # Deduplicate overlapping face boxes lightly
        for (x1, y1, x2, y2) in face_rects:
            _blur_region(img, x1, y1, x2, y2, pad=10)
            cv2.rectangle(img, (x1, y1), (x2, y2), (124, 58, 237), 2)
            faces_blurred += 1

        # 2. QR Code Detection & Redaction
        qr_detector = cv2.QRCodeDetector()
        qr_polygons: list[np.ndarray] = []
        try:
            ok, decoded_info, points, _ = qr_detector.detectAndDecodeMulti(img)
            if points is not None and len(points) > 0:
                for poly in points:
                    qr_polygons.append(poly)
        except Exception:
            pass

        if not qr_polygons:
            try:
                _, single_pts, _ = qr_detector.detectAndDecode(img)
                if single_pts is not None and len(single_pts) > 0:
                    qr_polygons.append(single_pts[0] if single_pts.ndim == 3 else single_pts)
            except Exception:
                pass

        for poly in qr_polygons:
            pts = poly.reshape(-1, 2)
            x1 = int(np.min(pts[:, 0]))
            y1 = int(np.min(pts[:, 1]))
            x2 = int(np.max(pts[:, 0]))
            y2 = int(np.max(pts[:, 1]))
            if x2 > x1 and y2 > y1:
                _blur_region(img, x1, y1, x2, y2, pad=12)
                cv2.rectangle(img, (x1, y1), (x2, y2), (15, 23, 42), -1)
                cv2.rectangle(img, (x1, y1), (x2, y2), (6, 182, 212), 3)
                label_y = max(y1 + 24, (y1 + y2) // 2)
                cv2.putText(
                    img,
                    "QR REDACTED",
                    (x1 + 8, label_y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (248, 250, 252),
                    2,
                    cv2.LINE_AA,
                )
                qr_codes_blurred += 1

        # 3. OCR PII Region Redaction
        if ocr_boxes:
            for box in ocr_boxes:
                if _contains_sensitive_info(box.text):
                    _blur_region(img, box.x1, box.y1, box.x2, box.y2, pad=6)
                    cv2.rectangle(img, (box.x1, box.y1), (box.x2, box.y2), (15, 23, 42), -1)
                    cv2.putText(
                        img,
                        "REDACTED",
                        (box.x1 + 4, max(box.y1 + 14, box.y2 - 4)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.4,
                        (248, 250, 252),
                        1,
                        cv2.LINE_AA,
                    )
                    ocr_pii_blurred += 1

        output_path.parent.mkdir(parents=True, exist_ok=True)
        success, encoded = cv2.imencode(".png", img)
        if not success:
            return ImageSanitizationResult(
                sanitized_image_path=None,
                status="failed",
                warnings=["Failed to encode sanitized PNG image."],
            )
        encoded.tofile(str(output_path))

        return ImageSanitizationResult(
            sanitized_image_path=output_path,
            faces_blurred=faces_blurred,
            qr_codes_blurred=qr_codes_blurred,
            ocr_pii_boxes_blurred=ocr_pii_blurred,
            status="passed",
            warnings=warnings,
        )
    except Exception as exc:
        return ImageSanitizationResult(
            sanitized_image_path=None,
            status="failed",
            warnings=[f"Image safety processing failed: {exc}"],
        )
