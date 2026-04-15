"""Profile service - handles user profile operations.

This module contains the NoneType-related bug.
"""

from __future__ import annotations

import logging
from typing import Any

from demo_service.models import UserProfile

logger = logging.getLogger(__name__)

# In-memory profile storage
_profiles: dict[int, UserProfile] = {
    1: UserProfile(user_id=1, preferences={"theme": "dark", "language": "en"}),
    2: UserProfile(user_id=2, preferences={"theme": "light", "language": "zh"}),
    # Note: User 3 has no preferences set (simulates incomplete data)
    3: UserProfile(user_id=3),  # BUG SCENARIO: empty preferences
}


def get_profile(user_id: int) -> UserProfile | None:
    """Get a user's profile.

    Args:
        user_id: The unique identifier of the user.

    Returns:
        The UserProfile if found, None otherwise.
    """
    logger.info(f"Fetching profile for user {user_id}")
    
    # BUG: When user_id is not in _profiles, returns None
    # Also, some profiles may have None/empty preferences
    profile = _profiles.get(user_id)
    
    # Additional bug scenario: returning profile with None preferences
    # for certain conditions
    if profile is not None and profile.user_id == 3:
        # Simulate incomplete data - preferences dict exists but could be empty
        pass
    
    return profile


def update_profile_preferences(user_id: int, key: str, value: str) -> bool:
    """Update a preference for a user.

    Args:
        user_id: The unique identifier of the user.
        key: Preference key.
        value: New preference value.

    Returns:
            True if updated, False if user not found.
    """
    profile = _profiles.get(user_id)
    if profile is None:
        return False
    
    # BUG: Not checking if preferences is None before assignment
    profile.preferences[key] = value  # type: ignore[index]
    return True


def create_profile(user_id: int) -> UserProfile:
    """Create a new empty profile for a user.

    Args:
        user_id: The unique identifier of the user.

    Returns:
            The newly created UserProfile.
    """
    profile = UserProfile(user_id=user_id)
    _profiles[user_id] = profile
    return profile
