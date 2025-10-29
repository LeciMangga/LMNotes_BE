from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from db.session import get_db

from models.user import User
from schemas.user import UserCreate, UserLogin, UserRead, Token
from utils.security import hash_password, verify_password, create_access_token, verify_access_token

from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status

import traceback

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/users/login")

async def create_user(db: AsyncSession, user: UserCreate) -> UserRead:
    try:
        email_check = await db.execute(select(User).where(User.email == user.email))
        existing_user = email_check.scalars().first()

        if existing_user:
            raise ValueError("Email already registered")

        hashed_pw = hash_password(user.password)
        if isinstance(hashed_pw, bytes):
            hashed_pw = hashed_pw.decode("utf-8")

        db_user = User(
            name=user.name,
            email=user.email,
            password_hash=hashed_pw
        )

        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)

        return UserRead.model_validate(db_user, from_attributes=True)

    except Exception as e:
        traceback.print_exc()
        raise


async def login(db: AsyncSession, user: UserLogin) -> Token | None:
    try:
        check_email = user.email is not None

        if check_email:
            result = await db.execute(select(User).where(User.email == user.email))
            user_found = result.scalars().first()

        if not user_found or not verify_password(user.password, user_found.password_hash):
            raise ValueError("Invalid credentials"+ str(user_found))
        
        access_token = create_access_token(data={"sub": str(user_found.user_id)})
        return Token(access_token=access_token)
    except Exception as e:
        traceback.print_exc()
        raise

async def get_current_user(db: AsyncSession = Depends(get_db), token: str = Depends(oauth2_scheme)):
    
    payload = verify_access_token(token)

    if payload is None:
        raise credentials_exception
    
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    result = await db.execute(select(User).where(User.user_id == user_id))
    user = result.scalars().first()
    if user is None:
        raise credentials_exception

    return UserRead.model_validate(user, from_attributes=True)