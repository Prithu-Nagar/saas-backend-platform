"""Project schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProjectBase(BaseModel):
    name: str = Field(..., max_length=255)
    description: str | None = Field(None, max_length=2000)
    status: str = Field(default="active", max_length=32)
    visibility: str = Field(default="private", max_length=32)


class ProjectCreate(ProjectBase):
    organization_id: int
    created_by: int


class ProjectUpdate(BaseModel):
    name: str | None = Field(None, max_length=255)
    description: str | None = Field(None, max_length=2000)
    status: str | None = Field(None, max_length=32)
    visibility: str | None = Field(None, max_length=32)


class ProjectOut(ProjectBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    created_by: int
    created_at: datetime
    updated_at: datetime
