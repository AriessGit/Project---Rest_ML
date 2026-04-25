from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
import logging

from auth import create_access_token
import dal_users

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Users"])


class UserCreate(BaseModel):
    user_name: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=4, max_length=100)


class UserUpdate(BaseModel):
    user_name: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=4, max_length=100)


class LoginRequest(BaseModel):
    user_name: str
    password: str


@router.get("/users")
def get_users():
    """Return all users (without passwords)."""
    users = dal_users.get_all_users()
    logger.info("GET /users — returned %d users", len(users))
    return users


@router.get("/users/{user_id}")
def get_user(user_id: int):
    """Return a single user by ID."""
    user = dal_users.get_user_by_id(user_id)
    if user is None:
        logger.warning("GET /users/%d — not found", user_id)
        raise HTTPException(status_code=404, detail="User not found")
    logger.info("GET /users/%d — found user '%s'", user_id, user["user_name"])
    return user


@router.post("/users", status_code=201)
def create_user(user: UserCreate):
    """Register a new user with 10 free predictions."""
    new_user = dal_users.insert_user(
        user_name=user.user_name,
        email=user.email,
        password=user.password,
    )

    if new_user is None:
        logger.warning("POST /users — duplicate username or email: '%s'", user.user_name)
        raise HTTPException(
            status_code=400,
            detail="Username or email already exists",
        )

    logger.info("POST /users — created user '%s' (id=%d)", new_user["user_name"], new_user["id"])
    return new_user


@router.put("/users/{user_id}")
def update_user(user_id: int, user: UserUpdate):
    """Update an existing user's details."""
    updated_user = dal_users.update_user(
        user_id=user_id,
        user_name=user.user_name,
        email=user.email,
        password=user.password,
    )

    if updated_user is None:
        logger.warning("PUT /users/%d — not found", user_id)
        raise HTTPException(status_code=404, detail="User not found")

    if updated_user == "duplicate":
        logger.warning("PUT /users/%d — duplicate username or email", user_id)
        raise HTTPException(
            status_code=400,
            detail="Username or email already exists",
        )

    logger.info("PUT /users/%d — updated successfully", user_id)
    return updated_user


@router.delete("/users/{user_id}")
def delete_user(user_id: int):
    """Delete a user by ID."""
    deleted_user = dal_users.delete_user(user_id)

    if deleted_user is None:
        logger.warning("DELETE /users/%d — not found", user_id)
        raise HTTPException(status_code=404, detail="User not found")

    logger.info("DELETE /users/%d — deleted user '%s'", user_id, deleted_user["user_name"])
    return {
        "message": "User deleted successfully",
        "user": deleted_user,
    }


@router.post("/auth/login")
def login(login_data: LoginRequest):
    """Authenticate user and return a JWT token."""
    is_valid = dal_users.login_user(
        user_name=login_data.user_name,
        password=login_data.password,
    )

    if not is_valid:
        logger.warning("POST /auth/login — failed login attempt for '%s'", login_data.user_name)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    access_token = create_access_token(login_data.user_name)
    logger.info("POST /auth/login — user '%s' logged in successfully", login_data.user_name)
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


@router.delete("/users/tables/recreate")
def recreate_users_table():
    """Drop and recreate the users table (dev utility)."""
    dal_users.recreate_table_users()
    logger.warning("Users table dropped and recreated")
    return {"message": "Users table dropped and recreated successfully"}
