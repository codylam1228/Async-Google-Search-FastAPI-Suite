"""
pyScript Package

This package contains Python scripts for Google Custom Search API operations.

Modules:
- google_search_api: Main API client for Google Custom Search
- example_usage: Example usage patterns and demonstrations
- main: Main application entry point with CLI and interactive modes
"""

from .google_search_api import (
    GoogleCustomSearchAPI,
    SafeSearch,
    SearchType,
    SiteSearchFilter,
    LanguageRestriction,
    SearchResult,
    SearchResponse,
)

__version__ = "1.0.0"
__author__ = "Google Custom Search API Client"

__all__ = [
    "GoogleCustomSearchAPI",
    "SafeSearch",
    "SearchType",
    "SiteSearchFilter",
    "LanguageRestriction",
    "SearchResult",
    "SearchResponse",
]
