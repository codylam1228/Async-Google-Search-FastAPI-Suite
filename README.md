# Google Custom Search API Python Client

A comprehensive **async Python client** for the Google Custom Search API with support for **all 35+ documented parameters** and features.

## ⚡ Key Highlights

- **🚀 Async/Await Support**: Built with `httpx` for high-performance concurrent searches
- **⚡ Concurrent Execution**: Run multiple searches in parallel for 5-10x speed improvement
- **📦 Complete API Coverage**: Supports all parameters from the [Google Custom Search API documentation](https://developers.google.com/custom-search/v1/reference/rest/v1/cse/list)
- **🌐 FastAPI Server**: Ready-to-use REST API server with GET and POST endpoints
- **🔒 Type Safety**: Uses Python dataclasses and enums for better type safety
- **⚙️ Easy Configuration**: Environment variable support for API credentials
- **🎯 Convenience Methods**: Quick search functions and specialized search methods
- **🛡️ Error Handling**: Comprehensive error handling and validation
- **🔄 Flexible Usage**: Both programmatic and quick-access interfaces
- **🌍 Country Restriction Builder**: Complex Boolean operators for multi-country filtering
- **🖼️ Image Search Support**: Full image filter support (size, type, color, dominant color)
- **📄 File Type Filtering**: Pre-enumerated file types plus custom support

## 🆕 Async & Concurrent Support

**NEW!** The API client is now fully async, enabling concurrent execution of multiple searches:

```python
import asyncio
from scripts.google_search_api import GoogleCustomSearchAPI

async def main():
    async with GoogleCustomSearchAPI() as api:
        # Run 5 searches concurrently - 5x faster than sequential!
        queries = ["Python", "JavaScript", "Rust", "Go", "TypeScript"]
        tasks = [api.search(query, num_results=10) for query in queries]
        results = await asyncio.gather(*tasks)
        
        for query, result in zip(queries, results):
            print(f"{query}: {result.total_results:,} results")

asyncio.run(main())
```

**Performance:** Sequential execution takes ~5 seconds for 5 queries, concurrent execution takes ~1 second! 🚀

📖 **[See comprehensive async examples →](examples/README.md)**

## Quick Start

### 1. Set Up Environment Variables

Create a `.env` file in the project root:
```bash
GOOGLE_API_KEY=your_api_key_here
CSE_GOOGLE_CX=your_search_engine_id_here
```

### 2. Run Examples

```bash
# Run comprehensive examples with all parameters
python3 pyScript/google_search_api.py


### 3. FastAPI Server (REST API)

Start the FastAPI server:
```bash
# Using uv
uv run server.py

# Or using python
python server.py
```

The server will be available at:
- **Base URL**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

#### GET Request Example
```bash
# Basic search
curl "http://localhost:8000/api/search?query=machine%20learning&num_results=5&lr=lang_en&gl=us"

# Site-specific search
curl "http://localhost:8000/api/search?query=python&site_search=github.com&site_search_filter=i"

# Image search
curl "http://localhost:8000/api/search?query=astronaut&search_type=image&img_size=large"
```

#### POST Request Example
```bash
# Basic search with JSON body
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "machine learning",
    "num_results": 5,
    "lr": "lang_en",
    "gl": "us",
    "safe_search": "active"
  }'

# Advanced search with filters
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "artificial intelligence",
    "exact_terms": "neural networks",
    "exclude_terms": "crypto",
    "site_search": "arxiv.org",
    "site_search_filter": "i",
    "date_restrict": "m6",
    "num_results": 10
  }'
```

#### Python Client Example
```python
import requests

# GET request
response = requests.get(
    "http://localhost:8000/api/search",
    params={
        "query": "machine learning",
        "num_results": 5,
        "lr": "lang_en",
        "gl": "us"
    }
)
print(response.json())

# POST request
response = requests.post(
    "http://localhost:8000/api/search",
    json={
        "query": "fastapi tutorial",
        "site_search": "github.com",
        "site_search_filter": "i",
        "num_results": 5
    }
)
print(response.json())
```

Run the example usage file:
```bash
uv run python example_usage.py
```

### 4. Programmatic Usage (Async)

```python
import asyncio
from scripts.google_search_api import (
    GoogleCustomSearchAPI, 
    SafeSearch, 
    LanguageRestriction, 
    CountryCode,
    FileType,
    ImgSize,
    ImgType,
    ImgColorType
)

