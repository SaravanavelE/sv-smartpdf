from sv_smartpdf import parse

def main():
    # Example usage (assuming 'sample.pdf' exists)
    try:
        doc = parse("sample.pdf")
        
        print(f"Title: {doc.title}")
        print(f"Pages: {doc.metadata.page_count}")
        
        print("\nSections:")
        for section in doc.sections:
            print(f"- {section.title}: {len(section.content)} chars")
            
    except Exception as e:
        print(f"Error: {e}")
        print("Please provide 'sample.pdf' in the current directory to run this example.")

if __name__ == "__main__":
    main()
