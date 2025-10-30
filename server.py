"""
FastAPI Server for Google Custom Search API

Provides both GET and POST endpoints to perform Google Custom Search queries
with support for all available API parameters.

GET endpoint: /search?query=...&param1=value1&param2=value2
POST endpoint: /search (with JSON body)
"""

from typing import Optional, Dict, Any, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
import uvicorn
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from scripts.google_search_api import (
    GoogleCustomSearchAPI,
    SearchResponse,
    SearchResult,
    SafeSearch,
    LanguageRestriction,
    SearchType,
    SiteSearchFilter,
    ImgSize,
    ImgType,
    ImgColorType,
    ImgDominantColor,
    DuplicateFilter,
    TurnOffC2C,
    CountryCode,
    FileType,
)


app = FastAPI(
    title="Google Custom Search API Server",
    description="FastAPI server providing GET and POST endpoints for Google Custom Search",
    version="1.0.0"
)


# === Helper Functions ===

def clean_empty_strings(value: Optional[str]) -> Optional[str]:
    """Convert empty strings to None for cleaner parameter handling"""
    return None if value == "" else value


# === Pydantic Models ===

class SearchRequest(BaseModel):
    """
    Pydantic model for search request parameters.
    All parameters are strings (or optional strings) to support both GET and POST requests.
    Enums are converted in the endpoint logic.
    """
    # Required parameter
    query: str = Field(..., description="Search query string")
    
    # Results configuration
    num_results: int = Field(10, ge=1, le=10, description="Number of results per page (1-10)")
    start_index: int = Field(1, ge=1, description="Index of first result (default: 1)")
    
    # Safe search filter
    safe_search: Optional[str] = Field(None, description="SafeSearch setting: 'active' or 'off'")
    
    # Search type
    search_type: Optional[str] = Field(None, description="Search type: 'web' or 'image'")
    
    # Language and Location
    lr: Optional[str] = Field(None, description="Language restriction (e.g., 'lang_en', 'lang_ja')")
    gl: Optional[str] = Field(None, description="Geolocation of end user (two-letter country code, e.g., 'us')")
    cr: Optional[str] = Field(None, description="Country restriction (e.g., 'US', 'countryUS', 'countryUS|countryCA')")
    hl: Optional[str] = Field(None, description="Interface language (e.g., 'en', 'es')")
    googlehost: Optional[str] = Field(None, description="Googlehost (deprecated, prefer gl)")
    
    # Query Modifiers
    exact_terms: Optional[str] = Field(None, description="Terms that must appear in results")
    exclude_terms: Optional[str] = Field(None, description="Terms to exclude from results")
    or_terms: Optional[str] = Field(None, description="At least one of these terms must appear")
    hq: Optional[str] = Field(None, description="Additional query terms to search for")
    
    # Site Search
    site_search: Optional[str] = Field(None, description="Site to search (e.g., 'example.com')")
    site_search_filter: Optional[str] = Field(None, description="Site search filter: 'i' (include) or 'e' (exclude)")
    link_site: Optional[str] = Field(None, description="Sites that link to this URL")
    
    # Date and Range
    date_restrict: Optional[str] = Field(None, description="Date restrict (e.g., 'd7', 'w2', 'm1', 'y1')")
    low_range: Optional[str] = Field(None, description="Minimum value for numeric range search")
    high_range: Optional[str] = Field(None, description="Maximum value for numeric range search")
    
    # File Type Filter
    file_type: Optional[str] = Field(None, description="File type filter (e.g., 'pdf', 'doc')")
    
    # Content Filtering
    filter_option: Optional[str] = Field("1", description="Duplicate filter: '0' (off) or '1' (on)")
    c2coff: Optional[str] = Field("0", description="Chinese search: '0' (enabled) or '1' (disabled)")
    
    # Rights
    rights: Optional[str] = Field(None, description="Filter by usage rights (e.g., 'cc_publicdomain')")
    
    # Sorting
    sort: Optional[str] = Field(None, description="Custom sort specification")
    
    # Image Filters (for image search)
    img_size: Optional[str] = Field(None, description="Image size: 'icon', 'small', 'medium', 'large', 'xlarge', 'xxlarge', 'huge'")
    img_type: Optional[str] = Field(None, description="Image type: 'clipart', 'face', 'lineart', 'stock', 'photo', 'animated'")
    img_color_type: Optional[str] = Field(None, description="Image color type: 'color', 'gray', 'mono', 'trans'")
    img_dominant_color: Optional[str] = Field(None, description="Dominant color: 'black', 'blue', 'brown', 'gray', 'green', 'orange', 'pink', 'purple', 'red', 'teal', 'white', 'yellow'")
    
    # Request timeout
    timeout: int = Field(30, ge=1, description="Request timeout in seconds")

    class Config:
        json_schema_extra = {
            "example": {
                "query": "machine learning",
                "num_results": 10,
                "start_index": 1,
                "safe_search": "active",
                "search_type": "web",
                "lr": "lang_en",
                "gl": "us",
                "site_search": "github.com",
                "site_search_filter": "i",
                "date_restrict": "y1",
                "filter_option": "1",
                "c2coff": "0",
            }
        }


