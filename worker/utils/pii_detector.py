import re
from typing import List, Tuple

class PIIDetector:
    # Common regex patterns for PII
    PATTERNS = {
        "EMAIL": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "PHONE": r'\b(\+\d{1,2}\s)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b',
        "SSN": r'\b\d{3}-\d{2}-\d{4}\b',
        "DATE": r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
        # Simple MRN pattern (example)
        "MRN": r'\bMRN\d+\b' 
    }

    @staticmethod
    def redact(text: str) -> str:
        """
        Redact detected PII from text.
        """
        redacted_text = text
        for label, pattern in PIIDetector.PATTERNS.items():
            redacted_text = re.sub(pattern, f"[{label}]", redacted_text)
        return redacted_text

    @staticmethod
    def detect(text: str) -> List[Tuple[str, str, int, int]]:
        """
        Return list of detected PII entities.
        """
        findings = []
        for label, pattern in PIIDetector.PATTERNS.items():
            for match in re.finditer(pattern, text):
                findings.append((label, match.group(), match.start(), match.end()))
        return findings
