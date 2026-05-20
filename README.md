# RESTful Web Crawler API

A lightweight, asynchronous backend API built with Python and Flask that scrapes target URLs, extracts hyperlink networks, and logs query histories into a relational SQLite database. Built with Object-Oriented Programming principles and includes HTTP header masking to bypass standard bot protections.

## Tech Stack
* **Language:** Python
* **Framework:** Flask
* **Database:** SQLite
* **Libraries:** BeautifulSoup4, Requests

## Endpoints

### 1. Run Crawler
`POST /api/crawl`
Accepts a target URL in JSON format, bypasses standard 403 blocks, and returns the page title and extracted hyperlinks.

**Example Request:**
```json
{
  "url": "[https://example.com](https://example.com)"
}