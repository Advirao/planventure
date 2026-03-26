"""Unit tests for the User model."""

import pytest
from models.user import User


def test_create_user(db):
    """User can be created with required fields and persisted."""
    user = User(username="alice", email="alice@example.com")
    user.set_password("secret123")
    db.session.add(user)
    db.session.commit()

    fetched = db.session.get(User, user.id)
    assert fetched is not None
    assert fetched.username == "alice"
    assert fetched.email == "alice@example.com"
    assert fetched.created_at is not None


def test_set_and_check_password(db):
    """Password hash is stored and correct passwords are accepted."""
    user = User(username="bob", email="bob@example.com")
    user.set_password("my_secure_password")
    db.session.add(user)
    db.session.commit()

    assert user.password_hash is not None
    assert user.password_hash != "my_secure_password"
    assert user.check_password("my_secure_password") is True


def test_wrong_password_rejected(db):
    """Incorrect passwords are rejected by check_password."""
    user = User(username="carol", email="carol@example.com")
    user.set_password("correct_password")
    db.session.add(user)
    db.session.commit()

    assert user.check_password("wrong_password") is False


def test_to_dict_excludes_password(db):
    """to_dict returns expected fields and never exposes the password hash."""
    user = User(username="dave", email="dave@example.com")
    user.set_password("pw")
    db.session.add(user)
    db.session.commit()

    result = user.to_dict()
    assert result["username"] == "dave"
    assert result["email"] == "dave@example.com"
    assert "id" in result
    assert "created_at" in result
    assert "password_hash" not in result


def test_unique_email_constraint(db):
    """Two users cannot share the same email address."""
    u1 = User(username="eve", email="shared@example.com")
    u1.set_password("pw")
    u2 = User(username="frank", email="shared@example.com")
    u2.set_password("pw")
    db.session.add(u1)
    db.session.commit()
    db.session.add(u2)

    with pytest.raises(Exception):
        db.session.commit()


def test_unique_username_constraint(db):
    """Two users cannot share the same username."""
    u1 = User(username="duplicate", email="u1@example.com")
    u1.set_password("pw")
    u2 = User(username="duplicate", email="u2@example.com")
    u2.set_password("pw")
    db.session.add(u1)
    db.session.commit()
    db.session.add(u2)

    with pytest.raises(Exception):
        db.session.commit()
