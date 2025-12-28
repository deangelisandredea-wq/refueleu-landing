from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Literal
from uuid import UUID

# --- Common ---
class EvidenceSpan(BaseModel):
    page_number: int
    text_snippet: str
    bbox: Optional[List[float]] = None # [x, y, w, h]

class AgentResponse(BaseModel):
    doc_id: UUID
    confidence: float
    open_questions: List[str] = []

# --- Agent A: IntakeClassifier ---
class IntakeResult(AgentResponse):
    doc_type: Literal[
        "invoice", 
        "delivery_note", 
        "certificate", 
        "batch_statement", 
        "mass_balance_statement", 
        "airport_statement", 
        "other"
    ]
    key_fields_guess: Dict[str, Any] = {
        "supplier": None,
        "airport": None, 
        "dates": [],
        "batch_id": None
    }
    evidence_spans: List[EvidenceSpan] = []

# --- Agent B: FieldExtractor ---
class ExtractedDocument(BaseModel):
    document_id: Optional[str] = None
    issue_date: Optional[str] = None

class ExtractedParties(BaseModel):
    supplier: Optional[str] = None
    airport: Optional[str] = None
    airline: Optional[str] = None

class ExtractedDelivery(BaseModel):
    delivery_date: Optional[str] = None
    fuel_type: Optional[str] = None
    total_volume_liters: Optional[float] = None
    batch_id: Optional[str] = None

class ExtractedBlend(BaseModel):
    saf_volume_liters: Optional[float] = None
    synthetic_volume_liters: Optional[float] = None

class ExtractedCertificate(BaseModel):
    certificate_id: Optional[str] = None
    scheme: Optional[str] = None
    issue_date: Optional[str] = None
    expiry_date: Optional[str] = None
    ghg_saving_percent: Optional[float] = None
    feedstock: Optional[str] = None

class ExtractedData(BaseModel):
    document: ExtractedDocument = ExtractedDocument()
    parties: ExtractedParties = ExtractedParties()
    delivery: ExtractedDelivery = ExtractedDelivery()
    blend: ExtractedBlend = ExtractedBlend()
    certificate: ExtractedCertificate = ExtractedCertificate()

class FieldExtractionResult(AgentResponse):
    extracted: ExtractedData
    evidence_spans: List[EvidenceSpan] = []

# --- Agent C: Validator ---
class ValidationFinding(BaseModel):
    severity: Literal["info", "warn", "fail"]
    code: str
    message: str
    evidence_spans: List[EvidenceSpan] = []

class ValidationAction(BaseModel):
    action: str
    rationale: str

class ValidationResult(BaseModel):
    doc_id: UUID
    confidence: float
    findings: List[ValidationFinding] = []
    recommended_actions: List[ValidationAction] = []

# --- Agent D: Reconciler ---
class ProposedDelivery(BaseModel):
    delivery_temp_id: str
    airport: Optional[str] = None
    supplier: Optional[str] = None
    delivery_date: Optional[str] = None
    fuel_type: Optional[str] = None
    total_volume_liters: Optional[float] = None
    saf_volume_liters: float = 0
    synthetic_volume_liters: float = 0
    batch_id: Optional[str] = None
    supporting_doc_ids: List[str] = []
    linked_certificate_ids: List[str] = []
    confidence: float = 1.0  # Default to 1.0 for demo/mock scenarios

class ProposedException(BaseModel):
    category: str
    title: str
    description: str
    evidence_doc_ids: List[str] = []

class ReconciliationResult(BaseModel):
    period_id: Optional[UUID] = None  # Optional for mock scenarios
    proposed_deliveries: List[ProposedDelivery] = []
    proposed_exceptions: List[ProposedException] = []
