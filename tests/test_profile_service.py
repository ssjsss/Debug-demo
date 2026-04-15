"""Tests for the profile service module."""

import pytest

from demo_service.profile_service import (
    _profiles,
    create_profile,
    get_profile,
    update_profile_preferences,
)


class TestGetProfile:
    """Tests for get_profile function."""

    def test_get_existing_profile(self) -> None:
        """Test getting an existing profile."""
        profile = get_profile(1)
        
        assert profile is not None
        assert profile.user_id == 1
        assert profile.preferences["theme"] == "dark"

    def test_get_nonexistent_profile(self) -> None:
        """Test that None is returned for non-existent user."""
        profile = get_profile(999)
        assert profile is None


class TestUpdateProfilePreferences:
    """Tests for update_profile_preferences function."""

    def test_update_preference_success(self) -> None:
        """Test updating a preference successfully."""
        result = update_profile_preferences(1, "theme", "light")
        
        assert result is True
        profile = get_profile(1)
        assert profile is not None
        assert profile.preferences["theme"] == "light"
        
        # Reset for other tests
        profile.preferences["theme"] = "dark"

    def test_update_nonexistent_user(self) -> None:
        """Test updating preference for non-existent user."""
        result = update_profile_preferences(999, "theme", "dark")
        assert result is False


class TestCreateProfile:
    """Tests for create_profile function."""

    def test_create_new_profile(self) -> None:
        """Test creating a new empty profile."""
        profile = create_profile(100)
        
        assert profile.user_id == 100
        assert len(profile.preferences) == 0
        
        # Cleanup
        if 100 in _profiles:
            del _profiles[100]
