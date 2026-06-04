from asyncpg import InternalServerError
from fastapi import APIRouter, HTTPException, Depends, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.connect import get_db
from src.entity.models import User
from src.repository import contacts as contact_repository
from src.schemas.contact import ContactResponse, ContactSchema, ContactUpdateSchema
from src.service.auth import auth_service
from src.service.limiter import limiter_for_create, limiter

from fastapi_limiter.depends import RateLimiter


router = APIRouter(prefix='/contacts', tags=['contacts'])


@router.get('/', response_model=list[ContactResponse], dependencies=[Depends(RateLimiter(limiter=limiter))])
async def get_contacts(db: AsyncSession = Depends(get_db), limit: int = Query(10, ge=10, le=100),
                       offset: int = Query(0, ge=0), current_user: User = Depends(auth_service.get_current_user)):
    contacts = await contact_repository.get_contacts(db, current_user, limit, offset)
    return contacts


# Пошук за іменем, прізвищем чи адресою електронної пошти
@router.get('/search', response_model=list[ContactResponse], dependencies=[Depends(RateLimiter(limiter=limiter))])
async def search_contacts(value: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    contact = await contact_repository.find_contact(db, value, current_user)
    if not contact:
        raise HTTPException(status_code=404, detail='Contact not found')
    return contact


# Отримати список контактів з днями народження на найближчі 7 днів.
@router.get('/birthdays_in_seven', response_model=list[ContactResponse], dependencies=[Depends(RateLimiter(limiter=limiter))])
async def closest_contacts_birthdays(db: AsyncSession = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    contact = await contact_repository.closest_birthdays(db, current_user)
    if not contact:
        raise HTTPException(status_code=404, detail='There is no birthdays for this week')
    return contact


@router.get('/{contact_id}', response_model=ContactResponse, dependencies=[Depends(RateLimiter(limiter=limiter))])
async def get_contact(contact_id: int = Path(ge=1), db: AsyncSession = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    contact = await contact_repository.get_contact(db, contact_id, current_user)
    if contact is None:
        raise HTTPException(status_code=404, detail='Contact not found')
    return contact


@router.post('/', response_model=ContactResponse, status_code=status.HTTP_201_CREATED, description='No more than 3 requests per minute', dependencies=[Depends(RateLimiter(limiter=limiter_for_create))])
async def create_contact(body: ContactSchema, db: AsyncSession = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    contact = await contact_repository.create_contact(db, body, current_user)
    return contact


@router.put('/{contact_id}', dependencies=[Depends(RateLimiter(limiter=limiter))])
async def update_contact(contact_id: int, body: ContactUpdateSchema, db: AsyncSession = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    contact = await contact_repository.update_contact(contact_id, body, db, current_user)
    if contact is None:
        raise HTTPException(status_code=404, detail='Contact not found')
    return contact


@router.delete('/{contact_id}', status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(RateLimiter(limiter=limiter))])
async def delete_contact(contact_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    contact = await contact_repository.delete_contact(db, contact_id, current_user)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return None
