"""
RFP Assistant - Document Processor Service

Handles parsing of multiple document formats: DOCX, PDF, XLSX, TXT.
Normalizes output to common structure for question extraction.
"""

from typing import Dict, Any, Optional
import logging
from pathlib import Path

# Document processing libraries
import docx
import pdfplumber
import openpyxl

logger = logging.getLogger(__name__)


# ============================================================================
# DOCUMENT PROCESSOR CLASS
# ============================================================================

class DocumentProcessor:
    """
    Process documents of various formats and extract text content.
    
    Supported formats:
    - DOCX (Microsoft Word)
    - PDF  
    - XLSX (Microsoft Excel)
    - TXT (Plain text)
    """
    
    def __init__(self):
        """Initialize document processor."""
        self.supported_extensions = [".docx", ".pdf", ".xlsx", ".txt"]
    
    def process(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """
        Process a document and extract text content.
        
        Args:
            file_path: Path to the document file
            file_type: File extension (.docx, .pdf, .xlsx, .txt)
            
        Returns:
            dict: Normalized document structure with:
                - text: Full text content
                - metadata: Document metadata (page count, etc.)
                - structure: Optional structural information
        """
        file_type = file_type.lower()
        
        if file_type not in self.supported_extensions:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        logger.info(f"Processing {file_type} file: {file_path}")
        
        try:
            if file_type == ".docx":
                return self._process_docx(file_path)
            elif file_type == ".pdf":
                return self._process_pdf(file_path)
            elif file_type == ".xlsx":
                return self._process_xlsx(file_path)
            elif file_type == ".txt":
                return self._process_txt(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
        
        except Exception as e:
            logger.error(f"Error processing {file_type} file: {e}")
            raise
    
    # ========================================================================
    # DOCX PROCESSING
    # ========================================================================
    
    def _process_docx(self, file_path: str) -> Dict[str, Any]:
        """
        Process Microsoft Word (.docx) document.
        
        Args:
            file_path: Path to DOCX file
            
        Returns:
            dict: Processed document data
        """
        logger.info(f"Processing DOCX file: {file_path}")
        
        doc = docx.Document(file_path)
        
        # Extract text from paragraphs
        paragraphs = []
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text.strip())
        
        # Extract text from tables
        tables_text = []
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)
                if row_text.strip():
                    tables_text.append(row_text)
        
        # Combine all text
        full_text = "\n\n".join(paragraphs)
        if tables_text:
            full_text += "\n\n" + "\n".join(tables_text)
        
        result = {
            "text": full_text,
            "metadata": {
                "format": "docx",
                "paragraphs_count": len(paragraphs),
                "tables_count": len(doc.tables),
                "char_count": len(full_text),
            },
            "structure": {
                "paragraphs": len(paragraphs),
                "tables": len(doc.tables),
            }
        }
        
        logger.info(f"DOCX processed: {len(paragraphs)} paragraphs, "
                   f"{len(doc.tables)} tables, {len(full_text)} characters")
        
        return result
    
    # ========================================================================
    # PDF PROCESSING
    # ========================================================================
    
    def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Process PDF document.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            dict: Processed document data
        """
        logger.info(f"Processing PDF file: {file_path}")
        
        pages_text = []
        tables_found = 0
        
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                # Extract text
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(f"[Page {page_num}]\n{page_text}")
                
                # Extract tables
                tables = page.extract_tables()
                if tables:
                    tables_found += len(tables)
                    for table in tables:
                        # Convert table to text
                        table_text = "\n".join(
                            " | ".join(str(cell or "") for cell in row)
                            for row in table
                        )
                        pages_text.append(f"[Table on Page {page_num}]\n{table_text}")
        
        full_text = "\n\n".join(pages_text)
        
        result = {
            "text": full_text,
            "metadata": {
                "format": "pdf",
                "pages_count": len(pages_text),
                "tables_count": tables_found,
                "char_count": len(full_text),
            },
            "structure": {
                "pages": len(pages_text),
                "tables": tables_found,
            }
        }
        
        logger.info(f"PDF processed: {len(pages_text)} pages, "
                   f"{tables_found} tables, {len(full_text)} characters")
        
        return result
    
    # ========================================================================
    # XLSX PROCESSING
    # ========================================================================
    
    def _process_xlsx(self, file_path: str) -> Dict[str, Any]:
        """
        Process Microsoft Excel (.xlsx) document.
        
        Args:
            file_path: Path to XLSX file
            
        Returns:
            dict: Processed document data
        """
        logger.info(f"Processing XLSX file: {file_path}")
        
        workbook = openpyxl.load_workbook(file_path, data_only=True)
        
        sheets_text = []
        total_rows = 0
        
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            
            sheet_data = []
            sheet_rows = 0
            
            # Extract all rows
            for row in sheet.iter_rows(values_only=True):
                # Convert row to text, filtering out None values
                row_text = " | ".join(
                    str(cell) for cell in row if cell is not None
                )
                if row_text.strip():
                    sheet_data.append(row_text)
                    sheet_rows += 1
            
            if sheet_data:
                sheets_text.append(
                    f"[Sheet: {sheet_name}]\n" + "\n".join(sheet_data)
                )
                total_rows += sheet_rows
        
        full_text = "\n\n".join(sheets_text)
        
        result = {
            "text": full_text,
            "metadata": {
                "format": "xlsx",
                "sheets_count": len(workbook.sheetnames),
                "rows_count": total_rows,
                "char_count": len(full_text),
            },
            "structure": {
                "sheets": len(workbook.sheetnames),
                "rows": total_rows,
            }
        }
        
        logger.info(f"XLSX processed: {len(workbook.sheetnames)} sheets, "
                   f"{total_rows} rows, {len(full_text)} characters")
        
        return result
    
    # ========================================================================
    # TXT PROCESSING
    # ========================================================================
    
    def _process_txt(self, file_path: str) -> Dict[str, Any]:
        """
        Process plain text (.txt) document.
        
        Args:
            file_path: Path to TXT file
            
        Returns:
            dict: Processed document data
        """
        logger.info(f"Processing TXT file: {file_path}")
        
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        
        # Count lines
        lines = text.split("\n")
        non_empty_lines = [line for line in lines if line.strip()]
        
        result = {
            "text": text,
            "metadata": {
                "format": "txt",
                "lines_count": len(lines),
                "non_empty_lines": len(non_empty_lines),
                "char_count": len(text),
            },
            "structure": {
                "lines": len(lines),
                "non_empty_lines": len(non_empty_lines),
            }
        }
        
        logger.info(f"TXT processed: {len(lines)} lines, {len(text)} characters")
        
        return result


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def chunk_text(
    text: str, 
    chunk_size: int = 15000, 
    overlap: int = 500
) -> list[str]:
    """
    Split text into overlapping chunks for LLM processing.
    
    Args:
        text: Full text to chunk
        chunk_size: Maximum characters per chunk
        overlap: Number of overlapping characters between chunks
        
    Returns:
        list: List of text chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        # Get chunk
        end = start + chunk_size
        chunk = text[start:end]
        
        # Try to break at a sentence/paragraph boundary
        if end < len(text):
            # Look for period, newline, or space near the end
            last_period = chunk.rfind(". ")
            last_newline = chunk.rfind("\n")
            last_space = chunk.rfind(" ")
            
            # Use the best break point
            break_point = max(last_period, last_newline, last_space)
            if break_point > chunk_size * 0.8:  # Only if it's not too far back
                chunk = chunk[:break_point + 1]
                end = start + len(chunk)
        
        chunks.append(chunk)
        
        # Move start forward, accounting for overlap
        start = end - overlap
    
    logger.info(f"Split text ({len(text)} chars) into {len(chunks)} chunks")
    
    return chunks
