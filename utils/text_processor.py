"""
Text processing utilities for contract analysis
"""

import re
import nltk
from typing import List, Dict, Tuple
import streamlit as st
import logging

logger = logging.getLogger(__name__)

class TextProcessor:
    """Handles text processing and clause identification"""
    
    def __init__(self):
        # Download required NLTK data if not present
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            try:
                nltk.download('punkt', quiet=True)
            except Exception as e:
                logger.warning(f"Could not download NLTK punkt tokenizer: {e}")
    
    def split_into_clauses(self, text: str) -> List[Dict[str, any]]:
        """
        Split contract text into identifiable clauses/sections
        
        Args:
            text: Contract text
            
        Returns:
            List of dictionaries containing clause information
        """
        clauses = []
        
        # Common patterns that indicate clause boundaries
        clause_patterns = [
            r'\b\d+\.\s+',  # Numbered sections (1. 2. 3.)
            r'\b\d+\.\d+\s+',  # Sub-numbered sections (1.1 1.2)
            r'\b[A-Z][A-Z\s]+:\s*',  # ALL CAPS headers followed by colon
            r'\n\s*[A-Z][a-z\s]+:\s*',  # Title case headers followed by colon
            r'\b(?:Section|Article|Clause)\s+\d+',  # Explicit section markers
            r'\b(?:SECTION|ARTICLE|CLAUSE)\s+\d+',  # Uppercase explicit markers
        ]
        
        # Combine all patterns
        combined_pattern = '|'.join(f'({pattern})' for pattern in clause_patterns)
        
        # Split text by clause boundaries
        sections = re.split(combined_pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        
        # Clean and process sections
        current_clause = ""
        clause_number = 1
        
        for i, section in enumerate(sections):
            if section is None:
                continue
                
            section = section.strip()
            if not section:
                continue
            
            # Check if this looks like a header/marker
            is_header = any(re.match(pattern, section, re.IGNORECASE) for pattern in clause_patterns)
            
            if is_header:
                # Save previous clause if it exists
                if current_clause.strip():
                    clauses.append({
                        'id': clause_number,
                        'header': f"Clause {clause_number}",
                        'content': current_clause.strip(),
                        'word_count': len(current_clause.split())
                    })
                    clause_number += 1
                
                # Start new clause with this header
                current_clause = section
            else:
                # Add to current clause
                current_clause += " " + section
        
        # Add the last clause
        if current_clause.strip():
            clauses.append({
                'id': clause_number,
                'header': f"Clause {clause_number}",
                'content': current_clause.strip(),
                'word_count': len(current_clause.split())
            })
        
        # If no clear clause structure found, split by paragraphs
        if len(clauses) <= 1:
            clauses = self._split_by_paragraphs(text)
        
        return clauses
    
    def _split_by_paragraphs(self, text: str) -> List[Dict[str, any]]:
        """
        Fallback method to split text by paragraphs when no clear clause structure exists
        
        Args:
            text: Contract text
            
        Returns:
            List of paragraph-based clauses
        """
        paragraphs = text.split('\n\n')
        clauses = []
        
        for i, paragraph in enumerate(paragraphs, 1):
            paragraph = paragraph.strip()
            if paragraph and len(paragraph.split()) > 10:  # Only substantial paragraphs
                clauses.append({
                    'id': i,
                    'header': f"Section {i}",
                    'content': paragraph,
                    'word_count': len(paragraph.split())
                })
        
        return clauses
    
    def extract_key_terms(self, text: str) -> List[str]:
        """
        Extract key legal terms and concepts from text
        
        Args:
            text: Text to analyze
            
        Returns:
            List of identified key terms
        """
        # Common legal terms to look for
        legal_terms_patterns = [
            r'\b(?:agreement|contract|party|parties)\b',
            r'\b(?:shall|must|will|may|should)\b',
            r'\b(?:liability|damages|penalty|fine)\b',
            r'\b(?:termination|cancellation|breach)\b',
            r'\b(?:renewal|extend|extension)\b',
            r'\b(?:payment|fee|cost|charge)\b',
            r'\b(?:warranty|guarantee|representation)\b',
            r'\b(?:intellectual property|IP|copyright|trademark)\b',
            r'\b(?:confidential|proprietary|trade secret)\b',
            r'\b(?:indemnity|indemnification|hold harmless)\b',
        ]
        
        found_terms = set()
        
        for pattern in legal_terms_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_terms.update(match.lower() for match in matches)
        
        return sorted(list(found_terms))
    
    def get_clause_summary(self, clause_content: str) -> str:
        """
        Generate a brief summary of a clause
        
        Args:
            clause_content: The text content of the clause
            
        Returns:
            Brief summary string
        """
        # Simple extractive summary - get first sentence and key points
        sentences = re.split(r'[.!?]+', clause_content)
        
        if not sentences:
            return "No content available"
        
        # Clean first sentence
        first_sentence = sentences[0].strip()
        
        # Limit length
        if len(first_sentence) > 150:
            first_sentence = first_sentence[:147] + "..."
        
        return first_sentence
    
    def identify_clause_type(self, clause_content: str) -> str:
        """
        Attempt to identify the type/category of a clause
        
        Args:
            clause_content: The text content of the clause
            
        Returns:
            Identified clause type
        """
        content_lower = clause_content.lower()
        
        # Define clause type patterns
        clause_types = {
            'Payment': r'(?:payment|fee|cost|billing|invoice|due|remit)',
            'Termination': r'(?:terminat|cancel|end|expir|dissolv)',
            'Liability': r'(?:liabil|damage|harm|injur|loss)',
            'Warranty': r'(?:warrant|guarante|represent|assur)',
            'Intellectual Property': r'(?:intellectual property|ip|copyright|trademark|patent)',
            'Confidentiality': r'(?:confidential|proprietary|secret|private|disclosure)',
            'Indemnification': r'(?:indemni|hold harmless|defend)',
            'Governing Law': r'(?:governing law|jurisdiction|court|legal|dispute)',
            'Amendment': r'(?:amend|modif|chang|alter|updat)',
            'Assignment': r'(?:assign|transfer|delegat)',
            'Force Majeure': r'(?:force majeure|act of god|unforeseeable)',
            'Renewal': r'(?:renew|extend|automatic|continue)',
        }
        
        for clause_type, pattern in clause_types.items():
            if re.search(pattern, content_lower):
                return clause_type
        
        return 'General'