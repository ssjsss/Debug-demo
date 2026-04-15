"""Data models for the demo user service."""

from __future__ import annotations

from pydantic import BaseModel, Field


class User(BaseModel):
    """User data model."""

    id: int = Field(description="Unique user identifier")
    name: str = Field(description="User display name")
    email: str = Field(description="User email address")
    role: str = Field(default="user", description="User role (user/admin)")
    is_active: bool = Field(default=True, description="Whether the account is active")


class CreateUserRequest(BaseModel):
    """Request body for creating a new user."""

    name: str
    email: str
    role: str = "user"


class UpdateUserRequest(BaseModel):
    """Request body for updating an existing user."""

    name: str | None = None
    email: str | None = None
    role: str | None = None
    is_active: bool | None = None


class APIResponse[T](BaseModel):
    """Generic API response wrapper."""

    success: bool
    data: T | None = None
    error: str | None = None


class UserProfile(BaseModel):
    """Extended user profile information."""

    user_id: int
    preferences: dict[str, str] = Field(default_factory=dict)
    metadata: dict[str, object] = Field(default_factory=dict)
