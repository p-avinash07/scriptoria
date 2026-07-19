import io
from flask import send_file
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from docx import Document
from docx.shared import Pt, Inches

from html import escape

class ExportService:
    @staticmethod
    def generate_pdf(content, filename="screenplay.pdf"):
        """
        Generates a PDF using ReportLab with proper text wrapping.
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=inch,
            leftMargin=1.5*inch,
            topMargin=inch,
            bottomMargin=inch
        )
        
        styles = getSampleStyleSheet()
        # Custom style for screenplay text (Courier)
        screenplay_style = ParagraphStyle(
            'Screenplay',
            fontName='Courier',
            fontSize=12,
            leading=14, # Line spacing
            spaceAfter=12 # Paragraph spacing
        )
        
        flowables = []
        paragraphs = content.split('\n')
        
        for para_text in paragraphs:
            # Handle empty lines as spacers
            if not para_text.strip():
                flowables.append(Spacer(1, 12))
                continue
                
            # Replace newlines with <br/> for ReportLab if needed within a paragraph
            # But we split by newline, so likely each is a paragraph
            # Escape HTML characters to prevent ReportLab XML parsing errors
            safe_text = escape(para_text).replace('\n', '<br/>')
            p = Paragraph(safe_text, screenplay_style)
            flowables.append(p)
            
        doc.build(flowables)
        buffer.seek(0)
        return buffer

    @staticmethod
    def generate_docx(content, filename="screenplay.docx"):
        """
        Generates a DOCX file using python-docx.
        """
        doc = Document()
        
        # Set default font to Courier New
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Courier New'
        font.size = Pt(12)
        
        # Split by paragraphs to maintain some structure
        paragraphs = content.split('\n')
        
        for para_text in paragraphs:
            p = doc.add_paragraph(para_text)
            paragraph_format = p.paragraph_format
            paragraph_format.space_after = Pt(0) # Screenplay usually controls spacing manually
            
            # Basic formatting logic could go here to center characters/dialogue 
            # if we parsed the structure. For now, we preserve text layout.
            
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer

    @staticmethod
    def generate_text(content, filename="screenplay.txt"):
        """
        Generates a plain text file.
        """
        buffer = io.BytesIO()
        buffer.write(content.encode('utf-8'))
        buffer.seek(0)
        return buffer
