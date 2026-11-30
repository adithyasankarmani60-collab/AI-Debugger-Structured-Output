"""Strict schemas for AI responses and application results."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator


class DebugResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    has_error: bool
    error_type: Literal["SyntaxError", "RuntimeError", "ZeroDivisionError",
                        "IndexError", "LogicalError", "Other", "None"]
    line_number: int | None = Field(ge=1)
    explanation: str = Field(min_length=1)
    corrected_code: str = Field(min_length=1)

    @model_validator(mode="after")
    def check_consistency(self):
        if self.has_error == (self.error_type == "None"):
            raise ValueError("has_error and error_type must agree")
        if not self.has_error and self.line_number is not None:
            raise ValueError("Error-free code must have a null line number")
        if not self.explanation.strip() or not self.corrected_code.strip():
            raise ValueError("Text fields must not be blank")
        return self


class DebugResult(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    success: bool
    attempts: int = Field(ge=0, le=3)
    data: DebugResponse | None
    message: str = Field(min_length=1)

    @model_validator(mode="after")
    def check_result(self):
        if self.success != (self.data is not None):
            raise ValueError("Successful results must contain data; failures must not")
        return self
