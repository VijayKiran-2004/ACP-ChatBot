# AI-Powered College Chatbot

A comprehensive conversational chatbot system designed for college websites to provide seamless navigation, student assistance, and administrative support using Google Gemini AI.

## 🚀 Features

### Core Functionality
- **Intelligent Navigation**: Guide users to correct portals and information quickly
- **FAQ System**: Answer frequently asked questions automatically
- **Personalized Assistance**: Access student-specific data (attendance, results, fees) after authentication
- **Multi-Platform Support**: Web interface, WhatsApp, and Telegram integration
- **Multilingual Support**: English + regional language support
- **Document Processing**: RAG system with Word, Excel, and PDF document processing
- **Admin Dashboard**: Analytics, feedback management, and system monitoring

### AI Capabilities
- **Google Gemini Integration**: Advanced AI responses using Gemini API
- **Hybrid Approach**: Combines rule-based navigation with AI-powered responses
- **Context-Aware**: Maintains conversation context and provides relevant suggestions
- **Document RAG**: Retrieval-Augmented Generation from college documents
- **Intent Classification**: Smart query routing and response generation

### Student Features
- **Personal Dashboard**: Attendance, results, fee status, and notifications
- **Portal Browser**: Easy access to all college portals
- **Academic Information**: Course schedules, exam timetables, and academic records
- **Notification System**: Real-time updates and reminders
- **Profile Management**: Update personal information and preferences

### Admin Features
- **Analytics Dashboard**: Query analytics, user engagement, and performance metrics
- **Content Management**: Manage FAQs, portals, and knowledge base
- **User Management**: Student registration and profile management
- **System Monitoring**: Health checks and performance monitoring
- **Feedback Management**: Review and respond to user feedback

## 🏗️ Architecture

### Backend (FastAPI + Python)
```
backend/
├── app/
│   └── routers/
│       ├── auth.py          # Authentication & user management
│       ├── chat.py          # Chatbot API endpoints
│       ├── admin.py         # Admin dashboard & management
│       └── erp.py           # ERP integration & student data
├── core/
│   ├── auth.py              # JWT authentication
│   ├── config.py            # Configuration settings
│   └── database.py          # Database models & utilities
├── services/
│   ├── chatbot_service.py   # Main chatbot logic
│   └── gemini_service.py    # Google Gemini AI integration
├── utils/
│   └── document_processor.py # Document processing utilities
└── main.py                  # FastAPI application
```

### Frontend (React + Modern UI)
```
frontend/
├── src/
│   ├── components/          # React components
│   ├── contexts/           # React contexts (Auth, Chat)
│   ├── services/           # API services
│   └── styles/             # Styled components
├── public/                 # Static assets
└── package.json           # Dependencies
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL (optional, uses pandas for demo)
- Google Gemini API key

### Backend Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd college-chatbot
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
```bash
cp env_template.txt .env
# Edit .env with your configuration
```

4. **Configure Gemini API**
```bash
# Add your Gemini API key to .env
GEMINI_API_KEY=your-gemini-api-key-here
```

5. **Run the backend**
```bash
cd backend
python main.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Install dependencies**
```bash
cd frontend
npm install
```

2. **Start the development server**
```bash
npm start
```

The frontend will be available at `http://localhost:3000`

## 📊 Data Integration

The system automatically processes documents in the `data/` directory:

- **Word Documents (.docx)**: Extracted text for knowledge base
- **Excel Files (.xlsx/.xls)**: Structured data for students, alumni, projects
- **PDF Files**: Document content for RAG system

### Supported Data Types
- Student datasets
- Alumni information
- Project data
- Academic documents
- Administrative forms

## 🔧 Configuration

### Environment Variables

```env
# AI Configuration
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-1.5-flash
GEMINI_TEMPERATURE=0.7

# Database
DATABASE_URL=postgresql://user:password@localhost/college_chatbot

# Authentication
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# External APIs
ERP_API_URL=https://your-erp-api.com
TELEGRAM_BOT_TOKEN=your-telegram-token
WHATSAPP_BUSINESS_TOKEN=your-whatsapp-token
```

### API Endpoints

#### Authentication
- `POST /api/auth/login` - User login
- `GET /api/auth/profile` - Get user profile
- `GET /api/auth/me` - Current user info

#### Chat
- `POST /api/chat/message` - Send message to chatbot
- `GET /api/chat/suggestions` - Get query suggestions
- `GET /api/chat/portals` - Get available portals
- `GET /api/chat/faq` - Get FAQ entries

#### ERP Integration
- `GET /api/erp/attendance` - Student attendance
- `GET /api/erp/results` - Exam results
- `GET /api/erp/fees` - Fee status
- `GET /api/erp/schedule` - Course schedule
- `GET /api/erp/notifications` - Student notifications

#### Admin
- `GET /api/admin/dashboard` - Admin dashboard
- `GET /api/admin/analytics` - Detailed analytics
- `POST /api/admin/faq` - Add FAQ entry
- `GET /api/admin/system/health` - System health

## 🎯 Usage Examples

### Basic Chat Interaction
```javascript
// Send a message to the chatbot
const response = await chatAPI.sendMessage({
  message: "How do I check my attendance?",
  user_id: "S001",
  platform: "web"
});
```

### Student Data Access
```javascript
// Get student attendance
const attendance = await erpAPI.getAttendance();

// Get exam results
const results = await erpAPI.getResults(3); // Semester 3

// Get fee status
const fees = await erpAPI.getFees();
```

### Admin Analytics
```javascript
// Get dashboard data
const dashboard = await adminAPI.getDashboard();

// Get detailed analytics
const analytics = await adminAPI.getDetailedAnalytics({
  start_date: "2024-01-01",
  end_date: "2024-01-31"
});
```

## 🔍 Query Types

The chatbot intelligently handles different types of queries:

1. **Navigation Queries**: "Show me the student portal", "Where can I check results?"
2. **FAQ Queries**: "How to check attendance?", "What are admission requirements?"
3. **Personal Queries**: "My attendance", "My fee status", "My results"
4. **Academic Queries**: "Course schedule", "Exam timetable", "Syllabus"
5. **Administrative Queries**: "Admission process", "Fee payment", "Document requirements"

## 🚀 Deployment

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up -d
```

### Production Configuration
1. Set up PostgreSQL database
2. Configure environment variables
3. Set up reverse proxy (Nginx)
4. Enable SSL certificates
5. Configure monitoring and logging

## 📈 Analytics & Monitoring

The system provides comprehensive analytics:

- **Query Analytics**: Most asked questions, response times
- **User Engagement**: Session duration, return rates
- **Performance Metrics**: Response accuracy, system health
- **Content Analytics**: Popular portals, FAQ effectiveness

## 🔒 Security Features

- JWT-based authentication
- Role-based access control
- Input validation and sanitization
- Rate limiting and abuse prevention
- Secure API endpoints

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## 🔮 Future Enhancements

- Voice-enabled chatbot with speech-to-text
- Integration with Learning Management Systems (LMS)
- AI-driven career counseling module
- Predictive alerts for attendance and deadlines
- Mobile app development
- Advanced analytics and reporting

---

**Built with ❤️ for modern college education**