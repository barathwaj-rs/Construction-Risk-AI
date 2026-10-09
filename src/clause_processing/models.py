"""
Data models for the Construction Contract Risk Prediction System.

These models are shared across the entire NLP pipeline.

Pipeline:
PDF -> Extraction -> Cleaning -> Clause Segmentation ->
Classification -> Risk Prediction -> Recommendation
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


# ==========================================================
# Enums
# ==========================================================

class ContractType(Enum):
    """Supported construction contract standards."""

    FIDIC = "FIDIC"
    NEC = "NEC"
    JCT = "JCT"
    WORLD_BANK = "World Bank"
    SEC_EPC = "SEC EPC"
    OTHER = "Other"


class ClauseType(Enum):
    """Purpose of a clause."""

    OBLIGATION = "Obligation"
    OPERATIONAL_ACTION = "Operational Action"
    OPTIONAL_PROVISION = "Optional Provision"
    GENERAL_STATEMENT = "General Statement"


class ProjectDimension(Enum):
    """Primary project objective affected by the clause."""

    COST = "Cost"
    TIME = "Time"
    QUALITY = "Quality"


class RiskType(Enum):
    """Primary risk associated with a clause."""

    FINANCIAL = "Financial Risk"
    DELAY = "Delay Risk"
    LEGAL = "Legal Risk"
    COMPLIANCE = "Compliance Risk"
    SAFETY = "Safety Risk"
    NO_RISK = "No Risk"


class Severity(Enum):
    """Risk severity."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


# ==========================================================
# Contract Metadata
# ==========================================================

@dataclass
class ContractMetadata:
    """
    Stores document-level information extracted from a contract.
    """

    contract_name: Optional[str] = None

    contract_type: Optional[ContractType] = None

    contract_edition: Optional[str] = None

    project_name: Optional[str] = None

    employer: Optional[str] = None

    contractor: Optional[str] = None

    country: Optional[str] = None

    currency: Optional[str] = None

    contract_value: Optional[str] = None

    duration: Optional[str] = None

    total_pages: Optional[int] = None

    source_file: Optional[str] = None


# ==========================================================
# Clause
# ==========================================================

@dataclass
class Clause:
    """
    Represents a single contract clause.
    """

    # ------------------------------------------------------
    # Basic Information
    # ------------------------------------------------------

    clause_number: str

    title: str

    content: str

    clause_uid: Optional[str] = None

    start_page: Optional[int] = None

    end_page: Optional[int] = None

    # ------------------------------------------------------
    # Classification Outputs
    # ------------------------------------------------------

    clause_type: Optional[ClauseType] = None

    project_dimension: Optional[ProjectDimension] = None

    risk_type: Optional[RiskType] = None

    severity: Optional[Severity] = None

    # ------------------------------------------------------
    # Recommendation
    # ------------------------------------------------------

    recommendation: Optional[str] = None

    # ------------------------------------------------------
    # Confidence Score
    # ------------------------------------------------------

    confidence: Optional[float] = None


# ==========================================================
# Contract
# ==========================================================

@dataclass
class Contract:
    """
    Represents an entire construction contract.
    """

    metadata: ContractMetadata

    clauses: list[Clause] = field(default_factory=list)

    overall_risk_score: Optional[float] = None

    summary: Optional[str] = None