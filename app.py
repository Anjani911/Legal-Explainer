"""
Legal Explainer - AI-Powered Contract Analysis Tool
"""

import streamlit as st
import os
import sys
from pathlib import Path
import logging
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"D:\tesseract-ocr-w64-setup-v5.3.0.20221214.exe"

# Add utils and models to path
current_dir = Path(__file__).parent
sys.path.append(str(current_dir / "utils"))
sys.path.append(str(current_dir / "models"))

# Import custom modules
from text_extractor import TextExtractor
from text_processor import TextProcessor
from risk_detector import RiskDetector
from embedding_system import EmbeddingSystem
from contract_ai import ContractAI
from pdf_exporter import PDFExporter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Legal Explainer",
    page_icon="⚖️", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    """Load custom CSS from external file"""
    css_file = current_dir / "assets" / "styles.css"
    if css_file.exists():
        with open(css_file, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# Initialize session state
def initialize_session_state():
    """Initialize session state variables"""
    if 'contract_text' not in st.session_state:
        st.session_state.contract_text = ""
    if 'clauses' not in st.session_state:
        st.session_state.clauses = []
    if 'contract_summary' not in st.session_state:
        st.session_state.contract_summary = ""
    if 'embeddings_ready' not in st.session_state:
        st.session_state.embeddings_ready = False
    if 'ai_model_loaded' not in st.session_state:
        st.session_state.ai_model_loaded = False
    if 'uploaded_filename' not in st.session_state:
        st.session_state.uploaded_filename = ""

initialize_session_state()

# Initialize components
@st.cache_resource
def get_text_extractor():
    return TextExtractor()

@st.cache_resource  
def get_text_processor():
    return TextProcessor()

@st.cache_resource
def get_risk_detector():
    return RiskDetector()

@st.cache_resource
def get_embedding_system():
    return EmbeddingSystem()

@st.cache_resource
def get_contract_ai():
    return ContractAI()

@st.cache_resource
def get_pdf_exporter():
    return PDFExporter()

# Get component instances
text_extractor = get_text_extractor()
text_processor = get_text_processor()
risk_detector = get_risk_detector()
embedding_system = get_embedding_system()
contract_ai = get_contract_ai()
pdf_exporter = get_pdf_exporter()

def main():
    """Main application function"""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>⚖️ Legal Explainer</h1>
        <p>AI-Powered Contract Analysis and Risk Detection</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for file upload and model management
    with st.sidebar:
        st.header("📁 Upload Contract")
        
        uploaded_file = st.file_uploader(
            "Choose a contract file",
            type=['pdf', 'png', 'jpg', 'jpeg'],
            help="Upload a PDF or image file containing the contract"
        )
        
        if uploaded_file is not None:
            st.success(f"File uploaded: {uploaded_file.name}")
            
            # Extract text button
            if st.button("🔍 Extract Text", type="primary"):
                with st.spinner("Extracting text from document..."):
                    text, success = text_extractor.extract_text(uploaded_file)
                    
                    if success:
                        st.session_state.contract_text = text_extractor.preprocess_text(text)
                        st.session_state.uploaded_filename = uploaded_file.name
                        st.success("Text extracted successfully!")
                        st.rerun()
                    else:
                        st.error(f"Failed to extract text: {text}")
        
        # AI Model Management
        st.header("🤖 AI Model")
        
        model_status = "Loaded" if st.session_state.ai_model_loaded else "Not Loaded"
        st.info(f"Status: {model_status}")
        
        if not st.session_state.ai_model_loaded:
            if st.button("Load AI Model", type="primary"):
                with st.spinner("Loading Falcon-7B model..."):
                    try:
                        success = contract_ai.load_model()
                        if success:
                            st.session_state.ai_model_loaded = True
                            st.success("AI model loaded successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to load AI model")
                    except Exception as e:
                        st.error(f"Error loading model: {e}")
        else:
            if st.button("Unload Model"):
                contract_ai.unload_model()
                st.session_state.ai_model_loaded = False
                st.success("AI model unloaded")
                st.rerun()
    
    # Main content area
    if not st.session_state.contract_text:
        st.markdown("""
        <div class="upload-section">
            <h3>📄 Get Started</h3>
            <p>Upload a contract in PDF or image format to begin analysis.</p>
            <ul>
                <li>Extract text using PyMuPDF and Tesseract OCR</li>
                <li>Get AI-powered plain-language summaries</li>
                <li>Identify risk clauses automatically</li>
                <li>Ask questions about your contract</li>
                <li>Export analysis as PDF</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Process contract if text is available
    if st.session_state.contract_text and not st.session_state.clauses:
        with st.spinner("Processing contract..."):
            # Split into clauses
            clauses = text_processor.split_into_clauses(st.session_state.contract_text)
            
            # Analyze each clause
            for clause in clauses:
                # Identify clause type
                clause['clause_type'] = text_processor.identify_clause_type(clause['content'])
                
                # Analyze risks
                clause['risk_analysis'] = risk_detector.analyze_clause_risk(clause['content'])
                
                # Generate summary
                clause['summary'] = text_processor.get_clause_summary(clause['content'])
            
            st.session_state.clauses = clauses
            
            # Create embeddings
            if embedding_system.create_embeddings(clauses):
                st.session_state.embeddings_ready = True
    
    # Tab interface
    tab1, tab2, tab3 = st.tabs(["📋 Summary", "⚠️ Clauses & Risk Flags", "❓ Ask Questions"])
    
    with tab1:
        display_summary_tab()
    
    with tab2:
        display_clauses_tab()
    
    with tab3:
        display_qa_tab()

def display_summary_tab():
    """Display the contract summary tab"""
    st.header("Contract Summary")
    
    if not st.session_state.ai_model_loaded:
        st.warning("⚠️ AI model not loaded. Please load the model in the sidebar to generate summaries.")
        return
    
    # Generate summary button
    if not st.session_state.contract_summary:
        if st.button("Generate AI Summary", type="primary"):
            with st.spinner("Generating contract summary..."):
                try:
                    summary = contract_ai.generate_summary(
                        st.session_state.contract_text,
                        st.session_state.clauses
                    )
                    st.session_state.contract_summary = summary
                    st.rerun()
                except Exception as e:
                    st.error(f"Error generating summary: {e}")
    
    # Display summary
    if st.session_state.contract_summary:
        st.markdown(f"""
        <div class="summary-card">
            <div class="summary-title">AI-Generated Summary</div>
            <div class="summary-content">{st.session_state.contract_summary}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Export options
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📄 Export Summary as PDF"):
                try:
                    pdf_bytes = pdf_exporter.create_quick_summary_pdf(
                        st.session_state.contract_summary,
                        st.session_state.uploaded_filename
                    )
                    
                    st.download_button(
                        label="Download Summary PDF",
                        data=pdf_bytes,
                        file_name=f"summary_{st.session_state.uploaded_filename}.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(f"Error creating PDF: {e}")
        
        with col2:
            if st.button("📊 Export Full Analysis PDF"):
                try:
                    # Get risk summary
                    all_risks = []
                    for clause in st.session_state.clauses:
                        risk_analysis = clause.get('risk_analysis', {})
                        if risk_analysis.get('has_risks', False):
                            all_risks.extend(risk_analysis.get('risks', []))
                    
                    risk_summary = risk_detector.get_risk_summary(all_risks)
                    
                    pdf_bytes = pdf_exporter.create_contract_summary_pdf(
                        st.session_state.contract_summary,
                        st.session_state.clauses,
                        risk_summary,
                        st.session_state.uploaded_filename
                    )
                    
                    st.download_button(
                        label="Download Full Analysis PDF",
                        data=pdf_bytes,
                        file_name=f"analysis_{st.session_state.uploaded_filename}.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(f"Error creating PDF: {e}")
    
    # Contract statistics
    if st.session_state.clauses:
        st.subheader("Contract Statistics")
        
        # Calculate statistics
        total_clauses = len(st.session_state.clauses)
        total_words = sum(clause.get('word_count', 0) for clause in st.session_state.clauses)
        
        # Risk statistics
        risk_counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0, 'none': 0}
        for clause in st.session_state.clauses:
            risk_level = clause.get('risk_analysis', {}).get('overall_risk_level', 'none')
            risk_counts[risk_level] += 1
        
        # Display statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Clauses", total_clauses)
        
        with col2:
            st.metric("Total Words", f"{total_words:,}")
        
        with col3:
            high_risk = risk_counts['critical'] + risk_counts['high']
            st.metric("High Risk Clauses", high_risk)
        
        with col4:
            safe_clauses = risk_counts['none'] + risk_counts['low']
            st.metric("Low Risk Clauses", safe_clauses)

def display_clauses_tab():
    """Display the clauses and risk analysis tab"""
    st.header("Clause Analysis & Risk Detection")
    
    if not st.session_state.clauses:
        st.info("No clauses available. Please upload and process a contract first.")
        return
    
    # Risk filter
    risk_filter = st.selectbox(
        "Filter by Risk Level",
        ["All", "Critical", "High", "Medium", "Low", "None"],
        index=0
    )
    
    # Filter clauses based on risk level
    filtered_clauses = st.session_state.clauses
    if risk_filter != "All":
        filtered_clauses = [
            clause for clause in st.session_state.clauses
            if clause.get('risk_analysis', {}).get('overall_risk_level', 'none').lower() == risk_filter.lower()
        ]
    
    st.write(f"Showing {len(filtered_clauses)} of {len(st.session_state.clauses)} clauses")
    
    # Display clauses
    for clause in filtered_clauses:
        risk_analysis = clause.get('risk_analysis', {})
        risk_level = risk_analysis.get('overall_risk_level', 'none')
        
        # Risk badge
        risk_class = f"risk-badge risk-badge-{risk_level}"
        
        st.markdown(f"""
        <div class="clause-card">
            <div class="clause-header">
                <h4 class="clause-title">{clause.get('header', 'Unknown Clause')}</h4>
                <div>
                    <span class="clause-type">{clause.get('clause_type', 'General')}</span>
                    <span class="{risk_class}">{risk_level.title()} Risk</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        # Clause content
        content = clause.get('content', '')
        if len(content) > 300:
            with st.expander("View Full Content"):
                st.write(content)
            st.write(content[:300] + "...")
        else:
            st.write(content)
        
        # AI explanation
        if st.session_state.ai_model_loaded:
            if f"explanation_{clause['id']}" not in st.session_state:
                if st.button(f"🤖 Get AI Explanation", key=f"explain_{clause['id']}"):
                    with st.spinner("Generating explanation..."):
                        try:
                            explanation = contract_ai.explain_clause(
                                clause['content'],
                                clause.get('clause_type', 'General')
                            )
                            st.session_state[f"explanation_{clause['id']}"] = explanation
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error generating explanation: {e}")
            else:
                explanation = st.session_state[f"explanation_{clause['id']}"]
                st.markdown(f"""
                <div class="clause-explanation">
                    <strong>AI Explanation:</strong> {explanation}
                </div>
                """, unsafe_allow_html=True)
        
        # Risk details
        if risk_analysis.get('has_risks', False):
            with st.expander(f"⚠️ Risk Details ({len(risk_analysis.get('risks', []))} risks found)"):
                for risk in risk_analysis.get('risks', []):
                    st.markdown(f"""
                    - **{risk['description']}** (Risk Level: {risk['risk_level'].title()})
                    - Found {risk['match_count']} occurrence(s)
                    """)
        
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("---")

def display_qa_tab():
    """Display the Q&A chatbot tab"""
    st.header("Contract Q&A Assistant")
    
    if not st.session_state.embeddings_ready:
        st.warning("⚠️ Embeddings not ready. Please wait for contract processing to complete.")
        return
    
    if not st.session_state.ai_model_loaded:
        st.warning("⚠️ AI model not loaded. Please load the model in the sidebar to ask questions.")
        return
    
    # Question input
    question = st.text_input(
        "Ask a question about the contract:",
        placeholder="e.g., What are the payment terms? How can this contract be terminated?",
        key="question_input"
    )
    
    if question and st.button("🔍 Get Answer", type="primary"):
        with st.spinner("Searching for relevant information and generating answer..."):
            try:
                # Get relevant context
                context, relevant_clauses = embedding_system.get_context_for_question(question, top_k=3)
                
                if not relevant_clauses:
                    st.warning("No relevant information found in the contract for your question.")
                    return
                
                # Generate answer
                answer = contract_ai.answer_question(question, relevant_clauses, context)
                
                # Display answer
                st.markdown(f"""
                <div class="answer-card">
                    <h4>💡 Answer</h4>
                    <div class="answer-content">{answer}</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Show cited clauses
                if relevant_clauses:
                    st.markdown("""
                    <div class="cited-clauses">
                        <h4>📄 Cited Clauses</h4>
                    """, unsafe_allow_html=True)
                    
                    for i, clause in enumerate(relevant_clauses, 1):
                        similarity = clause.get('similarity_score', 0)
                        st.markdown(f"""
                        <div class="cited-clause-item">
                            <strong>{clause.get('header', f'Clause {i}')} (Relevance: {similarity:.2f})</strong><br>
                            {clause.get('content', '')[:200]}{'...' if len(clause.get('content', '')) > 200 else ''}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("</div>", unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"Error processing question: {e}")
    
    # Sample questions
    st.subheader("💡 Sample Questions")
    sample_questions = [
        "What are the payment terms and deadlines?",
        "How can this contract be terminated?",
        "What are the penalties for breach of contract?",
        "Are there any automatic renewal clauses?",
        "What are my obligations under this contract?",
        "What liability do I have under this agreement?",
        "What happens if I want to cancel early?",
        "Are there any confidentiality requirements?"
    ]
    
    for i, sample_q in enumerate(sample_questions):
        if st.button(sample_q, key=f"sample_{i}"):
            st.session_state.question_input = sample_q
            st.rerun()

if __name__ == "__main__":
    main()