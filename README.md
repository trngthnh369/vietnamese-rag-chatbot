# Vietnamese RAG Chatbot

Hệ thống chatbot thông minh sử dụng RAG (Retrieval-Augmented Generation) và LangGraph cho tiếng Việt.

## 🌟 Tính năng

- ✅ **RAG với LangGraph**: Kiến trúc agent workflow phức tạp
- ✅ **Embeddings tiếng Việt**: Sử dụng Vietnamese SBERT
- ✅ **Vector Database**: ChromaDB cho tìm kiếm nhanh
- ✅ **Authentication**: JWT-based với FastAPI
- ✅ **Modern UI**: Next.js 14 với Tailwind CSS
- ✅ **Docker Support**: Container hóa hoàn chỉnh
- ✅ **Multi-Agent System**: Query rewriting, routing, evaluation

## 🏗️ Kiến trúc

```
┌─────────────────────────────────────────────────┐
│                   Frontend                       │
│            Next.js 14 + TypeScript              │
└──────────────────┬──────────────────────────────┘
                   │ REST API
┌──────────────────▼──────────────────────────────┐
│                  Backend                         │
│              FastAPI + Python                    │
├──────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────┐    │
│  │         LangGraph Agent                 │    │
│  │  - Language Detection                   │    │
│  │  - Query Rewriting                      │    │
│  │  - Agent Routing                        │    │
│  │  - Context Retrieval                    │    │
│  │  - Response Generation                  │    │
│  │  - Quality Evaluation                   │    │
│  └─────────────────────────────────────────┘    │
│                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │ Vector   │  │  Gemini  │  │ SerpAPI  │      │
│  │   DB     │  │   API    │  │  Search  │      │
│  └──────────┘  └──────────┘  └──────────┘      │
└──────────────────────────────────────────────────┘
```

## 📋 Yêu cầu hệ thống

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (tùy chọn)
- 4GB RAM minimum
- 10GB disk space

## 🚀 Cài đặt

### 1. Clone repository

```bash
git clone <repository-url>
cd vietnamese-rag-chatbot
```

### 2. Cài đặt Backend

```bash
cd backend

# Tạo virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# hoặc
venv\Scripts\activate  # Windows

# Cài đặt dependencies
pip install -r requirements.txt

# Copy và cấu hình .env
cp .env.example .env
# Chỉnh sửa .env với API keys của bạn

# Khởi tạo database
python scripts/init_db.py

# Build vector database
# Đặt file CSV vào data/raw/hoanghamobile.csv
python scripts/build_vector_db.py
```

### 3. Cài đặt Frontend

```bash
cd ../frontend

# Cài đặt dependencies
npm install

# Copy và cấu hình .env
cp .env.local.example .env.local
# Chỉnh sửa .env.local với API URL
```

### 4. Chạy ứng dụng

#### Development Mode

Terminal 1 - Backend:
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Terminal 2 - Frontend:
```bash
cd frontend
npm run dev
```

#### Development với Docker (Khuyến nghị)

```bash
# Khởi động development environment
make dev
# hoặc
docker-compose up --build

# Xem logs real-time
make logs-dev
# hoặc chỉ backend
make logs-backend
# hoặc chỉ frontend
make logs-frontend

# Restart services khi cần
make backend-restart
make frontend-restart

# Dừng services
make down

# Xóa tất cả và bắt đầu lại (cẩn thận!)
make reset
```

**Lưu ý Development:**
- Hot-reload được bật cho cả backend và frontend
- Code changes sẽ tự động reflect mà không cần rebuild
- Logs được output trực tiếp ra console
- Vector database và SQLite database được persist qua container restarts
- Port 8000 (Backend API), Port 3000 (Frontend) được expose

#### Production với Docker

```bash
# Build và chạy tất cả services
docker-compose -f docker-compose.prod.yml up -d

# Xem logs
docker-compose -f docker-compose.prod.yml logs -f

# Dừng services
docker-compose -f docker-compose.prod.yml down
```

## 🔧 Cấu hình

### Backend (.env)

