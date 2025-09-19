"""
Data Integration Service
Handles integration of uploaded files into the chatbot knowledge base
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import os
from pathlib import Path

from utils.document_processor import document_processor

logger = logging.getLogger(__name__)

class DataIntegrationService:
    """
    Service for integrating uploaded data files into the chatbot system
    """
    
    def __init__(self):
        self.data_dir = Path("../data")
        self.processed_files = []
        self.integration_log = []
    
    def integrate_all_data(self) -> Dict[str, Any]:
        """
        Integrate all data files into the chatbot system
        """
        try:
            integration_results = {
                "success": True,
                "processed_files": [],
                "integrated_data": {},
                "errors": [],
                "summary": {}
            }
            
            # Process all documents
            processed_docs = document_processor.process_all_documents()
            
            if "error" in processed_docs:
                integration_results["errors"].append(processed_docs["error"])
                integration_results["success"] = False
                return integration_results
            
            # Process each file type
            for doc_type in ["word_documents", "excel_files", "pdf_files"]:
                for doc in processed_docs.get(doc_type, []):
                    file_result = self._process_single_file(doc)
                    integration_results["processed_files"].append(file_result)
            
            # Extract and integrate structured data
            structured_data = document_processor.extract_structured_data(processed_docs)
            integration_results["integrated_data"] = structured_data
            
            # Create knowledge base entries
            knowledge_entries = document_processor.create_knowledge_base(processed_docs)
            integration_results["knowledge_entries"] = len(knowledge_entries)
            
            # Generate summary
            integration_results["summary"] = self._generate_integration_summary(processed_docs, structured_data)
            
            # Log integration
            self._log_integration(integration_results)
            
            return integration_results
            
        except Exception as e:
            logger.error(f"Error integrating data: {e}")
            return {
                "success": False,
                "error": str(e),
                "processed_files": [],
                "integrated_data": {}
            }
    
    def _process_single_file(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single document file"""
        try:
            file_info = {
                "filename": doc["filename"],
                "type": doc["type"],
                "status": "success",
                "content_length": 0,
                "structured_data": {},
                "knowledge_entries": 0
            }
            
            if isinstance(doc["content"], str):
                file_info["content_length"] = len(doc["content"])
            elif isinstance(doc["content"], dict):
                if "text_content" in doc["content"]:
                    file_info["content_length"] = sum(len(text) for text in doc["content"]["text_content"])
                if "structured_data" in doc["content"]:
                    file_info["structured_data"] = list(doc["content"]["structured_data"].keys())
            
            return file_info
            
        except Exception as e:
            logger.error(f"Error processing file {doc.get('filename', 'unknown')}: {e}")
            return {
                "filename": doc.get("filename", "unknown"),
                "type": doc.get("type", "unknown"),
                "status": "error",
                "error": str(e)
            }
    
    def _generate_integration_summary(self, processed_docs: Dict[str, Any], structured_data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Generate summary of integration results"""
        try:
            summary = {
                "total_files_processed": 0,
                "file_types": {},
                "total_text_content": 0,
                "structured_datasets": list(structured_data.keys()),
                "knowledge_entries_created": 0,
                "data_quality": {}
            }
            
            # Count files by type
            for doc_type in ["word_documents", "excel_files", "pdf_files"]:
                count = len(processed_docs.get(doc_type, []))
                summary["file_types"][doc_type] = count
                summary["total_files_processed"] += count
            
            # Count text content
            for doc_type in ["word_documents", "excel_files", "pdf_files"]:
                for doc in processed_docs.get(doc_type, []):
                    if isinstance(doc["content"], str):
                        summary["total_text_content"] += len(doc["content"])
                    elif isinstance(doc["content"], dict) and "text_content" in doc["content"]:
                        summary["total_text_content"] += sum(len(text) for text in doc["content"]["text_content"])
            
            # Count knowledge entries
            for doc_type in ["word_documents", "excel_files", "pdf_files"]:
                for doc in processed_docs.get(doc_type, []):
                    if isinstance(doc["content"], str):
                        summary["knowledge_entries_created"] += 1
                    elif isinstance(doc["content"], dict) and "text_content" in doc["content"]:
                        summary["knowledge_entries_created"] += len(doc["content"]["text_content"])
            
            # Data quality assessment
            summary["data_quality"] = self._assess_data_quality(structured_data)
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating integration summary: {e}")
            return {"error": str(e)}
    
    def _assess_data_quality(self, structured_data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Assess quality of structured data"""
        try:
            quality_metrics = {}
            
            for data_type, df in structured_data.items():
                if df.empty:
                    continue
                
                quality_metrics[data_type] = {
                    "total_records": len(df),
                    "columns": len(df.columns),
                    "completeness": float((1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100),
                    "duplicate_records": int(df.duplicated().sum()),
                    "data_types": df.dtypes.to_dict()
                }
                
                # Check for common data quality issues
                issues = []
                if quality_metrics[data_type]["completeness"] < 80:
                    issues.append("Low data completeness")
                if quality_metrics[data_type]["duplicate_records"] > 0:
                    issues.append("Duplicate records found")
                
                quality_metrics[data_type]["issues"] = issues
                quality_metrics[data_type]["quality_score"] = max(0, 100 - len(issues) * 20)
            
            return quality_metrics
            
        except Exception as e:
            logger.error(f"Error assessing data quality: {e}")
            return {"error": str(e)}
    
    def _log_integration(self, results: Dict[str, Any]):
        """Log integration results"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "success": results["success"],
                "files_processed": len(results["processed_files"]),
                "knowledge_entries": results.get("knowledge_entries", 0),
                "structured_datasets": len(results.get("integrated_data", {})),
                "errors": len(results.get("errors", []))
            }
            
            self.integration_log.append(log_entry)
            logger.info(f"Data integration completed: {log_entry}")
            
        except Exception as e:
            logger.error(f"Error logging integration: {e}")
    
    def get_integration_status(self) -> Dict[str, Any]:
        """Get current integration status"""
        try:
            return {
                "last_integration": self.integration_log[-1] if self.integration_log else None,
                "total_integrations": len(self.integration_log),
                "successful_integrations": len([log for log in self.integration_log if log["success"]]),
                "data_files_available": len(list(self.data_dir.glob("*"))),
                "processed_files": self.processed_files
            }
        except Exception as e:
            logger.error(f"Error getting integration status: {e}")
            return {"error": str(e)}
    
    def validate_data_integrity(self) -> Dict[str, Any]:
        """Validate integrity of integrated data"""
        try:
            validation_results = {
                "student_data": self._validate_student_data(),
                "academic_data": self._validate_academic_data(),
                "fee_data": self._validate_fee_data(),
                "overall_status": "healthy"
            }
            
            # Check overall health
            issues = []
            for data_type, validation in validation_results.items():
                if data_type != "overall_status" and not validation.get("valid", True):
                    issues.append(f"{data_type}: {validation.get('issues', [])}")
            
            if issues:
                validation_results["overall_status"] = "issues_found"
                validation_results["issues"] = issues
            
            return validation_results
            
        except Exception as e:
            logger.error(f"Error validating data integrity: {e}")
            return {"error": str(e)}
    
    def _validate_student_data(self) -> Dict[str, Any]:
        """Validate student data integrity"""
        try:
            student_file = self.data_dir / "student_data.csv"
            if not student_file.exists():
                return {"valid": False, "issues": ["Student data file not found"]}
            
            df = pd.read_csv(student_file)
            
            issues = []
            
            # Check required columns
            required_columns = ['student_id', 'name', 'attendance', 'cgpa', 'department', 'year']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                issues.append(f"Missing columns: {missing_columns}")
            
            # Check data ranges
            if 'attendance' in df.columns:
                invalid_attendance = df[(df['attendance'] < 0) | (df['attendance'] > 100)]
                if not invalid_attendance.empty:
                    issues.append(f"Invalid attendance values: {len(invalid_attendance)} records")
            
            if 'cgpa' in df.columns:
                invalid_cgpa = df[(df['cgpa'] < 0) | (df['cgpa'] > 10)]
                if not invalid_cgpa.empty:
                    issues.append(f"Invalid CGPA values: {len(invalid_cgpa)} records")
            
            # Check for duplicates
            if 'student_id' in df.columns:
                duplicates = df[df['student_id'].duplicated()]
                if not duplicates.empty:
                    issues.append(f"Duplicate student IDs: {len(duplicates)} records")
            
            return {
                "valid": len(issues) == 0,
                "issues": issues,
                "total_records": len(df),
                "columns": list(df.columns)
            }
            
        except Exception as e:
            return {"valid": False, "issues": [f"Error reading file: {str(e)}"]}
    
    def _validate_academic_data(self) -> Dict[str, Any]:
        """Validate academic data integrity"""
        try:
            academic_file = self.data_dir / "academic_records.csv"
            if not academic_file.exists():
                return {"valid": True, "message": "Academic data file not found - not required"}
            
            df = pd.read_csv(academic_file)
            
            issues = []
            
            # Check required columns
            required_columns = ['student_id', 'semester', 'sgpa', 'credits']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                issues.append(f"Missing columns: {missing_columns}")
            
            # Check data ranges
            if 'sgpa' in df.columns:
                invalid_sgpa = df[(df['sgpa'] < 0) | (df['sgpa'] > 10)]
                if not invalid_sgpa.empty:
                    issues.append(f"Invalid SGPA values: {len(invalid_sgpa)} records")
            
            if 'semester' in df.columns:
                invalid_semester = df[(df['semester'] < 1) | (df['semester'] > 8)]
                if not invalid_semester.empty:
                    issues.append(f"Invalid semester values: {len(invalid_semester)} records")
            
            return {
                "valid": len(issues) == 0,
                "issues": issues,
                "total_records": len(df),
                "columns": list(df.columns)
            }
            
        except Exception as e:
            return {"valid": False, "issues": [f"Error reading file: {str(e)}"]}
    
    def _validate_fee_data(self) -> Dict[str, Any]:
        """Validate fee data integrity"""
        try:
            fee_file = self.data_dir / "fee_records.csv"
            if not fee_file.exists():
                return {"valid": True, "message": "Fee data file not found - not required"}
            
            df = pd.read_csv(fee_file)
            
            issues = []
            
            # Check required columns
            required_columns = ['student_id', 'total_fee', 'paid_amount']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                issues.append(f"Missing columns: {missing_columns}")
            
            # Check data consistency
            if 'total_fee' in df.columns and 'paid_amount' in df.columns:
                invalid_payment = df[df['paid_amount'] > df['total_fee']]
                if not invalid_payment.empty:
                    issues.append(f"Paid amount exceeds total fee: {len(invalid_payment)} records")
            
            return {
                "valid": len(issues) == 0,
                "issues": issues,
                "total_records": len(df),
                "columns": list(df.columns)
            }
            
        except Exception as e:
            return {"valid": False, "issues": [f"Error reading file: {str(e)}"]}

# Global instance
data_integration_service = DataIntegrationService()

