"""Tests for the user repository module."""

import pytest

from demo_service.models import User
from demo_service.repository import UserRepository


@pytest.fixture
def repo() -> UserRepository:
    """Create a fresh repository instance for each test."""
    return UserRepository()


class TestRepositoryGetUserById:
    """Tests for get_user_by_id method (BUG #1)."""

    def test_get_existing_user(self, repo: UserRepository) -> None:
        """Test retrieving an existing user by ID."""
        user = repo.get_user_by_id(1)
        assert user is not None
        assert user.name == "Alice"

    def test_get_nonexistent_user(self, repo: UserRepository) -> None:
        """Test that None is returned for non-existent user."""
        user = repo.get_user_by_id(999)
        assert user is None


class TestRepositoryEmailDomain:
    """Tests for get_user_email_domain method (BUG #2)."""

    def test_get_email_domain_success(self, repo: UserRepository) -> None:
        """Test getting email domain for valid user."""
        domain = repo.get_user_email_domain(1)
        assert domain == "example.com"

    def test_get_email_domain_not_found(self, repo: UserRepository) -> None:
        """Test that None is returned for non-existent user."""
        domain = repo.get_user_email_domain(999)
        assert domain is None


class TestRepositoryScore:
    """Tests for compute_user_score method (BUG #3)."""

    def test_compute_score(self, repo: UserRepository) -> None:
        """Test computing score for a user."""
        score = repo.compute_user_score(1)
        assert isinstance(score, int)
        assert score > 0

    def test_compute_score_nonexistent_user(self, repo: UserRepository) -> None:
        """Test that error is raised for non-existent user."""
        with pytest.raises(ValueError, match="not found"):
            repo.compute_user_score(999)


class TestRepositoryCreateDelete:
    """Tests for create and delete operations (correct implementations)."""

    def test_create_user(self, repo: UserRepository) -> None:
        """Test creating a new user."""
        user = repo.create_user("Dave", "dave@example.com", "user")
        
        assert user.id == 4
        assert user.name == "Dave"
        assert user.email == "dave@example.com"
        
        retrieved = repo.get_user_by_id(4)
        assert retrieved is not None
        assert retrieved.name == "Dave"

    def test_delete_user(self, repo: UserRepository) -> None:
        """Test deleting an existing user."""
        result = repo.delete_user(3)
        assert result is True
        
        deleted = repo.get_user_by_id(3)
        assert deleted is None

    def test_delete_nonexistent_user(self, repo: UserRepository) -> None:
        """Test deleting a non-existing user returns False."""
        result = repo.delete_user(999)
        assert result is False


class TestRepositoryListUsers:
    """Tests for list_all_users method."""

    def test_list_returns_correct_count(self, repo: UserRepository) -> None:
        """Test that list returns all initial users."""
        users = repo.list_all_users()
        assert len(users) == 3

    def test_list_after_create(self, repo: UserRepository) -> None:
        """Test list count after creating a user."""
        repo.create_user("New User", "new@example.com")
        users = repo.list_all_users()
        assert len(users) == 4
