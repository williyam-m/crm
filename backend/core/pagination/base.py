"""
Standard pagination classes.
"""
from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """Default paginator for all CRM API endpoints."""
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class LargePagination(PageNumberPagination):
    """For bulk / export endpoints."""
    page_size = 100
    page_size_query_param = "page_size"
    max_page_size = 500


class SmallPagination(PageNumberPagination):
    """For lookup / autocomplete endpoints."""
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50
