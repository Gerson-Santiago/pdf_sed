import os
import re
from pypdf import PdfReader

# Directory containing the PDFs
PDF_DIR = "DOCMENTACAO_API_SED"
ALT_PDF_DIR = os.path.expanduser("~/Downloads/SED_PDF")
SEARCH_TERMS = ["Tipo de Classe", "outCodTipoClasse", "Código", "1 -", "Regular"]

def search_pdfs():
    dir_to_search = PDF_DIR
    if not os.path.exists(dir_to_search):
        if os.path.exists(ALT_PDF_DIR):
            dir_to_search = ALT_PDF_DIR
        else:
            print(f"Directory {PDF_DIR} or {ALT_PDF_DIR} not found.")
            return

    print(f"Searching in {dir_to_search}...")
    
    found_any = False

    for filename in os.listdir(dir_to_search):
        if not filename.lower().endswith(".pdf"):
            continue
            
        filepath = os.path.join(dir_to_search, filename)
        
        # Focus on likely candidates to save time/noise, but NCA104 and NCA057 are priority
        if "NCA104" not in filename and "NCA057" not in filename:
             # Skip others for now to reduce noise, or remove this check to scan all
             continue

        try:
            reader = PdfReader(filepath)
            text_content = ""
            
            for page in reader.pages:
                text_content += page.extract_text() + "\n"
            
            # Simple check for simple mapping patterns like "1 - Regular" or "14 - EJA"
            # Adjust regex based on what we expect. 
            # Looking for Number followed by Hyphen or Space and Text
            
            # Let's print context around "Tipo de Classe"
            if "Tipo de Classe" in text_content or "TipoClasse" in text_content:
                print(f"\n--- Found match in: {filename} ---")
                found_any = True
                
                # Try to find table-like lines: "Number <space/tab> Description"
                # Regex: Start of line, 1-3 digits, optional space/hyphen, alphanumeric
                pattern = re.compile(r'^\s*(\d{1,3})\s*[-–]?\s*([A-Za-z].+)', re.MULTILINE)
                
                matches = pattern.findall(text_content)
                if matches:
                    print("Potential codes found:")
                    for code, desc in matches:
                        # Filter out noise (e.g. page numbers, dates)
                        if len(desc) > 3 and "Página" not in desc and "Versão" not in desc:
                             print(f"  [{code}] {desc.strip()}")
                else:
                    print("(No obvious table pattern found, but text exists)")
                    
                # Dump a snippet of text for manual review if needed
                # print(text_content[:500]) 

        except Exception as e:
            print(f"Error reading {filename}: {e}")

    if not found_any:
        print("No matches found for search terms.")

if __name__ == "__main__":
    search_pdfs()
