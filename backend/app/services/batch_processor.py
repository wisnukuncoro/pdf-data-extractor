"""
Batch processing service.
Handles processing multiple PDF files in batch.
"""
import os
import concurrent.futures
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum

from .text_extractor import TextExtractor
from .table_extractor import TableExtractor
from .metadata_extractor import MetadataExtractor


class ExtractionType(Enum):
    """Types of extraction operations."""
    TEXT = 'text'
    TABLES = 'tables'
    METADATA = 'metadata'
    ALL = 'all'


@dataclass
class BatchJob:
    """Represents a single job in a batch."""
    filepath: str
    filename: str
    status: str = 'pending'
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class BatchProcessor:
    """Service for batch processing multiple PDF files."""
    
    def __init__(self, max_workers: int = 4):
        """
        Initialize the batch processor.
        
        Args:
            max_workers: Maximum number of concurrent workers.
        """
        self.max_workers = max_workers
    
    def process_batch(
        self,
        filepaths: List[str],
        extraction_types: List[str],
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Process multiple PDF files in batch.
        
        Args:
            filepaths: List of paths to PDF files.
            extraction_types: List of extraction types to perform.
            progress_callback: Optional callback for progress updates.
        
        Returns:
            Dictionary containing batch processing results.
        """
        result = {
            'success': True,
            'total_files': len(filepaths),
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'results': []
        }
        
        # Create jobs
        jobs = []
        for filepath in filepaths:
            if os.path.exists(filepath):
                jobs.append(BatchJob(
                    filepath=filepath,
                    filename=os.path.basename(filepath)
                ))
            else:
                result['results'].append({
                    'filename': os.path.basename(filepath),
                    'success': False,
                    'error': 'File not found'
                })
                result['failed'] += 1
        
        # Process jobs
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_job = {
                executor.submit(
                    self._process_single_file,
                    job.filepath,
                    extraction_types
                ): job
                for job in jobs
            }
            
            for future in concurrent.futures.as_completed(future_to_job):
                job = future_to_job[future]
                result['processed'] += 1
                
                try:
                    job_result = future.result()
                    job.status = 'completed'
                    job.result = job_result
                    
                    result['results'].append({
                        'filename': job.filename,
                        'success': True,
                        'data': job_result
                    })
                    result['successful'] += 1
                    
                except Exception as e:
                    job.status = 'failed'
                    job.error = str(e)
                    
                    result['results'].append({
                        'filename': job.filename,
                        'success': False,
                        'error': str(e)
                    })
                    result['failed'] += 1
                
                # Call progress callback if provided
                if progress_callback:
                    progress_callback(result['processed'], result['total_files'])
        
        return result
    
    def _process_single_file(
        self,
        filepath: str,
        extraction_types: List[str]
    ) -> Dict[str, Any]:
        """
        Process a single PDF file.
        
        Args:
            filepath: Path to the PDF file.
            extraction_types: Types of extraction to perform.
        
        Returns:
            Extraction results for the file.
        """
        results = {}
        
        # Handle 'all' extraction type
        if 'all' in extraction_types:
            extraction_types = ['text', 'tables', 'metadata']
        
        if 'text' in extraction_types:
            extractor = TextExtractor(filepath)
            results['text'] = extractor.extract_all_text()
        
        if 'tables' in extraction_types:
            extractor = TableExtractor(filepath)
            results['tables'] = extractor.extract_all_tables()
        
        if 'metadata' in extraction_types:
            extractor = MetadataExtractor(filepath)
            results['metadata'] = extractor.extract_metadata()
        
        return results
    
    def process_folder(
        self,
        folder_path: str,
        extraction_types: List[str],
        recursive: bool = False
    ) -> Dict[str, Any]:
        """
        Process all PDF files in a folder.
        
        Args:
            folder_path: Path to the folder.
            extraction_types: Types of extraction to perform.
            recursive: Whether to process subfolders.
        
        Returns:
            Batch processing results.
        """
        if not os.path.isdir(folder_path):
            return {
                'success': False,
                'error': 'Invalid folder path'
            }
        
        # Collect PDF files
        pdf_files = []
        
        if recursive:
            for root, _, files in os.walk(folder_path):
                for file in files:
                    if file.lower().endswith('.pdf'):
                        pdf_files.append(os.path.join(root, file))
        else:
            for file in os.listdir(folder_path):
                if file.lower().endswith('.pdf'):
                    pdf_files.append(os.path.join(folder_path, file))
        
        if not pdf_files:
            return {
                'success': True,
                'message': 'No PDF files found in folder',
                'total_files': 0
            }
        
        return self.process_batch(pdf_files, extraction_types)
    
    def get_batch_summary(self, batch_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a summary of batch processing results.
        
        Args:
            batch_result: Results from batch processing.
        
        Returns:
            Summary dictionary.
        """
        summary = {
            'total_files': batch_result.get('total_files', 0),
            'successful': batch_result.get('successful', 0),
            'failed': batch_result.get('failed', 0),
            'success_rate': 0,
            'total_pages': 0,
            'total_tables': 0,
            'total_words': 0,
            'files_with_tables': 0
        }
        
        if summary['total_files'] > 0:
            summary['success_rate'] = round(
                (summary['successful'] / summary['total_files']) * 100, 2
            )
        
        # Aggregate statistics
        for result in batch_result.get('results', []):
            if result.get('success') and result.get('data'):
                data = result['data']
                
                # Text statistics
                if 'text' in data and data['text'].get('success'):
                    summary['total_pages'] += data['text'].get('total_pages', 0)
                    summary['total_words'] += data['text'].get('word_count', 0)
                
                # Table statistics
                if 'tables' in data and data['tables'].get('success'):
                    table_count = data['tables'].get('total_tables', 0)
                    summary['total_tables'] += table_count
                    if table_count > 0:
                        summary['files_with_tables'] += 1
        
        return summary
