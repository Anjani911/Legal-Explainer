# Legal Explainer - AI-Powered Contract Analysis

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)

A Streamlit application that uses AI to analyze legal contracts, detect risks, and provide plain-language explanations.

## 🚀 Live Demo

Try the app locally by following the installation instructions below.

## Features

- 📄 **Document Processing**: Upload PDF or image contracts
- 🔍 **Text Extraction**: PyMuPDF for PDFs, Tesseract OCR for images  
- 🤖 **AI Analysis**: Hugging Face Falcon-7B for summaries and Q&A
- ⚠️ **Risk Detection**: Automated identification of risky clauses
- 💬 **Smart Q&A**: Ask questions about your contract
- 📊 **PDF Export**: Generate analysis reports
- 🎨 **Custom Styling**: External CSS for easy customization

## Tech Stack

- **Frontend**: Streamlit
- **Text Extraction**: PyMuPDF, Tesseract OCR
- **AI Models**: Hugging Face Transformers (Falcon-7B)
- **Embeddings**: SentenceTransformers (MiniLM)
- **Vector Search**: FAISS
- **PDF Generation**: ReportLab
- **Risk Detection**: Custom regex patterns

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Anjani911/Legal-Explainer.git
   cd Legal-Explainer
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Tesseract OCR**:
   - **Windows**: Download from [GitHub releases](https://github.com/UB-Mannheim/tesseract/wiki) and add to PATH
   - **macOS**: `brew install tesseract`
   - **Linux**: `sudo apt-get install tesseract-ocr`

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

## Usage

### 1. Upload a Contract
- Drag and drop a PDF or image file
- Click "Extract Text" to process the document

### 2. Load AI Model  
- Click "Load AI Model" in the sidebar
- Wait for Falcon-7B to download and load (first time only)

### 3. Analyze Contract
The app automatically:
- Splits text into clauses
- Detects risk levels
- Creates embeddings for Q&A

### 4. Explore Results
- **Summary Tab**: AI-generated plain-language summary
- **Clauses Tab**: Detailed clause analysis with risk flags
- **Q&A Tab**: Ask questions about the contract

### 5. Export Analysis
- Download summary as PDF
- Export full analysis report

## Risk Detection Categories

The app identifies these risk types:

- **Critical**: Unlimited liability, broad indemnification
- **High**: Financial penalties, IP assignment, termination restrictions  
- **Medium**: Auto-renewal, confidentiality, jurisdiction issues
- **Low**: Minor unfavorable terms

## File Structure

```
Legal explainer/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── assets/
│   └── styles.css           # Custom CSS styling
├── utils/
│   ├── text_extractor.py    # PDF/image text extraction
│   ├── text_processor.py    # Clause identification
│   ├── risk_detector.py     # Risk pattern matching
│   ├── embedding_system.py  # Vector embeddings & search
│   └── pdf_exporter.py      # PDF report generation
└── models/
    └── contract_ai.py       # Falcon-7B integration
```

## System Requirements

- **RAM**: 8GB minimum, 16GB recommended (for Falcon-7B)
- **Storage**: 15GB free space (for model downloads)
- **GPU**: Optional but recommended for faster inference
- **Python**: 3.8 or higher

## Memory Optimization

The app uses several techniques to run on free-tier resources:

- 4-bit quantization for model compression
- Session state management 
- Cached model loading
- Text chunking for long documents
- FAISS for efficient vector search

## Troubleshooting

### Common Issues

1. **Tesseract not found**:
   - Ensure Tesseract is installed and in PATH
   - Windows users: Add installation directory to system PATH

2. **Out of memory errors**:
   - Close other applications
   - Use smaller documents
   - Restart the app to clear memory

3. **Model loading fails**:
   - Check internet connection
   - Ensure sufficient disk space
   - Try restarting the application

4. **Slow performance**:
   - First model load takes time (downloading)
   - Subsequent loads are faster (cached)
   - Consider using GPU if available

### Dependencies Not Installing

If you encounter issues with specific packages:

```bash
# Install PyTorch first (for your system)
pip install torch torchvision torchaudio

# Install transformers
pip install transformers

# Install other packages individually
pip install streamlit PyMuPDF pytesseract sentence-transformers faiss-cpu reportlab
```

## Customization

### Styling
- Edit `assets/styles.css` to customize the appearance
- Modify CSS classes for different themes
- Add new color schemes or layouts

### Risk Patterns
- Edit `utils/risk_detector.py` to add new risk patterns
- Modify risk categories and severity levels
- Customize regex patterns for specific contract types

### AI Model
- Change model in `models/contract_ai.py`
- Try different Hugging Face models
- Adjust generation parameters for different output styles

## Limitations

- **Accuracy**: AI analysis is for guidance only, not legal advice
- **Model Size**: Falcon-7B requires significant resources
- **Processing Time**: Large documents may take several minutes
- **Language**: Currently optimized for English contracts

## Legal Disclaimer

This tool is for informational purposes only and does not constitute legal advice. Always consult with qualified legal professionals for important contractual matters.

## Contributing

Feel free to:
- Report bugs or issues on [GitHub Issues](https://github.com/Anjani911/Legal-Explainer/issues)
- Suggest new features
- Improve documentation
- Add new risk detection patterns
- Optimize performance

## License

This project is open source under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Hugging Face](https://huggingface.co/) for the Falcon-7B model
- [Streamlit](https://streamlit.io/) for the web framework
- [PyMuPDF](https://pymupdf.readthedocs.io/) for PDF processing
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) for image text extraction