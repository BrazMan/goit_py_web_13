from datetime import date, timedelta

from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from src.entity.models import Contact, User
from src.schemas.contact import ContactSchema, ContactUpdateSchema


async def get_contacts(db: AsyncSession, user: User, limit: int = 100, skip: int = 0):
    stmt = select(Contact).where(Contact.user_id==user.id).offset(skip).limit(limit)
    contacts = await db.execute(stmt)
    return contacts.scalars().all()


async def get_contact(db: AsyncSession, contact_id: int, user: User):
    stmt = select(Contact).where(Contact.id == contact_id, Contact.user_id==user.id)
    contact = await db.execute(stmt)
    return contact.scalar_one_or_none()


async def create_contact(db: AsyncSession, body: ContactSchema, user: User):
    contact = Contact(**body.model_dump(exclude_unset=True), user_id=user.id)
    db.add(contact)
    await db.commit()
    await db.refresh(contact)
    return contact


async def update_contact(contact_id: int, body: ContactUpdateSchema, db: AsyncSession, user: User):
    stmt = select(Contact).where(Contact.id == contact_id, Contact.user_id==user.id)
    result = await db.execute(stmt)
    contact = result.scalar_one_or_none()
    if contact is None:
        return None
    updated_contact = body.model_dump(exclude_unset=True, exclude_none=True)
    for key, value in updated_contact.items():
        setattr(contact, key, value)
    await db.commit()
    await db.refresh(contact)
    return contact


async def delete_contact(db: AsyncSession, contact_id: int, user: User):
    stmt = select(Contact).where(Contact.id == contact_id, Contact.user_id==user.id)
    result = await db.execute(stmt)
    contact = result.scalar_one_or_none()
    if contact:
        await db.delete(contact)
        await db.commit()
    return contact


async def closest_birthdays(db: AsyncSession, user: User, limit: int = 100):
    today = date.today()
    end_date = today + timedelta(days=7)
    upcoming = []
    stmt = select(Contact).where(Contact.user_id==user.id).limit(limit)
    result = await db.execute(stmt)
    contacts = result.scalars().all()
    for contact in contacts:
        contact_bd = contact.birthday
        this_year = contact_bd.replace(year=today.year)
        next_year = contact_bd.replace(year=today.year + 1)
        if today <= this_year <= end_date or today <= next_year <= end_date:
            upcoming.append(contact)
    return upcoming


async def find_contact(db: AsyncSession, query: str, user: User):
    stmt = select(Contact).where(Contact.user_id==user.id,
        or_(Contact.first_name.ilike(f"%{query}%"), Contact.last_name.ilike(f"%{query}%"), Contact.email == query))
    contacts = await db.execute(stmt)
    return contacts.scalars().all()
