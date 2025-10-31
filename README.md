<div align="center">

# 🤖 Vietnamese RAG Chatbot

### Trợ lý ảo thông minh với công nghệ RAG & LangGraph

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Tính năng](#-tính-năng) • [Demo](#-demo) • [Cài đặt](#-cài-đặt) • [Sử dụng](#-sử-dụng) • [API](#-api-documentation) • [Contributing](#-contributing)

</div>

---

## 📋 Mục lục

- [Giới thiệu](#-giới-thiệu)
- [Tính năng](#-tính-năng)
- [Kiến trúc](#-kiến-trúc-hệ-thống)
- [Demo](#-demo)
- [Yêu cầu](#-yêu-cầu-hệ-thống)
- [Cài đặt](#-cài-đặt)
- [Cấu hình](#-cấu-hình)
- [Sử dụng](#-sử-dụng)
- [API Documentation](#-api-documentation)
- [Testing](#-testing)
- [Deployment](#-deployment)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)
- [Contact](#-liên-hệ)

---

## 🎯 Giới thiệu

**Vietnamese RAG Chatbot** là một hệ thống chatbot thông minh được xây dựng đặc biệt cho tiếng Việt, sử dụng công nghệ **RAG (Retrieval-Augmented Generation)** kết hợp với **LangGraph** để tạo ra trải nghiệm hội thoại tự nhiên và chính xác.

Dự án này giải quyết bài toán tìm kiếm thông tin sản phẩm, tư vấn khách hàng tự động với khả năng:
- 🔍 Tìm kiếm thông tin sản phẩm từ cơ sở dữ liệu vector
- 🌐 Tìm kiếm thông tin trên internet khi cần
- 🧠 Suy luận và trả lời dựa trên ngữ cảnh
- 💬 Duy trì lịch sử hội thoại

### 🎓 Use Cases

- **E-commerce**: Hỗ trợ khách hàng tìm kiếm và tư vấn sản phẩm
- **Customer Service**: Chatbot chăm sóc khách hàng 24/7
- **Knowledge Base**: Hệ thống tra cứu thông tin nội bộ
- **Education**: Trợ lý học tập thông minh

---

## ✨ Tính năng

### 🚀 Core Features

- ✅ **RAG với LangGraph**: Workflow phức tạp với multi-agent system
  - Language Detection
  - Query Rewriting
  - Intelligent Routing
  - Context Retrieval
  - Response Generation
  - Quality Evaluation

- ✅ **Vietnamese Embeddings**: Tối ưu hóa cho tiếng Việt
  - Sử dụng `keepitreal/vietnamese-sbert`
  - Vector similarity search với ChromaDB
  - Chunking thông minh cho văn bản tiếng Việt

- ✅ **LLM Integration**: Powered by Google Gemini
  - Gemini 2.0 Flash cho response generation
  - Context-aware responses
  - Streaming support (coming soon)

- ✅ **Authentication & Security**
  - JWT-based authentication
  - Secure password hashing (bcrypt)
  - Token refresh mechanism
  - Role-based access control (RBAC)

### 💻 Technical Features

- ✅ **Backend (FastAPI)**
  - RESTful API design
  - SQLAlchemy ORM
  - Pydantic validation
  - Async/await support
  - Comprehensive error handling
  - Request logging & monitoring

- ✅ **Frontend (Next.js 14)**
  - Server-side rendering (SSR)
  - TypeScript for type safety
  - Tailwind CSS styling
  - Zustand state management
  - React Markdown rendering
  - Responsive design

- ✅ **DevOps**
  - Docker & Docker Compose
  - Hot-reload development
  - Health checks
  - Persistent volumes
  - Environment-based configuration

---

## 🏗️ Kiến trúc Hệ thống

```mermaid
graph TB
    subgraph Frontend["Frontend Layer"]
        UI[Next.js UI]
        Store[Zustand Store]
    end

    subgraph Backend["Backend Layer"]
        API[FastAPI Server]
        Auth[JWT Auth]
        
        subgraph Agent["LangGraph Agent"]
            LD[Language Detector]
            QR[Query Rewriter]
            Router[Agent Router]
            Retriever[Context Retriever]
            Generator[Response Generator]
            Evaluator[Quality Evaluator]
            
            LD --> QR
            QR --> Router
            Router --> Retriever
            Retriever --> Generator
            Generator --> Evaluator
        end
    end

    subgraph Data["Data Layer"]
        VDB[(ChromaDB<br/>Vector Store)]
        DB[(SQLite<br/>Database)]
        Cache[Cache Layer]
    end

    subgraph External["External Services"]
        Gemini[Google Gemini<br/>LLM]
        SerpAPI[SerpAPI<br/>Search]
        Embed[Vietnamese SBERT<br/>Embeddings]
    end

    UI --> Store
    Store --> API
    API --> Auth
    API --> Agent
    Agent --> VDB
    Agent --> Gemini
    Agent --> SerpAPI
    Agent --> Embed
    API --> DB
    
    style Frontend fill:#e1f5ff
    style Backend fill:#fff4e1
    style Data fill:#f0f0f0
    style External fill:#ffe1f5
```

### 📊 Data Flow

```
User Query
    ↓
1. Language Detection → Detect Vietnamese/English
    ↓
2. Query Rewriting → Optimize search query
    ↓
3. Agent Routing → Product/Shop/General/Web
    ↓
4. Context Retrieval → Vector DB / Web Search
    ↓
5. Response Generation → Gemini LLM
    ↓
6. Quality Evaluation → Score & validate
    ↓
Response to User
```

---

## 📸 Demo

### Chat Interface
```
┌─────────────────────────────────────────────────────────┐
│  🏠 Vietnamese RAG Chatbot                    🔍 ⚙️ 👤  │
├─────────────────────────────────────────────────────────┤
│ ┌──────────┐                                            │
│ │ 💬 Chat 1│  📱 Nokia 3210 có giá bao nhiêu?          │
│ │ 💬 Chat 2│                                            │
│ │ 💬 Chat 3│  🤖 Nokia 3210 4G hiện có giá 1.490.000đ  │
│ │          │     Sản phẩm có các màu: Xanh, Vàng...    │
│ │          │     📍 Có sẵn tại cửa hàng Hoàng Mai      │
│ │  + New   │                                            │
│ └──────────┘  ┌────────────────────────────────────┐   │
│               │ Nhập tin nhắn...            [ Send ]│   │
│               └────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### Key Features Demo

1. **Product Search**: "Nokia 3210 giá bao nhiêu?"
2. **Store Location**: "Cửa hàng ở đâu?"
3. **Comparison**: "So sánh iPhone 15 và Samsung S24"
4. **Web Search**: "Tin tức công nghệ mới nhất"

---

## 💻 Yêu cầu Hệ thống

### Minimum Requirements
- **OS**: Linux, macOS, Windows (with WSL2)
- **Python**: 3.11+
- **Node.js**: 20+
- **Memory**: 4GB RAM
- **Disk**: 10GB free space
- **Docker**: 20.10+ (optional)

### Recommended
- **Memory**: 8GB+ RAM
- **Disk**: 20GB+ SSD
- **GPU**: CUDA-compatible (optional, for faster embeddings)

---

## 🚀 Cài đặt

### Option 1: Docker (Khuyến nghị) ⭐

Docker setup cung cấp môi trường nhất quán và dễ dàng nhất.

```bash
# 1. Clone repository
git clone https://github.com/trngthnh369/vietnamese-rag-chatbot.git
cd vietnamese-rag-chatbot

# 2. Cấu hình environment variables
cp backend/.env.example backend/.env
# Chỉnh sửa backend/.env với API keys của bạn

# 3. Khởi động với Docker Compose
docker-compose up --build

# Hoặc sử dụng Makefile commands
make dev              # Start development mode
make logs-dev         # View logs
make backend-restart  # Restart backend
make down            # Stop all services
```

**URLs sau khi khởi động:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Manual Installation

#### Backend Setup

```bash
cd backend

# Tạo virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Cài đặt dependencies
pip install -r requirements.txt

# Cấu hình .env
cp .env.example .env
nano .env  # Chỉnh sửa với API keys

# Khởi tạo database
python scripts/init_db.py

# Build vector database
# Đặt file CSV vào data/raw/hoanghamobile.csv trước
python scripts/build_vector_db.py

# Chạy server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
cd frontend

# Cài đặt dependencies
npm install

# Cấu hình .env
cp .env.local.example .env.local
nano .env.local

# Chạy development server
npm run dev
```

---

## ⚙️ Cấu hình

### Backend Configuration (`backend/.env`)

```env
# ======================
# API Keys (REQUIRED)
# ======================
GEMINI_API_KEY=your_gemini_api_key_here
SERPAPI_API_KEY=your_serpapi_key_here  # Optional

# ======================
# Security
# ======================
SECRET_KEY=your-super-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# ======================
# Database
# ======================
DATABASE_URL=sqlite:///./chatbot.db
# PostgreSQL: postgresql://user:pass@localhost/dbname

# ======================
# Vector Database
# ======================
VECTOR_DB_PATH=./vector_db
EMBEDDING_MODEL=keepitreal/vietnamese-sbert
CHUNK_SIZE=500
CHUNK_OVERLAP=50

# ======================
# CORS
# ======================
CORS_ORIGINS=http://localhost:3000

# ======================
# Logging
# ======================
LOG_LEVEL=DEBUG
LOG_FILE=logs/app.log
```

### Frontend Configuration (`frontend/.env.local`)

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000

# Application
NEXT_PUBLIC_APP_NAME=AI Chatbot
NEXT_PUBLIC_APP_VERSION=1.0.0
```

### Lấy API Keys

1. **Gemini API Key** (Required)
   - Truy cập: https://makersuite.google.com/app/apikey
   - Tạo API key mới
   - Copy vào `GEMINI_API_KEY`

2. **SerpAPI Key** (Optional - for web search)
   - Truy cập: https://serpapi.com/
   - Sign up và lấy free API key
   - Copy vào `SERPAPI_API_KEY`

---

## 📖 Sử dụng

### 1. Khởi động Hệ thống

```bash
# Với Docker
docker-compose up -d

# Hoặc manual
# Terminal 1: Backend
cd backend && uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend && npm run dev
```

### 2. Đăng ký Tài khoản

Truy cập http://localhost:3000/register

```json
{
  "email": "user@example.com",
  "username": "demo_user",
  "password": "secure_password_123",
  "full_name": "Nguyen Van A"
}
```

### 3. Sử dụng Chatbot

**Ví dụ queries:**

```
🔍 Tìm kiếm sản phẩm:
"Nokia 3210 có giá bao nhiêu?"
"Điện thoại Samsung dưới 5 triệu"
"iPhone 15 Pro Max có những màu nào?"

📍 Thông tin cửa hàng:
"Cửa hàng ở đâu?"
"Giờ mở cửa?"
"Số điện thoại liên hệ?"

🌐 Tìm kiếm web:
"Tin tức công nghệ mới nhất"
"Review iPhone 15"
"So sánh smartphone 2024"

💬 Tổng hợp:
"So sánh Nokia 3210 và Nokia 5310, cửa hàng nào gần nhất?"
```

### 4. Build Vector Database với Data Mới

```bash
cd backend

# Đặt file CSV vào data/raw/
cp your_products.csv data/raw/hoanghamobile.csv

# Format CSV yêu cầu:
# title, current_price, product_specs, product_promotion, color_options

# Build vector database
python scripts/build_vector_db.py
```

---

## 📚 API Documentation

### Authentication Endpoints

#### POST `/api/v1/auth/register`
Đăng ký người dùng mới

**Request:**
```json
{
  "email": "user@example.com",
  "username": "user123",
  "password": "password123",
  "full_name": "Nguyen Van A"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "user123",
  "full_name": "Nguyen Van A",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-01T00:00:00"
}
```

#### POST `/api/v1/auth/login`
Đăng nhập

**Request:**
```json
{
  "username": "user123",
  "password": "password123"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

#### POST `/api/v1/auth/refresh`
Refresh access token

**Request:**
```json
{
  "refresh_token": "eyJhbGc..."
}
```

### Chat Endpoints

#### POST `/api/v1/chat/chat`
Gửi tin nhắn

**Headers:**
```
Authorization: Bearer {access_token}
```

**Request:**
```json
{
  "message": "Nokia 3210 giá bao nhiêu?",
  "conversation_id": 1
}
```

**Response:** `200 OK`
```json
{
  "message": "Nokia 3210 4G hiện có giá 1.490.000đ...",
  "conversation_id": 1,
  "metadata": {
    "routing": "product_agent",
    "sources": ["vector_db"],
    "execution_time": 1.23
  }
}
```

#### GET `/api/v1/chat/conversations`
Lấy danh sách cuộc trò chuyện

**Response:**
```json
{
  "conversations": [
    {
      "id": 1,
      "title": "Cuộc trò chuyện 1",
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T01:00:00",
      "messages": []
    }
  ],
  "total": 1
}
```

### Interactive API Docs

Swagger UI: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

### Frontend Tests

```bash
cd frontend

# Run tests
npm test

# Run with coverage
npm test -- --coverage

# Run in watch mode
npm test -- --watch
```

### Integration Tests

```bash
# Test full workflow
python backend/scripts/test_workflow.py
```

---

## 🚢 Deployment

### Production Docker

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Start production services
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Environment Variables for Production

```env
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO
DATABASE_URL=postgresql://user:pass@db:5432/chatbot
CORS_ORIGINS=https://yourdomain.com
```

### Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Response
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "production"
}
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. "Failed to load embedding model"

**Cause**: Model chưa được download hoặc không có internet

**Solution:**
```bash
# Download model manually
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('keepitreal/vietnamese-sbert')"
```

#### 2. "Database not found"

**Solution:**
```bash
cd backend
python scripts/init_db.py
```

#### 3. "Vector DB empty"

**Solution:**
```bash
cd backend
python scripts/build_vector_db.py
```

#### 4. CORS errors

**Solution:** Kiểm tra `CORS_ORIGINS` trong backend/.env
```env
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

#### 5. Port already in use

**Solution:**
```bash
# Kill process using port 8000
lsof -ti:8000 | xargs kill -9

# Or change port in docker-compose.yml
```

### Debug Mode

```bash
# Backend debug logs
cd backend
LOG_LEVEL=DEBUG uvicorn app.main:app --reload

# Frontend debug
cd frontend
npm run dev -- --debug
```

---

## 🤝 Contributing

Chúng tôi hoan nghênh mọi đóng góp! 

### Development Workflow

1. **Fork** repository
2. **Clone** fork của bạn
3. **Create** feature branch
   ```bash
   git checkout -b feature/amazing-feature
   ```
4. **Commit** changes
   ```bash
   git commit -m "Add amazing feature"
   ```
5. **Push** to branch
   ```bash
   git push origin feature/amazing-feature
   ```
6. **Open** Pull Request

### Code Style

- **Python**: Follow PEP 8, use `black` formatter
- **TypeScript**: Follow ESLint rules
- **Commit**: Conventional Commits format

### Testing Requirements

- Tất cả tests phải pass
- Coverage phải > 80%
- Code phải được format

---

## 📄 License

Dự án này được phân phối dưới giấy phép MIT. Xem file [LICENSE](LICENSE) để biết thêm chi tiết.

---

## 👥 Liên hệ

**Author**: Truong Thinh Nguyen

- 📧 Email: truongthinhnguyen30303@gmail.com
- 🐙 GitHub: [@trngthnh369](https://github.com/trngthnh369)
- 💼 LinkedIn: [linkedin.com/trngthnh369]

### Project Links

- 📁 Repository: [github.com/trngthnh369/vietnamese-rag-chatbot]
- 🐛 Issues: [github.com/trngthnh369/vietnamese-rag-chatbot/issues]
- 📖 Documentation: [Link to docs]

---

## 🙏 Acknowledgments

- **LangGraph**: For amazing agent orchestration framework
- **Google Gemini**: For powerful LLM capabilities
- **Vietnamese SBERT**: For Vietnamese language embeddings
- **FastAPI**: For excellent API framework
- **Next.js**: For modern React framework

---

## 📊 Project Stats

![GitHub stars](https://img.shields.io/github/stars/trngthnh369/vietnamese-rag-chatbot?style=social)
![GitHub forks](https://img.shields.io/github/forks/trngthnh369/vietnamese-rag-chatbot?style=social)
![GitHub issues](https://img.shields.io/github/issues/trngthnh369/vietnamese-rag-chatbot)
![GitHub pull requests](https://img.shields.io/github/issues-pr/trngthnh369/vietnamese-rag-chatbot)

---

<div align="center">

Made with ❤️ by Truong Thinh Nguyen

⭐ Star this repo if you find it helpful!

</div>