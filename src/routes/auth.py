from asyncpg import InternalServerError
from fastapi.responses import HTMLResponse
from fastapi import APIRouter, HTTPException, Depends, status, Query, Path, Security, BackgroundTasks, Request
from fastapi.security import OAuth2PasswordRequestForm, HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_limiter.depends import RateLimiter
from libgravatar import Gravatar
import pickle

from src.database.connect import get_db
from src.repository import users as users_repository
from src.schemas.user import UserResponse, UserSchema, TokenSchema, ResetPasswordSchema
from src.schemas.email import RequestEmail, RequestPasswordResetSchema
from src.service.auth import auth_service
from src.service.email import send_email_verify, send_email_reset_password
from src.service.limiter import limiter

router = APIRouter(prefix="/auth", tags=["auth"])
get_ref_token = HTTPBearer()


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(RateLimiter(limiter=limiter))])
async def signup(body: UserSchema, bt: BackgroundTasks, request: Request, db: AsyncSession = Depends(get_db)):
    exist_user = await users_repository.get_user_by_email(body.email, db)
    if exist_user:
        raise HTTPException(status_code=409, detail="Account already exists")
    body.password = auth_service.get_password_hash(body.password)
    new_user = await users_repository.create_user(body, db)
    bt.add_task(send_email_verify, new_user.email, new_user.username, str(request.base_url))
    return new_user


@router.post("/login", response_model=TokenSchema, dependencies=[Depends(RateLimiter(limiter=limiter))])
async def login(body: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    user = await users_repository.get_user_by_email(body.username, db)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email")
    if not user.confirmed:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Email not confirmed')
    if not auth_service.verify_password(body.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect password")

    access_token = await auth_service.create_access_token({'sub': user.email})
    refresh_token = await auth_service.create_refresh_token({'sub': user.email})
    await users_repository.update_token(user, refresh_token, db)
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}


@router.get("/refresh_token", dependencies=[Depends(RateLimiter(limiter=limiter))])
async def refresh_token(credentials: HTTPAuthorizationCredentials = Security(get_ref_token),
                        db: AsyncSession = Depends(get_db)):
    token = credentials.credentials
    email = await auth_service.decode_refresh_token(token)
    user = await users_repository.get_user_by_email(email, db)
    if user.refresh_token != token:
        await users_repository.update_token(user, None, db)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect refresh token")
    access_token = await auth_service.create_access_token({'sub': user.email})
    refresh_token = await auth_service.create_refresh_token({'sub': user.email})
    await users_repository.update_token(user, refresh_token, db)
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}


@router.get('/confirmed_email/{token}', dependencies=[Depends(RateLimiter(limiter=limiter))])
async def confirmed_email(token: str, db: AsyncSession = Depends(get_db)):
    email = await auth_service.get_email_from_token(token)
    user = await users_repository.get_user_by_email(email, db)
    if user is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verification error")
    if user.confirmed:
        return {"message": "Your email is already confirmed"}
    await users_repository.verify_email(email, db)
    return {"message": "Email confirmed"}


@router.post('/request_email', dependencies=[Depends(RateLimiter(limiter=limiter))])
async def request_email(body: RequestEmail, background_tasks: BackgroundTasks, request: Request,
                        db: AsyncSession = Depends(get_db)):
    user = await users_repository.get_user_by_email(body.email, db)

    if user.confirmed:
        return {"message": "Your email is already confirmed"}
    if user:
        background_tasks.add_task(send_email_verify, user.email, user.username, str(request.base_url))
    return {"message": "Check your email for confirmation."}


@router.post("/request_reset_password", dependencies=[Depends(RateLimiter(limiter=limiter))])
async def request_reset_password(body: RequestPasswordResetSchema, background_tasks: BackgroundTasks, request: Request, db: AsyncSession = Depends(get_db)):
    user = await users_repository.get_user_by_email(body.email, db)
    if user:
        background_tasks.add_task(send_email_reset_password,user.email, user.username, str(request.base_url))
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect email")

    return {"message": "Password reset email has been sent"}


@router.post('/reset_password', dependencies=[Depends(RateLimiter(limiter=limiter))])
async def reset_password(body: ResetPasswordSchema, background_task: BackgroundTasks, request: Request,
                         db: AsyncSession = Depends(get_db)):
    email = await auth_service.decode_reset_password_token(body.token)
    hashed_pass = auth_service.get_password_hash(body.new_password)
    if email:
        user = await users_repository.reset_password(email, hashed_pass, db)
        auth_service.cache.set(user.email, pickle.dumps(user))
        auth_service.cache.expire(user.email, 900)
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return {"message": "Password reset"}

