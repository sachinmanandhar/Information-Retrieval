from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import json
import os
from pathlib import Path
from search_engine import SimpleSearchEngine
import sys

# Add the classify directory to the path to import DocumentClassifier
# sys.path.append(str(Path(__file__).parent.parent / "classify"))
from classifier import DocumentClassifier

app = FastAPI(
    title="Publications API",
    description="A paginated API for listing academic publications with intelligent search and document classification",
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

# New response models for classification
class TrainingResponse:
    def __init__(self, accuracy: float, message: str, model_info: dict):
        self.accuracy = accuracy
        self.message = message
        self.model_info = model_info

    def to_dict(self):
        return {
            "accuracy": self.accuracy,
            "message": self.message,
            "model_info": self.model_info
        }

class ClassificationResponse:
    def __init__(self, prediction: str, confidence: float, probabilities: dict, preprocessed_text: str = None):
        self.prediction = prediction
        self.confidence = confidence
        self.probabilities = probabilities
        self.preprocessed_text = preprocessed_text

    def to_dict(self):
        result = {
            "prediction": self.prediction,
            "confidence": self.confidence,
            "probabilities": self.probabilities
        }
        if self.preprocessed_text:
            result["preprocessed_text"] = self.preprocessed_text
        return result

# Global variables
publications_data = []
search_engine = SimpleSearchEngine()
document_classifier = None  # Global classifier instance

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
        "message": "Publications API with Intelligent Search and Document Classification",
        "version": "1.0.0",
        "endpoints": {
            "publications": "/publications",
            "search": "/search",
            "health": "/health",
            "search_stats": "/search/stats",
            "classification": {
                "train": "/classify/train",
                "classify": "/classify/document",
                "status": "/classify/status",
                "features": "/classify/features"
            }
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

# New API endpoints for document classification

@app.post("/classify/train")
async def train_classification_model(
    use_nltk: bool = Query(True, description="Use NLTK for advanced text processing"),
    remove_stopwords: bool = Query(True, description="Remove stop words during preprocessing"),
    use_stemming: bool = Query(False, description="Apply stemming to words"),
    use_lemmatization: bool = Query(True, description="Apply lemmatization to words"),
    test_size: float = Query(0.2, ge=0.1, le=0.5, description="Test set size for training"),
    random_state: int = Query(42, description="Random seed for reproducibility")
):
    """
    Train the document classification model with specified parameters
    """
    global document_classifier
    
    try:
        print("Initializing document classifier...")
        document_classifier = DocumentClassifier(
            use_nltk=use_nltk,
            remove_stopwords=remove_stopwords,
            use_stemming=use_stemming,
            use_lemmatization=use_lemmatization
        )
        
        print("Training the model...")
        accuracy = document_classifier.train_model(
            test_size=test_size,
            random_state=random_state,
            compare_preprocessing=False  # Disable for API usage
        )
        
        # Get model information
        model_info = {
            "use_nltk": use_nltk,
            "remove_stopwords": remove_stopwords,
            "use_stemming": use_stemming,
            "use_lemmatization": use_lemmatization,
            "test_size": test_size,
            "random_state": random_state,
            "total_documents": len(document_classifier.documents),
            "categories": list(document_classifier.documents['category'].unique()),
            "category_distribution": document_classifier.documents['category'].value_counts().to_dict()
        }
        
        response = TrainingResponse(
            accuracy=accuracy,
            message="Model trained successfully!",
            model_info=model_info
        )
        
        return response.to_dict()
        
    except Exception as e:
        print(f"Training error: {e}")
        raise HTTPException(status_code=500, detail=f"Model training failed: {str(e)}")

@app.post("/classify/document")
async def classify_document(
    text: str = Query(..., description="Text document to classify"),
    include_preprocessing: bool = Query(False, description="Include preprocessed text in response")
):
    """
    Classify a document using the trained model
    """
    global document_classifier
    
    if document_classifier is None:
        raise HTTPException(
            status_code=400, 
            detail="Model not trained yet. Please call /classify/train first."
        )
    
    if not text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        # Classify the document
        result = document_classifier.classify_document(text)
        
        # Get preprocessed text if requested
        preprocessed_text = None
        if include_preprocessing and document_classifier.use_nltk:
            preprocessed_text = document_classifier.preprocess_text(text)
        
        response = ClassificationResponse(
            prediction=result['prediction'],
            confidence=result['confidence'],
            probabilities=result['probabilities'],
            preprocessed_text=preprocessed_text
        )
        
        return response.to_dict()
        
    except Exception as e:
        print(f"Classification error: {e}")
        raise HTTPException(status_code=500, detail=f"Document classification failed: {str(e)}")

@app.get("/classify/status")
async def get_classifier_status():
    """
    Get the current status of the document classifier
    """
    global document_classifier
    
    if document_classifier is None:
        return {
            "status": "not_trained",
            "message": "Model has not been trained yet"
        }
    
    return {
        "status": "trained",
        "message": "Model is ready for classification",
        "model_info": {
            "use_nltk": document_classifier.use_nltk,
            "remove_stopwords": document_classifier.remove_stopwords,
            "use_stemming": document_classifier.use_stemming,
            "use_lemmatization": document_classifier.use_lemmatization,
            "total_documents": len(document_classifier.documents),
            "categories": list(document_classifier.documents['category'].unique()),
            "category_distribution": document_classifier.documents['category'].value_counts().to_dict()
        }
    }

@app.get("/classify/features")
async def get_important_features(top_n: int = Query(10, ge=1, le=50, description="Number of top features to return")):
    """
    Get the most important features for each category
    """
    global document_classifier
    
    if document_classifier is None:
        raise HTTPException(
            status_code=400, 
            detail="Model not trained yet. Please call /classify/train first."
        )
    
    try:
        # This will print the features, but we need to capture them
        # For now, we'll return a message indicating the features were printed
        document_classifier.analyze_features(top_n=top_n)
        
        return {
            "message": f"Top {top_n} features for each category have been printed to console",
            "note": "Feature analysis is currently displayed in console output"
        }
        
    except Exception as e:
        print(f"Feature analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Feature analysis failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
