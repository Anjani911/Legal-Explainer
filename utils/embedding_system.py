"""
Embedding and vector search utilities using SentenceTransformers and FAISS
"""

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple, Optional
import pickle
import streamlit as st
import logging
import os

logger = logging.getLogger(__name__)

class EmbeddingSystem:
    """Handles text embeddings and similarity search for contract Q&A"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the embedding system
        
        Args:
            model_name: Name of the SentenceTransformer model to use
        """
        self.model_name = model_name
        self.model = None
        self.index = None
        self.clauses_data = []
        self.embedding_dim = None
        
        # Initialize model
        self._load_model()
    
    def _load_model(self):
        """Load the SentenceTransformer model"""
        try:
            with st.spinner(f"Loading embedding model ({self.model_name})..."):
                self.model = SentenceTransformer(self.model_name)
                # Get embedding dimension
                test_embedding = self.model.encode("test")
                self.embedding_dim = len(test_embedding)
                logger.info(f"Loaded model {self.model_name} with embedding dimension {self.embedding_dim}")
        except Exception as e:
            st.error(f"Failed to load embedding model: {e}")
            logger.error(f"Failed to load embedding model: {e}")
            raise
    
    def create_embeddings(self, clauses: List[Dict[str, any]]) -> bool:
        """
        Create embeddings for contract clauses and build FAISS index
        
        Args:
            clauses: List of clause dictionaries with 'content' field
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not clauses:
                logger.warning("No clauses provided for embedding creation")
                return False
            
            # Extract text content from clauses
            clause_texts = []
            self.clauses_data = []
            
            for i, clause in enumerate(clauses):
                content = clause.get('content', '')
                if content.strip():
                    clause_texts.append(content)
                    # Store clause data with index reference
                    self.clauses_data.append({
                        'index': len(clause_texts) - 1,
                        'id': clause.get('id', i),
                        'header': clause.get('header', f'Clause {i+1}'),
                        'content': content,
                        'clause_type': clause.get('clause_type', 'General'),
                        'word_count': clause.get('word_count', len(content.split()))
                    })
            
            if not clause_texts:
                logger.warning("No valid clause content found")
                return False
            
            # Generate embeddings
            with st.spinner(f"Creating embeddings for {len(clause_texts)} clauses..."):
                embeddings = self.model.encode(
                    clause_texts,
                    convert_to_numpy=True,
                    show_progress_bar=False
                )
            
            # Create FAISS index
            self.index = faiss.IndexFlatIP(self.embedding_dim)  # Inner product (cosine similarity)
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            
            # Add embeddings to index
            self.index.add(embeddings.astype(np.float32))
            
            logger.info(f"Successfully created embeddings for {len(clause_texts)} clauses")
            return True
            
        except Exception as e:
            logger.error(f"Error creating embeddings: {e}")
            st.error(f"Error creating embeddings: {e}")
            return False
    
    def search_similar_clauses(self, query: str, top_k: int = 3) -> List[Dict[str, any]]:
        """
        Search for clauses most similar to the query
        
        Args:
            query: User's question or search query
            top_k: Number of top results to return
            
        Returns:
            List of similar clauses with similarity scores
        """
        try:
            if self.index is None or not self.clauses_data:
                logger.warning("No embeddings available for search")
                return []
            
            # Generate query embedding
            query_embedding = self.model.encode([query], convert_to_numpy=True)
            
            # Normalize for cosine similarity
            faiss.normalize_L2(query_embedding)
            
            # Search in index
            similarities, indices = self.index.search(
                query_embedding.astype(np.float32), 
                min(top_k, len(self.clauses_data))
            )
            
            # Prepare results
            results = []
            for i, (similarity, idx) in enumerate(zip(similarities[0], indices[0])):
                if idx < len(self.clauses_data):  # Valid index
                    clause_data = self.clauses_data[idx].copy()
                    clause_data['similarity_score'] = float(similarity)
                    clause_data['rank'] = i + 1
                    results.append(clause_data)
            
            return results
            
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return []
    
    def get_context_for_question(self, query: str, top_k: int = 3) -> Tuple[str, List[Dict[str, any]]]:
        """
        Get relevant context clauses for answering a question
        
        Args:
            query: User's question
            top_k: Number of relevant clauses to retrieve
            
        Returns:
            Tuple of (combined_context, clause_details)
        """
        similar_clauses = self.search_similar_clauses(query, top_k)
        
        if not similar_clauses:
            return "No relevant context found.", []
        
        # Combine clause content for context
        context_parts = []
        clause_details = []
        
        for clause in similar_clauses:
            # Only include clauses with reasonable similarity
            if clause['similarity_score'] > 0.1:  # Threshold for relevance
                context_parts.append(f"[{clause['header']}]: {clause['content']}")
                clause_details.append(clause)
        
        if not context_parts:
            return "No sufficiently relevant context found.", []
        
        combined_context = "\n\n".join(context_parts)
        return combined_context, clause_details
    
    def save_embeddings(self, filepath: str) -> bool:
        """
        Save the FAISS index and clause data to disk
        
        Args:
            filepath: Path to save the embeddings (without extension)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.index is None:
                logger.warning("No embeddings to save")
                return False
            
            # Save FAISS index
            faiss.write_index(self.index, f"{filepath}.faiss")
            
            # Save clause data
            with open(f"{filepath}_clauses.pkl", 'wb') as f:
                pickle.dump(self.clauses_data, f)
            
            logger.info(f"Embeddings saved to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving embeddings: {e}")
            return False
    
    def load_embeddings(self, filepath: str) -> bool:
        """
        Load FAISS index and clause data from disk
        
        Args:
            filepath: Path to load the embeddings from (without extension)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            faiss_path = f"{filepath}.faiss"
            clauses_path = f"{filepath}_clauses.pkl"
            
            if not (os.path.exists(faiss_path) and os.path.exists(clauses_path)):
                logger.warning(f"Embedding files not found at {filepath}")
                return False
            
            # Load FAISS index
            self.index = faiss.read_index(faiss_path)
            
            # Load clause data
            with open(clauses_path, 'rb') as f:
                self.clauses_data = pickle.load(f)
            
            logger.info(f"Embeddings loaded from {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading embeddings: {e}")
            return False
    
    def get_embedding_stats(self) -> Dict[str, any]:
        """
        Get statistics about the current embedding system
        
        Returns:
            Dictionary with embedding statistics
        """
        if self.index is None:
            return {
                'status': 'No embeddings created',
                'num_clauses': 0,
                'embedding_dimension': self.embedding_dim,
                'model_name': self.model_name
            }
        
        return {
            'status': 'Ready',
            'num_clauses': len(self.clauses_data),
            'embedding_dimension': self.embedding_dim,
            'model_name': self.model_name,
            'index_size': self.index.ntotal if self.index else 0
        }
    
    def clear_embeddings(self):
        """Clear all embeddings and reset the system"""
        self.index = None
        self.clauses_data = []
        logger.info("Embeddings cleared")