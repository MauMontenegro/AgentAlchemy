"""OCR request domain entity."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class OCRRequest(BaseModel):
    """OCR request domain entity."""
    
    files: List[bytes]
    schema_fields: Optional[List[str]] = None
    extraction_type: str = "general"
    
    @classmethod
    def create(cls, files: List[bytes], schema_fields: List[str] = None) -> "OCRRequest":
        """Create a new OCR request."""
        return cls(
            files=files,
            schema_fields=schema_fields or []
        )