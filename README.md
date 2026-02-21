# 📄 PaperTrail API

An AI-powered research assistant API that performs web research, remembers user preferences, and generates intelligent responses using **Gemini AI**, **Tavily Search**, and **Qdrant Cloud vector memory**.

---

## 🚀 Features

- ✅ AI-powered research using Gemini 2.5 Flash  
- ✅ Web search with Tavily API  
- ✅ Vector memory with Qdrant Cloud  
- ✅ User preference learning & recall  
- ✅ FastAPI backend with retry & fault tolerance  
- ✅ CORS enabled for frontend integration  

---

## 🧠 How It Works

1. User sends a research query.
2. API stores preferences (e.g., “I like Python”).
3. Past preferences are retrieved using vector search.
4. Tavily fetches web context.
5. Gemini generates a response using:
   - User preferences
   - Web context
   - Query intent

---

## 🏗️ Tech Stack

- **Backend:** FastAPI
- **LLM:** Google Gemini (via LangChain)
- **Search:** Tavily API
- **Vector DB:** Qdrant Cloud
- **Embeddings:** HuggingFace `all-MiniLM-L6-v2`
- **Retry Logic:** Tenacity
- **Environment Management:** python-dotenv

---

## 📂 Project Structure
```bash
papertrail-api/
│
├── client
├── server
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```


---

## 🏗️ Tech Stack

| Component | Technology |
|----------|------------|
| Backend | FastAPI |
| LLM | Google Gemini (LangChain) |
| Web Search | Tavily API |
| Vector Database | Qdrant Cloud |
| Embeddings | HuggingFace all-MiniLM-L6-v2 |
| Retry Logic | Tenacity |
| Config | python-dotenv |

---

## 🔑 Environment Setup

Create a `.env` file in the root directory:

```env
GOOGLE_GEMINI_API_KEY=your_gemini_key
TAVILY_API_KEY=your_tavily_key
QDRANT_URL=https://your-qdrant-cluster-url
QDRANT_API_KEY=your_qdrant_api_key
```

## ⚙️ Installation

### 1️⃣ Clone the repository

```bash
git clone https://github.com/your-username/papertrail-api.git
cd papertrail-api
```

### 2️⃣ Create virtual environment

```bash
python -m venv venv
```

### 3️⃣ Install dependencies
```bash
client: npm install
server: pip install -r requirements.txt
```

### ▶️ Run the Server
```bash
client: npm run dev
server: python main.py
``` 

Server will run at:

```bash
client: http://localhost:5173
server: http://localhost:8000
```

Interactive API docs:

```bash
Swagger_UI: http://localhost:8000/docs
```

