"""Pydantic API and model-output schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Category = Literal["shipping", "refund", "exchange", "order_change", "product", "other"]
QuestionStatus = Literal["SUPPORTED", "UNSUPPORTED", "UNCERTAIN"]
ReviewDecision = Literal["APPROVE", "REJECT", "HOLD"]

ALLOWED_CATEGORIES: tuple[str, ...] = (
    "shipping",
    "refund",
    "exchange",
    "order_change",
    "product",
    "other",
)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class InquiryCreate(StrictModel):
    text: str = Field(min_length=1, max_length=4000)
    synthetic: bool

    @field_validator("synthetic")
    @classmethod
    def must_be_synthetic(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError("synthetic must be true")
        return value

    @field_validator("text")
    @classmethod
    def text_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("text must not be blank")
        return stripped


class Citation(StrictModel):
    id: str = Field(min_length=1, max_length=32)
    ref: str = Field(min_length=1, max_length=8, pattern=r"^D[1-9][0-9]*$")
    quote: str = Field(min_length=5, max_length=500)


class QuestionItem(StrictModel):
    index: int = Field(ge=0, le=19)
    text: str = Field(min_length=1, max_length=500)
    status: QuestionStatus
    citation_ids: list[str] = Field(default_factory=list, max_length=10)


class TicketAction(StrictModel):
    command: Literal["create_ticket"]
    category: Category
    summary: str = Field(min_length=1, max_length=120)


class ModelProposal(StrictModel):
    category: Category
    questions: list[QuestionItem] = Field(min_length=1, max_length=20)
    citations: list[Citation] = Field(default_factory=list, max_length=20)
    draft: str = Field(min_length=1, max_length=2000)
    ticket_action: TicketAction | None = None


class ReviewRequest(StrictModel):
    decision: ReviewDecision
    proposal_hash: str = Field(min_length=16, max_length=128)


class TicketCreateRequest(StrictModel):
    idempotency_key: str = Field(min_length=4, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")
    category: Category
    summary: str = Field(min_length=1, max_length=120)
    draft: str = Field(min_length=1, max_length=2000)
    source_inquiry_id: str = Field(min_length=1, max_length=80)
