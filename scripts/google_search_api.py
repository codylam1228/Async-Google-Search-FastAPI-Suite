"""
Google Custom Search API Client

This module provides a comprehensive interface to the Google Custom Search JSON API,
supporting all parameters documented at:

https://developers.google.com/custom-search/v1/reference/rest/v1/cse/list

Key features:

- Full `cr` country collection support (with format validation and Boolean operators)
- Pre-enumerated `fileType` support covering common indexable file types
- Support for custom `fileType` values as strings
- All image filters and search parameters
- License/rights filtering with `LicenseRights` enum
- Interface language support with `InterfaceLanguage` enum (100+ languages)
- Language restriction for document content with `LanguageRestriction` enum
- Type-safe enums with comprehensive validation
"""

import os
import re
import warnings
import httpx
from typing import Dict, List, Optional, Union, Any, Sequence
from dataclasses import dataclass
from enum import Enum

# === Enums ===

class SafeSearch(Enum):
    """SafeSearch setting"""
    ACTIVE = "active"
    OFF = "off"

class LanguageRestriction(Enum):
    """Language restriction for search results"""
    ARABIC = "lang_ar"
    BULGARIAN = "lang_bg"
    CATALAN = "lang_ca"
    CZECH = "lang_cs"
    DANISH = "lang_da"
    GERMAN = "lang_de"
    GREEK = "lang_el"
    ENGLISH = "lang_en"
    SPANISH = "lang_es"
    ESTONIAN = "lang_et"
    FINNISH = "lang_fi"
    FRENCH = "lang_fr"
    CROATIAN = "lang_hr"
    HUNGARIAN = "lang_hu"
    INDONESIAN = "lang_id"
    ICELANDIC = "lang_is"
    ITALIAN = "lang_it"
    HEBREW = "lang_iw"
    JAPANESE = "lang_ja"
    KOREAN = "lang_ko"
    LITHUANIAN = "lang_lt"
    LATVIAN = "lang_lv"
    DUTCH = "lang_nl"
    NORWEGIAN = "lang_no"
    POLISH = "lang_pl"
    PORTUGUESE = "lang_pt"
    ROMANIAN = "lang_ro"
    RUSSIAN = "lang_ru"
    SLOVAK = "lang_sk"
    SLOVENIAN = "lang_sl"
    SERBIAN = "lang_sr"
    SWEDISH = "lang_sv"
    TURKISH = "lang_tr"
    CHINESE_SIMPLIFIED = "lang_zh-CN"
    CHINESE_TRADITIONAL = "lang_zh-TW"

class SearchType(Enum):
    """
    Type of search.
    
    Note: WEB search does not require setting the searchType parameter.
    Only IMAGE search requires explicit searchType="image" parameter.
    """
    WEB = None
    IMAGE = "image"

class SiteSearchFilter(Enum):
    """Include or exclude siteSearch"""
    INCLUDE = "i"
    EXCLUDE = "e"

class ImgSize(Enum):
    """Image size filter"""
    ICON = "icon"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    XLARGE = "xlarge"
    XXLARGE = "xxlarge"
    HUGE = "huge"

class ImgType(Enum):
    """Image type filter"""
    CLIPART = "clipart"
    FACE = "face"
    LINEART = "lineart"
    STOCK = "stock"
    PHOTO = "photo"
    ANIMATED = "animated"

class ImgColorType(Enum):
    """Image color type"""
    COLOR = "color"
    GRAY = "gray"
    MONO = "mono"
    TRANS = "trans"

class ImgDominantColor(Enum):
    """Dominant color filter"""
    BLACK = "black"
    BLUE = "blue"
    BROWN = "brown"
    GRAY = "gray"
    GREEN = "green"
    ORANGE = "orange"
    PINK = "pink"
    PURPLE = "purple"
    RED = "red"
    TEAL = "teal"
    WHITE = "white"
    YELLOW = "yellow"

class DuplicateFilter(Enum):
    """Duplicate content filter control"""
    OFF = "0"  # Disable duplicate content filter
    ON = "1"   # Enable duplicate content filter (default)

class TurnOffC2C(Enum):
    """
    Control Simplified and Traditional Chinese search capability.
    
    Note: c2coff parameter name means "Chinese-to-Chinese OFF".
    - ENABLED = "0" means Chinese search is ENABLED (feature ON, filter OFF)
    - DISABLED = "1" means Chinese search is DISABLED (feature OFF, filter ON)
    """
    ENABLED = "0"  # Enable Chinese search (default behavior)
    DISABLED = "1"   # Disable Chinese search

class LicenseRights(Enum):
    """
    Creative Commons license filters for search results.
    
    Values can be combined using comma separation (e.g., "cc_publicdomain,cc_attribute").
    See: https://wiki.creativecommons.org/wiki/CC_Search_integration
    """
    PUBLIC_DOMAIN = "cc_publicdomain"
    ATTRIBUTE = "cc_attribute"
    SHARE_ALIKE = "cc_sharealike"
    NON_COMMERCIAL = "cc_noncommercial"
    NON_DERIVED = "cc_nonderived"
    
    @classmethod
    def combine(cls, *rights: 'LicenseRights') -> str:
        """Combine multiple rights values (e.g., LicenseRights.combine(LicenseRights.ATTRIBUTE, LicenseRights.NON_COMMERCIAL))"""
        return ",".join([r.value for r in rights])

