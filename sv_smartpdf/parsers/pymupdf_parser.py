import fitz  # PyMuPDF
from typing import Union, IO
from os import PathLike

from .base import BaseParser, ParsedData
from ..models import Section

class PyMuPDFParser(BaseParser):
    """Parser implementation using PyMuPDF (fitz)."""
    
    def parse(self, file_or_path: Union[str, PathLike, bytes, IO[bytes]]) -> ParsedData:
        data = ParsedData()
        
        # Open the document
        if isinstance(file_or_path, (str, PathLike)):
            doc = fitz.open(file_or_path)
        elif isinstance(file_or_path, bytes):
            doc = fitz.open("pdf", file_or_path)
        else:
            doc = fitz.open("pdf", file_or_path.read())
            
        try:
            self._extract_metadata(doc, data)
            self._extract_content(doc, data)
            # Table, Figure, and Reference extraction would be implemented here
        finally:
            doc.close()
            
        return data
        
    def _extract_metadata(self, doc: fitz.Document, data: ParsedData):
        meta = doc.metadata
        if meta:
            data.metadata.title = meta.get("title")
            data.metadata.authors = [a.strip() for a in meta.get("author", "").split(",") if a.strip()]
            data.metadata.creation_date = meta.get("creationDate")
            data.metadata.producer = meta.get("producer")
        data.metadata.page_count = len(doc)
        
    def _extract_content(self, doc: fitz.Document, data: ParsedData):
        """Basic extraction of content and heuristics for headings."""
        # This is a simplified implementation. A real one would track font sizes,
        # build a hierarchy, and detect reading order accurately.
        current_section = None
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            blocks = page.get_text("dict")["blocks"]
            
            for b in blocks:
                if "lines" in b:
                    for line in b["lines"]:
                        for s in line["spans"]:
                            text = s["text"].strip()
                            if not text:
                                continue
                                
                            # Simple heuristic for headings
                            # flags bit 4 means bold in PyMuPDF (usually)
                            is_bold = s["flags"] & 2 ** 4
                            
                            if s["size"] >= self.config.heading_font_size_threshold and is_bold:
                                new_section = Section(title=text, level=1, content="")
                                data.sections.append(new_section)
                                current_section = new_section
                            else:
                                if current_section:
                                    current_section.content += text + " "
                                else:
                                    # Create a default section if none exists
                                    current_section = Section(title="Introduction", level=1, content=text + " ")
                                    data.sections.append(current_section)
