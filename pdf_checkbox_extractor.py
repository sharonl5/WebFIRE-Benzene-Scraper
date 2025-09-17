#!/usr/bin/env python3
"""
PDF Checkbox Extractor

This script processes PDF files in a folder to find checkbox status for specific target phrases.
It extracts text content and attempts to identify checkbox symbols (☑, ☒, ✓, ✗, etc.) 
that appear before the target phrases.

Target phrases:
- "location shown on site map"
- "gates secured"  
- "no vandalism evident"

Results are written to a CSV file with columns:
- filename: PDF file name
- phrase: target phrase found
- checkbox_status: checked/unchecked/not_found
- context: surrounding text for verification
"""

import os
import sys
import csv
import re
from pathlib import Path
import fitz  # PyMuPDF
import pandas as pd
from typing import List, Dict, Tuple, Optional

# Target phrases to search for
TARGET_PHRASES = [
    "location shown on site map",
    "gates secured",
    "no vandalism evident",
    # Add more phrases as needed
]

# Common checkbox symbols and patterns
CHECKBOX_PATTERNS = {
    'checked': ['☑', '✓', '✔', '☒', '[X]', '[x]', '(X)', '(x)', '■', 'I', '\u2713', '\u2611'],
    'unchecked': ['☐', '□', '[ ]', '( )', '○', '◯', '\u2610', '\x13'],
    'mixed': ['☒', '✗', '✘']  # These could indicate checked but with negation
}

def find_checkbox_status_in_text(text: str, phrase: str, context_window: int = 200) -> Tuple[str, str]:
    """
    Find checkbox status for a phrase in the given text.
    
    Args:
        text: Text content to search in
        phrase: Target phrase to find
        context_window: Number of characters before phrase to look for checkbox
        
    Returns:
        Tuple of (status, context) where status is 'checked', 'unchecked', or 'not_found'
        and context is the surrounding text
    """
    # Find all occurrences of the phrase (case insensitive)
    phrase_pattern = re.compile(re.escape(phrase), re.IGNORECASE)
    matches = list(phrase_pattern.finditer(text))
    
    if not matches:
        return 'not_found', f"Phrase '{phrase}' not found in document"
    
    # For each match, look backwards for checkbox symbols
    for match in matches:
        start_pos = max(0, match.start() - context_window)
        end_pos = min(len(text), match.end() + 50)  # Small buffer after phrase
        context = text[start_pos:end_pos]
        
        # Look for checkbox patterns in the context before the phrase
        # Focus on the immediate line/area before the phrase
        before_phrase = text[start_pos:match.start()]
        
        # Look for patterns that suggest a line starts with a checkbox symbol
        lines_before = before_phrase.split('\n')
        if lines_before:
            # Check the last few lines before the phrase
            recent_lines = lines_before[-3:]  # Look at last 3 lines
            for line in recent_lines:
                line = line.strip()
                # Check if line starts with or contains checkbox symbols
                for symbol in CHECKBOX_PATTERNS['checked']:
                    if line.startswith(symbol) or (symbol in line and len(symbol) > 1):  # For patterns like [X]
                        return 'checked', context.strip()
                        
                for symbol in CHECKBOX_PATTERNS['unchecked']:
                    if line.startswith(symbol) or (symbol in line and len(symbol) > 1):  # For patterns like [ ]
                        return 'unchecked', context.strip()
        
        # Fallback: check for any checkbox symbols in the before_phrase text
        for symbol in CHECKBOX_PATTERNS['checked']:
            if symbol in before_phrase:
                return 'checked', context.strip()
                
        for symbol in CHECKBOX_PATTERNS['unchecked']:
            if symbol in before_phrase:
                return 'unchecked', context.strip()
    
    # If phrase found but no checkbox detected
    return 'no_checkbox_found', matches[0].group() + " (context: " + text[max(0, matches[0].start()-50):matches[0].end()+50] + ")"

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text content from a PDF file.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Extracted text content as string
    """
    try:
        doc = fitz.open(pdf_path)
        text = ""
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            text += page.get_text()
            
        doc.close()
        return text
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {str(e)}")
        return ""

def process_pdf_folder(folder_path: str, target_phrases: List[str] = None) -> List[Dict]:
    """
    Process all PDF files in a folder to extract checkbox status for target phrases.
    
    Args:
        folder_path: Path to folder containing PDF files
        target_phrases: List of phrases to search for (uses default if None)
        
    Returns:
        List of dictionaries containing results
    """
    if target_phrases is None:
        target_phrases = TARGET_PHRASES
        
    results = []
    pdf_files = list(Path(folder_path).glob("*.pdf"))
    
    if not pdf_files:
        print(f"No PDF files found in {folder_path}")
        return results
        
    print(f"Processing {len(pdf_files)} PDF files...")
    
    for pdf_file in pdf_files:
        print(f"Processing: {pdf_file.name}")
        
        # Extract text from PDF
        text_content = extract_text_from_pdf(str(pdf_file))
        
        if not text_content:
            # Add entry for failed PDF processing
            for phrase in target_phrases:
                results.append({
                    'filename': pdf_file.name,
                    'phrase': phrase,
                    'checkbox_status': 'pdf_error',
                    'context': 'Could not extract text from PDF'
                })
            continue
            
        # Search for each target phrase
        for phrase in target_phrases:
            status, context = find_checkbox_status_in_text(text_content, phrase)
            
            results.append({
                'filename': pdf_file.name,
                'phrase': phrase,
                'checkbox_status': status,
                'context': context[:500] + "..." if len(context) > 500 else context
            })
    
    return results

def save_results_to_csv(results: List[Dict], output_path: str = "checkbox_extraction_results.csv"):
    """
    Save results to a CSV file.
    
    Args:
        results: List of result dictionaries
        output_path: Path where to save the CSV file
    """
    if not results:
        print("No results to save.")
        return
        
    df = pd.DataFrame(results)
    df.to_csv(output_path, index=False)
    print(f"Results saved to: {output_path}")
    
    # Print summary
    print("\nSummary:")
    print(f"Total entries: {len(results)}")
    status_counts = df['checkbox_status'].value_counts()
    for status, count in status_counts.items():
        print(f"  {status}: {count}")

def main():
    """
    Main function to run the PDF checkbox extractor.
    """
    if len(sys.argv) < 2:
        print("Usage: python pdf_checkbox_extractor.py <pdf_folder_path> [output_csv_path]")
        print("Example: python pdf_checkbox_extractor.py ./pdf_files/ results.csv")
        return
        
    pdf_folder = sys.argv[1]
    output_csv = sys.argv[2] if len(sys.argv) > 2 else "checkbox_extraction_results.csv"
    
    if not os.path.exists(pdf_folder):
        print(f"Error: Folder '{pdf_folder}' does not exist.")
        return
        
    print(f"Scanning PDF files in: {pdf_folder}")
    print(f"Target phrases: {TARGET_PHRASES}")
    print(f"Output will be saved to: {output_csv}")
    print("-" * 50)
    
    # Process PDFs
    results = process_pdf_folder(pdf_folder, TARGET_PHRASES)
    
    # Save results
    if results:
        save_results_to_csv(results, output_csv)
    else:
        print("No results found.")

if __name__ == "__main__":
    main()