"""
Pydantic models for request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class Language(str, Enum):
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    CPP = "cpp"
    GO = "go"
    RUST = "rust"
    CSHARP = "csharp"


class AnalysisMode(str, Enum):
    RUNTIME = "runtime"
    STATIC = "static"
    FULL = "full"


class DebugRequest(BaseModel):
    code: str = Field(..., min_length=1)
    error_message: Optional[str] = Field(default="", description="Optional for static analysis mode")
    language: Language = Field(...)
    analysis_mode: AnalysisMode = Field(default=AnalysisMode.FULL)


class CodeFix(BaseModel):
    description: str
    fixed_code: str
    confidence: float = Field(ge=0.0, le=1.0)


class StaticIssue(BaseModel):
    line: int
    severity: str
    category: str
    message: str
    fix: str


class StaticAnalysisResult(BaseModel):
    issues: List[StaticIssue] = []
    issue_count: int = 0
    overall_severity: str = "info"


class DebugResponse(BaseModel):
    id: Optional[str] = None
    code: str
    error_message: Optional[str] = ""
    language: str
    analysis_mode: str = "full"
    error_type: str
    explanation: str
    root_cause: str
    suggestions: List[str]
    fixed_code: str
    confidence: float
    # Precise error location info
    line_number: Optional[int] = None
    problematic_line: Optional[str] = None
    # Static analysis results
    static_analysis: Optional[StaticAnalysisResult] = None
    created_at: Optional[datetime] = None


class DebugSessionSummary(BaseModel):
    id: str
    language: str
    error_type: str
    error_message: str
    created_at: datetime


class HealthResponse(BaseModel):
    status: str
    database: str
    version: str
