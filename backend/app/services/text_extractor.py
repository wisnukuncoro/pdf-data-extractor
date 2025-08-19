"""
PDF text extraction service.
Handles extraction of text content from PDF documents.
"""
import PyPDF2
import pdfplumber
from typing import Dict, List, Optional, Any


class TextExtractor:
    """Service for extracting text from PDF documents."""
    
    def __init__(self, filepath: str):
        """
        Initialize the text extractor with a PDF file.
        
        Args:
            filepath: Path to the PDF file.
        """
        self.filepath = filepath
        self._page_count = None
    
    @property
    def page_count(self) -> int:
        """Get the total number of pages in the PDF."""
        if self._page_count is None:
            with open(self.filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                self._page_count = len(reader.pages)
        return self._page_count
    
    def extract_all_text(self) -> Dict[str, Any]:
        """
        Extract all text from the PDF using pdfplumber for better accuracy.
        
        Returns:
            Dictionary containing extracted text and metadata.
        """
        result = {
            'success': True,
            'total_pages': 0,
            'pages': [],
            'full_text': '',
            'word_count': 0,
            'character_count': 0
        }
        
        try:
            with pdfplumber.open(self.filepath) as pdf:
                result['total_pages'] = len(pdf.pages)
                all_text_parts = []
                
                for i, page in enumerate(pdf.pages):
                    page_text = page.extract_text() or ''
                    page_data = {
                        'page_number': i + 1,
                        'text': page_text,
                        'word_count': len(page_text.split()),
                        'character_count': len(page_text)
                    }
                    result['pages'].append(page_data)
                    all_text_parts.append(page_text)
                
                result['full_text'] = '\n\n'.join(all_text_parts)
                result['word_count'] = sum(p['word_count'] for p in result['pages'])
                result['character_count'] = sum(p['character_count'] for p in result['pages'])
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def extract_text_from_page(self, page_number: int) -> Dict[str, Any]:
        """
        Extract text from a specific page.
        
        Args:
            page_number: Page number (1-indexed).
        
        Returns:
            Dictionary containing extracted text from the specified page.
        """
        result = {
            'success': True,
            'page_number': page_number,
            'text': '',
            'word_count': 0,
            'character_count': 0
        }
        
        try:
            with pdfplumber.open(self.filepath) as pdf:
                if page_number < 1 or page_number > len(pdf.pages):
                    result['success'] = False
                    result['error'] = f'Invalid page number. PDF has {len(pdf.pages)} pages.'
                    return result
                
                page = pdf.pages[page_number - 1]
                page_text = page.extract_text() or ''
                
                result['text'] = page_text
                result['word_count'] = len(page_text.split())
                result['character_count'] = len(page_text)
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def extract_text_range(self, start_page: int, end_page: int) -> Dict[str, Any]:
        """
        Extract text from a range of pages.
        
        Args:
            start_page: Starting page number (1-indexed).
            end_page: Ending page number (1-indexed, inclusive).
        
        Returns:
            Dictionary containing extracted text from the specified range.
        """
        result = {
            'success': True,
            'start_page': start_page,
            'end_page': end_page,
            'pages': [],
            'combined_text': '',
            'total_word_count': 0,
            'total_character_count': 0
        }
        
        try:
            with pdfplumber.open(self.filepath) as pdf:
                total_pages = len(pdf.pages)
                
                # Validate page range
                if start_page < 1 or end_page > total_pages or start_page > end_page:
                    result['success'] = False
                    result['error'] = f'Invalid page range. PDF has {total_pages} pages.'
                    return result
                
                text_parts = []
                for i in range(start_page - 1, end_page):
                    page = pdf.pages[i]
                    page_text = page.extract_text() or ''
                    
                    page_data = {
                        'page_number': i + 1,
                        'text': page_text,
                        'word_count': len(page_text.split()),
                        'character_count': len(page_text)
                    }
                    result['pages'].append(page_data)
                    text_parts.append(page_text)
                
                result['combined_text'] = '\n\n'.join(text_parts)
                result['total_word_count'] = sum(p['word_count'] for p in result['pages'])
                result['total_character_count'] = sum(p['character_count'] for p in result['pages'])
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def search_text(self, query: str, case_sensitive: bool = False) -> Dict[str, Any]:
        """
        Search for text within the PDF.
        
        Args:
            query: Text to search for.
            case_sensitive: Whether the search should be case-sensitive.
        
        Returns:
            Dictionary containing search results with page numbers and context.
        """
        result = {
            'success': True,
            'query': query,
            'total_matches': 0,
            'matches': []
        }
        
        try:
            with pdfplumber.open(self.filepath) as pdf:
                for i, page in enumerate(pdf.pages):
                    page_text = page.extract_text() or ''
                    
                    # Prepare text for searching
                    search_text = page_text if case_sensitive else page_text.lower()
                    search_query = query if case_sensitive else query.lower()
                    
                    # Count occurrences on this page
                    count = search_text.count(search_query)
                    
                    if count > 0:
                        # Find context around matches
                        contexts = self._find_match_contexts(page_text, query, case_sensitive)
                        
                        result['matches'].append({
                            'page_number': i + 1,
                            'count': count,
                            'contexts': contexts
                        })
                        result['total_matches'] += count
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def _find_match_contexts(
        self,
        text: str,
        query: str,
        case_sensitive: bool,
        context_length: int = 50
    ) -> List[str]:
        """
        Find context snippets around each match.
        
        Args:
            text: The text to search in.
            query: The query to find.
            case_sensitive: Whether search is case-sensitive.
            context_length: Number of characters to include before and after match.
        
        Returns:
            List of context strings.
        """
        contexts = []
        search_text = text if case_sensitive else text.lower()
        search_query = query if case_sensitive else query.lower()
        
        start = 0
        while True:
            pos = search_text.find(search_query, start)
            if pos == -1:
                break
            
            # Extract context
            context_start = max(0, pos - context_length)
            context_end = min(len(text), pos + len(query) + context_length)
            
            context = text[context_start:context_end]
            if context_start > 0:
                context = '...' + context
            if context_end < len(text):
                context = context + '...'
            
            contexts.append(context)
            start = pos + 1
            
            # Limit to first 10 contexts per page
            if len(contexts) >= 10:
                break
        
        return contexts
