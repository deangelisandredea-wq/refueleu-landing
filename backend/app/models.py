from datetime import datetime, date
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
from sqlmodel import Field, SQLModel, Relationship, JSON
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    ANALYST = "analyst"
    AUDITOR = "auditor"
    VIEWER = "viewer"

class DocType(str, Enum):
    INVOICE = "invoice"
    DELIVERY_NOTE = "delivery_note"
    CERTIFICATE = "certificate"
    BATCH_STATEMENT = "batch_statement"
    OTHER = "other"

class ExtractionStatus(str, Enum):
    PENDING = "pending"
    PROPOSED = "proposed"
    VALIDATED = "validated"
    REJECTED = "rejected"

class DeliveryStatus(str, Enum):
    PROPOSED = "proposed"
    VALIDATED = "validated"

class CheckSeverity(str, Enum):
    INFO = "info"
    WARN = "warn"
    FAIL = "fail"

# --- Core Entities ---

class Org(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class User(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    org_id: UUID = Field(foreign_key="org.id")
    email: str = Field(unique=True)
    full_name: str
    role: UserRole = Field(default=UserRole.ANALYST)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UnionAirport(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    code: str = Field(unique=True)  # IATA/ICAO
    name: str
    country_code: str # ISO 2

class Counterparty(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    org_id: UUID = Field(foreign_key="org.id")
    name: str
    type: str # supplier, airline, airport_operator

# --- Documents ---

class Doc(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    org_id: UUID = Field(foreign_key="org.id")
    filename: str
    file_path: str # S3 key
    file_hash: str = Field(index=True) # SHA-256 for dedup
    uploaded_by: UUID = Field(foreign_key="user.id")
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Metadata
    airport_id: Optional[UUID] = Field(foreign_key="unionairport.id", nullable=True)
    supplier_id: Optional[UUID] = Field(foreign_key="counterparty.id", nullable=True)
    reporting_period_id: Optional[UUID] = Field(foreign_key="reportingperiod.id", nullable=True)
    
    doc_type: DocType = Field(default=DocType.OTHER)
    status: ExtractionStatus = Field(default=ExtractionStatus.PENDING)
    
    # Relationships
    extractions: List["DocExtraction"] = Relationship(back_populates="doc")

class DocExtraction(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    doc_id: UUID = Field(foreign_key="doc.id")
    version: int = 1
    
    status: ExtractionStatus = Field(default=ExtractionStatus.PENDING)
    confidence_score: float = 0.0
    
    extracted_data: Dict[str, Any] = Field(default={}, sa_type=JSON) # The agent's JSON output
    evidence_spans: List[Dict[str, Any]] = Field(default=[], sa_type=JSON)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    validated_by: Optional[UUID] = Field(foreign_key="user.id", nullable=True)
    
    doc: Doc = Relationship(back_populates="extractions")

# --- Reconciliation & Deliveries ---

class FuelDelivery(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    org_id: UUID = Field(foreign_key="org.id")
    reporting_period_id: UUID = Field(foreign_key="reportingperiod.id")
    
    status: DeliveryStatus = Field(default=DeliveryStatus.PROPOSED)
    
    delivery_date: date
    airport_id: UUID = Field(foreign_key="unionairport.id")
    supplier_id: UUID = Field(foreign_key="counterparty.id")
    
    fuel_type: str = "Jet A-1"
    total_volume_liters: float = 0.0
    saf_volume_liters: float = 0.0
    synthetic_volume_liters: float = 0.0
    
    # Lineage links (IDs of source docs)
    source_doc_ids: List[str] = Field(default=[], sa_type=JSON) 
    batch_id: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)

class SafCertificate(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    org_id: UUID = Field(foreign_key="org.id")
    
    certificate_identifier: str
    scheme: str # ISCC, RSB, etc
    
    batch_id: str
    volume_liters: float
    ghg_reduction_percent: float
    feedstock: str
    
    issue_date: date
    expiry_date: date
    
    doc_id: UUID = Field(foreign_key="doc.id") # The cert PDF
    
    created_at: datetime = Field(default_factory=datetime.utcnow)

# --- Compliance ---

class ReportingPeriod(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    org_id: UUID = Field(foreign_key="org.id")
    name: str # e.g. "2025-Q1"
    start_date: date
    end_date: date
    is_locked: bool = False

class ComplianceRun(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    reporting_period_id: UUID = Field(foreign_key="reportingperiod.id")
    run_at: datetime = Field(default_factory=datetime.utcnow)
    run_by: UUID = Field(foreign_key="user.id")
    
    status: str # pass, at-risk, fail
    
    total_volume: float
    saf_volume: float
    synthetic_volume: float
    saf_share: float
    synthetic_share: float
    
    checks: List["ComplianceCheck"] = Relationship(back_populates="run")

class ComplianceCheck(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    run_id: UUID = Field(foreign_key="compliancerun.id")
    
    check_code: str # C1, C2...
    severity: CheckSeverity
    result: str # pass, fail
    message: str
    
    evidence_links: List[str] = Field(default=[], sa_type=JSON) # Delivery IDs
    
    run: ComplianceRun = Relationship(back_populates="checks")

# --- Workflow ---

class ExceptionTicket(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    org_id: UUID = Field(foreign_key="org.id")
    reporting_period_id: UUID = Field(foreign_key="reportingperiod.id")
    
    category: str # missing_cert, mismatch...
    title: str
    description: str
    status: str = "open" # open, resolved, dismissed
    
    assigned_to: Optional[UUID] = Field(foreign_key="user.id", nullable=True)
    evidence_doc_ids: List[str] = Field(default=[], sa_type=JSON)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AuditLog(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    org_id: UUID = Field(foreign_key="org.id")
    user_id: UUID = Field(foreign_key="user.id")
    action: str
    entity_type: str
    entity_id: str
    details: Dict[str, Any] = Field(default={}, sa_type=JSON)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