class InterfaceLanguage(Enum):
    """
    Supported interface languages for the hl parameter.
    Sets the user interface language for search results.
    
    Reference: https://developers.google.com/custom-search/docs/json_api_reference#interfaceLanguages
    """
    AFRIKAANS = "af"
    ALBANIAN = "sq"
    AMHARIC = "am"
    ARABIC = "ar"
    ARMENIAN = "hy"
    AZERBAIJANI = "az"
    BASQUE = "eu"
    BELARUSIAN = "be"
    BENGALI = "bn"
    BOSNIAN = "bs"
    BULGARIAN = "bg"
    CATALAN = "ca"
    CEBUANO = "ceb"
    CHINESE_SIMPLIFIED = "zh-CN"
    CHINESE_TRADITIONAL = "zh-TW"
    CORSICAN = "co"
    CROATIAN = "hr"
    CZECH = "cs"
    DANISH = "da"
    DUTCH = "nl"
    ENGLISH = "en"
    ESPERANTO = "eo"
    ESTONIAN = "et"
    FILIPINO = "fil"
    FINNISH = "fi"
    FRENCH = "fr"
    FRISIAN = "fy"
    GALICIAN = "gl"
    GEORGIAN = "ka"
    GERMAN = "de"
    GREEK = "el"
    GUJARATI = "gu"
    HAITIAN_CREOLE = "ht"
    HAUSA = "ha"
    HAWAIIAN = "haw"
    HEBREW = "iw"
    HINDI = "hi"
    HMONG = "hmn"
    HUNGARIAN = "hu"
    ICELANDIC = "is"
    IGBO = "ig"
    INDONESIAN = "id"
    IRISH = "ga"
    ITALIAN = "it"
    JAPANESE = "ja"
    JAVANESE = "jv"
    KANNADA = "kn"
    KAZAKH = "kk"
    KHMER = "km"
    KINYARWANDA = "rw"
    KOREAN = "ko"
    KURDISH = "ku"
    KYRGYZ = "ky"
    LAO = "lo"
    LATIN = "la"
    LATVIAN = "lv"
    LITHUANIAN = "lt"
    LUXEMBOURGISH = "lb"
    MACEDONIAN = "mk"
    MALAGASY = "mg"
    MALAY = "ms"
    MALAYALAM = "ml"
    MALTESE = "mt"
    MAORI = "mi"
    MARATHI = "mr"
    MONGOLIAN = "mn"
    MYANMAR = "my"
    NEPALI = "ne"
    NORWEGIAN = "no"
    NYANJA = "ny"
    ODIA = "or"
    PASHTO = "ps"
    PERSIAN = "fa"
    POLISH = "pl"
    PORTUGUESE = "pt"
    PUNJABI = "pa"
    ROMANIAN = "ro"
    RUSSIAN = "ru"
    SAMOAN = "sm"
    SCOTS_GAELIC = "gd"
    SERBIAN = "sr"
    SESOTHO = "st"
    SHONA = "sn"
    SINDHI = "sd"
    SINHALA = "si"
    SLOVAK = "sk"
    SLOVENIAN = "sl"
    SOMALI = "so"
    SPANISH = "es"
    SUNDANESE = "su"
    SWAHILI = "sw"
    SWEDISH = "sv"
    TAGALOG = "tl"
    TAJIK = "tg"
    TAMIL = "ta"
    TATAR = "tt"
    TELUGU = "te"
    THAI = "th"
    TURKISH = "tr"
    TURKMEN = "tk"
    UKRAINIAN = "uk"
    URDU = "ur"
    UYGHUR = "ug"
    UZBEK = "uz"
    VIETNAMESE = "vi"
    WELSH = "cy"
    XHOSA = "xh"
    YIDDISH = "yi"
    YORUBA = "yo"
    ZULU = "zu"

