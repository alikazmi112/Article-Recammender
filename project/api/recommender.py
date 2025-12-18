"""
Article Recommender using TF-IDF similarity.
"""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class Recommender:
    """Finds similar articles using TF-IDF."""
    
    def __init__(self):
        self.df = None
        self.vectorizer = None
        self.tfidf_matrix = None
        self.is_loaded = False
    
    def load(self, csv_path):
        """Load articles from CSV and build index."""
        try:
            # Read CSV
            self.df = pd.read_csv(csv_path)
            
            # Filter successful scrapes only
            if 'status' in self.df.columns:
                self.df = self.df[self.df['status'] == 'success']
            
            if len(self.df) == 0:
                return False
            
            # Fill missing values and ensure string types
            for col in ['title', 'subtitle', 'full_text', 'keywords', 'author_name']:
                if col in self.df.columns:
                    self.df[col] = self.df[col].fillna('').astype(str)
            
            for col in ['claps_count', 'reading_time_minutes']:
                if col in self.df.columns:
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0).astype(int)
            
            # Create combined text for matching (ensure all strings)
            self.df['text'] = (
                self.df['title'].astype(str) + ' ' +
                self.df['subtitle'].astype(str) + ' ' +
                self.df['keywords'].astype(str) + ' ' +
                self.df['full_text'].astype(str).str[:2000]
            ).str.lower()
            
            # Build TF-IDF index
            self.vectorizer = TfidfVectorizer(
                max_features=3000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            self.tfidf_matrix = self.vectorizer.fit_transform(self.df['text'])
            
            self.is_loaded = True
            return True
            
        except Exception as e:
            print(f"Error loading: {e}")
            return False
    
    def recommend(self, query, top_k=10):
        """Get similar articles for a query."""
        if not self.is_loaded:
            return []
        
        # Transform query
        query_vec = self.vectorizer.transform([query.lower()])
        
        # Calculate similarity
        scores = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # Add scores to dataframe
        results = self.df.copy()
        results['similarity'] = scores
        
        # Combine similarity with claps for ranking
        max_claps = results['claps_count'].max() or 1
        results['score'] = (
            0.8 * results['similarity'] +
            0.2 * (results['claps_count'] / max_claps)
        )
        
        # Get top results
        results = results.nlargest(top_k, 'score')
        
        # Format output
        recommendations = []
        for _, row in results.iterrows():
            recommendations.append({
                'title': row['title'],
                'url': row['url'],
                'author': row.get('author_name', ''),
                'claps': int(row.get('claps_count', 0)),
                'reading_time': int(row.get('reading_time_minutes', 0)),
                'similarity': round(float(row['similarity']), 4),
                'keywords': row.get('keywords', '').split(',')[:5]
            })
        
        return recommendations
    
    def get_all_articles(self):
        """Get all articles."""
        if not self.is_loaded:
            return []
        
        articles = []
        for _, row in self.df.iterrows():
            articles.append({
                'title': row['title'],
                'url': row['url'],
                'author': row.get('author_name', ''),
                'claps': int(row.get('claps_count', 0)),
                'reading_time': int(row.get('reading_time_minutes', 0)),
            })
        return articles
    
    def get_stats(self):
        """Get statistics."""
        if not self.is_loaded:
            return {'loaded': False, 'count': 0}
        
        return {
            'loaded': True,
            'count': len(self.df),
            'total_claps': int(self.df['claps_count'].sum()),
        }