class SearchResultResponse(BaseModel):
    """Response model for a single search result"""
    title: str
    link: str
    snippet: str
    display_link: str
    formatted_url: str
    html_title: str
    html_snippet: str
    pagemap: Optional[Dict[str, Any]] = None
    
    # Image-specific fields
    image_url: Optional[str] = None
    image_width: Optional[int] = None
    image_height: Optional[int] = None
    image_byte_size: Optional[int] = None
    image_context_link: Optional[str] = None
    image_thumbnail_url: Optional[str] = None
    image_thumbnail_width: Optional[int] = None
    image_thumbnail_height: Optional[int] = None


class SearchResponseModel(BaseModel):
    """Response model for search results"""
    total_results: int
    search_time: float
    results: List[SearchResultResponse]
    spelling_suggestion: Optional[str] = None
    next_page_start_index: Optional[int] = None
    context: Optional[Dict[str, Any]] = None
    queries: Optional[Dict[str, Any]] = None


# === Helper Functions ===

def convert_to_enum(value: Optional[str], enum_class):
    """
    Convert string value to enum.
    
    Args:
        value: String value to convert
        enum_class: Enum class to convert to
    
    Returns:
        Enum value or None if value is None
    
    Raises:
        HTTPException: If value is invalid
    """
    if value is None:
        return None
    
    # Handle special case for SearchType
    if enum_class == SearchType:
        value_lower = value.lower()
        if value_lower == "web":
            return SearchType.WEB
        elif value_lower == "image":
            return SearchType.IMAGE
        else:
            raise HTTPException(status_code=400, detail=f"Invalid search_type: {value}. Valid values: 'web', 'image'")
    
    try:
        # Try to find enum by value
        for item in enum_class:
            if item.value == value or (isinstance(item.value, str) and item.value.lower() == value.lower()):
                return item
        
        # Try to find enum by name
        return enum_class[value.upper()]
    except (KeyError, ValueError):
        valid_values = [item.value for item in enum_class if item.value is not None]
        raise HTTPException(
            status_code=400,
            detail=f"Invalid value '{value}' for {enum_class.__name__}. Valid values: {valid_values}"
        )


def convert_country_code(value: Optional[str]) -> Optional[str]:
    """
    Convert country code string to proper format.
    
    Args:
        value: Country code string (e.g., 'US', 'countryUS', 'countryUS|countryCA')
    
    Returns:
        Properly formatted country code string or None
    """
    if value is None:
        return None
    
    # If already in correct format (contains 'country'), return as is
    if 'country' in value.lower():
        return value
    
    # If it's a simple two-letter code, try to convert
    if len(value) == 2:
        try:
            country = CountryCode[value.upper()]
            return f"country{country.value}"
        except KeyError:
            # Return as is and let the API validate
            return value
    
    # Otherwise return as is
    return value


