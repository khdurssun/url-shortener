import secrets
import string

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.link import ShortLink

ALPHABET = string.ascii_letters + string.digits  


def generate_short_code(length: int = settings.short_code_length) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


async def create_short_link(
    db: AsyncSession, original_url: str, max_retries: int = 5
) -> ShortLink:
    for _ in range(max_retries):
        code = generate_short_code()
        link = ShortLink(short_code=code, original_url=original_url)
        db.add(link)
        try:
            await db.commit()
            await db.refresh(link)
            return link
        except IntegrityError:
            await db.rollback()

    raise RuntimeError("Не удалось сгенерировать уникальный короткий код")


async def resolve_and_track_click(
    db: AsyncSession, short_code: str
) -> ShortLink | None:
    stmt = (
        update(ShortLink)
        .where(ShortLink.short_code == short_code)
        .values(clicks=ShortLink.clicks + 1)
        .returning(ShortLink)
    )
    result = await db.execute(stmt)
    link = result.scalar_one_or_none()
    if link is None:
        return None

    await db.commit()
    return link


async def get_link_stats(db: AsyncSession, short_code: str) -> ShortLink | None:
    stmt = select(ShortLink).where(ShortLink.short_code == short_code)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()