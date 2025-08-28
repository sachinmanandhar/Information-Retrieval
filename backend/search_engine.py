"""
Simple Search Engine for Academic Publications
Uses TF-IDF vectorization and cosine similarity for relevance-based search
"""

import re
from typing import List, Dict
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Download required NLTK data (only needed once)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class SimpleSearchEngine:
    def __init__(self):
        self.publications = []
        self.vectorizer = None
        self.tfidf_matrix = None
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        
    def add_publications(self, publications: List[Dict]):
        """Add publications to the search engine"""
        self.publications = publications
        self._build_index()
        
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text: lowercase, remove punctuation, remove stopwords, stem"""
        if not text:
            return ""
            
        # Convert to lowercase and remove punctuation
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        
        # Tokenize
        words = text.split()
        
        # Remove stopwords and stem
        processed_words = []
        for word in words:
            if word not in self.stop_words and len(word) > 2:
                stemmed = self.stemmer.stem(word)
                processed_words.append(stemmed)
                
        return ' '.join(processed_words)
    
    def _build_index(self):
        """Build TF-IDF index for all publications using scikit-learn"""
        if not self.publications:
            return
            
        # Prepare documents for vectorization
        documents = []
        for pub in self.publications:
            # Combine title, authors, and abstract
            searchable_text = f"{pub.title} {' '.join(pub.authors)} {pub.abstract}"
            processed_text = self._preprocess_text(searchable_text)
            documents.append(processed_text)
        
        # Create and fit TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            max_features=10000,  # Limit vocabulary size for performance
            min_df=2,            # Words must appear in at least 2 documents
            max_df=0.95,         # Words that appear in >95% of docs are ignored
            stop_words='english', # Additional stop words
            ngram_range=(1, 2),  # Use unigrams and bigrams
            norm='l2'            # L2 normalization
        )
        
        # Transform documents to TF-IDF matrix
        self.tfidf_matrix = self.vectorizer.fit_transform(documents)
    
    def search(self, query: str, top_k: int = 50, min_similarity: float = 0.01) -> List[Dict]:
        """Search for publications based on query"""
        if not self.publications or self.tfidf_matrix is None:
            return []
        
        # Preprocess query
        processed_query = self._preprocess_text(query)
        if not processed_query:
            return []
        
        # Transform query to TF-IDF vector
        query_vector = self.vectorizer.transform([processed_query])
        
        # Calculate cosine similarities
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # Get indices and scores above threshold
        valid_indices = np.where(similarities >= min_similarity)[0]
        valid_scores = similarities[valid_indices]
        
        # Sort by similarity score (descending)
        sorted_indices = valid_indices[np.argsort(valid_scores)[::-1]]
        
        # Return top results
        results = []
        for idx in sorted_indices[:top_k]:
            pub = self.publications[idx]
            results.append({
                'publication': pub,
                'relevance_score': round(float(similarities[idx]), 4),
                'rank': len(results) + 1
            })
        
        return results
    
    def get_search_stats(self) -> Dict:
        """Get search engine statistics"""
        vocab_size = len(self.vectorizer.vocabulary_) if self.vectorizer else 0
        return {
            'total_publications': len(self.publications),
            'vocabulary_size': vocab_size,
            'index_built': self.tfidf_matrix is not None,
            'matrix_shape': self.tfidf_matrix.shape if self.tfidf_matrix is not None else None
        } 