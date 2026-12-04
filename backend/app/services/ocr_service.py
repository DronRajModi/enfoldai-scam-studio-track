"""OCR extraction service using RapidOCR (lightweight ONNX runtime)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np

_OCR_ENGINE: Any = None


@dataclass
class OcrBox:
    x1: int
    y1: int
    x2: int
    y2: int
    text: str
    confidence: float


def _get_ocr_engine():
    global _OCR_ENGINE
    if _OCR_ENGINE is None:
        from rapidocr_onnxruntime import RapidOCR
        _OCR_ENGINE = RapidOCR()
    return _OCR_ENGINE


def extract_text_and_boxes(image_path: Path) -> tuple[str, list[OcrBox], str | None]:
    """
    Run OCR on an image and return (combined_text, boxes, error_message).
    """
    try:
        raw_bytes = np.fromfile(str(image_path), dtype=np.uint8)
        img = cv2.imdecode(raw_bytes, cv2.IMREAD_COLOR)
        if img is None:
            return "", [], "Could not decode uploaded image."

        engine = _get_ocr_engine()
        result, _ = engine(img)
        if not result:
            return "", [], None

        boxes: list[OcrBox] = []
        lines: list[str] = []
        for item in result:
            poly, text, conf = item
            xs = [int(pt[0]) for pt in poly]
            ys = [int(pt[1]) for pt in poly]
            boxes.append(
                OcrBox(
                    x1=max(0, min(xs)),
                    y1=max(0, min(ys)),
                    x2=max(xs),
                    y2=max(ys),
                    text=str(text).strip(),
                    confidence=float(conf),
                )
            )
            if str(text).strip():
                lines.append(str(text).strip())

        return "\n".join(lines), boxes, None
    except Exception as exc:
        return "", [], f"OCR extraction error: {exc}"
