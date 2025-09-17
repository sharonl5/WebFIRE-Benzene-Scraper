# PDF Checkbox Extractor

This tool extracts checkbox status for specific target phrases from PDF files and saves the results to a CSV file.

## Features

- Processes all PDF files in a specified folder
- Searches for configurable target phrases
- Identifies checkbox status (checked/unchecked/not found) for each phrase
- Handles various checkbox symbols including Unicode symbols (☑, ✓, □) and text patterns ([X], [ ])
- Exports results to CSV format with context information

## Target Phrases (Default)

- "location shown on site map"
- "gates secured"
- "no vandalism evident"

## Installation

1. Install required dependencies:
```bash
pip install PyMuPDF pandas
```

## Usage

### Command Line
```bash
python pdf_checkbox_extractor.py <pdf_folder_path> [output_csv_path]
```

### Examples
```bash
# Process PDFs in current directory, save to default output file
python pdf_checkbox_extractor.py ./pdf_files/

# Process PDFs and specify output file
python pdf_checkbox_extractor.py ./inspection_pdfs/ inspection_results.csv
```

### Python Script
```python
from pdf_checkbox_extractor import process_pdf_folder, save_results_to_csv

# Process PDFs
results = process_pdf_folder("./pdf_files/")

# Save results
save_results_to_csv(results, "my_results.csv")
```

## Output Format

The CSV file contains the following columns:

- **filename**: Name of the PDF file
- **phrase**: Target phrase searched for
- **checkbox_status**: Status of the checkbox (`checked`, `unchecked`, `not_found`, `no_checkbox_found`, or `pdf_error`)
- **context**: Surrounding text for verification (truncated to 500 characters)

## Supported Checkbox Formats

### Checked Symbols
- ☑ (Unicode check mark in box)
- ✓ (Check mark)
- ✔ (Heavy check mark)
- [X] (Text pattern with X)
- [x] (Text pattern with lowercase x)
- (X) (Parentheses with X)
- And ASCII equivalents from PDF text extraction

### Unchecked Symbols
- ☐ (Empty box)
- □ (Square)
- [ ] (Empty brackets)
- ( ) (Empty parentheses)
- ○ (Circle)
- And ASCII equivalents from PDF text extraction

## Customizing Target Phrases

To modify the target phrases, edit the `TARGET_PHRASES` list at the top of the script:

```python
TARGET_PHRASES = [
    "location shown on site map",
    "gates secured",
    "no vandalism evident",
    "your custom phrase here"
]
```

## Test Files

Use the included `create_sample_pdfs.py` script to generate test PDF files:

```bash
python create_sample_pdfs.py
```

This creates sample PDFs in the `test_pdfs/` directory that you can use to test the extractor.

## Troubleshooting

### PDF Reading Issues
- Ensure PDF files are not corrupted or password protected
- Some scanned PDFs may not extract text properly (OCR preprocessing may be needed)

### Checkbox Detection Issues
- The script looks for checkbox symbols at the beginning of lines containing target phrases
- If phrases appear multiple times, the first occurrence is processed
- Context window can be adjusted by modifying the `context_window` parameter

### Character Encoding
- PDF text extraction may convert Unicode symbols to ASCII equivalents
- The script includes mappings for common conversions (e.g., ☑ → 'I', ☐ → '\x13')

## Dependencies

- **PyMuPDF (fitz)**: PDF text extraction
- **pandas**: CSV handling and data processing
- **reportlab**: For creating test PDFs (optional)