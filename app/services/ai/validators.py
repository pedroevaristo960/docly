import json
import logging
from typing import Optional, List, Any, Tuple
from pydantic import BaseModel, Field, ValidationError

logger = logging.getLogger(__name__)

class ValidationSchema(BaseModel):
    math_consistency: bool
    items_sum_matches_total: bool
    ocr_quality: str

class LearningSignalsSchema(BaseModel):
    new_patterns_detected: List[str] = Field(default_factory=list)
    corrections_applied: List[str] = Field(default_factory=list)

class StrictInvoiceItemSchema(BaseModel):
    description: Optional[str] = Field(default=None, description="Item description")
    quantity: Optional[float] = Field(default=None, description="Item quantity")
    unit_price: Optional[float] = Field(default=None, description="Unit price")
    total: Optional[float] = Field(default=None, description="Total price for the item")

class StrictExtractionSchema(BaseModel):
    document_type: str = Field(..., description="invoice | receipt | unknown")
    supplier_name: Optional[str] = Field(default=None, description="Supplier name")
    invoice_number: Optional[str] = Field(default=None, description="Invoice number")
    invoice_date: Optional[str] = Field(default=None, description="Invoice date (YYYY-MM-DD)")
    currency: Optional[str] = Field(default=None, description="Currency code or symbol")
    subtotal: Optional[float] = Field(default=None, description="Subtotal amount")
    tax: Optional[float] = Field(default=None, description="Tax amount")
    discount: Optional[float] = Field(default=None, description="Discount amount")
    total: Optional[float] = Field(default=None, description="Total amount")
    items: List[StrictInvoiceItemSchema] = Field(default_factory=list, description="List of extracted items")
    validation: ValidationSchema = Field(..., description="Self-validation metadata")
    confidence: float = Field(..., ge=0, le=1, description="Overall confidence score (0.0 to 1.0)")
    confidence_reason: str = Field(..., description="Reasoning behind the confidence score")
    learning_signals: LearningSignalsSchema = Field(..., description="Simulated learning signals")

class JSONValidator:
    @staticmethod
    def _clean_json_string(raw_text: str) -> str:
        """Removes markdown formatting if present."""
        raw_text = raw_text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        elif raw_text.startswith("```"):
            raw_text = raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
        return raw_text.strip()

    @classmethod
    def validate(cls, raw_response: str, doc_type: str) -> Tuple[bool, Any, str]:
        """
        Validates the raw LLM response against the expected strict Pydantic schema.
        Returns: (is_valid, parsed_data_or_none, error_message_if_any)
        """
        target_schema = StrictExtractionSchema
        
        try:
            cleaned_text = cls._clean_json_string(raw_response)
            parsed_json = json.loads(cleaned_text)
            validated_data = target_schema(**parsed_json)
            return True, validated_data, ""
        except json.JSONDecodeError as e:
            logger.error(f"JSON Parsing Error: {e}")
            return False, None, f"Failed to parse JSON. Ensure output is purely valid JSON without extra text. Error: {str(e)}"
        except ValidationError as e:
            logger.error(f"Schema Validation Error: {e}")
            return False, None, f"JSON does not match expected schema. Errors: {e.json()}"
        except Exception as e:
            logger.error(f"Unexpected error in validation: {e}")
            return False, None, f"Unexpected error: {str(e)}"