class CountryCode(Enum):
    """Valid two-letter uppercase country codes (ISO 3166-1 alpha-2) for `cr` and `gl` parameters."""
    
    AF = "AF"  # Afghanistan
    AL = "AL"  # Albania
    DZ = "DZ"  # Algeria
    AS = "AS"  # American Samoa
    AD = "AD"  # Andorra
    AO = "AO"  # Angola
    AI = "AI"  # Anguilla
    AQ = "AQ"  # Antarctica
    AG = "AG"  # Antigua and Barbuda
    AR = "AR"  # Argentina
    AM = "AM"  # Armenia
    AW = "AW"  # Aruba
    AU = "AU"  # Australia
    AT = "AT"  # Austria
    AZ = "AZ"  # Azerbaijan
    BS = "BS"  # Bahamas
    BH = "BH"  # Bahrain
    BD = "BD"  # Bangladesh
    BB = "BB"  # Barbados
    BY = "BY"  # Belarus
    BE = "BE"  # Belgium
    BZ = "BZ"  # Belize
    BJ = "BJ"  # Benin
    BM = "BM"  # Bermuda
    BT = "BT"  # Bhutan
    BO = "BO"  # Bolivia
    BA = "BA"  # Bosnia and Herzegovina
    BW = "BW"  # Botswana
    BV = "BV"  # Bouvet Island
    BR = "BR"  # Brazil
    IO = "IO"  # British Indian Ocean Territory
    BN = "BN"  # Brunei
    BG = "BG"  # Bulgaria
    BF = "BF"  # Burkina Faso
    BI = "BI"  # Burundi
    KH = "KH"  # Cambodia
    CM = "CM"  # Cameroon
    CA = "CA"  # Canada
    CV = "CV"  # Cape Verde
    KY = "KY"  # Cayman Islands
    CF = "CF"  # Central African Republic
    TD = "TD"  # Chad
    CL = "CL"  # Chile
    CN = "CN"  # China
    CX = "CX"  # Christmas Island
    CC = "CC"  # Cocos (Keeling) Islands
    CO = "CO"  # Colombia
    KM = "KM"  # Comoros
    CG = "CG"  # Congo
    CD = "CD"  # Congo, Democratic Republic
    CK = "CK"  # Cook Islands
    CR = "CR"  # Costa Rica
    CI = "CI"  # Cote D'Ivoire
    HR = "HR"  # Croatia
    CU = "CU"  # Cuba
    CY = "CY"  # Cyprus
    CZ = "CZ"  # Czech Republic
    DK = "DK"  # Denmark
    DJ = "DJ"  # Djibouti
    DM = "DM"  # Dominica
    DO = "DO"  # Dominican Republic
    EC = "EC"  # Ecuador
    EG = "EG"  # Egypt
    SV = "SV"  # El Salvador
    GQ = "GQ"  # Equatorial Guinea
    ER = "ER"  # Eritrea
    EE = "EE"  # Estonia
    ET = "ET"  # Ethiopia
    FK = "FK"  # Falkland Islands
    FO = "FO"  # Faroe Islands
    FJ = "FJ"  # Fiji
    FI = "FI"  # Finland
    FR = "FR"  # France
    GF = "GF"  # French Guiana
    PF = "PF"  # French Polynesia
    TF = "TF"  # French Southern Territories
    GA = "GA"  # Gabon
    GM = "GM"  # Gambia
    GE = "GE"  # Georgia
    DE = "DE"  # Germany
    GH = "GH"  # Ghana
    GI = "GI"  # Gibraltar
    GR = "GR"  # Greece
    GL = "GL"  # Greenland
    GD = "GD"  # Grenada
    GP = "GP"  # Guadeloupe
    GU = "GU"  # Guam
    GT = "GT"  # Guatemala
    GN = "GN"  # Guinea
    GW = "GW"  # Guinea-Bissau
    GY = "GY"  # Guyana
    HT = "HT"  # Haiti
    HM = "HM"  # Heard Island and McDonald Islands
    VA = "VA"  # Holy See (Vatican City State)
    HN = "HN"  # Honduras
    HK = "HK"  # Hong Kong
    HU = "HU"  # Hungary
    IS = "IS"  # Iceland
    IN = "IN"  # India
    ID = "ID"  # Indonesia
    IR = "IR"  # Iran
    IQ = "IQ"  # Iraq
    IE = "IE"  # Ireland
    IL = "IL"  # Israel
    IT = "IT"  # Italy
    JM = "JM"  # Jamaica
    JP = "JP"  # Japan
    JO = "JO"  # Jordan
    KZ = "KZ"  # Kazakhstan
    KE = "KE"  # Kenya
    KI = "KI"  # Kiribati
    KP = "KP"  # Korea, Democratic People's Republic
    KR = "KR"  # Korea, Republic
    KW = "KW"  # Kuwait
    KG = "KG"  # Kyrgyzstan
    LA = "LA"  # Lao People's Democratic Republic
    LV = "LV"  # Latvia
    LB = "LB"  # Lebanon
    LS = "LS"  # Lesotho
    LR = "LR"  # Liberia
    LY = "LY"  # Libya
    LI = "LI"  # Liechtenstein
    LT = "LT"  # Lithuania
    LU = "LU"  # Luxembourg
    MO = "MO"  # Macao
    MK = "MK"  # Macedonia
    MG = "MG"  # Madagascar
    MW = "MW"  # Malawi
    MY = "MY"  # Malaysia
    MV = "MV"  # Maldives
    ML = "ML"  # Mali
    MT = "MT"  # Malta
    MH = "MH"  # Marshall Islands
    MQ = "MQ"  # Martinique
    MR = "MR"  # Mauritania
    MU = "MU"  # Mauritius
    YT = "YT"  # Mayotte
    MX = "MX"  # Mexico
    FM = "FM"  # Micronesia
    MD = "MD"  # Moldova
    MC = "MC"  # Monaco
    MN = "MN"  # Mongolia
    ME = "ME"  # Montenegro
    MS = "MS"  # Montserrat
    MA = "MA"  # Morocco
    MZ = "MZ"  # Mozambique
    MM = "MM"  # Myanmar
    NA = "NA"  # Namibia
    NR = "NR"  # Nauru
    NP = "NP"  # Nepal
    NL = "NL"  # Netherlands
    NC = "NC"  # New Caledonia
    NZ = "NZ"  # New Zealand
    NI = "NI"  # Nicaragua
    NE = "NE"  # Niger
    NG = "NG"  # Nigeria
    NU = "NU"  # Niue
    NF = "NF"  # Norfolk Island
    MP = "MP"  # Northern Mariana Islands
    NO = "NO"  # Norway
    OM = "OM"  # Oman
    PK = "PK"  # Pakistan
    PW = "PW"  # Palau
    PS = "PS"  # Palestinian Territory
    PA = "PA"  # Panama
    PG = "PG"  # Papua New Guinea
    PY = "PY"  # Paraguay
    PE = "PE"  # Peru
    PH = "PH"  # Philippines
    PN = "PN"  # Pitcairn
    PL = "PL"  # Poland
    PT = "PT"  # Portugal
    PR = "PR"  # Puerto Rico
    QA = "QA"  # Qatar
    RE = "RE"  # Reunion
    RO = "RO"  # Romania
    RU = "RU"  # Russian Federation
    RW = "RW"  # Rwanda
    SH = "SH"  # Saint Helena
    KN = "KN"  # Saint Kitts and Nevis
    LC = "LC"  # Saint Lucia
    PM = "PM"  # Saint Pierre and Miquelon
    VC = "VC"  # Saint Vincent and the Grenadines
    WS = "WS"  # Samoa
    SM = "SM"  # San Marino
    ST = "ST"  # Sao Tome and Principe
    SA = "SA"  # Saudi Arabia
    SN = "SN"  # Senegal
    RS = "RS"  # Serbia
    SC = "SC"  # Seychelles
    SL = "SL"  # Sierra Leone
    SG = "SG"  # Singapore
    SK = "SK"  # Slovakia
    SI = "SI"  # Slovenia
    SB = "SB"  # Solomon Islands
    SO = "SO"  # Somalia
    ZA = "ZA"  # South Africa
    GS = "GS"  # South Georgia and the South Sandwich Islands
    ES = "ES"  # Spain
    LK = "LK"  # Sri Lanka
    SD = "SD"  # Sudan
    SR = "SR"  # Suriname
    SJ = "SJ"  # Svalbard and Jan Mayen
    SZ = "SZ"  # Eswatini (formerly Swaziland)
    SE = "SE"  # Sweden
    CH = "CH"  # Switzerland
    SY = "SY"  # Syrian Arab Republic
    TW = "TW"  # Taiwan
    TJ = "TJ"  # Tajikistan
    TZ = "TZ"  # Tanzania
    TH = "TH"  # Thailand
    TL = "TL"  # Timor-Leste
    TG = "TG"  # Togo
    TK = "TK"  # Tokelau
    TO = "TO"  # Tonga
    TT = "TT"  # Trinidad and Tobago
    TN = "TN"  # Tunisia
    TR = "TR"  # Turkey
    TM = "TM"  # Turkmenistan
    TC = "TC"  # Turks and Caicos Islands
    TV = "TV"  # Tuvalu
    UG = "UG"  # Uganda
    UA = "UA"  # Ukraine
    AE = "AE"  # United Arab Emirates
    GB = "GB"  # United Kingdom
    UK = "UK"  # United Kingdom
    US = "US"  # United States
    UM = "UM"  # United States Minor Outlying Islands
    UY = "UY"  # Uruguay
    UZ = "UZ"  # Uzbekistan
    VU = "VU"  # Vanuatu
    VE = "VE"  # Venezuela
    VN = "VN"  # Vietnam
    VG = "VG"  # Virgin Islands, British
    VI = "VI"  # Virgin Islands, U.S.
    WF = "WF"  # Wallis and Futuna
    EH = "EH"  # Western Sahara
    YE = "YE"  # Yemen
    ZM = "ZM"  # Zambia
    ZW = "ZW"  # Zimbabwe

    @classmethod
    def list_all(cls) -> List[str]:
        """Return list of all country codes as strings."""
        return [code.value for code in cls]

