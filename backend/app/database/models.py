"""SQLAlchemy models for the application."""
from sqlalchemy import Column, Integer, String, Boolean, Float, Text
from .base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """User model for authentication and profile."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}')>"


# Scaffolding for future features
class SavedRoute(Base, TimestampMixin):
    """Saved route for authenticated users (future feature)."""
    __tablename__ = "saved_routes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)  # FK to users.id
    name = Column(String(255), nullable=False)
    route_data = Column(Text, nullable=False)  # JSON-serialized route
    distance_km = Column(Float, nullable=False)
    route_type = Column(String(20), nullable=False)  # "loop" or "out-and-back"

    def __repr__(self):
        return f"<SavedRoute(id={self.id}, user_id={self.user_id}, name='{self.name}')>"


class UserPreference(Base, TimestampMixin):
    """User preferences and settings (future feature)."""
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)  # FK to users.id
    preference_key = Column(String(100), nullable=False)
    preference_value = Column(String, nullable=False)

    def __repr__(self):
        return f"<UserPreference(user_id={self.user_id}, key='{self.preference_key}')>"