```env
# API Keys
GEMINI_API_KEY=your_gemini_api_key
SERPAPI_API_KEY=your_serpapi_key  # Optional

# Security
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database
DATABASE_URL=sqlite:///./chatbot.db

# Vector Database
VECTOR_DB_PATH=./vector_db
EMBEDDING_MODEL=keepitreal/vietnamese-sbert
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📚 API Documentation

Sau khi chạy backend, truy cập:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Endpoints chính

#### Authentication
- `POST /api/v1/auth/register` - Đăng ký
- `POST /api/v1/auth/login` - Đăng nhập
- `POST /api/v1/auth/refresh` - Refresh token

#### Chat
- `POST /api/v1/chat/chat` - Gửi tin nhắn
- `GET /api/v1/chat/conversations` - Danh sách cuộc trò chuyện
- `GET /api/v1/chat/conversations/{id}` - Chi tiết cuộc trò chuyện
- `DELETE /api/v1/chat/conversations/{id}` - Xóa cuộc trò chuyện

## 🎯 Sử dụng

1. **Đăng ký tài khoản**: Truy cập http://localhost:3000/register
2. **Đăng nhập**: Sử dụng thông tin đã đăng ký
3. **Bắt đầu chat**: Tạo cuộc trò chuyện mới
4. **Hỏi câu hỏi**: 
   - Thông tin sản phẩm: "Nokia 3210 giá bao nhiêu?"
   - Địa chỉ cửa hàng: "Cửa hàng ở đâu?"
   - So sánh: "So sánh iPhone 15 và Samsung S24"

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest tests/
```

### Frontend Tests

```bash
cd frontend
npm test
```

## 📦 Build Production

### Backend

```bash
cd backend
docker build -t rag-chatbot-backend .
```

### Frontend

```bash
cd frontend
npm run build
docker build -t rag-chatbot-frontend .
```

## 🛠️ Công nghệ sử dụng

### Backend
- **FastAPI**: Modern Python web framework
- **LangGraph**: Agent workflow orchestration
- **Google Gemini**: LLM for response generation
- **Sentence Transformers**: Vietnamese embeddings
- **ChromaDB**: Vector database
- **SQLAlchemy**: ORM
- **JWT**: Authentication

### Frontend
- **Next.js 14**: React framework
- **TypeScript**: Type safety
- **Tailwind CSS**: Styling
- **Zustand**: State management
- **Axios**: HTTP client
- **React Markdown**: Message rendering

## 📂 Cấu trúc thư mục

```
vietnamese-rag-chatbot/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # API endpoints
│   │   ├── core/            # Security, database
│   │   ├── models/          # Database models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # Business logic
│   │   └── utils/           # Utilities
│   ├── scripts/             # Setup scripts
│   ├── data/                # Data files
│   ├── vector_db/           # Vector database
│   └── tests/               # Tests
├── frontend/
│   ├── src/
│   │   ├── app/             # Next.js pages
│   │   ├── components/      # React components
│   │   ├── hooks/           # Custom hooks
│   │   ├── lib/             # Utilities
│   │   └── types/           # TypeScript types
│   └── public/              # Static files
└── docker-compose.yml       # Docker orchestration
```

## 🐛 Troubleshooting

### Backend không kết nối được
- Kiểm tra GEMINI_API_KEY trong .env
- Đảm bảo port 8000 không bị chiếm dụng

### Vector database trống
- Chạy lại `python scripts/build_vector_db.py`
- Kiểm tra file CSV có đúng format không

### Frontend không gọi được API
- Kiểm tra NEXT_PUBLIC_API_URL
- Kiểm tra CORS settings trong backend

## 📝 Giấy phép

MIT License

## 👥 Đóng góp

Mọi đóng góp đều được chào đón! Vui lòng tạo issue hoặc pull request.

## 📧 Liên hệ

- Email: truongthinhnguyen30303@gmail.com
- GitHub: [github.com/trngthnh369]

## 🙏 Credits

- Vietnamese SBERT: keepitreal/vietnamese-sbert
- LangGraph: LangChain team
- Icons: Lucide React