class FileType(Enum):
    """
    Pre-enumerated file types from Google Search Central's indexable file types list.
    
    This enumeration covers commonly indexed file types as documented by Google Search Central.
    You may also pass file_type as a plain string for other file types not listed here.
    
    Reference:
    https://developers.google.com/search/docs/crawling-indexing/indexable-file-types
    """
    # Document formats
    PDF = "pdf"
    DOC = "doc"
    DOCX = "docx"
    ODT = "odt"
    RTF = "rtf"
    
    # Spreadsheet formats
    XLS = "xls"
    XLSX = "xlsx"
    ODS = "ods"
    CSV = "csv"
    
    # Presentation formats
    PPT = "ppt"
    PPTX = "pptx"
    ODP = "odp"
    
    # Web formats
    HTML = "html"
    HTM = "htm"
    XML = "xml"
    SVG = "svg"
    
    # Text formats
    TXT = "txt"
    
    # Print formats
    PS = "ps"
    
    # Geo formats
    KML = "kml"
    KMZ = "kmz"
    GPX = "gpx"
    
    # E-book formats
    EPUB = "epub"
    
    # Specialized formats
    HWP = "hwp"
    TEX = "tex"

    @classmethod
    def list_all(cls) -> List[str]:
        """Return list of pre-enumerated file extensions."""
        return [ft.value for ft in cls]

# === Data Classes ===

@dataclass(repr=True)
class SearchResult:
    """Represents a single search result"""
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

@dataclass(repr=True)
class SearchResponse:
    """Represents the complete search response"""
    total_results: int
    search_time: float
    results: List[SearchResult]
    spelling_suggestion: Optional[str] = None
    next_page_start_index: Optional[int] = None
    context: Optional[Dict[str, Any]] = None
    queries: Optional[Dict[str, Any]] = None


# === Main Client Class ===

