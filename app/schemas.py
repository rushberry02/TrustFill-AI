"""Validated provider output, independent of persistence."""
from typing import Literal
from pydantic import BaseModel, Field

class Citation(BaseModel):
    chunk_id: str
    document_id: str
    section_id: str
    quote: str = Field(min_length=1)

class Fact(BaseModel):
    claim: str
    chunk_ids: list[str] = Field(min_length=1)

class QuestionPart(BaseModel):
    part: str
    supported: bool
    chunk_ids: list[str]

class GeneratedAnswer(BaseModel):
    supported_facts: list[Fact]
    question_parts: list[QuestionPart] = Field(default_factory=list)
    answer: str
    answerability: Literal['supported', 'partially_supported', 'insufficient_evidence', 'conflicting_evidence']
    citations: list[Citation]
    missing_information: list[str]
    warnings: list[str]
    response_value: Literal['Yes', 'No', 'Partial', 'Not applicable', 'Insufficient evidence'] | None = None

class ReviewAction(BaseModel):
    action: Literal['edit', 'approve', 'reject', 'needs_information']
    answer: str | None = Field(default=None, max_length=20000)
    response_value: Literal['Yes', 'No', 'Partial', 'Not applicable', 'Insufficient evidence'] | None = None