def perform_search(params: SearchRequest) -> SearchResponse:
    """
    Perform Google Custom Search using the provided parameters.
    
    Args:
        params: SearchRequest object containing all search parameters
    
    Returns:
        SearchResponse object with results
    
    Raises:
        HTTPException: If search fails or parameters are invalid
    """
    try:
        # Initialize API client
        api = GoogleCustomSearchAPI()
        
        # Convert string parameters to enums
        safe_search_enum = convert_to_enum(params.safe_search, SafeSearch) if params.safe_search else None
        search_type_enum = convert_to_enum(params.search_type, SearchType) if params.search_type else None
        lr_enum = convert_to_enum(params.lr, LanguageRestriction) if params.lr else None
        site_search_filter_enum = convert_to_enum(params.site_search_filter, SiteSearchFilter) if params.site_search_filter else None
        img_size_enum = convert_to_enum(params.img_size, ImgSize) if params.img_size else None
        img_type_enum = convert_to_enum(params.img_type, ImgType) if params.img_type else None
        img_color_type_enum = convert_to_enum(params.img_color_type, ImgColorType) if params.img_color_type else None
        img_dominant_color_enum = convert_to_enum(params.img_dominant_color, ImgDominantColor) if params.img_dominant_color else None
        filter_option_enum = convert_to_enum(params.filter_option, DuplicateFilter) if params.filter_option else DuplicateFilter.ON
        c2coff_enum = convert_to_enum(params.c2coff, TurnOffC2C) if params.c2coff else TurnOffC2C.ENABLED
        
        # Handle country restriction (cr)
        cr_value = convert_country_code(params.cr)
        
        # Handle file type (can be enum or string)
        file_type_value = None
        if params.file_type:
            try:
                file_type_value = convert_to_enum(params.file_type, FileType)
            except HTTPException:
                # If not a valid enum, use as string
                file_type_value = params.file_type
        
        # Perform search
        response = api.search(
            query=params.query,
            num_results=params.num_results,
            start_index=params.start_index,
            safe_search=safe_search_enum,
            search_type=search_type_enum,
            lr=lr_enum,
            gl=params.gl,
            cr=cr_value,
            hl=params.hl,
            googlehost=params.googlehost,
            exact_terms=params.exact_terms,
            exclude_terms=params.exclude_terms,
            or_terms=params.or_terms,
            hq=params.hq,
            site_search=params.site_search,
            site_search_filter=site_search_filter_enum,
            link_site=params.link_site,
            date_restrict=params.date_restrict,
            low_range=params.low_range,
            high_range=params.high_range,
            file_type=file_type_value,
            filter_option=filter_option_enum,
            c2coff=c2coff_enum,
            rights=params.rights,
            sort=params.sort,
            img_size=img_size_enum,
            img_type=img_type_enum,
            img_color_type=img_color_type_enum,
            img_dominant_color=img_dominant_color_enum,
            timeout=params.timeout,
        )
        
        return response
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