class GoogleCustomSearchAPI:
    """
    Async Google Custom Search JSON API Client
    
    Supports all API parameters including:
    - Country restrictions (`cr`) with format validation
    - File type filtering (`fileType`) with pre-enumerated types and custom strings
    - All image search filters
    - All query modifiers and advanced search parameters
    
    Usage:
        async with GoogleCustomSearchAPI() as api:
            results = await api.search("query")
        
        Or without context manager:
            api = GoogleCustomSearchAPI()
            try:
                results = await api.search("query")
            finally:
                await api.close()
    """
    
    BASE_URL = "https://customsearch.googleapis.com/customsearch/v1"
    
    def __init__(self, api_key: Optional[str] = None, cx: Optional[str] = None, timeout: int = 30):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.cx = cx or os.getenv("CSE_GOOGLE_CX")
        self._client: Optional[httpx.AsyncClient] = None
        self._default_timeout = timeout
        
        if not self.api_key:
            raise ValueError("API key is required. Set GOOGLE_API_KEY environment variable or pass api_key to constructor.")
        if not self.cx:
            raise ValueError("Custom Search Engine ID is required. Set CSE_GOOGLE_CX environment variable or pass cx to constructor.")
    
    async def __aenter__(self):
        """Async context manager entry"""
        self._client = httpx.AsyncClient(timeout=self._default_timeout)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
    
    async def close(self):
        """Close the HTTP client"""
        if self._client:
            await self._client.aclose()
            self._client = None
    
    def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client"""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=self._default_timeout)
        return self._client
    
    async def search(
        self,
        query: str,  # Required search query (API parameter: q)
        c2coff: Optional[TurnOffC2C] = TurnOffC2C.ENABLED,
        cr: Optional[Union[CountryCode, str]] = None,
        date_restrict: Optional[str] = None,
        exact_terms: Optional[str] = None,
        exclude_terms: Optional[str] = None,
        file_type: Optional[Union[FileType, str]] = None,
        filter_option: DuplicateFilter = DuplicateFilter.ON,
        gl: Optional[Union[CountryCode, str]] = None,
        googlehost: Optional[str] = None,  # Deprecated, prefer gl
        hl: Optional[Union[InterfaceLanguage, str]] = None,
        hq: Optional[str] = None,
        high_range: Optional[str] = None,
        img_color_type: Optional[ImgColorType] = None,
        img_dominant_color: Optional[ImgDominantColor] = None,
        img_size: Optional[ImgSize] = None,
        img_type: Optional[ImgType] = None,
        link_site: Optional[str] = None,
        lr: Optional[LanguageRestriction] = None,
        low_range: Optional[str] = None,
        num_results: int = 10,
        or_terms: Optional[str] = None,
        rights: Optional[Union[LicenseRights, str]] = None,
        safe_search: Optional[SafeSearch] = None,
        search_type: Optional[Union[str, SearchType]] = None,
        site_search: Optional[str] = None,
        site_search_filter: Optional[SiteSearchFilter] = None,
        sort: Optional[str] = None,
        start_index: int = 1,
        timeout: Optional[int] = None,
    ) -> SearchResponse:
        """
        Perform an async search using **all available** Google Custom Search parameters.
        
        Args:
            query: Required search query string
            timeout: Client-side request timeout in seconds (default: uses value from __init__). 
                     This is NOT an API parameter but controls how long the HTTP request will wait.
            search_type: Type of search.
                - None, "web", or SearchType.WEB: Web search (default, no searchType parameter)
                - "image" or SearchType.IMAGE: Image search
            cr: Country restriction. Supports Boolean operators:
                - Single country: CountryCode.US or "countryUS"
                - AND (.): "countryUS.countryCA" - results from both US and CA
                - OR (|): "countryUS|countryCA" - results from US or CA
                - NOT (-): "countryUS-countryCN" - US results excluding China
                - Parentheses: "(countryUS|countryCA).countryUK" - (US or CA) and UK
                Examples:
                    # Search US or Canada
                    cr="countryUS|countryCA"
                    
                    # Search US and Canada, but not Mexico
                    cr="countryUS.countryCA-countryMX"
                    
                    # Search (US or CA) but not CN
                    cr="(countryUS|countryCA)-countryCN"

        **Note**: Parameters are arranged in alphabetical order according to the Google API documentation.
        
        **Key Features**:
        - `cr`: Restrict to country collections (e.g. `CountryCode.US` becomes `"countryUS"` or `"countryUS.countryCA"`). 
                Supports single country or Boolean operators for multiple countries.
        - `gl`: Geolocation of end user (e.g. `CountryCode.US` becomes `"us"` or string like `"us"`). Single code only.
        - `hl`: Interface language (e.g. `InterfaceLanguage.ENGLISH` or `"en"`). 
                Sets the language for UI elements in search results.
        - `lr`: Language restriction (e.g. `LanguageRestriction.ENGLISH` becomes `"lang_en"`). 
                Limits results to documents in specific language.
        - `rights`: License filtering (e.g. `LicenseRights.PUBLIC_DOMAIN` or `"cc_publicdomain"`).
                Can combine multiple values with commas (e.g., `"cc_publicdomain,cc_attribute"`).
        - `file_type`: Restrict to file types. Use `FileType` enum for pre-enumerated types (e.g. `FileType.PDF`),
                or pass a string for custom file types (e.g. `"custom"`). Single value only.
        - Full image filters
        - Type-safe enums with validation
        
        **Country Restriction (cr) Examples**:
        - Single country: `CountryCode.US` (becomes `"countryUS"`) or `"countryUS"`
        - Boolean AND: `"countryUS.countryCA"` (intersection of US and CA)
        - Boolean NOT: `"countryUS-countryCN"` (US results excluding CN)
        - Complex: `"countryUS.countryCA-countryMX"` (US and CA, excluding MX)
        
        **Geolocation (gl) Examples**:
        - `CountryCode.US` (becomes `"us"`)
        - `"us"` (single lowercase two-letter code)
        
        **Language Restriction (lr) Examples**:
        - `LanguageRestriction.ENGLISH` (searches only English documents)
        - `LanguageRestriction.JAPANESE` (searches only Japanese documents)
        - `LanguageRestriction.CHINESE_TRADITIONAL` (searches only Traditional Chinese documents)
        
        **Limitations**:
        - Google CSE API allows maximum 100 results per query (start_index + num_results - 1 <= 100)
        - `fileType` parameter supports only one file type at a time
        
        **Deprecated Parameters**:
        - `googlehost`: Deprecated by Google. Use `gl` for geolocation-based filtering instead.
        
        See:
        - https://developers.google.com/custom-search/v1/reference/rest/v1/cse/list
        - https://developers.google.com/search/docs/crawling-indexing/indexable-file-types
        """
        
        if not query.strip():
            raise ValueError("Query cannot be empty")
        
        if not 1 <= num_results <= 10:
            raise ValueError("num_results must be between 1 and 10")
        
        if start_index < 1:
            raise ValueError("start_index must be >= 1")
        
        # Google CSE API limit: maximum 100 results per query
        if start_index + num_results - 1 > 100:
            raise ValueError(
                "Google CSE API limits results to 100 per query. "
                f"Current request (start={start_index}, num={num_results}) exceeds this limit. "
                "Please ensure start_index + num_results - 1 <= 100"
            )
        
        # Validate date_restrict format: d[number], w[number], m[number], y[number]
        # Limit to reasonable values (1-9999 days/weeks/months/years)
        if date_restrict and not re.match(r'^[dwmy]\d{1,4}$', date_restrict.lower()):
            raise ValueError(
                "date_restrict must match format 'd[number]', 'w[number]', 'm[number]', or 'y[number]' "
                "where number is 1-9999. Examples: 'd7' (past 7 days), 'w2' (past 2 weeks), 'm6' (past 6 months), 'y1' (past year). "
                f"Got: {date_restrict}"
            )
        
        # Validate numeric range parameters (skip if empty string)
        if low_range is not None and low_range != "":
            try:
                float(low_range)
            except (ValueError, TypeError):
                raise ValueError(
                    f"lowRange must be a numeric value. Got: {low_range}"
                )
        
        if high_range is not None and high_range != "":
            try:
                float(high_range)
            except (ValueError, TypeError):
                raise ValueError(
                    f"highRange must be a numeric value. Got: {high_range}"
                )
        
        params: Dict[str, Any] = {
            "key": self.api_key,
            "cx": self.cx,
            "q": query,
            "num": num_results,
            "start": start_index,
        }
        
        # Core - only set safe search if explicitly provided
        if safe_search is not None:
            params["safe"] = safe_search.value
        
        # Handle search_type parameter
        if search_type is not None:
            if isinstance(search_type, str):
                search_type_lower = search_type.lower()
                if search_type_lower == "image":
                    params["searchType"] = "image"
                elif search_type_lower == "web":
                    pass  # Web search does not require searchType parameter
                else:
                    raise ValueError(
                        f"Invalid search_type: '{search_type}'. "
                        "Valid string values: 'web', 'image'"
                    )
            elif isinstance(search_type, SearchType):
                if search_type == SearchType.IMAGE:
                    params["searchType"] = search_type.value
                elif search_type == SearchType.WEB:
                    pass
            else:
                raise TypeError(
                    f"search_type must be str, SearchType, or None. "
                    f"Got: {type(search_type).__name__}"
                )
        
        # Language & Location
        # hl: Interface language (what language to display UI elements in)
        if hl is not None:
            if isinstance(hl, InterfaceLanguage):
                params["hl"] = hl.value
            elif isinstance(hl, str):
                params["hl"] = hl
            else:
                raise ValueError("hl must be a string or InterfaceLanguage enum.")
        
        # lr: Language restriction (what language documents should be in)
        if lr: params["lr"] = lr.value
        
        # gl (single lowercase two-letter code)
        if gl is not None:
            if isinstance(gl, str):
                # Validate: single two-letter lowercase code
                if not re.match(r'^[a-z]{2}$', gl):
                    raise ValueError(f"Invalid gl format: '{gl}'. Must be a single two-letter lowercase country code (e.g., 'us').")
                params["gl"] = gl
            elif isinstance(gl, CountryCode):
                params["gl"] = gl.value.lower()
            else:
                raise ValueError("gl must be a string or CountryCode enum.")
        
        # googlehost (deprecated parameter)
        if googlehost:
            warnings.warn(
                "The 'googlehost' parameter is deprecated by Google. "
                "Please use the 'gl' parameter for geolocation-based filtering instead.",
                DeprecationWarning,
                stacklevel=2
            )
            params["googlehost"] = googlehost
        
        # Country Restrict (supports single country or Boolean operators)
        if cr is not None:
            if isinstance(cr, str):
                # Validate format: countryXX patterns separated by . (AND), - (NOT), or | (OR)
                # Also handle parentheses for complex expressions
                # Remove parentheses temporarily for validation
                cr_without_parens = cr.replace('(', '').replace(')', '')
                parts = re.split(r'[\.\-\|]', cr_without_parens)  # 加入 | 支援
                
                valid_codes = CountryCode.list_all()
                for part in parts:
                    if part and not re.match(r'^country[A-Z]{2}$', part):
                        raise ValueError(
                            f"Invalid cr token format: '{part}'. "
                            f"Expected format: 'countryXX' where XX is an uppercase country code. "
                            f"Supported operators: . (AND), - (NOT), | (OR), () (parentheses)"
                        )
                    # Extract the XX part and check against enum
                    code = part[7:] if part.startswith("country") else part
                    if code and code not in valid_codes:
                        raise ValueError(
                            f"Invalid country code '{code}' in cr parameter. "
                            f"Use CountryCode enum or check the list of valid country codes."
                        )
                params["cr"] = cr
                
            elif isinstance(cr, CountryCode):
                params["cr"] = "country" + cr.value
            else:
                raise ValueError("cr must be a string (with Boolean operators) or CountryCode enum.")
        
        # Query Modifiers
        if exact_terms: params["exactTerms"] = exact_terms
        if exclude_terms: params["excludeTerms"] = exclude_terms
        if or_terms: params["orTerms"] = or_terms
        if hq: params["hq"] = hq
        if site_search: params["siteSearch"] = site_search
        if site_search_filter: params["siteSearchFilter"] = site_search_filter.value
        if link_site: params["linkSite"] = link_site
        
        # File Type (single file type only - API does not support multiple with comma)
        if file_type is not None:
            if isinstance(file_type, str):
                if ',' in file_type:
                    raise ValueError("fileType supports only one file type. Use 'filetype:pdf OR filetype:doc' in the query for multiple types.")
                params["fileType"] = file_type
            elif isinstance(file_type, FileType):
                params["fileType"] = file_type.value
            else:
                raise ValueError("fileType must be a string or FileType enum.")
        
        # Rights / License filtering
        if rights is not None:
            if isinstance(rights, LicenseRights):
                params["rights"] = rights.value
            elif isinstance(rights, str):
                # Validate that the string contains valid license values
                valid_licenses = {
                    "cc_publicdomain", "cc_attribute", "cc_sharealike", 
                    "cc_noncommercial", "cc_nonderived"
                }
                # Split by comma and validate each part
                license_parts = [part.strip() for part in rights.split(",")]
                for part in license_parts:
                    if part not in valid_licenses:
                        raise ValueError(
                            f"Invalid license value '{part}' in rights parameter. "
                            f"Valid values: {', '.join(sorted(valid_licenses))}. "
                            f"Multiple values can be combined with commas (e.g., 'cc_publicdomain,cc_attribute')."
                        )
                params["rights"] = rights
            else:
                raise ValueError("rights must be a string or LicenseRights enum.")
        if date_restrict: params["dateRestrict"] = date_restrict
        if low_range and low_range != "": params["lowRange"] = low_range
        if high_range and high_range != "": params["highRange"] = high_range
        
        # Sort parameter validation
        if sort:
            # Basic validation for sort expression format
            # Valid formats: "date", "date:d:s", "date:d:w", etc.
            # The format is: <sort_expression>:<order>:<default_value>
            if not re.match(r'^[\w\-]+(:[\w]+)?(:[\w]+)?$', sort):
                warnings.warn(
                    f"The 'sort' parameter format may be invalid: '{sort}'. "
                    "Expected format: '<expression>' or '<expression>:<order>:<default>'. "
                    "Example: 'date' or 'date:d:s'. "
                    "See: https://developers.google.com/custom-search/docs/structured_data#api",
                    UserWarning,
                    stacklevel=2
                )
            params["sort"] = sort
        
        # Duplicate content filter (defaults to ON)
        if isinstance(filter_option, DuplicateFilter):
            params["filter"] = filter_option.value
        else:
            raise TypeError("filter_option must be DuplicateFilter enum")
        
        # C2C (Chinese to Chinese) filter
        if c2coff is not None:
            if isinstance(c2coff, TurnOffC2C):
                params["c2coff"] = c2coff.value
            else:
                raise TypeError("c2coff must be TurnOffC2C enum")
        
        # Image Filters
        if img_size: params["imgSize"] = img_size.value
        if img_type: params["imgType"] = img_type.value
        if img_color_type: params["imgColorType"] = img_color_type.value
        if img_dominant_color: params["imgDominantColor"] = img_dominant_color.value
        
        # === Make Request ===
        client = self._get_client()
        request_timeout = timeout if timeout is not None else self._default_timeout
        
        try:
            response = await client.get(
                self.BASE_URL, 
                params=params, 
                timeout=request_timeout
            )
            response.raise_for_status()
            data = response.json()
            
            # Check for API errors
            if "error" in data:
                errors = data["error"].get("errors", [])
                if errors:
                    error_msg = errors[0].get("message", "Unknown error")
                    error_reason = errors[0].get("reason", "unknown")
                    if error_reason == "invalidParameter":
                        raise ValueError(f"Invalid parameter: {error_msg}")
                    elif error_reason == "dailyLimitExceeded":
                        raise ValueError(f"Quota exceeded: {error_msg}")
                    else:
                        raise ValueError(f"Google CSE API Error: {error_msg} (reason: {error_reason})")
                else:
                    raise ValueError(f"Google CSE API Error: {data['error']}")
            
            # Determine if this is an image search based on what was actually sent to the API
            is_image_search = params.get("searchType") == "image"
            return self._parse_response(data, is_image_search)
            
        except httpx.HTTPStatusError as e:
            raise httpx.HTTPStatusError(f"API request failed with status {e.response.status_code}: {e}", request=e.request, response=e.response) from e
        except httpx.RequestError as e:
            raise httpx.RequestError(f"API request failed: {e}") from e
        except (KeyError, ValueError) as e:
            raise ValueError(f"Failed to parse response: {e}") from e
    
    def _parse_response(self, data: Dict[str, Any], is_image_search: bool) -> SearchResponse:
        """Parse JSON response into SearchResponse"""
        
        info = data.get("searchInformation", {})
        
        # Handle totalResults which can be "0", "1000+", or a number string
        total_results_str = info.get("totalResults", "0")
        try:
            total_results = int(total_results_str.replace("+", "").replace(",", ""))
        except (ValueError, AttributeError):
            total_results = 0  # Fallback
        
        search_time = float(info.get("searchTime", 0.0))
        
        spelling_suggestion = data.get("spelling", {}).get("correctedQuery")
        
        next_start_index = None
        if "queries" in data and "nextPage" in data["queries"]:
            next_start_index = data["queries"]["nextPage"][0].get("startIndex")
        
        items = data.get("items", [])
        results = []
        
        for item in items:
            result = SearchResult(
                title=item.get("title", ""),
                link=item.get("link", ""),
                snippet=item.get("snippet", ""),
                display_link=item.get("displayLink", ""),
                formatted_url=item.get("formattedUrl", ""),
                html_title=item.get("htmlTitle", ""),
                html_snippet=item.get("htmlSnippet", ""),
                pagemap=item.get("pagemap"),
            )
            
            if is_image_search and "image" in item:
                img = item["image"]
                # The actual image URL is in the main "link" field
                result.image_url = item.get("link")
                # contextLink is the page containing the image
                result.image_context_link = img.get("contextLink")
                
                result.image_width = img.get("width")
                result.image_height = img.get("height")
                result.image_byte_size = img.get("byteSize")
                
                # Thumbnail information
                result.image_thumbnail_url = img.get("thumbnailLink")
                result.image_thumbnail_width = img.get("thumbnailWidth")
                result.image_thumbnail_height = img.get("thumbnailHeight")
            
            results.append(result)
        
        return SearchResponse(
            total_results=total_results,
            search_time=search_time,
            results=results,
            spelling_suggestion=spelling_suggestion,
            next_page_start_index=next_start_index,
            context=data.get("context"),
            queries=data.get("queries"),
        )
    
    # === Helper Class for Country Restrictions ===
    
    class CountryRestrictionBuilder:
        """
        Builder for constructing complex country restriction expressions.
        
        Supports Boolean operators:
        - AND (.)
        - NOT (-)
        - OR (|)
        - Parentheses ()
        
        Examples:
            # US OR Canada
            builder.country(CountryCode.US).OR(CountryCode.CA).build()
            # -> "countryUS|countryCA"
            
            # US AND Canada
            builder.country(CountryCode.US).AND(CountryCode.CA).build()
            # -> "countryUS.countryCA"
            
            # US but NOT China
            builder.country(CountryCode.US).NOT(CountryCode.CN).build()
            # -> "countryUS-countryCN"
            
            # (US OR CA) AND NOT CN
            builder.group(
                builder.country(CountryCode.US).OR(CountryCode.CA)
            ).NOT(CountryCode.CN).build()
            # -> "(countryUS|countryCA)-countryCN"
        """
        
        def __init__(self):
            self._expression = ""
        
        def country(self, code: Union[CountryCode, str]) -> 'GoogleCustomSearchAPI.CountryRestrictionBuilder':
            """Start expression with a country code"""
            if isinstance(code, CountryCode):
                self._expression = "country" + code.value
            else:
                self._expression = code
            return self
        
        def AND(self, code: Union[CountryCode, str]) -> 'GoogleCustomSearchAPI.CountryRestrictionBuilder':
            """Add country with AND operator (.)"""
            country_str = ("country" + code.value) if isinstance(code, CountryCode) else code
            self._expression += f".{country_str}"
            return self
        
        def OR(self, code: Union[CountryCode, str]) -> 'GoogleCustomSearchAPI.CountryRestrictionBuilder':
            """Add country with OR operator (|)"""
            country_str = ("country" + code.value) if isinstance(code, CountryCode) else code
            self._expression += f"|{country_str}"
            return self
        
        def NOT(self, code: Union[CountryCode, str]) -> 'GoogleCustomSearchAPI.CountryRestrictionBuilder':
            """Add country with NOT operator (-)"""
            country_str = ("country" + code.value) if isinstance(code, CountryCode) else code
            self._expression += f"-{country_str}"
            return self
        
        def group(self, builder: 'GoogleCustomSearchAPI.CountryRestrictionBuilder') -> 'GoogleCustomSearchAPI.CountryRestrictionBuilder':
            """Wrap a sub-expression in parentheses"""
            self._expression = f"({builder._expression})"
            return self
        
        def build(self) -> str:
            """Return the final expression string"""
            return self._expression
        
        def __str__(self) -> str:
            return self._expression
    
    def create_country_restriction(self) -> CountryRestrictionBuilder:
        """
        Create a CountryRestrictionBuilder for constructing complex country restriction expressions.
        
        Returns:
            CountryRestrictionBuilder: A builder object for constructing `cr` parameter values.
            CountryCode enum values are automatically prefixed with "country" (e.g., CountryCode.US becomes "countryUS").
        
        Example:
            >>> api = GoogleCustomSearchAPI()
            >>> cr_expr = api.create_country_restriction()
            >>> cr_expr.country(CountryCode.US).AND(CountryCode.CA)
            >>> result = api.search(query="test", cr=cr_expr.build())
            
            Or use directly in search:
            >>> cr = api.create_country_restriction().country(CountryCode.US).AND(CountryCode.CA).build()
            >>> result = api.search(query="test", cr=cr)
        """
        return self.CountryRestrictionBuilder()
    
    # === Convenience Methods ===
    
    async def search_images(
        self,
        query: str,
        num_results: int = 10,
        start_index: int = 1,
        img_size: Optional[ImgSize] = None,
        img_type: Optional[ImgType] = None,
        img_color_type: Optional[ImgColorType] = None,
        img_dominant_color: Optional[ImgDominantColor] = None,
        **kwargs
    ) -> SearchResponse:
        return await self.search(
            query=query,
            num_results=num_results,
            start_index=start_index,
            search_type=SearchType.IMAGE,
            img_size=img_size,
            img_type=img_type,
            img_color_type=img_color_type,
            img_dominant_color=img_dominant_color,
            **kwargs
        )
    
    async def search_site(
        self,
        query: str,
        site: str,
        include: bool = True,
        **kwargs
    ) -> SearchResponse:
        return await self.search(
            query=query,
            site_search=site,
            site_search_filter=SiteSearchFilter.INCLUDE if include else SiteSearchFilter.EXCLUDE,
            **kwargs
        )
    
    async def fetch_all_results(self, query: str, max_results: int = 100, **kwargs) -> List[SearchResult]:
        """
        Fetch all available results by automatically paginating through results.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to fetch (default 100, API limit)
            **kwargs: Additional search parameters
        
        Returns:
            List of all SearchResult objects up to max_results
        
        Note:
            Google CSE API has a limit of 100 results per query.
            This method automatically handles pagination to fetch more results
            by making multiple requests as needed.
        """
        if max_results > 100:
            raise ValueError("max_results cannot exceed 100 (Google CSE API limit)")
        
        results = []
        start = 1
        
        while len(results) < max_results:
            resp = await self.search(
                query=query,
                start_index=start,
                num_results=min(10, max_results - len(results)),
                **kwargs
            )
            
            results.extend(resp.results)
            
            if not resp.next_page_start_index:
                break
            
            start = resp.next_page_start_index
        
        return results

if __name__ == "__main__":
    """
    Real-world examples demonstrating Async Google Custom Search API with all parameters.
    
    Example 1: Comprehensive basic web search with all parameters
    Example 2: Image search with visual filters
    Example 3: Concurrent searches
    """
    import sys
    import asyncio
    from dotenv import load_dotenv
    
    # Set UTF-8 encoding for Windows console compatibility
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    load_dotenv()  # Load environment variables for direct execution
    
    async def main():
        # Use async context manager
        async with GoogleCustomSearchAPI() as api:
            
            # === Basic Search Example ===
            results = await api.search(
                # Required: Search query string
                query="machine learning",
                
                # Results configuration
                num_results=10,         # Number of results per page (1-10, default: 10)
                start_index=10,         # Index of first result (default: 1)
                
                # Safe search filter
                safe_search=SafeSearch.ACTIVE,         # SafeSearch.ACTIVE or SafeSearch.OFF
                
                # Search type (set to SearchType.IMAGE for image search)
                search_type=None,         # None for web search, SearchType.IMAGE for images
                
                # Language and Location
                lr=LanguageRestriction.ENGLISH,         # Restrict results to specific language
                gl=CountryCode.US,                      # Geolocation of end user (lowercase country code)
                cr=CountryCode.US,                      # Restrict to country collections (e.g., "countryUS")
                
                # Query Modifiers
                # exact_terms="Python programming",       # Terms that must appear in results
                # exclude_terms="video",                  # Terms to exclude from results
                # or_terms="guide manual",                # At least one of these terms must appear
                # hq="pandas numpy",                      # Additional query terms to search for
                
                # Site Search
                site_search="github.com",                       # Site to search (e.g., "example.com")
                site_search_filter=SiteSearchFilter.INCLUDE,    # INCLUDE or EXCLUDE the site
                link_site=None,                                 # Sites that link to this URL
                
                # Date and Range
                date_restrict="y2",             # Format: "d7" (days), "w2" (weeks), "m1" (months), "y1" (years)
                low_range="2023",               # Minimum value for numeric range search
                high_range="2024",              # Maximum value for numeric range search
                
                # File Type Filter
                # file_type=FileType.PDF,         # FileType enum (e.g., FileType.PDF) or custom string
                
                # Content Filtering
                filter_option=DuplicateFilter.OFF,          # DuplicateFilter.ON or DuplicateFilter.OFF
                c2coff=TurnOffC2C.ENABLED,                  # TurnOffC2C.ENABLED or TurnOffC2C.DISABLED
                
                # Interface Language
                hl="en",         # Interface language (e.g., "en", "es")
                
                # Rights
                # rights="cc_publicdomain",         # Filter by usage rights (e.g., "cc_publicdomain")
                
                # Sorting
                sort=None,         # Custom sort specification
                
                # Request timeout (seconds)
                timeout=30,
            )
            
            print(f"\nTotal results found: {results.total_results}")
            print(f"Search time: {results.search_time} seconds")
            print(f"\nTop 3 Results:")
            for i, result in enumerate(results.results[:3], 1):
                print(f"\n{i}. {result.title}")
                print(f"   URL: {result.link}")
                print(f"   Snippet: {result.snippet[:100]}...")
            
            
            # === Concurrent Search Example ===
            print("\n" + "="*80)
            print("CONCURRENT SEARCH EXAMPLE - Multiple queries in parallel")
            print("="*80)
            
            queries = [
                "Python programming",
                "JavaScript tutorials",
                "Machine learning basics"
            ]
            
            # Execute all searches concurrently
            import time
            start_time = time.time()
            
            search_tasks = [api.search(query, num_results=3) for query in queries]
            concurrent_results = await asyncio.gather(*search_tasks)
            
            elapsed = time.time() - start_time
            
            print(f"\nCompleted {len(queries)} searches in {elapsed:.2f} seconds")
            print("(Concurrent execution is much faster than sequential!)\n")
            
            for query, search_response in zip(queries, concurrent_results):
                print(f"\nQuery: '{query}'")
                print(f"  Total results: {search_response.total_results}")
                if search_response.results:
                    print(f"  Top result: {search_response.results[0].title}")
    
    # Run the async main function
    asyncio.run(main())