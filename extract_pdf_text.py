import sys
try:
    import PyPDF2
    pdf_lib = 'PyPDF2'
except ImportError:
    try:
        import pypdf
        pdf_lib = 'pypdf'
    except ImportError:
        print("Installing pypdf...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pypdf"])
        import pypdf
        pdf_lib = 'pypdf'

import os

def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF file"""
    try:
        with open(pdf_path, 'rb') as file:
            if pdf_lib == 'PyPDF2':
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            else:
                reader = pypdf.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            return text
    except Exception as e:
        return f"Error reading {pdf_path}: {str(e)}"

# Extract text from all PDFs
pdf_files = [
    "Nuclear_Plant_Data_Mining_Technical_Summary.pdf",
    "Results_Summary.pdf",
    "walkthru.pdf",
    "Data MIning.pdf"
]

for pdf_file in pdf_files:
    if os.path.exists(pdf_file):
        print(f"\n{'='*80}")
        print(f"EXTRACTING TEXT FROM: {pdf_file}")
        print('='*80)
        text = extract_text_from_pdf(pdf_file)
        # Save to text file
        output_file = pdf_file.replace('.pdf', '_extracted.txt')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"Extracted {len(text)} characters. Saved to {output_file}")
        print(f"\nFirst 2000 characters:\n{text[:2000]}...")
    else:
        print(f"File not found: {pdf_file}")

