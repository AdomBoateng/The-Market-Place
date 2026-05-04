from fastapi import Query
from typing import Optional

def pagination_params(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    page: Optional[int] = Query(None, ge=1),
    page_size: Optional[int] = Query(None, ge=1, le=100),
):
    # If page and page_size are provided, calculate limit and offset
    actual_limit = limit
    actual_offset = offset

    if page is not None and page_size is not None:
        actual_limit = page_size
        actual_offset = (page - 1) * page_size

    return {
        "limit": actual_limit,
        "offset": actual_offset
    }
