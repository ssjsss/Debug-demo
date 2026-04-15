"""Tests for the user service module."""

import pytest

from demo_service.models import CreateUserRequest, UpdateUserRequest
from demo_service.service import UserService


@pytest.fixture
def service() -> UserService:
    """Create a fresh service instance for each test."""
    return UserService()


class TestServiceGetUser:
    """Tests for get_user method."""

    def test_get_existing_user(self, service: UserService) -> None:
        """Test getting an existing user."""
        result = service.get_user(1)
        
        assert result.success is True
        assert result.data is not None
        assert result.data.name == "Alice"

    def test_get_nonexistent_user(self, service: UserService) -> None:
        """Test getting a non-existent user returns error."""
        result = service.get_user(999)
        
        assert result.success is False
        assert "not found" in result.error


class TestServiceCreateUser:
    """Tests for create_user method."""

    def test_create_new_user(self, service: UserService) -> None:
        """Test creating a new user successfully."""
        request = CreateUserRequest(name="Eve", email="eve@example.com", role="user")
        result = service.create_user(request)
        
        assert result.success is True
        assert result.data is not None
        assert result.data.id == 4
        assert result.data.name == "Eve"

    def test_duplicate_email_rejected(self, service: UserService) -> None:
        """Test that duplicate emails are rejected."""
        request1 = CreateUserRequest(name="Alice2", email="alice@example.com")
        result1 = service.create_user(request1)
        
        assert result1.success is False
        assert "already exists" in result1.error


class TestServiceUpdateUser:
    """Tests for update_user method."""

    def test_update_user_name(self, service: UserService) -> None:
        """Test updating a user's name."""
        request = UpdateUserRequest(name="Alice Updated")
        result = service.update_user(1, request)
        
        assert result.success is True
        assert result.data.name == "Alice Updated"

    def test_update_nonexistent_user(self, service: UserService) -> None:
        """Test updating a non-existent user returns error."""
        request = UpdateUserRequest(name="Ghost")
        result = service.update_user(999, request)
        
        assert result.success is False


class TestServiceDeleteUser:
    """Tests for delete_user method."""

    def test_delete_existing_user(self, service: UserService) -> None:
        """Test deleting an existing user."""
        result = service.delete_user(3)
        
        assert result.success is True
        
        # Verify deletion
        get_result = service.get_user(3)
        assert get_result.success is False


class TestServiceListUsers:
    """Tests for list_users method."""

    def test_list_returns_users(self, service: UserService) -> None:
        """Test that list returns all users."""
        result = service.list_users()
        
        assert result.success is True
        assert result.data is not None
        assert len(result.data) == 3
