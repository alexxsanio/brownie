from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .utilities.meta_search.ddgs import (
    search_and_summarize,
)

from .utilities.meta_search.exceptions import (
    SearchFailure,
    SynthesisFailure
)

router = APIRouter(tags=["Search"])


class SearchRequest(BaseModel):
    search_term: str = Field(min_length=1, max_length=1200)
    k: int = Field(default=5, ge=1, le=50)
    sub_summary_tokens: int = Field(default=800, ge=30, le=1000)
    max_summary_tokens: int = Field(default=2000, ge=30, le=4000)


@router.post("/meta_search")
def meta_search_endpoint(payload: SearchRequest):

    search_term = payload.search_term.strip()

    if not search_term:
        raise HTTPException(
            status_code=422,
            detail="Search term cannot be blank."
        )

    try:
        return search_and_summarize(
            search_term=search_term,
            k=payload.k,
            sub_summary_tokens=payload.sub_summary_tokens,
            max_summary_tokens=payload.max_summary_tokens
        )

    except SearchFailure as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

    except SynthesisFailure as exc:
        raise HTTPException(
            status_code=502,
            detail={
                "message": str(exc),
                "results": exc.sources
            }
        ) from exc