async def main():
    # Use async context manager
    async with GoogleCustomSearchAPI() as api:
        
        # Basic search
        results = await api.search(
            query="machine learning",
            num_results=10,
            safe_search=SafeSearch.ACTIVE,
            lr=LanguageRestriction.ENGLISH,
            gl=CountryCode.US,
            cr=CountryCode.US
        )
        
        # Image search with filters
        image_results = await api.search_images(
            query="astronaut space",
            num_results=10,
            img_size=ImgSize.LARGE,
            img_type=ImgType.PHOTO,
            img_color_type=ImgColorType.COLOR,
            exact_terms="NASA"
        )
        
        # Concurrent searches (much faster!)
        queries = ["Python", "JavaScript", "Rust"]
        tasks = [api.search(q, num_results=5) for q in queries]
        concurrent_results = await asyncio.gather(*tasks)

asyncio.run(main())
```

**📚 For more examples, see:**
- [examples/simple_async_test.py](examples/simple_async_test.py) - Quick verification test
- [examples/async_concurrent_search.py](examples/async_concurrent_search.py) - 6 comprehensive examples
- [examples/ASYNC_MIGRATION_GUIDE.md](examples/ASYNC_MIGRATION_GUIDE.md) - Complete migration guide

## API Reference

### GoogleCustomSearchAPI Class

#### Constructor
```python
GoogleCustomSearchAPI(api_key=None, cx=None, timeout=30)
```
- `api_key`: Google API key (defaults to `GOOGLE_API_KEY` env var)
- `cx`: Custom Search Engine ID (defaults to `CSE_GOOGLE_CX` env var)
- `timeout`: Default request timeout in seconds (default: 30)

**Usage:**
```python
# With context manager (recommended)
async with GoogleCustomSearchAPI() as api:
    results = await api.search("query")

# Manual management
api = GoogleCustomSearchAPI()
try:
    results = await api.search("query")
finally:
    await api.close()
```

#### Main Search Method (Async)
```python
async def search(
    query: str,                              # Required: Search query
    num_results: int = 10,                    # Results per page (1-10)
    start_index: int = 1,                     # First result index
    
    # Safety & Type
    safe_search: Optional[SafeSearch] = None,
    search_type: Optional[SearchType] = None,
    
    # Language & Location
    lr: Optional[LanguageRestriction] = None,
    gl: Optional[Union[CountryCode, str]] = None,
    cr: Optional[Union[CountryCode, str]] = None,
    hl: Optional[str] = None,
    
    # Query Modifiers
    exact_terms: Optional[str] = None,
    exclude_terms: Optional[str] = None,
    or_terms: Optional[str] = None,
    hq: Optional[str] = None,
    
    # Site & Link Search
    site_search: Optional[str] = None,
    site_search_filter: Optional[SiteSearchFilter] = None,
    link_site: Optional[str] = None,
    
    # Date & Range
    date_restrict: Optional[str] = None,
    low_range: Optional[str] = None,
    high_range: Optional[str] = None,
    
    # File Type & Content
    file_type: Optional[Union[FileType, str]] = None,
    filter_option: DuplicateFilter = DuplicateFilter.ON,
    c2coff: Optional[TurnOffC2C] = TurnOffC2C.ENABLED,
    
    # Rights & Sort
    rights: Optional[str] = None,
    sort: Optional[str] = None,
    
    # Request Config
    timeout: int = 30,
) -> SearchResponse
```

#### Convenience Methods (All Async)
- `async search_images(query, num_results, img_size, img_type, img_color_type, img_dominant_color, **kwargs)`: Image-specific search
- `async search_site(query, site, include=True, **kwargs)`: Site-specific search
- `async fetch_all_results(query, max_results=100, **kwargs)`: Fetch all available results with pagination
- `create_country_restriction()`: Returns CountryRestrictionBuilder for complex country expressions (sync method)

**Note:** All search methods are async and must be called with `await`.

### Enums

#### SafeSearch
```python
class SafeSearch(Enum):
    ACTIVE = "active"
    OFF = "off"
```

#### LanguageRestriction
```python
class LanguageRestriction(Enum):
    ENGLISH = "lang_en"
    SPANISH = "lang_es"
    FRENCH = "lang_fr"
    GERMAN = "lang_de"
    # ... 40+ languages
```

#### CountryCode
```python
class CountryCode(Enum):
    US = "US"  # United States
    CA = "CA"  # Canada
    GB = "GB"  # United Kingdom
    # ... 250+ countries
