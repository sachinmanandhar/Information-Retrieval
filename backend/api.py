from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import json
import os
from pathlib import Path
from search_engine import SimpleSearchEngine

app = FastAPI(
    title="Publications API",
    description="A paginated API for listing academic publications with intelligent search",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Publication model
class Publication:
    def __init__(self, data: dict):
        self.title = data.get("title", "")
        self.link = data.get("link", "")
        self.authors = data.get("authors", [])
        self.published_date = data.get("published_date", "")
        self.abstract = data.get("abstract", "")

    def to_dict(self):
        return {
            "title": self.title,
            "link": self.link,
            "authors": self.authors,
            "published_date": self.published_date,
            "abstract": self.abstract
        }

# Response models
class PublicationResponse:
    def __init__(self, publications: List[Publication], total: int, page: int, size: int, total_pages: int):
        self.publications = [pub.to_dict() for pub in publications]
        self.pagination = {
            "total": total,
            "page": page,
            "size": size,
            "total_pages": total_pages
        }

    def to_dict(self):
        return {
            "publications": self.publications,
            "pagination": self.pagination
        }

class SearchResponse:
    def __init__(self, results: List[dict], query: str, total_results: int):
        self.results = results
        self.query = query
        self.total_results = total_results
        self.search_stats = {
            "query": query,
            "total_results": total_results,
            "results_returned": len(results)
        }

    def to_dict(self):
        return {
            "results": self.results,
            "search_stats": self.search_stats
        }

# Global variables
publications_data = []
search_engine = SimpleSearchEngine()

def load_publications():
    """Load publications from JSON file"""
    global publications_data, search_engine
    try:
        # Get the path to the publications.json file
        current_dir = Path(__file__).parent
        data_file = current_dir.parent / "data" / "publications.json"
        
        if not data_file.exists():
            raise FileNotFoundError(f"Publications file not found at {data_file}")
        
        with open(data_file, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
            publications_data = [Publication(pub) for pub in raw_data]
        
        print(f"Loaded {len(publications_data)} publications")
        
        # Initialize search engine with publications
        print("Building search index...")
        search_engine.add_publications(publications_data)
        stats = search_engine.get_search_stats()
        print(f"Search index built: {stats['vocabulary_size']} unique words")
        
    except Exception as e:
        print(f"Error loading publications: {e}")
        publications_data = []

@app.on_event("startup")
async def startup_event():
    """Load publications when the app starts"""
    load_publications()

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Publications API with Intelligent Search",
        "version": "1.0.0",
        "endpoints": {
            "publications": "/publications",
            "search": "/search",
            "health": "/health",
            "search_stats": "/search/stats"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "publications_loaded": len(publications_data),
        "search_index_built": search_engine.get_search_stats()["index_built"],
        "timestamp": "2025-01-27T00:00:00Z"
    }

@app.get("/publications")
async def get_publications(
    page: int = Query(1, ge=1, description="Page number (starts from 1)"),
    size: int = Query(10, ge=1, le=100, description="Number of publications per page (max 100)"),
    search: Optional[str] = Query(None, description="Search term for title or abstract"),
    author: Optional[str] = Query(None, description="Filter by author name"),
    sort_by: Optional[str] = Query("published_date", description="Sort by: title, published_date, or authors"),
    sort_order: Optional[str] = Query("desc", description="Sort order: asc or desc")
):
    """
    Get paginated list of publications with optional filtering and sorting
    """
    if not publications_data:
        raise HTTPException(status_code=500, detail="Publications data not loaded")
    
    # Filter publications
    filtered_publications = publications_data.copy()
    
    # Apply search filter
    if search:
        search_lower = search.lower()
        filtered_publications = [
            pub for pub in filtered_publications
            if search_lower in pub.title.lower() or search_lower in pub.abstract.lower()
        ]
    
    # Apply author filter
    if author:
        author_lower = author.lower()
        filtered_publications = [
            pub for pub in filtered_publications
            if any(author_lower in auth.lower() for auth in pub.authors)
        ]
    
    # Sort publications
    if sort_by == "title":
        filtered_publications.sort(key=lambda x: x.title.lower(), reverse=(sort_order == "desc"))
    elif sort_by == "published_date":
        filtered_publications.sort(key=lambda x: x.published_date, reverse=(sort_order == "desc"))
    elif sort_by == "authors":
        filtered_publications.sort(key=lambda x: x.authors[0].lower() if x.authors else "", reverse=(sort_order == "desc"))
    
    # Calculate pagination
    total = len(filtered_publications)
    total_pages = (total + size - 1) // size  # Ceiling division
    
    if page > total_pages and total_pages > 0:
        raise HTTPException(status_code=400, detail=f"Page {page} does not exist. Total pages: {total_pages}")
    
    # Get publications for current page
    start_idx = (page - 1) * size
    end_idx = start_idx + size
    page_publications = filtered_publications[start_idx:end_idx]
    
    # Create response
    response = PublicationResponse(
        publications=page_publications,
        total=total,
        page=page,
        size=size,
        total_pages=total_pages
    )
    
    return response.to_dict()

@app.get("/search")
async def search_publications(
    q: str = Query(..., description="Search query"),
    top_k: int = Query(50, ge=1, le=100, description="Maximum number of results to return"),
    min_similarity: float = Query(0.01, ge=0.0, le=1.0, description="Minimum similarity threshold")
):
    """
    Intelligent search for publications using TF-IDF and cosine similarity
    """
    if not search_engine.get_search_stats()["index_built"]:
        raise HTTPException(status_code=500, detail="Search index not built")
    
    if not q.strip():
        raise HTTPException(status_code=400, detail="Search query cannot be empty")
    
    try:
        # Perform search
        results = search_engine.search(q, top_k=top_k, min_similarity=min_similarity)
        
        # Format results for response
        formatted_results = []
        for result in results:
            pub = result['publication']
            formatted_results.append({
                "title": pub.title,
                "link": pub.link,
                "authors": pub.authors,
                "published_date": pub.published_date,
                "abstract": pub.abstract,
                "relevance_score": result['relevance_score'],
                "rank": result['rank']
            })
        
        # Create response
        response = SearchResponse(
            results=formatted_results,
            query=q,
            total_results=len(formatted_results)
        )
        
        return response.to_dict()
        
    except Exception as e:
        print(f"Search error: {e}")
        raise HTTPException(status_code=500, detail="Search failed")

@app.get("/search/stats")
async def get_search_stats():
    """Get search engine statistics"""
    return search_engine.get_search_stats()

@app.get("/publications/{publication_id}")
async def get_publication(publication_id: int):
    """
    Get a specific publication by ID (index)
    """
    if not publications_data:
        raise HTTPException(status_code=500, detail="Publications data not loaded")
    
    if publication_id < 0 or publication_id >= len(publications_data):
        raise HTTPException(status_code=404, detail="Publication not found")
    
    return publications_data[publication_id].to_dict()

@app.get("/publications/count")
async def get_publications_count():
    """
    Get total count of publications
    """
    return {
        "total_publications": len(publications_data)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
