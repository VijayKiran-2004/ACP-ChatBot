"""
Document Processing Utilities
Handles Word documents, Excel files, and other document types for RAG system
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
import os
from pathlib import Path
import re
from datetime import datetime

# Document processing libraries
try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    logging.warning("python-docx not available. Word document processing disabled.")

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    logging.warning("PyPDF2 not available. PDF processing disabled.")

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """
    Process various document types and extract text for RAG system
    """
    
    def __init__(self, data_dir: str = "../data"):
        self.data_dir = Path(data_dir)
        self.processed_documents = []
        
    def process_all_documents(self) -> Dict[str, Any]:
        """
        Process all documents in the data directory
        """
        try:
            results = {
                "word_documents": [],
                "excel_files": [],
                "pdf_files": [],
                "text_content": [],
                "structured_data": [],
                "errors": []
            }
            
            # Process all files in data directory
            for file_path in self.data_dir.iterdir():
                if file_path.is_file():
                    try:
                        if file_path.suffix.lower() == '.docx':
                            content = self.process_word_document(file_path)
                            results["word_documents"].append({
                                "filename": file_path.name,
                                "content": content,
                                "type": "word"
                            })
                            
                        elif file_path.suffix.lower() in ['.xlsx', '.xls']:
                            content = self.process_excel_file(file_path)
                            results["excel_files"].append({
                                "filename": file_path.name,
                                "content": content,
                                "type": "excel"
                            })
                            
                        elif file_path.suffix.lower() == '.pdf':
                            content = self.process_pdf_file(file_path)
                            results["pdf_files"].append({
                                "filename": file_path.name,
                                "content": content,
                                "type": "pdf"
                            })
                            
                    except Exception as e:
                        error_msg = f"Error processing {file_path.name}: {str(e)}"
                        logger.error(error_msg)
                        results["errors"].append(error_msg)
            
            # Combine all text content
            all_text = []
            for doc_type in ["word_documents", "excel_files", "pdf_files"]:
                for doc in results[doc_type]:
                    if isinstance(doc["content"], str):
                        all_text.append(doc["content"])
                    elif isinstance(doc["content"], list):
                        all_text.extend(doc["content"])
            
            results["text_content"] = all_text
            results["total_documents"] = len(results["word_documents"]) + len(results["excel_files"]) + len(results["pdf_files"])
            
            return results
            
        except Exception as e:
            logger.error(f"Error processing documents: {e}")
            return {"error": str(e)}
    
    def process_word_document(self, file_path: Path) -> str:
        """
        Extract text from Word document
        """
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx not available")
        
        try:
            doc = Document(file_path)
            text_content = []
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text.strip())
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text_content.append(" | ".join(row_text))
            
            return "\n".join(text_content)
            
        except Exception as e:
            logger.error(f"Error processing Word document {file_path}: {e}")
            raise
    
    def process_excel_file(self, file_path: Path) -> Dict[str, Any]:
        """
        Extract data from Excel file
        """
        try:
            # Read all sheets
            excel_data = pd.read_excel(file_path, sheet_name=None)
            
            processed_data = {
                "filename": file_path.name,
                "sheets": {},
                "text_content": [],
                "structured_data": {}
            }
            
            for sheet_name, df in excel_data.items():
                # Convert DataFrame to text
                sheet_text = self.dataframe_to_text(df, sheet_name)
                processed_data["sheets"][sheet_name] = {
                    "data": df.to_dict('records'),
                    "columns": df.columns.tolist(),
                    "shape": df.shape,
                    "text_content": sheet_text
                }
                processed_data["text_content"].append(sheet_text)
                
                # Store structured data for specific use cases
                if "student" in sheet_name.lower() or "student" in str(df.columns).lower():
                    processed_data["structured_data"]["students"] = df
                elif "alumni" in sheet_name.lower() or "alumni" in str(df.columns).lower():
                    processed_data["structured_data"]["alumni"] = df
                elif "project" in sheet_name.lower() or "project" in str(df.columns).lower():
                    processed_data["structured_data"]["projects"] = df
            
            return processed_data
            
        except Exception as e:
            logger.error(f"Error processing Excel file {file_path}: {e}")
            raise
    
    def process_pdf_file(self, file_path: Path) -> str:
        """
        Extract text from PDF file
        """
        if not PDF_AVAILABLE:
            raise ImportError("PyPDF2 not available")
        
        try:
            text_content = []
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    if text.strip():
                        text_content.append(f"Page {page_num + 1}:\n{text.strip()}")
            
            return "\n\n".join(text_content)
            
        except Exception as e:
            logger.error(f"Error processing PDF file {file_path}: {e}")
            raise
    
    def dataframe_to_text(self, df: pd.DataFrame, sheet_name: str) -> str:
        """
        Convert DataFrame to readable text format
        """
        try:
            text_parts = [f"Sheet: {sheet_name}"]
            
            # Add column information
            text_parts.append(f"Columns: {', '.join(df.columns.tolist())}")
            text_parts.append(f"Total rows: {len(df)}")
            
            # Add sample data
            if not df.empty:
                text_parts.append("\nSample data:")
                sample_size = min(5, len(df))
                for idx, row in df.head(sample_size).iterrows():
                    row_text = []
                    for col in df.columns:
                        value = row[col]
                        if pd.notna(value):
                            row_text.append(f"{col}: {value}")
                    text_parts.append(f"Row {idx + 1}: {' | '.join(row_text)}")
            
            return "\n".join(text_parts)
            
        except Exception as e:
            logger.error(f"Error converting DataFrame to text: {e}")
            return f"Error processing sheet {sheet_name}: {str(e)}"
    
    def extract_structured_data(self, processed_docs: Dict[str, Any]) -> Dict[str, pd.DataFrame]:
        """
        Extract structured data from processed documents
        """
        structured_data = {}
        
        try:
            # Process Excel files for structured data
            for excel_file in processed_docs.get("excel_files", []):
                if "structured_data" in excel_file["content"]:
                    for data_type, df in excel_file["content"]["structured_data"].items():
                        if data_type not in structured_data:
                            structured_data[data_type] = df
                        else:
                            # Combine DataFrames if multiple files have same data type
                            structured_data[data_type] = pd.concat([structured_data[data_type], df], ignore_index=True)
            
            return structured_data
            
        except Exception as e:
            logger.error(f"Error extracting structured data: {e}")
            return {}
    
    def create_knowledge_base(self, processed_docs: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Create knowledge base entries from processed documents
        """
        knowledge_entries = []
        
        try:
            # Process text content
            for doc_type in ["word_documents", "excel_files", "pdf_files"]:
                for doc in processed_docs.get(doc_type, []):
                    if isinstance(doc["content"], str):
                        # Single text content
                        knowledge_entries.append({
                            "source": doc["filename"],
                            "type": doc["type"],
                            "content": doc["content"],
                            "metadata": {
                                "processed_at": datetime.now().isoformat(),
                                "file_type": doc["type"]
                            }
                        })
                    elif isinstance(doc["content"], dict) and "text_content" in doc["content"]:
                        # Multiple text contents (like Excel sheets)
                        for text_content in doc["content"]["text_content"]:
                            knowledge_entries.append({
                                "source": doc["filename"],
                                "type": doc["type"],
                                "content": text_content,
                                "metadata": {
                                    "processed_at": datetime.now().isoformat(),
                                    "file_type": doc["type"]
                                }
                            })
            
            return knowledge_entries
            
        except Exception as e:
            logger.error(f"Error creating knowledge base: {e}")
            return []
    
    def update_chatbot_data(self, processed_docs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update chatbot service with new data
        """
        try:
            # Extract structured data
            structured_data = self.extract_structured_data(processed_docs)
            
            # Create knowledge base
            knowledge_entries = self.create_knowledge_base(processed_docs)
            
            # Update specific data types
            updates = {}
            
            # Update student data if available
            if "students" in structured_data:
                updates["student_data"] = structured_data["students"]
            
            # Update alumni data if available
            if "alumni" in structured_data:
                updates["alumni_data"] = structured_data["alumni"]
            
            # Update project data if available
            if "projects" in structured_data:
                updates["project_data"] = structured_data["projects"]
            
            # Add knowledge base entries
            updates["knowledge_base"] = knowledge_entries
            
            return {
                "success": True,
                "updates": updates,
                "total_entries": len(knowledge_entries),
                "structured_datasets": list(structured_data.keys())
            }
            
        except Exception as e:
            logger.error(f"Error updating chatbot data: {e}")
            return {"success": False, "error": str(e)}

# Global instance
document_processor = DocumentProcessor()
