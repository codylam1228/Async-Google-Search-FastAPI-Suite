# Parameter Comparison: WordPress Layer vs Google Custom Search API

## Detailed Parameter Comparison

| WordPress Layer Parameter | Status | Google API Parameter | Notes |
|--------------------------|--------|---------------------|-------|
| **Query** | ✅ Supported | `q` (query) | Directly maps to the search query string |
| **Country** | ✅ Supported | `gl` or `cr` | `gl`: User geolocation (lowercase 2-letter code, e.g., "us")<br>`cr`: Country restriction (e.g., "countryUS") |
| **Location** (e.g., "California, United States") | ❌ Not Supported | N/A | Google API doesn't support city/state-level filtering. Only country-level via `gl` or `cr` |
| **Language** | ✅ Supported | `hl` or `lr` | `hl`: Interface language (e.g., "en")<br>`lr`: Language restriction for document content (e.g., "lang_en") |
| **Date range** | ✅ Supported | `dateRestrict` | Format: `d[number]` (days), `w[number]` (weeks), `m[number]` (months), `y[number]` (years)<br>Examples: "d7", "w2", "m1", "y1" |
| **Autocorrect** | ❌ Not Supported | N/A | Google API auto-corrects by default with no toggle option |
| **Number of result** | ⚠️ Partially Supported | `num` | WordPress Layer: 30 (default)<br>**Google API: Max 10 per request** (1-10 range)<br>See [detailed pagination section](#pagination-parameters-num-and-start) below |
| **Page number** | ✅ Supported | `start` | WordPress Layer: 0-based indexing<br>Google API: 1-based indexing (start=1 for page 1)<br>See [detailed pagination section](#pagination-parameters-num-and-start) below |
| **Sending multiple queries in a batch** | ❌ Not Supported | N/A | Must make separate API calls for each query |
| **Search type: Search (Web)** | ✅ Supported | `searchType=None` | Default web search (no searchType parameter needed) |
| **Search type: Images** | ✅ Supported | `searchType="image"` | Image search with additional filters (imgSize, imgType, etc.) |
| **Search type: Videos** | ❌ Not Supported | N/A | Not available in Google Custom Search API |
| **Search type: News** | ❌ Not Supported | N/A | Not available in Google Custom Search API |
| **Search type: Scholar** | ❌ Not Supported | N/A | Not available in Google Custom Search API |
| **Search type: Patents** | ❌ Not Supported | N/A | Not available in Google Custom Search API |
| **Search type: Places** | ❌ Not Supported | N/A | Not available in Google Custom Search API |
| **Search type: Shopping** | ❌ Not Supported | N/A | Not available in Google Custom Search API |
| **Search type: Autocomplete** | ❌ Not Supported | N/A | Not available in Google Custom Search API |
| **Crawl links** | ❌ Not Supported | N/A | This is a web scraping feature, not available in Google API |
| **Max characters** | ❌ Not Supported | N/A | This is a web scraping feature, not available in Google API |
| **Crawl enabled** | ❌ Not Supported | N/A | This is a web scraping feature, not available in Google API |
| **Format** (Text/HTML/Markdown) | ❌ Not Supported | N/A | Google API returns JSON only. Content extraction would require additional scraping |

---

## Pagination Parameters: `num` and `start`

### Overview
Google Custom Search API uses two parameters for pagination control: `num` (results per page) and `start` (starting index).

**Reference:** [Google Custom Search API - Method: cse.list](https://developers.google.com/custom-search/v1/reference/rest/v1/cse/list?hl=zh-tw)

---

### Parameter: `num` (Number of Results)

| Property | Value |
|----------|-------|
| **Type** | `integer` |
| **Valid Range** | 1 to 10 (inclusive) |
| **Default** | 10 |
| **Description** | Specifies the number of search results to return in a single request |

#### Key Constraints:
- ✅ Minimum: 1 result per request
- ✅ Maximum: **10 results per request** (hard limit)
- ❌ Cannot request more than 10 results in a single API call
- ⚠️ WordPress Layer expects 30 results by default - **requires 3 separate API calls**

#### Example Usage:
```python
# Valid requests
api.search(query="python", num=1)   # Returns 1 result
api.search(query="python", num=5)   # Returns 5 results
api.search(query="python", num=10)  # Returns 10 results (maximum)

# Invalid request
api.search(query="python", num=30)  # ❌ ERROR: num must be between 1 and 10
```

---

### Parameter: `start` (Start Index)

| Property | Value |
|----------|-------|
| **Type** | `integer` (uint32 format) |
| **Valid Range** | 1 to 91 (when `num=10`) |
| **Default** | 1 (first result) |
| **Description** | The index of the first result to return (1-based indexing) |

#### Key Constraints:
- ✅ **1-based indexing**: First result is at index 1 (not 0)
- ✅ Default results per page: 10
- ❌ **Maximum total results: 100 per query** (hard API limit)
- ❌ **Critical rule**: `start + num - 1` must be ≤ 100
- ⚠️ Even if millions of documents match, API will never return more than 100 results

#### Indexing Difference:
| System | Indexing | Page 1 | Page 2 | Page 3 |
|--------|----------|--------|--------|--------|
| **WordPress Layer** | 0-based | `page=0` | `page=1` | `page=2` |
| **Google API** | 1-based | `start=1` | `start=11` | `start=21` |

#### Pagination Formula:
```python
# Convert page number to start index
start_index = (page_number * results_per_page) + 1

# Examples with num=10:
# Page 1: start = (0 * 10) + 1 = 1   (results 1-10)
# Page 2: start = (1 * 10) + 1 = 11  (results 11-20)
# Page 3: start = (2 * 10) + 1 = 21  (results 21-30)
```

---

### Combined Constraints: `start + num ≤ 101`

The most important rule from the [official documentation](https://developers.google.com/custom-search/v1/reference/rest/v1/cse/list?hl=zh-tw):

> **Note**: Even if more than 100 documents match the query, the JSON API will **never return more than 100 results**. Therefore, setting `start + num` to a number greater than 100 will produce an error. Also note that the maximum value of `num` is 10.

#### Valid Combinations:

| start | num | Last Result Index | Status | Note |
|-------|-----|-------------------|--------|------|
| 1 | 10 | 10 | ✅ Valid | Page 1 (results 1-10) |
| 11 | 10 | 20 | ✅ Valid | Page 2 (results 11-20) |
| 91 | 10 | 100 | ✅ Valid | Page 10 (results 91-100, **last possible page**) |
| 95 | 6 | 100 | ✅ Valid | Partial last page |
| 96 | 10 | 105 | ❌ **ERROR** | Exceeds 100 result limit |
| 101 | 1 | 101 | ❌ **ERROR** | Exceeds 100 result limit |

#### Error Example:
```python
# This will raise an error
api.search(query="python", start=96, num=10)
# Error: start + num - 1 = 105, which exceeds the maximum of 100
```

---

### Practical Pagination Examples

#### Example 1: Fetching First 30 Results (WordPress Layer Default)

Since WordPress Layer expects 30 results but Google API max is 10 per request:

```python
# Method 1: Manual pagination (3 API calls)
results_page1 = api.search(query="python", start=1, num=10)   # Results 1-10
results_page2 = api.search(query="python", start=11, num=10)  # Results 11-20
results_page3 = api.search(query="python", start=21, num=10)  # Results 21-30

all_results = (
    results_page1.results + 
    results_page2.results + 
    results_page3.results
)  # Total: 30 results
```

```python
# Method 2: Use built-in fetch_all_results method
all_results = api.fetch_all_results(query="python", max_results=30)
# Automatically handles pagination (makes 3 API calls internally)
```

#### Example 2: Fetching Maximum 100 Results

```python
# Fetch all 100 available results (10 API calls)
all_results = api.fetch_all_results(query="python", max_results=100)

# Manual pagination for page 10 (last page)
last_page = api.search(query="python", start=91, num=10)  # Results 91-100
```

#### Example 3: Pagination with Different Page Sizes

```python
# Smaller pages (5 results each)
page1 = api.search(query="python", start=1, num=5)   # Results 1-5
page2 = api.search(query="python", start=6, num=5)   # Results 6-10
page3 = api.search(query="python", start=11, num=5)  # Results 11-15

# Maximum pages possible: 100 results ÷ 5 per page = 20 pages
```
