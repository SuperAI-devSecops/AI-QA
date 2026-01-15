import os
from dotenv import load_dotenv
from src.web_interface import run_web_interface


def main():
    print("loading env.....")
    load_dotenv()
    print("Environment loaded")
    
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: API key missing")
        return
    print("API key found")
    
    pdf_path = os.path.join('data', 'hebrew_bible.pdf')
    if not os.path.exists(pdf_path):
        print(f"ERROR: PDF not found")
        return
    print("PDF found")
    
    print("Starting web interface...")
    run_web_interface(port=5000)
if __name__ == "__main__":
    main()