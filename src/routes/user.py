from fastapi import HTTPException, APIRouter, Depends, status, Path, Query, File, UploadFile
from fastapi_limiter.depends import RateLimiter
from sqlalchemy.ext.asyncio import AsyncSession
import cloudinary
import cloudinary.uploader
import pickle

from src.database.connect import get_db
from src.entity.models import User
from src.schemas.user import UserResponse
from src.service.auth import auth_service
from src.service.limiter import limiter
from src.conf.config import config
from src.repository import users as users_repository

router = APIRouter(
    prefix="/user",
    tags=["user"],
)
cloudinary.config(cloud_name=config.CLOUDINARY_NAME, api_key=config.CLOUDINARY_API_KEY,
                  api_secret=config.CLOUDINARY_API_SECRET, secure=True)


@router.get("/me", response_model=UserResponse)
async def get_current_user(user: User = Depends(auth_service.get_current_user)):
    return user


@router.patch("/avatar", response_model=UserResponse)
async def update_avatar(file: UploadFile = File(), user: User = Depends(auth_service.get_current_user),
                           db: AsyncSession = Depends(get_db)):
    public_id = f"HW13/{user.email}"
    avatar = cloudinary.uploader.upload(file.file, public_id=public_id, asset_folder="HW13", overwrite=True)
    print(avatar)
    avatar_url = cloudinary.CloudinaryImage(public_id).build_url(width=250, height=250, crop="fill", version=avatar.get("version"))
    user = await users_repository.update_avatar(user.email, avatar_url, db)
    auth_service.cache.set(user.email, pickle.dumps(user))
    auth_service.cache.expire(user.email, 900)
    return user
