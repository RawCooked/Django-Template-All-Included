"""
Default pagination classes.

* StandardPagination — offset-based, suitable for most paged UIs.
* StandardCursorPagination — cursor-based, stable on append-heavy lists
  (activity feeds, audit logs).

Tip: prefer CursorPagination on tables where rows are inserted at the head
(newest first) because offsets shift as new rows arrive.
"""

from __future__ import annotations

from rest_framework.pagination import CursorPagination, LimitOffsetPagination


class StandardPagination(LimitOffsetPagination):
    default_limit = 25
    max_limit = 200
    limit_query_param = "limit"
    offset_query_param = "offset"


class StandardCursorPagination(CursorPagination):
    page_size = 50
    max_page_size = 200
    ordering = "-created_at"
    cursor_query_param = "cursor"
    page_size_query_param = "page_size"