```

#### FileType
```python
class FileType(Enum):
    PDF = "pdf"
    DOC = "doc"
    DOCX = "docx"
    XLS = "xls"
    XLSX = "xlsx"
    # ... 20+ file types
```

#### Image Filter Enums
```python
class ImgSize(Enum):
    ICON, SMALL, MEDIUM, LARGE, XLARGE, XXLARGE, HUGE

class ImgType(Enum):
    CLIPART, FACE, LINEART, STOCK, PHOTO, ANIMATED

class ImgColorType(Enum):
    COLOR, GRAY, MONO, TRANS

class ImgDominantColor(Enum):
    BLACK, BLUE, BROWN, GRAY, GREEN, ORANGE, PINK, PURPLE, RED, TEAL, WHITE, YELLOW
```

### Data Classes

#### SearchResult
```python
@dataclass
class SearchResult:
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
```

#### SearchResponse
```python
@dataclass
class SearchResponse:
    total_results: int
    search_time: float
    results: List[SearchResult]
    spelling_suggestion: Optional[str] = None
    next_page_start_index: Optional[int] = None
    context: Optional[Dict[str, Any]] = None
    queries: Optional[Dict[str, Any]] = None
```

## Examples

### Basic Web Search with All Parameters
```python
from pyScript.google_search_api import (
    GoogleCustomSearchAPI, SafeSearch, LanguageRestriction, 
    CountryCode, FileType, SiteSearchFilter, DuplicateFilter
)

api = GoogleCustomSearchAPI()

results = api.search(
    query="machine learning tutorial",
    num_results=10,
    safe_search=SafeSearch.ACTIVE,
    lr=LanguageRestriction.ENGLISH,
    gl=CountryCode.US,
    cr=CountryCode.US,
    exact_terms="Python",
    exclude_terms="video",
    site_search="github.com",
    site_search_filter=SiteSearchFilter.INCLUDE,
    date_restrict="y2",
    file_type=FileType.PDF,
    filter_option=DuplicateFilter.OFF,
    hl="en"
)
```

### Image Search with Visual Filters
```python
from pyScript.google_search_api import (
    GoogleCustomSearchAPI, ImgSize, ImgType, 
    ImgColorType, ImgDominantColor, SafeSearch
)

api = GoogleCustomSearchAPI()

image_results = api.search_images(
    query="astronaut space mission",
    num_results=10,
    img_size=ImgSize.LARGE,
    img_type=ImgType.PHOTO,
    img_color_type=ImgColorType.COLOR,
    img_dominant_color=ImgDominantColor.BLUE,
    exact_terms="NASA",
    safe_search=SafeSearch.ACTIVE
)
```

### Complex Country Restriction
```python
# Single country
results = api.search(query="Python", cr=CountryCode.US)

# Multiple countries with Boolean operators
cr_builder = api.create_country_restriction()
cr_expression = cr_builder.country(CountryCode.US).AND(CountryCode.CA).NOT(CountryCode.MX).build()
# Result: "countryUS.countryCA-countryMX"

results = api.search(query="Python", cr=cr_expression)
```

### Site-Specific Search
```python
# Search only within a specific site
results = api.search_site(
    query="machine learning",
    site="github.com",
    include=True
)
```

### Fetch All Results (with Pagination)
```python
# Automatically fetches all results up to 100
all_results = api.fetch_all_results(
    query="Python programming",
    max_results=100,
    safe_search=SafeSearch.OFF,
    lr=LanguageRestriction.ENGLISH
)
```

## Supported Parameters

The API supports **all 35+ parameters** from the official Google Custom Search API:

### Basic Search
- `query`, `num_results`, `start_index`
- `safe_search` - Active/Off
- `search_type` - WEB/IMAGE

### Language & Location
- `lr` - Language restriction (40+ languages)
- `gl` - Geolocation (country code)
- `cr` - Country restriction (single or Boolean operators)
- `hl` - Interface language

### Query Modifiers
- `exact_terms` - Terms that must appear
- `exclude_terms` - Terms to exclude
- `or_terms` - At least one of these terms
- `hq` - Additional query terms

### Site & Link Search
- `site_search` - Restrict to specific site
- `site_search_filter` - Include/Exclude filter
- `link_site` - Sites linking to URL

### Date & Range
- `date_restrict` - Format: "d7", "w2", "m1", "y1"
- `low_range` - Minimum numeric value
- `high_range` - Maximum numeric value

### File & Content Filtering
- `file_type` - PDF, DOC, XLS, etc. (20+ types)
- `filter_option` - Duplicate filter ON/OFF
- `c2coff` - Chinese search control

### Image Filters
- `img_size` - ICON to HUGE (7 sizes)
- `img_type` - PHOTO, CLIPART, FACE, etc.
- `img_color_type` - COLOR, GRAY, MONO, TRANS
- `img_dominant_color` - 12 color options

### Other
- `rights` - Usage rights filter
- `sort` - Custom sorting
- `timeout` - Request timeout

## Error Handling

The client provides comprehensive error handling with specific error types:

```python
from pyScript.google_search_api import GoogleCustomSearchAPI

