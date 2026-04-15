"""User service - business logic layer.

This module orchestrates repository calls and contains additional bug scenarios.
"""

from __future__ import annotations

import logging
from typing import Any

from demo_service.models import (
    APIResponse,
    CreateUserRequest,
    UpdateUserRequest,
    User,
)
from demo_service.repository import UserRepository

logger = logging.getLogger(__name__)


class UserService:
    """Service layer for user operations."""

    def __init__(self) -> None:
        """Initialize the service with a new repository."""
        self._repo = UserRepository()

    # ==================== BUG #6: TypeError in service logic ====================
    # Wrong type passed to function expecting different type
    def get_user_summary(self, user_id: int) -> dict[str, Any]:
        """Get a summary of user information.

        Args:
            user_id: The unique identifier of the user.

        Returns:
            Dictionary containing user summary data.
        """
        user = self._repo.get_user_by_id(user_id)
        if user is None:
            return {"error": "User not found"}
        
        # BUG: Passing int to string formatting that expects str
        role_display = f"Role: {user.role.upper()}" if isinstance(user.role, str) else user.role
        
        score = None
        try:
            score = self._repo.compute_user_score(user_id)
        except (TypeError, ValueError) as e:
            logger.error(f"Failed to compute score: {e}")
        
        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role_display": role_display,
            "score": score,
            "is_active": user.is_active,
        }

    def get_user(self, user_id: int) -> APIResponse[User]:
        """Get a single user by ID.

        Args:
            user_id: The unique identifier of the user.

        Returns:
            APIResponse containing the User or error.
        """
        logger.info(f"Service: Getting user {user_id}")
        user = self._repo.get_user_by_id(user_id)
        
        if user is None:
            return APIResponse(success=False, error=f"User {user_id} not found")
        
        return APIResponse(success=True, data=user)

    def create_user(self, request: CreateUserRequest) -> APIResponse[User]:
        """Create a new user.

        Args:
            request: The creation request body.

        Returns:
            APIResponse containing the created User.
        """
        logger.info(f"Service: Creating user {request.email}")
        
        # Check for duplicate email
        existing = self._repo.list_all_users()
        if any(u.email == request.email for u in existing):
            return APIResponse(success=False, error="Email already exists")
        
        user = self._repo.create_user(
            name=request.name,
            email=request.email,
            role=request.role,
        )
        
        return APIResponse(success=True, data=user)

    def update_user(self, user_id: int, request: UpdateUserRequest) -> APIResponse[User]:
        """Update an existing user.

        Args:
            user_id: The unique identifier of the user.
            request: The update request body.

        Returns:
            APIResponse containing the updated User or error.
        """
        logger.info(f"Service: Updating user {user_id}")
        
        user = self._repo.get_user_by_id(user_id)
        if user is None:
            return APIResponse(success=False, error="User not found")
        
        # Apply updates
        update_data = request.model_dump(exclude_none=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        return APIResponse(success=True, data=user)

    def delete_user(self, user_id: int) -> APIResponse[dict[str, Any]]:
        """Delete a user by ID.

        Args:
            user_id: The unique identifier of the user.

        Returns:
            APIResponse confirming deletion or error.
        """
        logger.info(f"Service: Deleting user {user_id}")
        
        deleted = self._repo.delete_user(user_id)
        if not deleted:
            return APIResponse(success=False, error="User not found")
        
        return APIResponse(success=True, data={"deleted": True})

    def list_users(self) -> APIResponse[list[User]]:
        """List all users.

        Returns:
            APIResponse containing list of all Users.
        """
        users = self._repo.list_all_users()
        return APIResponse(success=True, data=users)

    def get_email_domain(self, user_id: int) -> APIResponse[str]:
        """Get the email domain for a user.

        Args:
            user_id: The unique identifier of the user.

        Returns:
            APIResponse containing the email domain or error.
        """
        domain = self._repo.get_user_email_domain(user_id)
        if domain is None:
            return APIResponse(success=False, error="User not found or has no email")
        
        return APIResponse(success=True, data=domain)

    def get_preference(self, user_id: int, key: str) -> APIResponse[str]:
        """Get a preference value for a user.

        Args:
            user_id: The unique identifier of the user.
            key: The preference key to retrieve.

        Returns:
            APIResponse containing the preference value or error.
        """
        try:
            value = self._repo.get_user_preference(user_id, key)
            if value is None:
                return APIResponse(success=False, error=f"Preference '{key}' not set")
            return APIResponse(success=True, data=value)
        except (KeyError, TypeError, AttributeError) as e:
            logger.error(f"Error getting preference: {e}")
            return APIResponse(success=False, error=str(e))
