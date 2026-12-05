from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.schemas.link import LinkCreateRequest, LinkResponse
from app.services.shortener import (
    create_short_link,
    get_link_stats,
    resolve_and_track_click,
)

router = APIRouter()


def _to_response(link) -> LinkResponse:
    base = settings.base_url.rstrip("/")
    return LinkResponse(
        short_code=link.short_code,
        short_url=f"{base}/{link.short_code}",
        original_url=link.original_url,
        clicks=link.clicks,
        created_at=link.created_at,
    )


@router.post(
    "/api/links",
    response_model=LinkResponse,
    status_code=status.HTTP_201_CREATED,
)
async def shorten_url(
    payload: LinkCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> LinkResponse:
    link = await create_short_link(db=db, original_url=str(payload.original_url))
    return _to_response(link)


@router.get("/api/links/{short_code}", response_model=LinkResponse)
async def link_stats(
    short_code: str,
    db: AsyncSession = Depends(get_db),
) -> LinkResponse:
    link = await get_link_stats(db=db, short_code=short_code)
    if link is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ссылка не найдена",
        )
    return _to_response(link)


@router.get("/{short_code}")
async def redirect_to_original(
    short_code: str,
    db: AsyncSession = Depends(get_db),
) -> RedirectResponse:
    link = await resolve_and_track_click(db=db, short_code=short_code)
    if link is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Короткая ссылка не найдена",
        )
    return RedirectResponse(
        url=link.original_url,
        status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    )