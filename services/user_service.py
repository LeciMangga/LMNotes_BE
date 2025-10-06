from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from models.user import User
from schemas.user import UserCreate, UserRead
from utils.security import hash_password

async def create_user(db: AsyncSession, user: UserCreate) -> UserRead:
    try:
        email_check = await db.execute(select(User).where(User.email == user.email))
        existing_user = email_check.scalars().first()

        if existing_user:
            raise ValueError("Email already registered")

        hashed_pw = hash_password(user.password)
        if isinstance(hashed_pw, bytes):
            hashed_pw = hashed_pw.decode("utf-8")  # pastikan string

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
        import traceback
        traceback.print_exc()
        raise