api = GoogleCustomSearchAPI()

try:
    # Query validation errors
    results = api.search("")  # ValueError: Query cannot be empty
    
    # Parameter validation errors
    results = api.search("test", num_results=20)  # ValueError: num_results must be between 1 and 10
    
    # Country restriction validation
    results = api.search("test", cr="invalidCountry")  # ValueError: Invalid country code
    
    # API errors
    results = api.search("test", cr="countryINVALID")  # ValueError: Invalid parameter
    
except ValueError as e:
    print(f"Validation error: {e}")
except requests.RequestException as e:
    print(f"API request failed: {e}")
```

### Error Types
- **ValueError**: Invalid parameters, empty queries, validation failures
- **requests.RequestException**: Network errors, API timeouts
- **TypeError**: Incorrect enum types used

## Project Structure

```
Web_search_Google_API/
├── pyScript/
│   ├── __init__.py                      # Package exports
│   ├── google_search_api.py             # Main API client (1000+ lines)
├── .env                                 # Environment variables (create this)
├── .gitignore                           # Git ignore rules
├── requirements.txt                     # Requirements (legacy)
└── README.md                            # This file
```

## Installation

### Using pip
```bash
# Install dependencies
pip install -r requirements.txt

# Run with python
python -m pyScript.google_search_api
```

## FastAPI Server API

### Endpoints

#### `GET /`
Root endpoint with API information and available endpoints.

#### `GET /health`
Health check endpoint to verify server is running.

#### `GET /api/search`
Perform search with URL query parameters.

**Query Parameters**: All parameters from the Google Custom Search API (see Supported Parameters section above)

**Example**:
```
GET /api/search?query=machine%20learning&num_results=5&lr=lang_en
```

#### `POST /api/search`
Perform search with JSON body.

**Request Body**: JSON object with search parameters

**Example**:
```json
{
  "query": "machine learning",
  "num_results": 10,
  "safe_search": "active",
  "lr": "lang_en",
  "gl": "us",
  "site_search": "github.com",
  "site_search_filter": "i"
}
```

**Response**: JSON object with search results
```json
{
  "total_results": 1000,
  "search_time": 0.123,
  "results": [
    {
      "title": "...",
      "link": "...",
      "snippet": "...",
      "display_link": "...",
      "formatted_url": "...",
      "html_title": "...",
      "html_snippet": "..."
    }
  ],
  "spelling_suggestion": null,
  "next_page_start_index": 11
}
```

### Server Configuration

The server runs on `http://0.0.0.0:8000` by default. You can modify host and port in `server.py`:

```python
if __name__ == "__main__":
    uvicorn.run(
        "server:app",
        host="0.0.0.0",  # Change host
        port=8000,        # Change port
        reload=True,
        log_level="info"
    )
```

### Interactive Documentation

FastAPI automatically generates interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These interfaces allow you to:
- View all available endpoints
- See parameter descriptions
- Try out API calls directly in the browser
- View request/response schemas

## Requirements

- Python 3.12+
- **httpx >= 0.27.0** (async HTTP client, replaces requests)
- python-dotenv >= 1.0.0
- pydantic >= 2.0.0
- fastapi >= 0.120.1
- uvicorn >= 0.38.0

### Installation

```bash
# Using uv (recommended)
uv add httpx

# Using pip
pip install httpx>=0.27.0

# Or install all dependencies
pip install -r requirements.txt
```

## License

This project is open source and available under the MIT License.

## References

- [Google Custom Search API Documentation](https://developers.google.com/custom-search/v1/reference/rest/v1/cse/list)
- [Google Search Central - Indexable File Types](https://developers.google.com/search/docs/crawling-indexing/indexable-file-types)
- [ISO 3166-1 alpha-2 Country Codes](https://en.wikipedia.org/wiki/ISO_3166-1_alpha-2)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
