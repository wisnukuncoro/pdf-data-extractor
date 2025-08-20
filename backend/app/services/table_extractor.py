"""
PDF table extraction service.
Handles extraction of tabular data from PDF documents.
"""
import pdfplumber
import pandas as pd
from typing import Dict, List, Any, Optional


class TableExtractor:
    """Service for extracting tables from PDF documents."""
    
    def __init__(self, filepath: str):
        """
        Initialize the table extractor with a PDF file.
        
        Args:
            filepath: Path to the PDF file.
        """
        self.filepath = filepath
    
    def extract_all_tables(self) -> Dict[str, Any]:
        """
        Extract all tables from the PDF.
        
        Returns:
            Dictionary containing all extracted tables with metadata.
        """
        result = {
            'success': True,
            'total_pages': 0,
            'total_tables': 0,
            'tables': []
        }
        
        try:
            with pdfplumber.open(self.filepath) as pdf:
                result['total_pages'] = len(pdf.pages)
                table_index = 0
                
                for page_num, page in enumerate(pdf.pages, 1):
                    tables = page.extract_tables()
                    
                    for table in tables:
                        if table and len(table) > 0:
                            table_data = self._process_table(table, table_index, page_num)
                            result['tables'].append(table_data)
                            table_index += 1
                
                result['total_tables'] = len(result['tables'])
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def extract_tables_from_page(self, page_number: int) -> Dict[str, Any]:
        """
        Extract tables from a specific page.
        
        Args:
            page_number: Page number (1-indexed).
        
        Returns:
            Dictionary containing extracted tables from the specified page.
        """
        result = {
            'success': True,
            'page_number': page_number,
            'tables': []
        }
        
        try:
            with pdfplumber.open(self.filepath) as pdf:
                if page_number < 1 or page_number > len(pdf.pages):
                    result['success'] = False
                    result['error'] = f'Invalid page number. PDF has {len(pdf.pages)} pages.'
                    return result
                
                page = pdf.pages[page_number - 1]
                tables = page.extract_tables()
                
                for i, table in enumerate(tables):
                    if table and len(table) > 0:
                        table_data = self._process_table(table, i, page_number)
                        result['tables'].append(table_data)
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def _process_table(
        self,
        table: List[List[str]],
        table_index: int,
        page_number: int
    ) -> Dict[str, Any]:
        """
        Process raw table data into structured format.
        
        Args:
            table: Raw table data as list of lists.
            table_index: Index of the table.
            page_number: Page where the table was found.
        
        Returns:
            Processed table data dictionary.
        """
        # Clean up the table data
        cleaned_table = []
        for row in table:
            cleaned_row = []
            for cell in row:
                # Handle None values and clean whitespace
                if cell is None:
                    cleaned_row.append('')
                else:
                    cleaned_row.append(str(cell).strip())
            cleaned_table.append(cleaned_row)
        
        # Determine if first row is header
        has_header = self._detect_header(cleaned_table)
        
        # Create table structure
        table_data = {
            'index': table_index,
            'page_number': page_number,
            'row_count': len(cleaned_table),
            'column_count': max(len(row) for row in cleaned_table) if cleaned_table else 0,
            'has_header': has_header,
            'headers': cleaned_table[0] if has_header and cleaned_table else None,
            'data': cleaned_table[1:] if has_header else cleaned_table,
            'raw_data': cleaned_table
        }
        
        return table_data
    
    def _detect_header(self, table: List[List[str]]) -> bool:
        """
        Detect if the first row is likely a header.
        
        Args:
            table: Table data.
        
        Returns:
            True if first row appears to be a header.
        """
        if not table or len(table) < 2:
            return False
        
        first_row = table[0]
        rest_rows = table[1:]
        
        # Check if first row has different characteristics
        # Headers often have no empty cells
        first_row_empty = sum(1 for cell in first_row if not cell)
        
        # Check if first row contains mostly non-numeric values
        first_row_numeric = sum(1 for cell in first_row if self._is_numeric(cell))
        rest_numeric = sum(
            1 for row in rest_rows 
            for cell in row 
            if self._is_numeric(cell)
        )
        
        # If first row is less numeric than rest, likely a header
        if len(first_row) > 0:
            first_row_ratio = first_row_numeric / len(first_row)
            if first_row_ratio < 0.3 and first_row_empty == 0:
                return True
        
        return False
    
    def _is_numeric(self, value: str) -> bool:
        """
        Check if a string value represents a number.
        
        Args:
            value: String to check.
        
        Returns:
            True if the value is numeric.
        """
        if not value:
            return False
        try:
            # Remove common number formatting
            cleaned = value.replace(',', '').replace('$', '').replace('%', '')
            float(cleaned)
            return True
        except ValueError:
            return False
    
    def table_to_dataframe(self, table_data: Dict[str, Any]) -> pd.DataFrame:
        """
        Convert extracted table data to pandas DataFrame.
        
        Args:
            table_data: Table data dictionary from extraction.
        
        Returns:
            pandas DataFrame.
        """
        raw_data = table_data.get('raw_data', [])
        
        if not raw_data:
            return pd.DataFrame()
        
        if table_data.get('has_header') and len(raw_data) > 0:
            headers = raw_data[0]
            data = raw_data[1:]
            df = pd.DataFrame(data, columns=headers)
        else:
            df = pd.DataFrame(raw_data)
        
        return df
    
    def get_table_summary(self) -> Dict[str, Any]:
        """
        Get a summary of all tables in the PDF without full data.
        
        Returns:
            Summary dictionary with table counts and basic info.
        """
        result = {
            'success': True,
            'total_pages': 0,
            'pages_with_tables': 0,
            'total_tables': 0,
            'table_summary': []
        }
        
        try:
            with pdfplumber.open(self.filepath) as pdf:
                result['total_pages'] = len(pdf.pages)
                pages_with_tables = set()
                
                for page_num, page in enumerate(pdf.pages, 1):
                    tables = page.extract_tables()
                    
                    for i, table in enumerate(tables):
                        if table and len(table) > 0:
                            pages_with_tables.add(page_num)
                            result['table_summary'].append({
                                'page': page_num,
                                'table_index': i,
                                'rows': len(table),
                                'columns': max(len(row) for row in table) if table else 0
                            })
                
                result['pages_with_tables'] = len(pages_with_tables)
                result['total_tables'] = len(result['table_summary'])
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
