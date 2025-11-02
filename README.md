# Google Custom Search API Python Client

Everything mentioned in the [Google Custom Search API documentation](https://developers.google.com/custom-search/v1/reference/rest/v1/cse/list) has been implemented in this repo. This repo creates a FastAPI server that allows users to call Google Custom Search API via GET/POST requests, plus you can use it directly as a Python async library.

## Why Use This?

- **Ready-to-deploy FastAPI server** - Just add your API keys and run
- **Full async support** - Run multiple searches concurrently (5-10x faster!)
- **100% parameter coverage** - All 35+ Google API parameters supported
- **Type-safe** - Python enums and dataclasses for better DX
- **Two ways to use**: As a REST API server OR as a Python library

## ⚡ Technical Features

- **Async/Await** - Built with `httpx` for concurrent searches
- **FastAPI Server** - REST API with GET/POST endpoints + interactive docs
- **Type Safety** - Python dataclasses and enums everywhere
- **All Search Types** - Web search, image search, site-specific search
- **All Filters** - Country, language, date, file type, image filters, etc.
- **Error Handling** - Built-in validation and helpful error messages
- **Country Restriction** - Boolean operators for complex multi-country queries
- **Easy Setup** - Just set environment variables and go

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

## Quick Start

### 1. Set Up Environment and Environment Variables

This repo currently using `uv`
```bash
uv sync
```

then, create a `.env` file in the project root (remember no spacing): 
```bash
GOOGLE_API_KEY=your_api_key_here
CSE_GOOGLE_CX=your_search_engine_id_here
```

### 2. Run Examples

```bash
# Run comprehensive examples with all parameters
uv run scripts/google_search_api.py
```

### 3. FastAPI Server (REST API)

Start the FastAPI server:
```bash
# Using uv
uv run server.py

# Or using python
python server.py
```

The server will be available at:
- **Base URL**: http://HOST:8000
- **Interactive Docs**: http://HOST:8000/docs
- **ReDoc**: http://HOST:8000/redoc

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

## More Examples

### Basic Web Search with All Parameters
```python
import asyncio
from scripts.google_search_api import (
    GoogleCustomSearchAPI, SafeSearch, LanguageRestriction, 
    CountryCode, FileType, SiteSearchFilter, DuplicateFilter
)

async def main():
    async with GoogleCustomSearchAPI() as api:
        results = await api.search(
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
        print(f"Found {results.total_results:,} results")

asyncio.run(main())
```

### Image Search with Visual Filters
```python
import asyncio
from scripts.google_search_api import (
    GoogleCustomSearchAPI, ImgSize, ImgType, 
    ImgColorType, ImgDominantColor, SafeSearch
)

async def main():
    async with GoogleCustomSearchAPI() as api:
        image_results = await api.search_images(
            query="astronaut space mission",
            num_results=10,
            img_size=ImgSize.LARGE,
            img_type=ImgType.PHOTO,
            img_color_type=ImgColorType.COLOR,
            img_dominant_color=ImgDominantColor.BLUE,
            exact_terms="NASA",
            safe_search=SafeSearch.ACTIVE
        )
        print(f"Found {len(image_results.results)} images")

asyncio.run(main())
```

### Complex Country Restriction
```python
import asyncio
from scripts.google_search_api import GoogleCustomSearchAPI, CountryCode

async def main():
    async with GoogleCustomSearchAPI() as api:
        # Single country
        results = await api.search(query="Python", cr=CountryCode.US)
        
        # Multiple countries with Boolean operators
        cr_builder = api.create_country_restriction()
        cr_expression = cr_builder.country(CountryCode.US).AND(CountryCode.CA).NOT(CountryCode.MX).build()
        # Result: "countryUS.countryCA-countryMX"
        
        results = await api.search(query="Python", cr=cr_expression)
        print(f"Found {results.total_results:,} results")

asyncio.run(main())
```

### Site-Specific Search
```python
import asyncio
from scripts.google_search_api import GoogleCustomSearchAPI

async def main():
    async with GoogleCustomSearchAPI() as api:
        # Search only within a specific site
        results = await api.search_site(
            query="machine learning",
            site="github.com",
            include=True
        )
        print(f"Found {results.total_results:,} results on github.com")

asyncio.run(main())
```

### Fetch All Results (with Pagination)
```python
import asyncio
from scripts.google_search_api import GoogleCustomSearchAPI, SafeSearch, LanguageRestriction

async def main():
    async with GoogleCustomSearchAPI() as api:
        # Automatically fetches all results up to 100
        all_results = await api.fetch_all_results(
            query="Python programming",
            max_results=100,
            safe_search=SafeSearch.OFF,
            lr=LanguageRestriction.ENGLISH
        )
        print(f"Fetched {len(all_results)} total results")

asyncio.run(main())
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

The client has built-in validation and error handling:

```python
import asyncio
import httpx
from scripts.google_search_api import GoogleCustomSearchAPI

async def main():
    async with GoogleCustomSearchAPI() as api:
        try:
            # Query validation errors
            results = await api.search("")  # ValueError: Query cannot be empty
            
            # Parameter validation errors
            results = await api.search("test", num_results=20)  # ValueError: num_results must be between 1 and 10
            
            # Country restriction validation
            results = await api.search("test", cr="invalidCountry")  # ValueError: Invalid country code
            
            # API errors
            results = await api.search("test", cr="countryINVALID")  # ValueError: Invalid parameter
            
        except ValueError as e:
            print(f"Validation error: {e}")
        except httpx.HTTPStatusError as e:
            print(f"HTTP error {e.response.status_code}: {e}")
        except httpx.RequestError as e:
            print(f"Network error: {e}")

asyncio.run(main())
```

### Error Types
- **ValueError**: Invalid parameters, empty queries, validation failures
- **httpx.HTTPStatusError**: HTTP errors (4xx, 5xx status codes)
- **httpx.RequestError**: Network errors, connection issues, timeouts
- **TypeError**: Incorrect enum types used

## Project Structure

```
Web_search_Google_API/
├── scripts/
│   ├── __init__.py
│   └── google_search_api.py      # Main async API client (1400+ lines)
├── server.py                      # FastAPI server
├── .env                           # Your API keys (create this)
├── requirements.txt               # Dependencies
├── pyproject.toml                 # uv config
└── README.md
```

## FastAPI Server Endpoints

The server exposes these endpoints:

### `GET /`
Root endpoint - shows API info and available endpoints

### `GET /health`
Health check - verify server is running

### `GET /api/search`
Search with URL query parameters - supports all Google Custom Search API parameters

Example:
```
GET /api/search?query=machine%20learning&num_results=5&lr=lang_en
```

### `POST /api/search`
Search with JSON body - same parameters as GET but in JSON format

Example:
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

Response format:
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

### Interactive API Docs

FastAPI automatically generates interactive docs:
- **Swagger UI**: `http://localhost:8000/docs` (or your HOST)
- **ReDoc**: `http://localhost:8000/redoc`

You can test all endpoints directly in the browser!

## Requirements & Installation

**Python 3.12+** required

Main dependencies:
- `httpx` >= 0.27.0 (async HTTP client)
- `python-dotenv` >= 1.0.0
- `pydantic` >= 2.0.0
- `fastapi` >= 0.120.1
- `uvicorn` >= 0.38.0

Install everything:
```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -r requirements.txt
```

## Quick Tips

**Getting Started:**
1. Get your Google API key and Custom Search Engine ID
2. Create `.env` file with your credentials (no spaces!)
3. Run `uv sync` to install dependencies
4. Run `uv run server.py` for the FastAPI server OR use it as a Python library

**Common Issues:**
- Missing `await`? All search methods are async, don't forget `await`
- API quota exceeded? Google CSE has daily limits (100 searches/day free tier)
- Empty results? Check your Custom Search Engine settings in Google Console
- Import errors? Make sure you're importing from `scripts.google_search_api`

**Pro Tips:**
- Use `async with GoogleCustomSearchAPI() as api:` for automatic cleanup
- Use `asyncio.gather()` for concurrent searches (much faster!)
- Set `timeout` parameter for slow connections
- Check the interactive docs at `/docs` for the FastAPI server

## References

- [Google Custom Search API Docs](https://developers.google.com/custom-search/v1/reference/rest/v1/cse/list) - Official API documentation
- [FastAPI Documentation](https://fastapi.tiangolo.com/) - Web framework used for the server

