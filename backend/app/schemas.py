from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import date, datetime
from app.models import UserRole, DocType, ExtractionStatus, DeliveryStatus, CheckSeverity

# --- Auth/Users ---
class UserOut(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: UserRole
    org_id: UUID

# --- Documents ---
class DocCreate(BaseModel):
    reporting_period_id: UUID
    airport_id: UUID
    supplier_id: UUID

class DocOut(BaseModel):
    id: UUID
    filename: str
    doc_type: DocType
    status: ExtractionStatus
    uploadDate: datetime = Field(..., alias="upload_date")
    periodStr: Optional[str] = Field(None, alias="period_str")
    fileUrl: Optional[str] = Field(None, alias="file_url")

    class Config:
        from_attributes = True
        populate_by_name = True
class DocExtractionOut(BaseModel):
    id: UUID
    version: int
    status: ExtractionStatus
    confidence_score: float
    extracted_data: Dict[str, Any]
    evidence_spans: List[Dict[str, Any]]
    
    class Config:
        from_attributes = True

class DocDetail(DocOut):
    extractedFields: List[Dict[str, Any]] = Field(default_factory=list, alias="extracted_fields")
    evidenceSpans: Dict[str, Any] = Field(default_factory=dict, alias="evidence_spans")
    extractions: List[DocExtractionOut] = Field(default_factory=list)
    
    class Config:
        from_attributes = True

# --- Deliveries ---
class DeliveryOut(BaseModel):
    id: UUID
    date: date  # mapped from delivery_date
    airport: str  # mapped from unionairport.name
    supplier: str  # mapped from counterparty.name
    totalVolume: float  # mapped from total_volume_liters
    safVolume: float  # mapped from saf_volume_liters
    syntheticVolume: float = 0.0  # mapped from synthetic_volume_liters
    batchId: Optional[str] = None # mapped from batch_id
    status: DeliveryStatus
    linkedDocumentIds: List[str] # mapped from source_doc_ids
    linkedCertificateIds: List[str] = [] # placeholder

# --- Compliance ---
class ReportingPeriodOut(BaseModel):
    id: UUID
    name: str
    start_date: date
    end_date: date
    is_locked: bool

class ComplianceRunCreate(BaseModel):
    reporting_period_id: UUID

class ComplianceCheckOut(BaseModel):
    id: str  # mapped from check_code
    name: str # mapped from message
    status: str # mapped from result
    evidenceLinks: List[Dict[str, Any]] = [] # mapped from evidence_links

class ComplianceRunOut(BaseModel):
    id: UUID
    periodStr: str  # mapped from reportingperiod.name
    jurisdiction: str = "UK" # mapped from ... defaults to UK for now
    runDate: datetime  # mapped from run_at
    status: str
    saf_share: float
    checks: List[ComplianceCheckOut]
    
    # Backward compatibility for demo scripts
    run_id: Optional[UUID] = None
    result: Optional[str] = None
    
    class Config:
        from_attributes = True

# --- Exceptions ---
class ExceptionCreate(BaseModel):
    reporting_period_id: UUID
    category: str
    title: str
    description: str

class ExceptionOut(BaseModel):
    id: UUID
    title: str
    status: str
    severity: str = "warn"

# --- Export ---
class ExportBlocker(BaseModel):
    reason: str
    fixSuggestion: str

class ExportOut(BaseModel):
    allowed: bool
    blockers: List[ExportBlocker] = []
    downloadUrl: Optional[str] = None
    evidenceIndexUrl: Optional[str] = None
    generated_at: Optional[datetime] = None
