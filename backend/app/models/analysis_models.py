"""
Analysis models for Sentinel backend
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator


class ConfidenceLevel(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class IntentType(str, Enum):
    CREDENTIAL_THEFT = "credential_theft"
    WIRE_TRANSFER = "wire_transfer"
    MALWARE_DELIVERY = "malware_delivery"
    RECONNAISSANCE = "reconnaissance"
    OTHER = "other"


class DeceptionIndicatorType(str, Enum):
    SPOOFING = "spoofing"
    URGENCY = "urgency"
    AUTHORITY = "authority"
    SUSPICIOUS_LINKS = "suspicious_links"
    GRAMMAR = "grammar"


class IOCType(str, Enum):
    URL = "url"
    IP = "ip"
    DOMAIN = "domain"


class SeverityLevel(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class AnalysisOptions(BaseModel):
    include_iocs: bool = Field(default=True, alias="includeIOCs")
    confidence_threshold: float = Field(default=0.5, ge=0.0, le=1.0, alias="confidenceThreshold")


class EmailAnalysisRequest(BaseModel):
    email_content: str = Field(..., min_length=10, max_length=1024*1024, alias="emailContent")
    analysis_options: Optional[AnalysisOptions] = Field(default=None, alias="analysisOptions")

    @validator('email_content')
    def validate_email_content(cls, v):
        if not v.strip():
            raise ValueError("Email content cannot be empty")
        return v.strip()

    class Config:
        populate_by_name = True


class DeceptionIndicator(BaseModel):
    type: DeceptionIndicatorType
    description: str = Field(..., min_length=1, max_length=500)
    evidence: str = Field(..., min_length=1, max_length=1000)
    severity: SeverityLevel


class IOCItem(BaseModel):
    value: str = Field(..., min_length=1, max_length=500)
    type: IOCType
    vt_link: str = Field(..., alias="vtLink")
    context: Optional[str] = Field(default=None, max_length=200)

    class Config:
        populate_by_name = True


class IntentAnalysis(BaseModel):
    primary: IntentType
    confidence: ConfidenceLevel
    alternatives: Optional[List[IntentType]] = Field(default=None)


class RiskScore(BaseModel):
    score: int = Field(..., ge=1, le=10)
    confidence: ConfidenceLevel
    reasoning: str = Field(..., min_length=1, max_length=1000)


class IOCCollection(BaseModel):
    urls: List[IOCItem] = Field(default_factory=list)
    ips: List[IOCItem] = Field(default_factory=list)
    domains: List[IOCItem] = Field(default_factory=list)


class AnalysisResult(BaseModel):
    intent: IntentAnalysis
    deception_indicators: List[DeceptionIndicator] = Field(default_factory=list, alias="deceptionIndicators")
    risk_score: RiskScore = Field(..., alias="riskScore")
    iocs: IOCCollection
    processing_time: float = Field(..., ge=0, alias="processingTime")
    timestamp: datetime

    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }