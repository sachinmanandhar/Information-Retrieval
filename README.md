# Publications API

A FastAPI-based REST API for serving academic publications with pagination, search, and filtering capabilities.

## Features

- **Paginated Publications**: Get publications with configurable page size
- **Search**: Search publications by title or abstract content
- **Author Filtering**: Filter publications by author name
- **Sorting**: Sort by title, published date, or authors
- **RESTful Endpoints**: Clean API design following REST principles
- **CORS Support**: Cross-origin resource sharing enabled
- **Auto-generated Documentation**: Interactive API docs with Swagger UI

## Installation

1. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

2. **Verify the data file**:
   Make sure `data/publications.json` exists in your project directory.

## Running the API

### Option 1: Direct Python execution

```bash
cd backend
python api.py
```

### Option 2: Using uvicorn directly

```bash
cd backend
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Base Information

- `GET /` - API information and available endpoints
- `GET /health` - Health check and data loading status
- `GET /publications/count` - Total number of publications

### Publications

- `GET /publications` - Get paginated publications with filtering and sorting
- `GET /publications/{id}` - Get a specific publication by ID

## API Usage Examples

### Get first page of publications (default 10 per page)

```bash
curl "http://localhost:8000/publications"
```

### Get publications with custom pagination

```bash
curl "http://localhost:8000/publications?page=2&size=5"
```

### Search publications

```bash
curl "http://localhost:8000/publications?search=finance&page=1&size=10"
```

### Filter by author

```bash
curl "http://localhost:8000/publications?author=Hassan&page=1&size=10"
```

### Sort publications

```bash
# Sort by title ascending
curl "http://localhost:8000/publications?sort_by=title&sort_order=asc&page=1&size=10"

# Sort by published date descending (default)
curl "http://localhost:8000/publications?sort_by=published_date&sort_order=desc&page=1&size=10"
```

### Get specific publication

```bash
curl "http://localhost:8000/publications/0"
```

## Query Parameters

### Pagination

- `page` (int, default: 1): Page number (starts from 1)
- `size` (int, default: 10, max: 100): Number of publications per page

### Filtering

- `search` (string, optional): Search term for title or abstract
- `author` (string, optional): Filter by author name

### Sorting

- `sort_by` (string, default: "published_date"): Sort field
  - Options: "title", "published_date", "authors"
- `sort_order` (string, default: "desc"): Sort direction
  - Options: "asc", "desc"

## Response Format

### Publications List Response

```json
{
  "publications": [
    {
      "title": "Publication Title",
      "link": "https://example.com/publication",
      "authors": ["Author 1", "Author 2"],
      "published_date": "Jan 2025",
      "abstract": "Publication abstract..."
    }
  ],
  "pagination": {
    "total": 100,
    "page": 1,
    "size": 10,
    "total_pages": 10
  }
}
```

### Individual Publication Response

```json
{
  "title": "Publication Title",
  "link": "https://example.com/publication",
  "authors": ["Author 1", "Author 2"],
  "published_date": "Jan 2025",
  "abstract": "Publication abstract..."
}
```

## Testing the API

Run the test script to verify all endpoints work correctly:

```bash
python test_api.py
```

**Note**: Make sure the FastAPI server is running before executing the test script.

## Interactive Documentation

Once the API is running, you can access:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

These provide interactive documentation where you can test the API endpoints directly in your browser.

## Data Structure

The API expects `data/publications.json` to contain an array of publication objects with the following structure:

```json
{
  "title": "Publication Title",
  "link": "Publication URL",
  "authors": ["Author 1", "Author 2"],
  "published_date": "Publication Date",
  "abstract": "Publication Abstract"
}
```

## Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Invalid pagination parameters
- **404 Not Found**: Publication ID doesn't exist
- **500 Internal Server Error**: Data loading issues

## Performance Notes

- Publications are loaded into memory on startup for fast access
- Search and filtering are performed in-memory for optimal performance
- Pagination is calculated efficiently using ceiling division
- CORS is enabled for frontend integration

## Development

To modify the API:

1. Edit `backend/api.py`
2. The server will auto-reload if using `uvicorn --reload`
3. Test changes using the test script or interactive documentation

## License

This project is part of an academic assignment for Information Retrieval coursework.
