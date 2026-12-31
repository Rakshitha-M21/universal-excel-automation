import ipaddress
import socket
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
from docx import Document
import pandas as pd

MAX_BYTES = 8 * 1024 * 1024

def _contains(text, keyword, case_sensitive=False, whole_word=False):
    haystack, needle = (text, keyword) if case_sensitive else (text.casefold(), keyword.casefold())
    if whole_word:
        import re
        return re.search(r"(?<!\\w)" + re.escape(needle) + r"(?!\\w)", haystack) is not None
    return needle in haystack

def _matches(text, location, keywords, case_sensitive, whole_word):
    found = [word for word in keywords if _contains(text, word, case_sensitive, whole_word)]
    return [{"Location": location, "Keyword": word, "Text": text[:2000]} for word in found]

def search_docx(file, keywords, case_sensitive=False, whole_word=False):
    doc = Document(file)
    results = []
    for index, paragraph in enumerate(doc.paragraphs, 1):
        results += _matches(paragraph.text, f"Paragraph {index}", keywords, case_sensitive, whole_word)
    for table_no, table in enumerate(doc.tables, 1):
        for row_no, row in enumerate(table.rows, 1):
            text = " | ".join(cell.text for cell in row.cells)
            results += _matches(text, f"Table {table_no}, row {row_no}", keywords, case_sensitive, whole_word)
    return results

def search_excel(file, keywords, case_sensitive=False, whole_word=False):
    sheets = pd.read_excel(file, sheet_name=None, engine="openpyxl")
    results = []
    for sheet, frame in sheets.items():
        for row_no, row in frame.iterrows():
            text = " | ".join("" if pd.isna(v) else str(v) for v in row.tolist())
            results += _matches(text, f"Sheet {sheet}, row {row_no + 2}", keywords, case_sensitive, whole_word)
    return results

def _validate_public_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Enter a valid public http:// or https:// URL.")
    try:
        addresses = socket.getaddrinfo(parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
    except socket.gaierror as exc:
        raise ValueError("The website hostname could not be resolved.") from exc
    for item in addresses:
        ip = ipaddress.ip_address(item[4][0])
        if not ip.is_global:
            raise ValueError("Private or local network addresses are not allowed.")

def search_website(url, keywords, case_sensitive=False, whole_word=False):
    _validate_public_url(url)
    response = requests.get(url, timeout=15, headers={"User-Agent": "UniversalExcelAutomation/1.0"}, stream=True)
    response.raise_for_status()
    content = bytearray()
    for chunk in response.iter_content(65536):
        content.extend(chunk)
        if len(content) > MAX_BYTES:
            raise ValueError("Page exceeds the 8 MB safety limit.")
    soup = BeautifulSoup(bytes(content), "html.parser")
    for node in soup(["script", "style", "noscript"]):
        node.decompose()
    text = " ".join(soup.stripped_strings)
    return _matches(text, url, keywords, case_sensitive, whole_word)
