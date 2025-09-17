#!/usr/bin/env python3
"""
Create sample PDF files for testing the checkbox extractor.
"""

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import os

def create_sample_pdf(filename, content_items):
    """Create a PDF with the specified content items."""
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, height - 72, "Facility Inspection Report")
    
    y_position = height - 120
    c.setFont("Helvetica", 12)
    
    for item in content_items:
        checkbox = item['checkbox']
        text = item['text']
        
        # Draw checkbox symbol
        c.setFont("Helvetica", 14)
        c.drawString(72, y_position, checkbox)
        
        # Draw text
        c.setFont("Helvetica", 12)
        c.drawString(90, y_position, text)
        
        y_position -= 30
    
    c.save()

def main():
    """Create sample test PDFs."""
    test_dir = "test_pdfs"
    os.makedirs(test_dir, exist_ok=True)
    
    # Sample PDF 1 - All checked
    sample1_content = [
        {'checkbox': '☑', 'text': 'Location shown on site map'},
        {'checkbox': '✓', 'text': 'Gates secured properly'},
        {'checkbox': '☑', 'text': 'No vandalism evident'},
        {'checkbox': '□', 'text': 'Equipment needs maintenance'}
    ]
    
    # Sample PDF 2 - Mixed status
    sample2_content = [
        {'checkbox': '□', 'text': 'Location shown on site map'},
        {'checkbox': '☑', 'text': 'Gates secured'},
        {'checkbox': '✓', 'text': 'No vandalism evident on premises'},
        {'checkbox': '☑', 'text': 'Security camera operational'}
    ]
    
    # Sample PDF 3 - Different format
    sample3_content = [
        {'checkbox': '[X]', 'text': 'Location shown on site map - verified'},
        {'checkbox': '[ ]', 'text': 'Gates secured and locked'},
        {'checkbox': '[X]', 'text': 'No vandalism evident during inspection'},
        {'checkbox': '[X]', 'text': 'All safety protocols followed'}
    ]
    
    create_sample_pdf(os.path.join(test_dir, "facility_inspection_1.pdf"), sample1_content)
    create_sample_pdf(os.path.join(test_dir, "facility_inspection_2.pdf"), sample2_content)
    create_sample_pdf(os.path.join(test_dir, "facility_inspection_3.pdf"), sample3_content)
    
    print(f"Created 3 sample PDF files in {test_dir}/ directory")
    print("Files created:")
    for file in os.listdir(test_dir):
        if file.endswith('.pdf'):
            print(f"  - {file}")

if __name__ == "__main__":
    main()