"""User repository - handles data access operations.

This module contains intentional bugs that can be triggered for testing agentfix.
"""

from __future__ import annotations

import logging
from typing import Any

from demo_service.models import User

logger = logging.getLogger(__name__)

# In-memory storage for demo purposes
_users: dict[int, User] = {
    1: User(id=1, name="Alice", email="alice@example.com", role="admin"),
    2: User(id=2, name="Bob", email="bob@example.com", role="user"),
    3: User(id=3, name="Charlie", email="charlie@example.com", role="user"),
}

_next_id: int = 4


class UserRepository:
    """Repository for user CRUD operations."""

    def __init__(self) -> None:
        """Initialize the repository."""
        self._users = dict(_users)
        self._next_id = _next_id

    # ==================== BUG #1: KeyError ====================
    # Accessing dict key with wrong field name ('user_id' vs 'id')
    def get_user_by_id(self, user_id: int) -> User | None:
        """Get a user by their ID.

        Args:
            user_id: The unique identifier of the user.

        Returns:
            The User object if found, None otherwise.
        """
        logger.info(f"Fetching user with id={user_id}")
        # BUG: Using 'user_id' as key instead of 'id'
        for user in self._users.values():
            if user.user_id == user_id:  # type: ignore[attr-defined]
                return user
        return None

    # ==================== BUG #2: AttributeError ====================
    # Accessing non-existent attribute on User model
    def get_user_email_domain(self, user_id: int) -> str | None:
        """Extract the email domain for a given user.

        Args:
            user_id: The unique identifier of the user.

        Returns:
            The email domain string, or None if user not found.
        """
        user = self.get_user_by_id(user_id)
        if user is None:
            return None
        # BUG: Using wrong attribute name 'email_address' instead of 'email'
        return user.email_address.split("@")[1]  # type: ignore[attr-defined]

    # ==================== BUG #3: TypeError ====================
    # Wrong type operation (adding string to int)
    def compute_user_score(self, user_id: int) -> int:
        """Compute an arbitrary score for the user based on ID and name length.

        Args:
            user_id: The unique identifier of the user.

        Returns:
            The computed score.
        """
        user = self.get_user_by_id(user_id)
        if user is None:
            raise ValueError(f"User {user_id} not found")
        
        name_length = len(user.name)
        # BUG: Concatenating int with string instead of adding numerically
        score = user_id + "bonus_points"  # type: ignore[operator]
        return score  # type: ignore[return-value]

    # ==================== BUG #4: ImportError / ModuleNotFoundError ====================
    # Importing non-existent module
    def get_user_with_permissions(self, user_id: int) -> dict[str, Any]:
        """Get user data along with their permissions.

        Args:
            user_id: The unique identifier of the user.

        Returns:
            Dictionary containing user info and permissions.
        """
        # This bug would normally be at module level, but we simulate it here
        from demo_service.permissions import load_permissions  # type: ignore[attr-defined]
        
        user = self.get_user_by_id(user_id)
        if user is None:
            return {"error": "User not found"}
        
        permissions = load_permissions(user.role)
        return {"user": user.model_dump(), "permissions": permissions}

    # ==================== BUG #5: NoneType error ====================
    # Not handling None properly before accessing attributes/keys
    def get_user_preference(self, user_id: int, key: str) -> str | None:
        """Get a specific preference value for a user.

        Args:
            user_id: The unique identifier of the user.
            key: The preference key to retrieve.

        Returns:
            The preference value, or None if not set.
        """
        from demo_service.profile_service import get_profile
        
        profile = get_profile(user_id)
        # BUG: profile.preferences could be None if profile is incomplete
        return profile.preferences[key]  # type: ignore[index]

    # ==================== Correct implementations (for reference/testing) ====================
    
    def list_all_users(self) -> list[User]:
        """List all users in the system.

        Returns:
            List of all User objects.
        """
        return list(self._users.values())

    def create_user(self, name: str, email: str, role: str = "user") -> User:
        """Create a new user.

        Args:
            name: Display name.
            email: Email address.
            role: User role.

        Returns:
            The newly created User object.
        """
        user = User(
            id=self._next_id,
            name=name,
            email=email,
            role=role,
        )
        self._users[self._next_id] = user
        self._next_id += 1
        logger.info(f"Created user: {user.id} - {name}")
        return user

    def delete_user(self, user_id: int) -> bool:
        """Delete a user by ID.

        Args:
            user_id: The unique identifier of the user to delete.

        Returns:
            True if deleted, False if not found.
        """
        if user_id in self._users:
            del self._users[user_id]
            logger.info(f"Deleted user {user_id}")
            return True
        return False
