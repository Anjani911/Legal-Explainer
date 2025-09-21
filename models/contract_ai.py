"""
AI model integration for contract analysis using Hugging Face Falcon-7B
"""

import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    pipeline,
    BitsAndBytesConfig
)
import streamlit as st
from typing import List, Dict, Optional
import logging
import gc

logger = logging.getLogger(__name__)

class ContractAI:
    """Handles AI-powered contract analysis and Q&A using Hugging Face Falcon-7B"""
    
    def __init__(self, model_name: str = "tiiuae/falcon-7b-instruct"):
        """
        Initialize the AI model
        
        Args:
            model_name: Name of the Hugging Face model to use
        """
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.pipeline = None
        self.max_length = 2048  # Maximum token length for generation
        
        # Try to use quantization for memory efficiency
        self.use_quantization = True
        
    def load_model(self) -> bool:
        """
        Load the Falcon model with memory optimizations
        
        Returns:
            True if successful, False otherwise
        """
        try:
            with st.spinner("Loading Falcon-7B model (this may take a few minutes)..."):
                
                # Try different loading strategies
                success = False
                
                # Strategy 1: Try with quantization
                if self.use_quantization:
                    try:
                        quantization_config = BitsAndBytesConfig(
                            load_in_4bit=True,
                            bnb_4bit_compute_dtype=torch.float16,
                            bnb_4bit_use_double_quant=True,
                            bnb_4bit_quant_type="nf4"
                        )
                        success = self._load_with_config(quantization_config)
                    except Exception as e:
                        logger.warning(f"Quantization failed: {e}")
                        self.use_quantization = False
                
                # Strategy 2: Try without quantization but with device_map
                if not success:
                    try:
                        success = self._load_with_config(None, use_device_map=True)
                    except Exception as e:
                        logger.warning(f"Device mapping failed: {e}")
                
                # Strategy 3: Simple CPU loading
                if not success:
                    try:
                        success = self._load_with_config(None, use_device_map=False)
                    except Exception as e:
                        logger.error(f"All loading strategies failed: {e}")
                
                if success:
                    logger.info(f"Successfully loaded {self.model_name}")
                    return True
                else:
                    st.error("Failed to load AI model. Please check your system resources.")
                    return False
                
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            st.error(f"Error loading model: {e}")
            return False
    
    def _load_with_config(self, quantization_config=None, use_device_map=True) -> bool:
        """
        Helper method to load model with specific configuration
        
        Args:
            quantization_config: BitsAndBytesConfig or None
            use_device_map: Whether to use device mapping
            
        Returns:
            True if successful, False otherwise
        """
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            trust_remote_code=True
        )
        
        # Add padding token if not present
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model with specified configuration
        load_kwargs = {
            "trust_remote_code": True,
            "low_cpu_mem_usage": True
        }
        
        if quantization_config is not None:
            load_kwargs["quantization_config"] = quantization_config
        else:
            load_kwargs["torch_dtype"] = torch.float16
        
        if use_device_map:
            load_kwargs["device_map"] = "auto"
        
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            **load_kwargs
        )
        
        # Create pipeline
        pipeline_kwargs = {
            "task": "text-generation",
            "model": self.model,
            "tokenizer": self.tokenizer,
            "return_full_text": False,
            "do_sample": True,
            "temperature": 0.1,
            "top_p": 0.95,
            "max_new_tokens": 512
        }
        
        if not quantization_config:
            pipeline_kwargs["torch_dtype"] = torch.float16
        
        if use_device_map:
            pipeline_kwargs["device_map"] = "auto"
        
        self.pipeline = pipeline(**pipeline_kwargs)
        
        return True
    
    def generate_summary(self, contract_text: str, clauses: List[Dict[str, any]]) -> str:
        """
        Generate a plain-language summary of the contract
        
        Args:
            contract_text: Full contract text
            clauses: List of identified clauses
            
        Returns:
            Generated summary
        """
        try:
            if self.pipeline is None:
                return "AI model not loaded. Please load the model first."
            
            # Prepare summary prompt
            clause_info = []
            for clause in clauses[:10]:  # Limit to first 10 clauses to avoid token limits
                clause_type = clause.get('clause_type', 'General')
                content_preview = clause.get('content', '')[:200] + "..." if len(clause.get('content', '')) > 200 else clause.get('content', '')
                clause_info.append(f"- {clause_type}: {content_preview}")
            
            prompt = f"""Please provide a clear, plain-language summary of this contract. Focus on the key terms, obligations, and important details that a non-lawyer would need to understand.

Contract clauses:
{chr(10).join(clause_info)}

Summary:"""
            
            # Generate summary
            with st.spinner("Generating contract summary..."):
                result = self.pipeline(
                    prompt,
                    max_new_tokens=400,
                    temperature=0.1,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            summary = result[0]['generated_text'].strip()
            
            # Clean up the summary
            summary = self._clean_generated_text(summary)
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return f"Error generating summary: {e}"
    
    def answer_question(self, question: str, context_clauses: List[Dict[str, any]], context_text: str = "") -> str:
        """
        Answer a question about the contract using relevant context
        
        Args:
            question: User's question
            context_clauses: Relevant clauses from similarity search
            context_text: Additional context text
            
        Returns:
            Generated answer
        """
        try:
            if self.pipeline is None:
                return "AI model not loaded. Please load the model first."
            
            # Prepare context from clauses
            if context_clauses:
                context_parts = []
                for clause in context_clauses[:3]:  # Limit context to avoid token limits
                    header = clause.get('header', 'Clause')
                    content = clause.get('content', '')[:300] + "..." if len(clause.get('content', '')) > 300 else clause.get('content', '')
                    context_parts.append(f"{header}: {content}")
                
                context = "\n\n".join(context_parts)
            else:
                context = context_text[:1000] if context_text else "No specific context available."
            
            # Create Q&A prompt
            prompt = f"""Based on the following contract information, please answer the question clearly and accurately. If the information is not sufficient to answer the question, please say so.

Contract Information:
{context}

Question: {question}

Answer:"""
            
            # Generate answer
            with st.spinner("Generating answer..."):
                result = self.pipeline(
                    prompt,
                    max_new_tokens=300,
                    temperature=0.1,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            answer = result[0]['generated_text'].strip()
            
            # Clean up the answer
            answer = self._clean_generated_text(answer)
            
            return answer
            
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return f"Error answering question: {e}"
    
    def explain_clause(self, clause_content: str, clause_type: str = "General") -> str:
        """
        Generate a plain-language explanation of a specific clause
        
        Args:
            clause_content: The text content of the clause
            clause_type: The type/category of the clause
            
        Returns:
            Plain-language explanation
        """
        try:
            if self.pipeline is None:
                return "AI model not loaded. Please load the model first."
            
            # Limit clause content to avoid token limits
            if len(clause_content) > 500:
                clause_content = clause_content[:497] + "..."
            
            prompt = f"""Please explain this {clause_type.lower()} clause in simple, plain language that anyone can understand. Focus on what it means practically and what obligations or rights it creates.

Clause: {clause_content}

Plain-language explanation:"""
            
            # Generate explanation
            result = self.pipeline(
                prompt,
                max_new_tokens=250,
                temperature=0.1,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            explanation = result[0]['generated_text'].strip()
            
            # Clean up the explanation
            explanation = self._clean_generated_text(explanation)
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error explaining clause: {e}")
            return f"Error explaining clause: {e}"
    
    def _clean_generated_text(self, text: str) -> str:
        """
        Clean up generated text by removing artifacts and formatting
        
        Args:
            text: Raw generated text
            
        Returns:
            Cleaned text
        """
        # Remove common artifacts
        text = text.strip()
        
        # Remove repetitive patterns
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('Note:') and not line.startswith('Disclaimer:'):
                cleaned_lines.append(line)
        
        # Join and clean up spacing
        cleaned_text = ' '.join(cleaned_lines)
        cleaned_text = ' '.join(cleaned_text.split())  # Normalize whitespace
        
        return cleaned_text
    
    def unload_model(self):
        """
        Unload the model to free up memory
        """
        try:
            if hasattr(self, 'pipeline') and self.pipeline is not None:
                del self.pipeline
                self.pipeline = None
            
            if hasattr(self, 'model') and self.model is not None:
                del self.model
                self.model = None
            
            if hasattr(self, 'tokenizer') and self.tokenizer is not None:
                del self.tokenizer
                self.tokenizer = None
            
            # Force garbage collection
            gc.collect()
            
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            logger.info("Model unloaded successfully")
            
        except Exception as e:
            logger.error(f"Error unloading model: {e}")
    
    def is_model_loaded(self) -> bool:
        """
        Check if the model is currently loaded
        
        Returns:
            True if model is loaded, False otherwise
        """
        return self.pipeline is not None
    
    def get_model_info(self) -> Dict[str, any]:
        """
        Get information about the current model
        
        Returns:
            Dictionary with model information
        """
        return {
            'model_name': self.model_name,
            'is_loaded': self.is_model_loaded(),
            'max_length': self.max_length,
            'use_quantization': self.use_quantization,
            'device': str(next(self.model.parameters()).device) if self.model else None
        }