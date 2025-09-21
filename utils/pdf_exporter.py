"""
PDF export utilities for contract summaries and analysis
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image as RLImage
)
from reportlab.lib.colors import black, red, orange, blue, green, gray
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from datetime import datetime
import io
from typing import List, Dict, Optional
import streamlit as st
import logging
import io
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def export_summary_pdf(text, filename="summary.pdf"):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
    story = [Paragraph("Contract Summary", styles["Heading1"]), Spacer(1, 12)]
    story.append(Paragraph(text, styles["Normal"]))
    doc.build(story)
    buffer.seek(0)
    return buffer

logger = logging.getLogger(__name__)

class PDFExporter:
    """Handles PDF export of contract analysis and summaries"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()
        
    def _create_custom_styles(self):
        """Create custom paragraph styles for the PDF"""
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.darkblue,
            alignment=TA_CENTER
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=colors.darkblue
        ))
        
        # Subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubheading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=8,
            spaceBefore=12,
            textColor=colors.darkslategray
        ))
        
        # Risk styles
        self.styles.add(ParagraphStyle(
            name='RiskCritical',
            parent=self.styles['Normal'],
            fontSize=10,
            leftIndent=20,
            backgroundColor=colors.mistyrose,
            borderColor=colors.red,
            borderWidth=1,
            borderPadding=8
        ))
        
        self.styles.add(ParagraphStyle(
            name='RiskHigh',
            parent=self.styles['Normal'],
            fontSize=10,
            leftIndent=20,
            backgroundColor=colors.lightyellow,
            borderColor=colors.orange,
            borderWidth=1,
            borderPadding=8
        ))
        
        self.styles.add(ParagraphStyle(
            name='RiskMedium',
            parent=self.styles['Normal'],
            fontSize=10,
            leftIndent=20,
            backgroundColor=colors.lavender,
            borderColor=colors.purple,
            borderWidth=1,
            borderPadding=8
        ))
        
        # Summary style
        self.styles.add(ParagraphStyle(
            name='Summary',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceBefore=10,
            spaceAfter=10,
            leftIndent=10,
            rightIndent=10
        ))
        
        # Clause content style
        self.styles.add(ParagraphStyle(
            name='ClauseContent',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_JUSTIFY,
            spaceBefore=8,
            spaceAfter=8,
            leftIndent=15,
            rightIndent=15
        ))
        
    def create_contract_summary_pdf(
        self, 
        contract_summary: str,
        clauses: List[Dict[str, any]],
        risk_summary: Dict[str, any],
        contract_filename: str = "contract"
    ) -> bytes:
        """
        Create a comprehensive PDF report of the contract analysis
        
        Args:
            contract_summary: AI-generated summary of the contract
            clauses: List of analyzed clauses
            risk_summary: Summary of detected risks
            contract_filename: Original contract filename
            
        Returns:
            PDF file as bytes
        """
        try:
            # Create PDF buffer
            buffer = io.BytesIO()
            
            # Create document
            doc = SimpleDocTemplate(
                buffer,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Build story (content)
            story = []
            
            # Title page
            story.extend(self._create_title_page(contract_filename))
            
            # Executive summary
            story.extend(self._create_executive_summary(contract_summary, risk_summary))
            
            # Risk analysis section
            story.extend(self._create_risk_analysis_section(risk_summary, clauses))
            
            # Detailed clause analysis
            story.extend(self._create_clause_analysis_section(clauses))
            
            # Build PDF
            doc.build(story)
            
            # Get PDF bytes
            pdf_bytes = buffer.getvalue()
            buffer.close()
            
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"Error creating PDF: {e}")
            raise
    
    def _create_title_page(self, contract_filename: str) -> List:
        """Create the title page content"""
        story = []
        
        # Main title
        story.append(Paragraph("Legal Contract Analysis Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 30))
        
        # Contract info
        story.append(Paragraph(f"<b>Contract:</b> {contract_filename}", self.styles['Normal']))
        story.append(Spacer(1, 12))
        
        story.append(Paragraph(f"<b>Analysis Date:</b> {datetime.now().strftime('%B %d, %Y')}", self.styles['Normal']))
        story.append(Spacer(1, 12))
        
        story.append(Paragraph("<b>Generated by:</b> Legal Explainer AI", self.styles['Normal']))
        story.append(Spacer(1, 40))
        
        # Disclaimer
        disclaimer = """
        <b>DISCLAIMER:</b> This analysis is generated by AI and is for informational purposes only. 
        It should not be considered as legal advice. Please consult with a qualified attorney for 
        legal matters and before making any decisions based on this analysis.
        """
        story.append(Paragraph(disclaimer, self.styles['Normal']))
        
        story.append(PageBreak())
        
        return story
    
    def _create_executive_summary(self, summary: str, risk_summary: Dict[str, any]) -> List:
        """Create executive summary section"""
        story = []
        
        story.append(Paragraph("Executive Summary", self.styles['CustomHeading']))
        story.append(Spacer(1, 12))
        
        # Contract summary
        story.append(Paragraph("Contract Overview", self.styles['CustomSubheading']))
        story.append(Paragraph(summary, self.styles['Summary']))
        story.append(Spacer(1, 20))
        
        # Risk overview
        story.append(Paragraph("Risk Assessment Overview", self.styles['CustomSubheading']))
        
        if risk_summary.get('total_risks', 0) > 0:
            risk_text = f"""
            This contract contains <b>{risk_summary['total_risks']}</b> identified risk areas requiring attention. 
            The highest risk level detected is <b>{risk_summary['highest_risk_level'].upper()}</b>.
            """
            
            # Risk distribution
            distribution = risk_summary.get('risk_distribution', {})
            if any(distribution.values()):
                risk_breakdown = []
                for level, count in distribution.items():
                    if count > 0:
                        risk_breakdown.append(f"{count} {level.title()} risk(s)")
                
                risk_text += f"<br/><br/>Risk breakdown: {', '.join(risk_breakdown)}"
            
        else:
            risk_text = "No significant risks were identified in this contract."
        
        story.append(Paragraph(risk_text, self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        return story
    
    def _create_risk_analysis_section(self, risk_summary: Dict[str, any], clauses: List[Dict[str, any]]) -> List:
        """Create detailed risk analysis section"""
        story = []
        
        story.append(Paragraph("Detailed Risk Analysis", self.styles['CustomHeading']))
        story.append(Spacer(1, 12))
        
        if risk_summary.get('total_risks', 0) == 0:
            story.append(Paragraph("No significant risks were identified in this contract.", self.styles['Normal']))
            return story
        
        # Group clauses by risk level
        risk_clauses = {'critical': [], 'high': [], 'medium': [], 'low': []}
        
        for clause in clauses:
            risk_analysis = clause.get('risk_analysis', {})
            risk_level = risk_analysis.get('overall_risk_level', 'none')
            if risk_level != 'none' and risk_analysis.get('has_risks', False):
                risk_clauses[risk_level].append(clause)
        
        # Display risks by level
        risk_colors = {
            'critical': 'RiskCritical',
            'high': 'RiskHigh', 
            'medium': 'RiskMedium',
            'low': 'Normal'
        }
        
        for risk_level in ['critical', 'high', 'medium', 'low']:
            clauses_with_risk = risk_clauses[risk_level]
            if not clauses_with_risk:
                continue
                
            story.append(Paragraph(f"{risk_level.title()} Risk Areas", self.styles['CustomSubheading']))
            
            for clause in clauses_with_risk:
                risk_analysis = clause.get('risk_analysis', {})
                
                # Clause header
                clause_title = f"<b>{clause.get('header', 'Unknown Clause')}</b> (Risk Score: {risk_analysis.get('risk_score', 0)})"
                story.append(Paragraph(clause_title, self.styles['Normal']))
                
                # Risk details
                for risk in risk_analysis.get('risks', []):
                    risk_desc = f"• <b>{risk['description']}</b> ({risk['match_count']} occurrence(s))"
                    style = risk_colors.get(risk['risk_level'], 'Normal')
                    story.append(Paragraph(risk_desc, self.styles[style]))
                
                story.append(Spacer(1, 10))
        
        return story
    
    def _create_clause_analysis_section(self, clauses: List[Dict[str, any]]) -> List:
        """Create detailed clause-by-clause analysis"""
        story = []
        
        story.append(PageBreak())
        story.append(Paragraph("Clause-by-Clause Analysis", self.styles['CustomHeading']))
        story.append(Spacer(1, 12))
        
        for i, clause in enumerate(clauses):
            # Clause header
            header = clause.get('header', f'Clause {i+1}')
            clause_type = clause.get('clause_type', 'General')
            
            story.append(Paragraph(f"<b>{header}</b> ({clause_type})", self.styles['CustomSubheading']))
            
            # Clause content (truncated if too long)
            content = clause.get('content', '')
            if len(content) > 500:
                content = content[:497] + "..."
            
            story.append(Paragraph(f"<b>Content:</b> {content}", self.styles['ClauseContent']))
            
            # AI explanation if available
            explanation = clause.get('explanation', '')
            if explanation:
                story.append(Paragraph(f"<b>Plain-Language Explanation:</b> {explanation}", self.styles['Normal']))
            
            # Risk information
            risk_analysis = clause.get('risk_analysis', {})
            if risk_analysis.get('has_risks', False):
                risk_level = risk_analysis.get('overall_risk_level', 'none')
                story.append(Paragraph(f"<b>Risk Level:</b> {risk_level.title()}", self.styles['Normal']))
            
            story.append(Spacer(1, 15))
            
            # Page break every 3 clauses to avoid cramping
            if (i + 1) % 3 == 0 and i < len(clauses) - 1:
                story.append(PageBreak())
        
        return story
    
    def create_quick_summary_pdf(self, contract_summary: str, filename: str = "contract") -> bytes:
        """
        Create a quick summary PDF with just the AI-generated summary
        
        Args:
            contract_summary: AI-generated summary
            filename: Contract filename
            
        Returns:
            PDF file as bytes
        """
        try:
            buffer = io.BytesIO()
            
            doc = SimpleDocTemplate(
                buffer,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )
            
            story = []
            
            # Title
            story.append(Paragraph(f"Contract Summary: {filename}", self.styles['CustomTitle']))
            story.append(Spacer(1, 30))
            
            # Date
            story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}", self.styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Summary
            story.append(Paragraph("Summary", self.styles['CustomHeading']))
            story.append(Paragraph(contract_summary, self.styles['Summary']))
            
            doc.build(story)
            
            pdf_bytes = buffer.getvalue()
            buffer.close()
            
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"Error creating quick summary PDF: {e}")
            raise