"""Repository pattern for database access - provides abstraction layer."""
from abc import ABC, abstractmethod
from typing import Optional, List
from sqlalchemy.orm import Session
from .models import User, SavedRoute


class IUserRepository(ABC):
    """Abstract interface for user repository."""

    @abstractmethod
    def create(self, email: str, password_hash: str) -> User:
        """Create a new user."""
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        pass

    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        pass

    @abstractmethod
    def update(self, user: User) -> User:
        """Update an existing user."""
        pass

    @abstractmethod
    def delete(self, user_id: int) -> bool:
        """Delete a user by ID."""
        pass


class SQLAlchemyUserRepository(IUserRepository):
    """SQLAlchemy concrete implementation of user repository."""

    def __init__(self, session: Session):
        """Initialize with a SQLAlchemy session."""
        self.session = session

    def create(self, email: str, password_hash: str) -> User:
        """Create a new user."""
        user = User(email=email, password_hash=password_hash)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.session.query(User).filter(User.email == email).first()

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self.session.query(User).filter(User.id == user_id).first()

    def update(self, user: User) -> User:
        """Update an existing user."""
        self.session.merge(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def delete(self, user_id: int) -> bool:
        """Delete a user by ID."""
        user = self.get_by_id(user_id)
        if not user:
            return False
        self.session.delete(user)
        self.session.commit()
        return True


def get_user_repository(session: Session) -> IUserRepository:
    """Factory function to get user repository instance."""
    return SQLAlchemyUserRepository(session)


class ISavedRouteRepository(ABC):
    """Abstract interface for saved routes repository."""

    @abstractmethod
    def list_for_user(self, user_id: int) -> List[SavedRoute]:
        """List saved routes for a user."""
        pass

    @abstractmethod
    def create(
        self,
        user_id: int,
        name: str,
        route_data: str,
        distance_km: float,
        route_type: str,
    ) -> SavedRoute:
        """Create a saved route."""
        pass

    @abstractmethod
    def get_for_user(self, user_id: int, route_id: int) -> Optional[SavedRoute]:
        """Get a saved route owned by a user."""
        pass

    @abstractmethod
    def delete_for_user(self, user_id: int, route_id: int) -> bool:
        """Delete a saved route owned by a user."""
        pass


class SQLAlchemySavedRouteRepository(ISavedRouteRepository):
    """SQLAlchemy concrete implementation of saved routes repository."""

    def __init__(self, session: Session):
        self.session = session

    def list_for_user(self, user_id: int) -> List[SavedRoute]:
        return (
            self.session.query(SavedRoute)
            .filter(SavedRoute.user_id == user_id)
            .order_by(SavedRoute.created_at.desc())
            .all()
        )

    def create(
        self,
        user_id: int,
        name: str,
        route_data: str,
        distance_km: float,
        route_type: str,
    ) -> SavedRoute:
        saved = SavedRoute(
            user_id=user_id,
            name=name,
            route_data=route_data,
            distance_km=distance_km,
            route_type=route_type,
        )
        self.session.add(saved)
        self.session.commit()
        self.session.refresh(saved)
        return saved

    def get_for_user(self, user_id: int, route_id: int) -> Optional[SavedRoute]:
        return (
            self.session.query(SavedRoute)
            .filter(SavedRoute.user_id == user_id, SavedRoute.id == route_id)
            .first()
        )

    def delete_for_user(self, user_id: int, route_id: int) -> bool:
        saved = self.get_for_user(user_id, route_id)
        if not saved:
            return False
        self.session.delete(saved)
        self.session.commit()
        return True


def get_saved_route_repository(session: Session) -> ISavedRouteRepository:
    """Factory function to get saved route repository instance."""
    return SQLAlchemySavedRouteRepository(session)
