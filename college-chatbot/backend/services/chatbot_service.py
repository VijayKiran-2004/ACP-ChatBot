"""
Chatbot Service - Hybrid Rule-Based + GenAI Engine
Integrates pandas for data processing and analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import logging
from datetime import datetime, timedelta
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
# Optional imports for advanced AI features
try:
    import openai
    from langchain.embeddings import OpenAIEmbeddings
    from langchain.vectorstores import Chroma
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain.chains import RetrievalQA
    from langchain.llms import OpenAI
    AI_FEATURES_AVAILABLE = True
except ImportError:
    openai = None
    OpenAIEmbeddings = None
    Chroma = None
    RecursiveCharacterTextSplitter = None
    RetrievalQA = None
    OpenAI = None
    AI_FEATURES_AVAILABLE = False

# Import our custom services
from services.gemini_service import gemini_service
from services.web_scraping_service import web_scraping_service
from services.language_voice_service import language_voice_service
from utils.document_processor import document_processor

logger = logging.getLogger(__name__)

class HybridChatbotService:
    """
    Hybrid chatbot combining rule-based navigation with GenAI capabilities
    Uses pandas for data processing and analysis
    """
    
    def __init__(self):
        self.faq_df = None
        self.portal_df = None
        self.student_data_df = None
        self.alumni_data_df = None
        self.project_data_df = None
        self.vector_store = None
        self.embeddings = None
        self.llm = None
        self.qa_chain = None
        self.knowledge_base = []
        
        # Initialize components
        self._load_data()
        self._initialize_ai_components()
        self._process_uploaded_documents()
        
    def _load_data(self):
        """Load FAQ and portal data using pandas"""
        try:
            # Load FAQ data
            try:
                self.faq_df = pd.read_csv('../data/faq_data.csv')
                logger.info(f"Loaded {len(self.faq_df)} FAQ entries")
            except FileNotFoundError:
                # Create default FAQ data if file doesn't exist
                self.faq_df = self._create_default_faq_data()
                logger.info("Created default FAQ data")
            
            # Load portal data
            try:
                self.portal_df = pd.read_csv('../data/portal_data.csv')
                logger.info(f"Loaded {len(self.portal_df)} portal entries")
            except FileNotFoundError:
                # Create default portal data if file doesn't exist
                self.portal_df = self._create_default_portal_data()
                logger.info("Created default portal data")
            
            # Load ACP links data
            try:
                self.acp_links_df = pd.read_csv('../data/ACP-links.csv')
                logger.info(f"Loaded {len(self.acp_links_df)} ACP links")
            except FileNotFoundError:
                logger.warning("ACP-links.csv not found")
                self.acp_links_df = pd.DataFrame()
            
            # Load real student data from generated CSV
            try:
                self.student_data_df = pd.read_csv('../data/student_data.csv')
                logger.info(f"Loaded {len(self.student_data_df)} student records")
            except FileNotFoundError:
                # Fallback to sample data
                self.student_data_df = pd.DataFrame({
                    'student_id': ['S001', 'S002', 'S003'],
                    'name': ['John Doe', 'Jane Smith', 'Bob Johnson'],
                    'attendance': [85.5, 92.3, 78.9],
                    'fee_status': ['paid', 'pending', 'paid'],
                    'last_login': ['2024-01-15', '2024-01-14', '2024-01-13'],
                    'department': ['Computer Science', 'Electronics', 'Mechanical'],
                    'year': [3, 2, 4],
                    'cgpa': [8.2, 7.8, 7.1]
                })
                logger.info("Using fallback student data")
            
            # Load academic records
            try:
                self.academic_records_df = pd.read_csv('../data/academic_records.csv')
                logger.info(f"Loaded {len(self.academic_records_df)} academic records")
            except FileNotFoundError:
                self.academic_records_df = pd.DataFrame()
                logger.info("No academic records found")
            
            # Load fee records
            try:
                self.fee_records_df = pd.read_csv('../data/fee_records.csv')
                logger.info(f"Loaded {len(self.fee_records_df)} fee records")
            except FileNotFoundError:
                self.fee_records_df = pd.DataFrame()
                logger.info("No fee records found")
            
            # Load query analytics
            try:
                self.query_analytics_df = pd.read_csv('../data/query_analytics.csv')
                logger.info(f"Loaded {len(self.query_analytics_df)} query analytics records")
            except FileNotFoundError:
                self.query_analytics_df = pd.DataFrame()
                logger.info("No query analytics found")
            
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            # Create empty DataFrames as fallback
            self.faq_df = pd.DataFrame()
            self.portal_df = pd.DataFrame()
            self.student_data_df = pd.DataFrame()
            self.academic_records_df = pd.DataFrame()
            self.fee_records_df = pd.DataFrame()
            self.query_analytics_df = pd.DataFrame()
    
    def _create_default_faq_data(self):
        """Create default FAQ data"""
        faq_data = {
            'question': [
                'How to check exam results?',
                'Where to pay fees?',
                'How to check attendance?',
                'What are the admission requirements?',
                'How to apply for library membership?',
                'How to access the student portal?',
                'What is the fee structure?',
                'How to contact the administration?',
                'What are the academic calendar dates?',
                'How to apply for scholarships?'
            ],
            'answer': [
                'Visit the results portal at results.college.edu or check your student portal',
                'Pay fees through the finance portal, online payment gateway, or at the finance office',
                'Check attendance in the student portal under the academic section',
                'Check admission requirements in the prospectus or admission portal',
                'Apply for library membership at the library counter or through the online portal',
                'Access the student portal at student.college.edu using your credentials',
                'Fee structure is available in the prospectus and on the finance portal',
                'Contact administration through the contact form or visit the admin office',
                'Academic calendar is available on the college website and student portal',
                'Apply for scholarships through the scholarship portal or contact the scholarship office'
            ],
            'category': [
                'academics', 'finance', 'academics', 'admissions', 'library',
                'navigation', 'finance', 'general', 'academics', 'finance'
            ],
            'keywords': [
                'exam results grades marks',
                'fee payment dues finance',
                'attendance percentage academic',
                'admission criteria eligibility',
                'library membership books',
                'student portal access login',
                'fee structure payment',
                'contact administration office',
                'academic calendar dates',
                'scholarship application financial aid'
            ]
        }
        return pd.DataFrame(faq_data)
    
    def _create_default_portal_data(self):
        """Create default portal data"""
        portal_data = {
            'portal_name': [
                'Student Portal', 'ERP System', 'Library', 'Results', 
                'Admissions', 'Placements', 'Finance', 'Alumni',
                'Scholarship Portal', 'Examination Portal'
            ],
            'url': [
                'https://student.college.edu',
                'https://erp.college.edu', 
                'https://library.college.edu',
                'https://results.college.edu',
                'https://admissions.college.edu',
                'https://placements.college.edu',
                'https://finance.college.edu',
                'https://alumni.college.edu',
                'https://scholarship.college.edu',
                'https://exam.college.edu'
            ],
            'description': [
                'Access academic records, attendance, and course materials',
                'Enterprise resource planning and administrative functions',
                'Library resources, book search, and digital collections',
                'Examination results and grade sheets',
                'Admission applications and status tracking',
                'Job opportunities and placement information',
                'Fee payments and financial transactions',
                'Alumni network and connections',
                'Scholarship applications and financial aid information',
                'Examination schedules and related information'
            ],
            'keywords': [
                'student portal academic records attendance',
                'erp system administrative functions',
                'library books digital resources',
                'results exam grades marks',
                'admissions application status',
                'placements jobs career opportunities',
                'finance fees payment transactions',
                'alumni network connections',
                'scholarship financial aid',
                'examination schedule exam'
            ]
        }
        return pd.DataFrame(portal_data)
    
    def _initialize_ai_components(self):
        """Initialize AI/ML components for GenAI functionality"""
        if not AI_FEATURES_AVAILABLE:
            logger.warning("AI features not available - OpenAI/LangChain not installed")
            return
            
        try:
            # Initialize OpenAI components
            openai.api_key = "your-openai-api-key"  # Set in environment
            self.embeddings = OpenAIEmbeddings()
            self.llm = OpenAI(temperature=0.7)
            
            # Create vector store for RAG
            self._create_vector_store()
            
        except Exception as e:
            logger.error(f"Error initializing AI components: {e}")
    
    def _create_vector_store(self):
        """Create vector store for document retrieval"""
        if not AI_FEATURES_AVAILABLE:
            logger.warning("Vector store not created - AI features not available")
            return
            
        try:
            # Combine FAQ and portal data for vector store
            combined_texts = []
            
            # Add FAQ data
            for _, row in self.faq_df.iterrows():
                combined_texts.append(f"FAQ: {row['question']} - {row['answer']}")
            
            # Add portal data
            for _, row in self.portal_df.iterrows():
                combined_texts.append(f"Portal: {row['portal_name']} - {row['description']}")
            
            # Create embeddings and vector store
            self.vector_store = Chroma.from_texts(
                combined_texts,
                self.embeddings,
                persist_directory="../data/vector_store"
            )
            
            # Create QA chain
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.vector_store.as_retriever()
            )
            
        except Exception as e:
            logger.error(f"Error creating vector store: {e}")
    
    def _process_uploaded_documents(self):
        """Process uploaded documents and integrate into knowledge base"""
        try:
            # Process all documents in data directory
            processed_docs = document_processor.process_all_documents()
            
            if "error" in processed_docs:
                logger.error(f"Error processing documents: {processed_docs['error']}")
                return
            
            # Update chatbot data with processed documents
            update_result = document_processor.update_chatbot_data(processed_docs)
            
            if update_result.get("success"):
                # Update DataFrames with new data
                if "student_data" in update_result["updates"]:
                    self.student_data_df = update_result["updates"]["student_data"]
                    logger.info(f"Updated student data: {len(self.student_data_df)} records")
                
                if "alumni_data" in update_result["updates"]:
                    self.alumni_data_df = update_result["updates"]["alumni_data"]
                    logger.info(f"Updated alumni data: {len(self.alumni_data_df)} records")
                
                if "project_data" in update_result["updates"]:
                    self.project_data_df = update_result["updates"]["project_data"]
                    logger.info(f"Updated project data: {len(self.project_data_df)} records")
                
                # Update knowledge base
                self.knowledge_base = update_result["updates"].get("knowledge_base", [])
                logger.info(f"Updated knowledge base: {len(self.knowledge_base)} entries")
                
                # Recreate vector store with new data
                self._create_vector_store()
                
            logger.info("Document processing completed successfully")
            
        except Exception as e:
            logger.error(f"Error processing uploaded documents: {e}")
    
    def process_query(self, query: str, user_id: Optional[str] = None, language: str = 'en', is_voice: bool = False) -> Dict[str, Any]:
        """
        Main method to process user queries using hybrid approach with Gemini AI
        Supports multi-language and voice input
        """
        try:
            # Step 0: Handle voice input if needed
            if is_voice:
                voice_result = language_voice_service.speech_to_text(language=language)
                if voice_result['success']:
                    query = voice_result['text']
                    # Update language if detected from voice
                    if 'detected_language' in voice_result:
                        language = voice_result['detected_language']
                else:
                    return language_voice_service.format_response({
                        "type": "error",
                        "message": "I couldn't understand your voice input. Please try again.",
                        "voice_error": voice_result.get('error', 'Unknown error')
                    }, language)
            
            # Step 0.5: Auto-detect language if not specified
            if language == 'en':
                detected_lang = language_voice_service.detect_language(query)
                if detected_lang != 'en':
                    language = detected_lang
            
            # Step 1: Use Gemini for intelligent classification
            if gemini_service.is_available():
                classification = gemini_service.classify_query_intent(query)
                query_type = classification.get("intent", "general")
                confidence = classification.get("confidence", 0.5)
            else:
                # Fallback to rule-based classification
                query_type = self._classify_query(query)
                confidence = 0.7
            
            # Step 2: Get context for AI response
            context = self._get_context_for_query(query, query_type)
            
            # Step 3: Route to appropriate handler
            if query_type == "navigation":
                response = self._handle_navigation_query(query, context)
            elif query_type == "faq":
                response = self._handle_faq_query(query, context)
            elif query_type == "personal":
                response = self._handle_personal_query(query, user_id, context)
            elif query_type == "academic":
                response = self._handle_academic_query(query, context)
            elif query_type == "administrative":
                response = self._handle_administrative_query(query, context)
            elif query_type == "link_search":
                response = self._handle_link_search_query(query, context)
            elif query_type == "web_scraping":
                response = self._handle_web_scraping_query(query, context)
            else:
                response = self._handle_general_query(query, context)
            
            # Step 4: Enhance response with Gemini if available
            if gemini_service.is_available() and response.get("type") != "error":
                enhanced_response = self._enhance_response_with_gemini(query, response, context)
                if enhanced_response:
                    response = enhanced_response
            
            # Step 5: Add suggestions
            if gemini_service.is_available():
                suggestions = gemini_service.generate_suggestions(query_type, context)
                response["suggestions"] = suggestions
            
            # Step 6: Format response in requested language
            response = language_voice_service.format_response(response, language)
            
            # Step 7: Log query for analytics
            self._log_query(query, query_type, response)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "type": "error",
                "message": "Sorry, I encountered an error. Please try again.",
                "timestamp": datetime.now().isoformat()
            }
    
    def _classify_query(self, query: str) -> str:
        """Classify query type using rule-based approach with pandas"""
        query_lower = query.lower()
        
        # Navigation keywords
        nav_keywords = ['portal', 'link', 'website', 'access', 'go to', 'navigate']
        
        # FAQ keywords
        faq_keywords = ['how to', 'what is', 'when', 'where', 'why', 'can i']
        
        # Personal keywords
        personal_keywords = ['my attendance', 'my results', 'my fees', 'my profile', 'student id']
        
        # Link search keywords - specific terms from ACP-links
        link_search_keywords = [
            'digital library', 'library', 'nirf', 'results', 'time table', 'timetable',
            'attendance', 'placement', 'hostel', 'transport', 'sports', 'facilities',
            'cse', 'civil', 'mechanical', 'eee', 'ece', 'it', 'mba', 'diploma',
            'events', 'alumni', 'contact', 'syllabus', 'question papers',
            'academic calendar', 'admission', 'fee', 'scholarship', 'committee',
            'ncc', 'nss', 'achievements', 'mandatory disclosure', 'code of conduct'
        ]
        
        # Web scraping keywords
        scraping_keywords = [
            'latest news', 'recent updates', 'current events', 'today news',
            'exam results', 'latest results', 'recent results', 'new results',
            'upcoming events', 'college events', 'recent events',
            'announcements', 'notices', 'circulars', 'updates',
            'scrape', 'fetch', 'get latest', 'what\'s new'
        ]
        
        # Check for link search intent first (most specific)
        if any(keyword in query_lower for keyword in link_search_keywords):
            return "link_search"
        
        # Check for web scraping intent
        if any(keyword in query_lower for keyword in scraping_keywords):
            return "web_scraping"
        
        # Check for navigation intent
        if any(keyword in query_lower for keyword in nav_keywords):
            return "navigation"
        
        # Check for personal data intent
        if any(keyword in query_lower for keyword in personal_keywords):
            return "personal"
        
        # Check for FAQ intent
        if any(keyword in query_lower for keyword in faq_keywords):
            return "faq"
        
        # Default to general
        return "general"
    
    def _get_context_for_query(self, query: str, query_type: str) -> str:
        """Get relevant context for the query"""
        context_parts = []
        
        try:
            # Add relevant FAQ context
            if self.faq_df is not None and not self.faq_df.empty:
                relevant_faqs = self.faq_df[self.faq_df['category'].str.contains(query_type, case=False, na=False)]
                if not relevant_faqs.empty:
                    faq_context = "Relevant FAQs:\n"
                    for _, faq in relevant_faqs.head(3).iterrows():
                        faq_context += f"Q: {faq['question']}\nA: {faq['answer']}\n\n"
                    context_parts.append(faq_context)
            
            # Add portal context for navigation queries
            if query_type == "navigation" and self.portal_df is not None and not self.portal_df.empty:
                portal_context = "Available portals:\n"
                for _, portal in self.portal_df.head(5).iterrows():
                    portal_context += f"- {portal['portal_name']}: {portal['description']}\n"
                context_parts.append(portal_context)
            
            # Add knowledge base context
            if self.knowledge_base:
                kb_context = "Additional information:\n"
                for entry in self.knowledge_base[:2]:  # Limit to 2 entries
                    kb_context += f"{entry['content'][:200]}...\n"
                context_parts.append(kb_context)
            
            return "\n".join(context_parts)
            
        except Exception as e:
            logger.error(f"Error getting context: {e}")
            return ""
    
    def _enhance_response_with_gemini(self, query: str, response: Dict[str, Any], context: str) -> Optional[Dict[str, Any]]:
        """Enhance response using Gemini AI"""
        try:
            # Create conversation history
            conversation_history = [{"query": query, "response": response.get("message", "")}]
            
            # Generate enhanced response
            gemini_response = gemini_service.generate_response(
                query=query,
                context=context,
                conversation_history=conversation_history
            )
            
            if gemini_response.get("confidence", 0) > 0.7:
                # Enhance the existing response
                enhanced_response = response.copy()
                enhanced_response["message"] = gemini_response["response"]
                enhanced_response["ai_enhanced"] = True
                enhanced_response["ai_confidence"] = gemini_response["confidence"]
                return enhanced_response
            
            return None
            
        except Exception as e:
            logger.error(f"Error enhancing response with Gemini: {e}")
            return None
    
    def _handle_academic_query(self, query: str, context: str) -> Dict[str, Any]:
        """Handle academic-related queries"""
        try:
            # Use Gemini for academic queries
            if gemini_service.is_available():
                response = gemini_service.generate_response(query, context)
                return {
                    "type": "academic",
                    "message": response["response"],
                    "confidence": response["confidence"],
                    "source": "gemini"
                }
            else:
                return {
                    "type": "academic",
                    "message": "For academic queries, please contact the academic department or check the student portal for detailed information.",
                    "suggestions": [
                        "Check course schedule",
                        "View exam timetable", 
                        "Access syllabus information",
                        "Contact academic advisor"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Error handling academic query: {e}")
            return {"type": "error", "message": "Academic service temporarily unavailable"}
    
    def _handle_administrative_query(self, query: str, context: str) -> Dict[str, Any]:
        """Handle administrative queries"""
        try:
            # Use Gemini for administrative queries
            if gemini_service.is_available():
                response = gemini_service.generate_response(query, context)
                return {
                    "type": "administrative",
                    "message": response["response"],
                    "confidence": response["confidence"],
                    "source": "gemini"
                }
            else:
                return {
                    "type": "administrative",
                    "message": "For administrative queries, please visit the relevant department or check our main portals for information.",
                    "suggestions": [
                        "Visit admissions portal",
                        "Check fee payment status",
                        "Contact administration office",
                        "View administrative calendar"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Error handling administrative query: {e}")
            return {"type": "error", "message": "Administrative service temporarily unavailable"}
    
    def _handle_navigation_query(self, query: str, context: str = "") -> Dict[str, Any]:
        """Handle navigation queries using pandas similarity matching"""
        try:
            # Use TF-IDF for similarity matching
            vectorizer = TfidfVectorizer()
            
            # Combine query with portal descriptions
            portal_descriptions = self.portal_df['description'].tolist()
            all_texts = [query] + portal_descriptions
            
            # Fit and transform
            tfidf_matrix = vectorizer.fit_transform(all_texts)
            
            # Calculate similarities
            similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
            
            # Find best match
            best_match_idx = np.argmax(similarities)
            best_similarity = similarities[best_match_idx]
            
            if best_similarity > 0.3:  # Threshold for similarity
                portal_info = self.portal_df.iloc[best_match_idx]
                return {
                    "type": "navigation",
                    "message": f"Here's the link to {portal_info['portal_name']}: {portal_info['url']}",
                    "portal_name": portal_info['portal_name'],
                    "url": portal_info['url'],
                    "description": portal_info['description'],
                    "confidence": float(best_similarity)
                }
            else:
                return {
                    "type": "navigation",
                    "message": "I couldn't find a specific portal for your request. Here are our main portals:",
                    "suggestions": self.portal_df[['portal_name', 'url', 'description']].to_dict('records')
                }
                
        except Exception as e:
            logger.error(f"Error handling navigation query: {e}")
            return {"type": "error", "message": "Navigation service temporarily unavailable"}
    
    def _handle_faq_query(self, query: str, context: str = "") -> Dict[str, Any]:
        """Handle FAQ queries using pandas similarity matching"""
        try:
            # Use TF-IDF for FAQ matching
            vectorizer = TfidfVectorizer()
            
            # Combine query with FAQ questions
            faq_questions = self.faq_df['question'].tolist()
            all_texts = [query] + faq_questions
            
            # Fit and transform
            tfidf_matrix = vectorizer.fit_transform(all_texts)
            
            # Calculate similarities
            similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
            
            # Find best match
            best_match_idx = np.argmax(similarities)
            best_similarity = similarities[best_match_idx]
            
            if best_similarity > 0.4:  # Higher threshold for FAQ
                faq_info = self.faq_df.iloc[best_match_idx]
                return {
                    "type": "faq",
                    "question": faq_info['question'],
                    "answer": faq_info['answer'],
                    "category": faq_info['category'],
                    "confidence": float(best_similarity)
                }
            else:
                # Use GenAI for complex FAQ queries
                return self._handle_general_query(query)
                
        except Exception as e:
            logger.error(f"Error handling FAQ query: {e}")
            return {"type": "error", "message": "FAQ service temporarily unavailable"}
    
    def _handle_personal_query(self, query: str, user_id: Optional[str], context: str = "") -> Dict[str, Any]:
        """Handle personal student data queries using real data"""
        if not user_id:
            return {
                "type": "error",
                "message": "Please login to access your personal information"
            }
        
        try:
            # Find student data
            student_data = self.student_data_df[self.student_data_df['student_id'] == user_id]
            
            if student_data.empty:
                return {
                    "type": "error",
                    "message": "Student data not found. Please contact administration."
                }
            
            student = student_data.iloc[0]
            query_lower = query.lower()
            
            # Handle specific personal queries
            if 'attendance' in query_lower:
                attendance = float(student['attendance'])
                status = "excellent" if attendance >= 90 else "good" if attendance >= 75 else "warning" if attendance >= 60 else "critical"
                
                # Get department average for comparison
                dept_avg = self.student_data_df[self.student_data_df['department'] == student['department']]['attendance'].mean()
                
                return {
                    "type": "personal",
                    "data_type": "attendance",
                    "value": attendance,
                    "message": f"Your current attendance is {attendance:.1f}% (Department average: {dept_avg:.1f}%)",
                    "status": status,
                    "department_average": float(dept_avg),
                    "rank": self._get_attendance_rank(user_id, student['department'])
                }
            
            elif 'fee' in query_lower or 'payment' in query_lower:
                fee_status = student['fee_status']
                
                # Get detailed fee information if available
                fee_details = self._get_fee_details(user_id)
                
                return {
                    "type": "personal",
                    "data_type": "fee_status",
                    "value": fee_status,
                    "message": f"Your fee status is: {fee_status}",
                    "status": "paid" if fee_status == 'paid' else "pending",
                    "fee_details": fee_details
                }
            
            elif 'result' in query_lower or 'grade' in query_lower or 'cgpa' in query_lower:
                cgpa = float(student['cgpa'])
                academic_details = self._get_academic_details(user_id)
                
                return {
                    "type": "personal",
                    "data_type": "academic",
                    "value": cgpa,
                    "message": f"Your current CGPA is {cgpa:.2f}",
                    "status": "excellent" if cgpa >= 8.0 else "good" if cgpa >= 7.0 else "average" if cgpa >= 6.0 else "needs_improvement",
                    "academic_details": academic_details
                }
            
            elif 'profile' in query_lower or 'information' in query_lower:
                return {
                    "type": "personal",
                    "message": "Here's your complete profile information:",
                    "data": {
                        "student_id": student['student_id'],
                        "name": student['name'],
                        "department": student['department'],
                        "year": int(student['year']),
                        "attendance": float(student['attendance']),
                        "cgpa": float(student['cgpa']),
                        "fee_status": student['fee_status'],
                        "last_login": student['last_login']
                    },
                    "academic_summary": self._get_academic_summary(user_id)
                }
            
            else:
                return {
                    "type": "personal",
                    "message": "Here's your profile information:",
                    "data": {
                        "name": student['name'],
                        "attendance": float(student['attendance']),
                        "cgpa": float(student['cgpa']),
                        "fee_status": student['fee_status'],
                        "department": student['department'],
                        "year": int(student['year'])
                    },
                    "suggestions": [
                        "Check my attendance",
                        "View my results",
                        "Check fee status",
                        "Show my profile"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Error handling personal query: {e}")
            return {"type": "error", "message": "Personal data service temporarily unavailable"}
    
    def _get_fee_details(self, user_id: str) -> Dict[str, Any]:
        """Get detailed fee information for a student"""
        try:
            if self.fee_records_df.empty:
                return {}
            
            student_fees = self.fee_records_df[self.fee_records_df['student_id'] == user_id]
            if student_fees.empty:
                return {}
            
            total_fee = student_fees['total_fee'].sum()
            paid_amount = student_fees['paid_amount'].sum()
            outstanding = total_fee - paid_amount
            
            return {
                "total_fee": float(total_fee),
                "paid_amount": float(paid_amount),
                "outstanding": float(outstanding),
                "payment_percentage": float((paid_amount / total_fee) * 100) if total_fee > 0 else 0,
                "records": student_fees.to_dict('records')
            }
        except Exception as e:
            logger.error(f"Error getting fee details: {e}")
            return {}
    
    def _get_academic_details(self, user_id: str) -> Dict[str, Any]:
        """Get detailed academic information for a student"""
        try:
            if self.academic_records_df.empty:
                return {}
            
            student_academic = self.academic_records_df[self.academic_records_df['student_id'] == user_id]
            if student_academic.empty:
                return {}
            
            completed_semesters = student_academic[student_academic['status'] == 'completed']
            avg_sgpa = completed_semesters['sgpa'].mean() if not completed_semesters.empty else 0
            total_credits = completed_semesters['credits'].sum() if not completed_semesters.empty else 0
            
            return {
                "completed_semesters": len(completed_semesters),
                "average_sgpa": float(avg_sgpa),
                "total_credits": int(total_credits),
                "current_semester": int(student_academic['semester'].max()),
                "semester_details": completed_semesters.to_dict('records')
            }
        except Exception as e:
            logger.error(f"Error getting academic details: {e}")
            return {}
    
    def _get_academic_summary(self, user_id: str) -> Dict[str, Any]:
        """Get academic summary for a student"""
        try:
            student = self.student_data_df[self.student_data_df['student_id'] == user_id].iloc[0]
            academic_details = self._get_academic_details(user_id)
            
            # Calculate performance metrics
            cgpa = float(student['cgpa'])
            attendance = float(student['attendance'])
            
            performance_level = "excellent" if cgpa >= 8.0 and attendance >= 90 else \
                              "good" if cgpa >= 7.0 and attendance >= 75 else \
                              "average" if cgpa >= 6.0 and attendance >= 60 else "needs_improvement"
            
            return {
                "performance_level": performance_level,
                "cgpa": cgpa,
                "attendance": attendance,
                "department_rank": self._get_department_rank(user_id, student['department']),
                "academic_details": academic_details
            }
        except Exception as e:
            logger.error(f"Error getting academic summary: {e}")
            return {}
    
    def _get_attendance_rank(self, user_id: str, department: str) -> int:
        """Get attendance rank within department"""
        try:
            dept_students = self.student_data_df[self.student_data_df['department'] == department]
            student_attendance = self.student_data_df[self.student_data_df['student_id'] == user_id]['attendance'].iloc[0]
            
            rank = (dept_students['attendance'] > student_attendance).sum() + 1
            return int(rank)
        except Exception as e:
            logger.error(f"Error calculating attendance rank: {e}")
            return 0
    
    def _get_department_rank(self, user_id: str, department: str) -> int:
        """Get overall rank within department based on CGPA"""
        try:
            dept_students = self.student_data_df[self.student_data_df['department'] == department]
            student_cgpa = self.student_data_df[self.student_data_df['student_id'] == user_id]['cgpa'].iloc[0]
            
            rank = (dept_students['cgpa'] > student_cgpa).sum() + 1
            return int(rank)
        except Exception as e:
            logger.error(f"Error calculating department rank: {e}")
            return 0
    
    def _handle_link_search_query(self, query: str, context: str = "") -> Dict[str, Any]:
        """Handle link search queries using ACP-links.csv"""
        try:
            if self.acp_links_df.empty:
                return {
                    "type": "link_search",
                    "message": "Link search service is currently unavailable.",
                    "error": "No link data loaded"
                }
            
            # Use TF-IDF for similarity matching with ACP links
            vectorizer = TfidfVectorizer()
            
            # Prepare text for matching - combine page names and links
            search_texts = []
            for _, row in self.acp_links_df.iterrows():
                page_name = str(row['Page Name']) if pd.notna(row['Page Name']) else ""
                link_text = str(row['Webpage Links / Website Link']) if pd.notna(row['Webpage Links / Website Link']) else ""
                combined_text = f"{page_name} {link_text}".lower()
                search_texts.append(combined_text)
            
            # Add user query
            all_texts = [query.lower()] + search_texts
            
            # Fit and transform
            tfidf_matrix = vectorizer.fit_transform(all_texts)
            
            # Calculate similarities
            similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
            
            # Find best matches
            best_matches = []
            for i, similarity in enumerate(similarities):
                if similarity > 0.1:  # Lower threshold for broader matching
                    best_matches.append((i, similarity))
            
            # Sort by similarity score
            best_matches.sort(key=lambda x: x[1], reverse=True)
            
            if best_matches:
                # Get top 3 matches
                top_matches = best_matches[:3]
                response_matches = []
                
                for match_idx, similarity in top_matches:
                    link_row = self.acp_links_df.iloc[match_idx]
                    page_name = link_row['Page Name'] if pd.notna(link_row['Page Name']) else "Unnamed Page"
                    link_url = link_row['Webpage Links / Website Link'] if pd.notna(link_row['Webpage Links / Website Link']) else ""
                    
                    if link_url and link_url.strip():  # Only include if there's a valid URL
                        response_matches.append({
                            "page_name": page_name,
                            "url": link_url,
                            "similarity": float(similarity),
                            "description": f"Click here to access {page_name}"
                        })
                
                if response_matches:
                    primary_match = response_matches[0]
                    return {
                        "type": "link_search",
                        "message": f"Found {len(response_matches)} matching link(s) for '{query}':",
                        "primary_match": primary_match,
                        "all_matches": response_matches,
                        "confidence": primary_match["similarity"],
                        "redirect_url": primary_match["url"],
                        "suggestions": [f"Visit {match['page_name']}" for match in response_matches]
                    }
            
            # No matches found
            return {
                "type": "link_search",
                "message": f"I couldn't find a specific link for '{query}'. Here are some popular links you might be looking for:",
                "suggestions": [
                    "Digital Library",
                    "Student Portal",
                    "Results Portal",
                    "Time Tables",
                    "Placements",
                    "Library Resources"
                ]
            }
                
        except Exception as e:
            logger.error(f"Error handling link search query: {e}")
            return {"type": "error", "message": "Link search service temporarily unavailable"}
    
    def _handle_web_scraping_query(self, query: str, context: str = "") -> Dict[str, Any]:
        """Handle web scraping queries to fetch real-time information"""
        try:
            query_lower = query.lower()
            
            # Determine what to scrape based on query
            if any(keyword in query_lower for keyword in ['news', 'updates', 'announcements']):
                return self._scrape_college_news(query)
            elif any(keyword in query_lower for keyword in ['results', 'exam', 'grades']):
                return self._scrape_exam_results(query)
            elif any(keyword in query_lower for keyword in ['events', 'activities', 'programs']):
                return self._scrape_college_events(query)
            elif any(keyword in query_lower for keyword in ['notices', 'circulars']):
                return self._scrape_notices(query)
            else:
                # General scraping - try to find relevant URLs from ACP links
                return self._scrape_general_content(query)
                
        except Exception as e:
            logger.error(f"Error handling web scraping query: {e}")
            return {"type": "error", "message": "Web scraping service temporarily unavailable"}
    
    def _scrape_college_news(self, query: str) -> Dict[str, Any]:
        """Scrape college news and announcements"""
        try:
            # Get news from TKRCET website
            news_data = web_scraping_service.scrape_college_news()
            
            if news_data:
                latest_news = news_data[0]  # Get most recent news
                return {
                    "type": "web_scraping",
                    "scraping_type": "news",
                    "message": f"Here's the latest news from the college:",
                    "scraped_content": {
                        "title": latest_news.get('title', 'College News'),
                        "content": latest_news.get('content', ''),
                        "url": latest_news.get('url', ''),
                        "timestamp": latest_news.get('timestamp', ''),
                        "type": "news"
                    },
                    "confidence": 0.8,
                    "suggestions": [
                        "Show more news",
                        "Check exam results",
                        "View upcoming events"
                    ]
                }
            else:
                return {
                    "type": "web_scraping",
                    "scraping_type": "news",
                    "message": "I couldn't fetch the latest news at the moment. Please try again later or visit the college website directly.",
                    "suggestions": [
                        "Try again",
                        "Visit college website",
                        "Check other information"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Error scraping college news: {e}")
            return {"type": "error", "message": "Failed to fetch news"}
    
    def _scrape_exam_results(self, query: str) -> Dict[str, Any]:
        """Scrape exam results"""
        try:
            # Try to find results URLs from ACP links
            if not self.acp_links_df.empty:
                results_links = self.acp_links_df[
                    self.acp_links_df['Page Name'].str.contains('result|exam|cbt', case=False, na=False)
                ]
                
                if not results_links.empty:
                    results_url = results_links.iloc[0]['Webpage Links / Website Link']
                    if pd.notna(results_url) and results_url.startswith('http'):
                        results_data = web_scraping_service.scrape_exam_results(results_url)
                        
                        if results_data:
                            result_info = results_data[0]
                            return {
                                "type": "web_scraping",
                                "scraping_type": "results",
                                "message": f"Here's the latest exam results information:",
                                "scraped_content": {
                                    "title": result_info.get('title', 'Exam Results'),
                                    "content": result_info.get('content', ''),
                                    "url": result_info.get('url', ''),
                                    "timestamp": result_info.get('timestamp', ''),
                                    "type": "results"
                                },
                                "redirect_url": result_info.get('url', ''),
                                "confidence": 0.8,
                                "suggestions": [
                                    "Check specific results",
                                    "View result portal",
                                    "Get more details"
                                ]
                            }
            
            return {
                "type": "web_scraping",
                "scraping_type": "results",
                "message": "I couldn't fetch the latest exam results at the moment. Please visit the results portal directly.",
                "suggestions": [
                    "Visit results portal",
                    "Try again later",
                    "Check other information"
                ]
            }
                
        except Exception as e:
            logger.error(f"Error scraping exam results: {e}")
            return {"type": "error", "message": "Failed to fetch exam results"}
    
    def _scrape_college_events(self, query: str) -> Dict[str, Any]:
        """Scrape college events and activities"""
        try:
            # Try to find events URLs from ACP links
            if not self.acp_links_df.empty:
                events_links = self.acp_links_df[
                    self.acp_links_df['Page Name'].str.contains('event', case=False, na=False)
                ]
                
                if not events_links.empty:
                    events_url = events_links.iloc[0]['Webpage Links / Website Link']
                    if pd.notna(events_url) and events_url.startswith('http'):
                        events_data = web_scraping_service.scrape_events(events_url)
                        
                        if events_data:
                            event_info = events_data[0]
                            return {
                                "type": "web_scraping",
                                "scraping_type": "events",
                                "message": f"Here are the latest college events:",
                                "scraped_content": {
                                    "title": event_info.get('title', 'College Events'),
                                    "content": event_info.get('content', ''),
                                    "url": event_info.get('url', ''),
                                    "timestamp": event_info.get('timestamp', ''),
                                    "type": "events"
                                },
                                "redirect_url": event_info.get('url', ''),
                                "confidence": 0.8,
                                "suggestions": [
                                    "View all events",
                                    "Check event details",
                                    "Get more information"
                                ]
                            }
            
            return {
                "type": "web_scraping",
                "scraping_type": "events",
                "message": "I couldn't fetch the latest events at the moment. Please visit the events page directly.",
                "suggestions": [
                    "Visit events page",
                    "Try again later",
                    "Check other information"
                ]
            }
                
        except Exception as e:
            logger.error(f"Error scraping college events: {e}")
            return {"type": "error", "message": "Failed to fetch events"}
    
    def _scrape_notices(self, query: str) -> Dict[str, Any]:
        """Scrape college notices and circulars"""
        try:
            # Try to find notices URLs from ACP links
            if not self.acp_links_df.empty:
                notices_links = self.acp_links_df[
                    self.acp_links_df['Page Name'].str.contains('notice|notification|circular', case=False, na=False)
                ]
                
                if not notices_links.empty:
                    notices_url = notices_links.iloc[0]['Webpage Links / Website Link']
                    if pd.notna(notices_url) and notices_url.startswith('http'):
                        notices_data = web_scraping_service.scrape_content(notices_url, 'notices')
                        
                        if notices_data:
                            return {
                                "type": "web_scraping",
                                "scraping_type": "notices",
                                "message": f"Here are the latest notices and circulars:",
                                "scraped_content": {
                                    "title": notices_data.get('title', 'College Notices'),
                                    "content": notices_data.get('content', ''),
                                    "url": notices_url,
                                    "timestamp": notices_data.get('timestamp', ''),
                                    "type": "notices"
                                },
                                "redirect_url": notices_url,
                                "confidence": 0.8,
                                "suggestions": [
                                    "View all notices",
                                    "Check specific notices",
                                    "Get more details"
                                ]
                            }
            
            return {
                "type": "web_scraping",
                "scraping_type": "notices",
                "message": "I couldn't fetch the latest notices at the moment. Please visit the notices page directly.",
                "suggestions": [
                    "Visit notices page",
                    "Try again later",
                    "Check other information"
                ]
            }
                
        except Exception as e:
            logger.error(f"Error scraping notices: {e}")
            return {"type": "error", "message": "Failed to fetch notices"}
    
    def _scrape_general_content(self, query: str) -> Dict[str, Any]:
        """Scrape general content based on query"""
        try:
            # Try to find relevant URLs from ACP links based on query
            if not self.acp_links_df.empty:
                # Search for relevant links
                relevant_links = []
                query_words = query.lower().split()
                
                for _, row in self.acp_links_df.iterrows():
                    page_name = str(row['Page Name']).lower() if pd.notna(row['Page Name']) else ""
                    link_url = str(row['Webpage Links / Website Link']) if pd.notna(row['Webpage Links / Website Link']) else ""
                    
                    if any(word in page_name or word in link_url.lower() for word in query_words if len(word) > 3):
                        if link_url.startswith('http'):
                            relevant_links.append((page_name, link_url))
                
                if relevant_links:
                    # Scrape the first relevant link
                    page_name, url = relevant_links[0]
                    content = web_scraping_service.get_page_summary(url)
                    
                    if content:
                        return {
                            "type": "web_scraping",
                            "scraping_type": "general",
                            "message": f"Here's information about {page_name}:",
                            "scraped_content": content,
                            "redirect_url": url,
                            "confidence": 0.7,
                            "suggestions": [
                                "Get more details",
                                "Visit the page",
                                "Check related information"
                            ]
                        }
            
            return {
                "type": "web_scraping",
                "scraping_type": "general",
                "message": "I couldn't find specific information to scrape for your query. Please try being more specific or visit the relevant college pages directly.",
                "suggestions": [
                    "Try a more specific query",
                    "Search for links instead",
                    "Visit college website"
                ]
            }
                
        except Exception as e:
            logger.error(f"Error in general content scraping: {e}")
            return {"type": "error", "message": "Failed to scrape content"}
    
    def _handle_general_query(self, query: str, context: str = "") -> Dict[str, Any]:
        """Handle general queries using GenAI/RAG"""
        try:
            if self.qa_chain:
                # Use RAG for general queries
                result = self.qa_chain.run(query)
                return {
                    "type": "general",
                    "message": result,
                    "source": "rag"
                }
            else:
                # Fallback to simple response
                return {
                    "type": "general",
                    "message": "I understand your query. For more specific information, please visit our main portals or contact the administration.",
                    "source": "fallback"
                }
                
        except Exception as e:
            logger.error(f"Error handling general query: {e}")
            return {"type": "error", "message": "AI service temporarily unavailable"}
    
    def _handle_unknown_query(self, query: str) -> Dict[str, Any]:
        """Handle unknown queries with suggestions"""
        return {
            "type": "unknown",
            "message": "I'm not sure how to help with that. Here are some things I can assist you with:",
            "suggestions": [
                "Navigate to college portals",
                "Answer frequently asked questions",
                "Check your attendance and results",
                "Provide general college information"
            ]
        }
    
    def _log_query(self, query: str, query_type: str, response: Dict[str, Any]):
        """Log query for analytics using pandas"""
        try:
            # Create log entry
            log_entry = {
                'timestamp': datetime.now(),
                'query': query,
                'query_type': query_type,
                'response_type': response.get('type', 'unknown'),
                'confidence': response.get('confidence', 0.0),
                'user_satisfaction': None  # To be filled by user feedback
            }
            
            # In production, this would be stored in database
            # For now, we'll just log it
            logger.info(f"Query logged: {log_entry}")
            
        except Exception as e:
            logger.error(f"Error logging query: {e}")
    
    def get_analytics(self) -> Dict[str, Any]:
        """Generate comprehensive analytics using real data"""
        try:
            analytics = {
                "total_queries": 0,
                "query_types": {},
                "platform_usage": {},
                "response_times": {},
                "user_satisfaction": {},
                "popular_portals": {},
                "common_questions": {},
                "student_analytics": {},
                "department_analytics": {},
                "time_analytics": {}
            }
            
            # Query analytics
            if not self.query_analytics_df.empty:
                analytics["total_queries"] = len(self.query_analytics_df)
                analytics["query_types"] = self.query_analytics_df['query_type'].value_counts().to_dict()
                analytics["platform_usage"] = self.query_analytics_df['platform'].value_counts().to_dict()
                
                # Response time analytics
                analytics["response_times"] = {
                    "average": float(self.query_analytics_df['response_time'].mean()),
                    "median": float(self.query_analytics_df['response_time'].median()),
                    "min": float(self.query_analytics_df['response_time'].min()),
                    "max": float(self.query_analytics_df['response_time'].max())
                }
                
                # User satisfaction
                analytics["user_satisfaction"] = {
                    "average": float(self.query_analytics_df['user_satisfaction'].mean()),
                    "distribution": self.query_analytics_df['user_satisfaction'].value_counts().to_dict(),
                    "satisfaction_rate": float((self.query_analytics_df['user_satisfaction'] >= 4).mean() * 100)
                }
                
                # Time-based analytics
                self.query_analytics_df['timestamp'] = pd.to_datetime(self.query_analytics_df['timestamp'])
                self.query_analytics_df['hour'] = self.query_analytics_df['timestamp'].dt.hour
                self.query_analytics_df['day_of_week'] = self.query_analytics_df['timestamp'].dt.day_name()
                
                analytics["time_analytics"] = {
                    "peak_hours": self.query_analytics_df['hour'].value_counts().head(5).to_dict(),
                    "daily_distribution": self.query_analytics_df['day_of_week'].value_counts().to_dict(),
                    "queries_today": len(self.query_analytics_df[self.query_analytics_df['timestamp'].dt.date == pd.Timestamp.now().date()])
                }
            
            # Portal analytics
            if not self.portal_df.empty:
                analytics["popular_portals"] = self.portal_df['portal_name'].value_counts().to_dict()
            
            # FAQ analytics
            if not self.faq_df.empty:
                analytics["common_questions"] = self.faq_df['question'].value_counts().head(10).to_dict()
            
            # Student analytics
            if not self.student_data_df.empty:
                analytics["student_analytics"] = {
                    "total_students": len(self.student_data_df),
                    "average_attendance": float(self.student_data_df['attendance'].mean()),
                    "average_cgpa": float(self.student_data_df['cgpa'].mean()),
                    "fee_status_distribution": self.student_data_df['fee_status'].value_counts().to_dict(),
                    "year_distribution": self.student_data_df['year'].value_counts().to_dict()
                }
                
                # Department analytics
                dept_stats = self.student_data_df.groupby('department').agg({
                    'attendance': ['mean', 'count'],
                    'cgpa': 'mean',
                    'fee_status': lambda x: (x == 'paid').sum() / len(x) * 100
                }).round(2)
                
                analytics["department_analytics"] = {
                    "attendance_by_dept": dept_stats['attendance']['mean'].to_dict(),
                    "cgpa_by_dept": dept_stats['cgpa']['mean'].to_dict(),
                    "payment_rate_by_dept": dept_stats['fee_status'].to_dict(),
                    "student_count_by_dept": dept_stats['attendance']['count'].to_dict()
                }
            
            # Academic performance insights
            if not self.academic_records_df.empty:
                academic_insights = {
                    "total_academic_records": len(self.academic_records_df),
                    "average_sgpa": float(self.academic_records_df['sgpa'].mean()),
                    "completion_rate": float((self.academic_records_df['status'] == 'completed').mean() * 100),
                    "credits_distribution": {
                        "total_credits": int(self.academic_records_df['credits'].sum()),
                        "average_credits_per_semester": float(self.academic_records_df['credits'].mean())
                    }
                }
                analytics["academic_insights"] = academic_insights
            
            # Fee analytics
            if not self.fee_records_df.empty:
                fee_insights = {
                    "total_fee_collected": float(self.fee_records_df['paid_amount'].sum()),
                    "total_fee_due": float(self.fee_records_df['total_fee'].sum()),
                    "collection_rate": float((self.fee_records_df['paid_amount'].sum() / self.fee_records_df['total_fee'].sum()) * 100),
                    "outstanding_amount": float((self.fee_records_df['total_fee'] - self.fee_records_df['paid_amount']).sum()),
                    "payment_status_distribution": self.fee_records_df['status'].value_counts().to_dict()
                }
                analytics["fee_insights"] = fee_insights
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error generating analytics: {e}")
            return {"error": "Analytics unavailable", "details": str(e)}

# Global instance
chatbot_service = HybridChatbotService()
