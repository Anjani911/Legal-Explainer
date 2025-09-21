"""
Configuration file for Legal Explainer application
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Model configurations
DEFAULT_LLM_MODEL = "tiiuae/falcon-7b-instruct"
DEFAULT_EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Text processing settings
MAX_CLAUSE_LENGTH = 1000  # Maximum characters per clause for processing
MIN_CLAUSE_WORDS = 10     # Minimum words to consider as a clause
MAX_CONTEXT_LENGTH = 2048 # Maximum context length for AI models

# Risk detection settings
RISK_THRESHOLD_SCORES = {
    'critical': 10,
    'high': 6,
    'medium': 3,
    'low': 1
}

# PDF export settings
PDF_MAX_CLAUSES_PER_PAGE = 3
PDF_PAGE_SIZE = "A4"

# Cache directories
CACHE_DIR = BASE_DIR / "cache"
MODELS_CACHE_DIR = CACHE_DIR / "models"
EMBEDDINGS_CACHE_DIR = CACHE_DIR / "embeddings"

# Create cache directories if they don't exist
CACHE_DIR.mkdir(exist_ok=True)
MODELS_CACHE_DIR.mkdir(exist_ok=True)
EMBEDDINGS_CACHE_DIR.mkdir(exist_ok=True)

# Logging configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Streamlit configuration
STREAMLIT_CONFIG = {
    "page_title": "Legal Explainer",
    "page_icon": "⚖️",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# File upload settings
ALLOWED_FILE_TYPES = {
    'pdf': ['application/pdf'],
    'images': ['image/png', 'image/jpeg', 'image/jpg']
}

MAX_FILE_SIZE_MB = 50  # Maximum file size in MB