# === API Endpoints ===

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Google Custom Search API Server",
        "version": "1.0.0",
        "endpoints": {
            "GET /search": "Perform search with URL query parameters",
            "POST /search": "Perform search with JSON body",
            "GET /docs": "Interactive API documentation",
            "GET /health": "Health check endpoint"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/search", response_model=SearchResponseModel)
async def search_get(
    # Required parameter
    query: str = Query(..., description="Search query string"),
    
    # Results configuration
    num_results: int = Query(10, ge=1, le=10, description="Number of results per page (1-10)"),
    start_index: int = Query(1, ge=1, description="Index of first result"),
    
    # Safe search filter
    safe_search: Optional[str] = Query(None, description="SafeSearch setting: 'active' or 'off'"),
    
    # Search type
    search_type: Optional[str] = Query(None, description="Search type: 'web' or 'image'"),
    
    # Language and Location
    lr: Optional[str] = Query(None, description="Language restriction (e.g., 'lang_en')"),
    gl: Optional[str] = Query(None, description="Geolocation (two-letter country code, e.g., 'us')"),
    cr: Optional[str] = Query(None, description="Country restriction (e.g., 'US' or 'countryUS')"),
    hl: Optional[str] = Query(None, description="Interface language (e.g., 'en')"),
    googlehost: Optional[str] = Query(None, description="Googlehost (deprecated)"),
    
    # Query Modifiers
    exact_terms: Optional[str] = Query(None, description="Terms that must appear in results"),
    exclude_terms: Optional[str] = Query(None, description="Terms to exclude from results"),
    or_terms: Optional[str] = Query(None, description="At least one of these terms must appear"),
    hq: Optional[str] = Query(None, description="Additional query terms"),
    
    # Site Search
    site_search: Optional[str] = Query(None, description="Site to search (e.g., 'example.com')"),
    site_search_filter: Optional[str] = Query(None, description="'i' (include) or 'e' (exclude)"),
    link_site: Optional[str] = Query(None, description="Sites that link to this URL"),
    
    # Date and Range
    date_restrict: Optional[str] = Query(None, description="Date restrict (e.g., 'd7', 'w2', 'm1', 'y1')"),
    low_range: Optional[str] = Query(None, description="Minimum value for numeric range"),
    high_range: Optional[str] = Query(None, description="Maximum value for numeric range"),
    
    # File Type Filter
    file_type: Optional[str] = Query(None, description="File type (e.g., 'pdf', 'doc')"),
    
    # Content Filtering
    filter_option: Optional[str] = Query("1", description="Duplicate filter: '0' (off) or '1' (on)"),
    c2coff: Optional[str] = Query("0", description="Chinese search: '0' (enabled) or '1' (disabled)"),
    
    # Rights
    rights: Optional[str] = Query(None, description="Usage rights filter"),
    
    # Sorting
    sort: Optional[str] = Query(None, description="Custom sort specification"),
    
    # Image Filters
    img_size: Optional[str] = Query(None, description="Image size filter"),
    img_type: Optional[str] = Query(None, description="Image type filter"),
    img_color_type: Optional[str] = Query(None, description="Image color type"),
    img_dominant_color: Optional[str] = Query(None, description="Dominant color"),
    
    # Request timeout
    timeout: int = Query(30, ge=1, description="Request timeout in seconds"),
):
    """
    Perform Google Custom Search using GET request with URL query parameters.
    
    Example:
        GET /search?query=machine%20learning&num_results=10&safe_search=active&lr=lang_en
    """
    # Create SearchRequest object from query parameters
    # Clean empty strings to prevent validation errors
    search_request = SearchRequest(
        query=query,
        num_results=num_results,
        start_index=start_index,
        safe_search=clean_empty_strings(safe_search),
        search_type=clean_empty_strings(search_type),
        lr=clean_empty_strings(lr),
        gl=clean_empty_strings(gl),
        cr=clean_empty_strings(cr),
        hl=clean_empty_strings(hl),
        googlehost=clean_empty_strings(googlehost),
        exact_terms=clean_empty_strings(exact_terms),
        exclude_terms=clean_empty_strings(exclude_terms),
        or_terms=clean_empty_strings(or_terms),
        hq=clean_empty_strings(hq),
        site_search=clean_empty_strings(site_search),
        site_search_filter=clean_empty_strings(site_search_filter),
        link_site=clean_empty_strings(link_site),
        date_restrict=clean_empty_strings(date_restrict),
        low_range=clean_empty_strings(low_range),
        high_range=clean_empty_strings(high_range),
        file_type=clean_empty_strings(file_type),
        filter_option=clean_empty_strings(filter_option),
        c2coff=clean_empty_strings(c2coff),
        rights=clean_empty_strings(rights),
        sort=clean_empty_strings(sort),
        img_size=clean_empty_strings(img_size),
        img_type=clean_empty_strings(img_type),
        img_color_type=clean_empty_strings(img_color_type),
        img_dominant_color=clean_empty_strings(img_dominant_color),
        timeout=timeout,
    )
    
    # Perform search
    response = perform_search(search_request)
    
    # Convert SearchResponse to SearchResponseModel
    return SearchResponseModel(
        total_results=response.total_results,
        search_time=response.search_time,
        results=[
            SearchResultResponse(
                title=result.title,
                link=result.link,
                snippet=result.snippet,
                display_link=result.display_link,
                formatted_url=result.formatted_url,
                html_title=result.html_title,
                html_snippet=result.html_snippet,
                pagemap=result.pagemap,
                image_url=result.image_url,
                image_width=result.image_width,
                image_height=result.image_height,
                image_byte_size=result.image_byte_size,
                image_context_link=result.image_context_link,
                image_thumbnail_url=result.image_thumbnail_url,
                image_thumbnail_width=result.image_thumbnail_width,
                image_thumbnail_height=result.image_thumbnail_height,
            )
            for result in response.results
        ],
        spelling_suggestion=response.spelling_suggestion,
        next_page_start_index=response.next_page_start_index,
        context=response.context,
        queries=response.queries,
    )


@app.post("/search", response_model=SearchResponseModel)
async def search_post(request: SearchRequest):
    """
    Perform Google Custom Search using POST request with JSON body.
    
    Example:
        POST /search
        {
            "query": "machine learning",
            "num_results": 10,
            "safe_search": "active",
            "lr": "lang_en",
            "gl": "us",
            "site_search": "github.com",
            "site_search_filter": "i"
        }
    """
    # Perform search
    response = perform_search(request)
    
    # Convert SearchResponse to SearchResponseModel
    return SearchResponseModel(
        total_results=response.total_results,
        search_time=response.search_time,
        results=[
            SearchResultResponse(
                title=result.title,
                link=result.link,
                snippet=result.snippet,
                display_link=result.display_link,
                formatted_url=result.formatted_url,
                html_title=result.html_title,
                html_snippet=result.html_snippet,
                pagemap=result.pagemap,
                image_url=result.image_url,
                image_width=result.image_width,
                image_height=result.image_height,
                image_byte_size=result.image_byte_size,
                image_context_link=result.image_context_link,
                image_thumbnail_url=result.image_thumbnail_url,
                image_thumbnail_width=result.image_thumbnail_width,
                image_thumbnail_height=result.image_thumbnail_height,
            )
            for result in response.results
        ],
        spelling_suggestion=response.spelling_suggestion,
        next_page_start_index=response.next_page_start_index,
        context=response.context,
        queries=response.queries,
    )


if __name__ == "__main__":
    """
    Run the FastAPI server with uvicorn.
    
    Usage:
        python server.py
        
    Or with uv:
        uv run server.py
    
    The server will be available at:
        - http://localhost:8000
        - Interactive docs: http://localhost:8000/docs
        - ReDoc: http://localhost:8000/redoc
    """
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

