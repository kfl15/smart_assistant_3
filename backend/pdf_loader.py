from pypdf import PdfReader

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts and returns the full text content from a given PDF file.
    """
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

if __name__ == "__main__":
    pdf_path = "knowledge_base/Atomic_Habits.pdf"
    print("Extracted text preview:")
    print(extract_text_from_pdf(pdf_path)[:500])
