"""
Simple Search Engine for Academic Publications
Uses TF-IDF vectorization and cosine similarity for relevance-based search
"""

import re
import math
from collections import Counter
from typing import List, Dict, Tuple
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

# Download required NLTK data (only needed once)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class SimpleSearchEngine:
    def __init__(self):
        self.publications = []
        self.tfidf_matrix = []
        self.vocabulary = {}
        self.idf_scores = {}
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        
    def add_publications(self, publications: List[Dict]):
        """Add publications to the search engine"""
        self.publications = publications
        self._build_index()
        
    def _preprocess_text(self, text: str) -> List[str]:
        """Preprocess text: lowercase, remove punctuation, tokenize, remove stopwords, stem"""
        if not text:
            return []
            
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
                
        return processed_words
    
    def _build_index(self):
        """Build TF-IDF index for all publications"""
        if not self.publications:
            return
            
        # Build vocabulary and document frequencies
        doc_frequencies = Counter()
        all_docs = []
        
        for pub in self.publications:
            # Combine title, authors, and abstract
            searchable_text = f"{pub.title} {' '.join(pub.authors)} {pub.abstract}"
            processed_words = self._preprocess_text(searchable_text)
            
            # Count word frequencies in this document
            word_counts = Counter(processed_words)
            all_docs.append(word_counts)
            
            # Update document frequencies
            for word in set(processed_words):
                doc_frequencies[word] += 1
        
        # Build vocabulary (words that appear in at least 2 documents)
        self.vocabulary = {word: idx for idx, (word, freq) in 
                          enumerate(doc_frequencies.most_common()) 
                          if freq >= 2}
        
        # Calculate IDF scores
        total_docs = len(self.publications)
        for word in self.vocabulary:
            doc_freq = doc_frequencies[word]
            self.idf_scores[word] = math.log(total_docs / doc_freq)
        
        # Build TF-IDF matrix
        self.tfidf_matrix = []
        for doc_words in all_docs:
            doc_vector = [0.0] * len(self.vocabulary)
            
            for word, count in doc_words.items():
                if word in self.vocabulary:
                    idx = self.vocabulary[word]
                    # TF-IDF = (word_count / total_words) * IDF
                    tf = count / sum(doc_words.values())
                    doc_vector[idx] = tf * self.idf_scores[word]
            
            self.tfidf_matrix.append(doc_vector)
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        if not vec1 or not vec2:
            return 0.0
            
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = math.sqrt(sum(a * a for a in vec1))
        magnitude2 = math.sqrt(sum(b * b for b in vec2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
            
        return dot_product / (magnitude1 * magnitude2)
    
    def search(self, query: str, top_k: int = 50, min_similarity: float = 0.01) -> List[Dict]:
        """Search for publications based on query"""
        if not self.publications or not self.tfidf_matrix:
            return []
        
        # Preprocess query
        query_words = self._preprocess_text(query)
        if not query_words:
            return []
        
        # Create query vector
        query_vector = [0.0] * len(self.vocabulary)
        query_word_counts = Counter(query_words)
        
        for word, count in query_word_counts.items():
            if word in self.vocabulary:
                idx = self.vocabulary[word]
                tf = count / len(query_words)
                query_vector[idx] = tf * self.idf_scores.get(word, 0)
        
        # Calculate similarities
        similarities = []
        for idx, doc_vector in enumerate(self.tfidf_matrix):
            similarity = self._cosine_similarity(query_vector, doc_vector)
            if similarity >= min_similarity:
                similarities.append((idx, similarity))
        
        # Sort by similarity score (descending)
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Return top results
        results = []
        for idx, score in similarities[:top_k]:
            pub = self.publications[idx]
            results.append({
                'publication': pub,
                'relevance_score': round(score, 4),
                'rank': len(results) + 1
            })
        
        return results
    
    def get_search_stats(self) -> Dict:
        """Get search engine statistics"""
        return {
            'total_publications': len(self.publications),
            'vocabulary_size': len(self.vocabulary),
            'index_built': len(self.tfidf_matrix) > 0
        } 