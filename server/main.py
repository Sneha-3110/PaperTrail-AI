import os
import time
import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential

os.environ["HF_HOME"] = "D:/huggingface_cache"
os.environ["TRANSFORMERS_CACHE"] = "D:/huggingface_cache"
os.environ["HF_HUB_CACHE"] = "D:/huggingface_cache"

# AI Libraries
from langchain_google_genai import ChatGoogleGenerativeAI, HarmBlockThreshold, HarmCategory
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_huggingface import HuggingFaceEmbeddings

# Qdrant
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.models import (
    PointStruct,
    VectorParams,
    Distance,
    Filter,
    FieldCondition,
    MatchValue,
)


# Load environment variables
load_dotenv()

# ---------------- FastAPI ---------------- #
app = FastAPI(title="PaperTrail API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# print(QdrantClient)
# print(dir(QdrantClient))

# ---------------- Embeddings ---------------- #
print("📥 Loading embedding model...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")  # 384 dims

# ---------------- Qdrant Cloud ---------------- #
qdrant = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY"),
)

COLLECTION_NAME = "user_preferences_v3"

# Ensure collection exists
if not qdrant.collection_exists(COLLECTION_NAME):
    print(f"Creating collection: {COLLECTION_NAME}")
    qdrant.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=384, distance=Distance.COSINE),
    )
    
    # Create an index for 'user_id' so we can filter by it later
    qdrant.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="user_id",
        field_schema=models.PayloadSchemaType.KEYWORD,
    )
    print("✅ Payload index created for user_id")

# ---------------- Tavily Search ---------------- #
if not os.getenv("TAVILY_API_KEY"):
    print("⚠️ WARNING: TAVILY_API_KEY not found!")

tavily_tool = TavilySearchResults(
    max_results=3,
    include_answer=True,
    include_raw_content=True,
)

# ---------------- Gemini LLM ---------------- #
if not os.getenv("GOOGLE_GEMINI_API_KEY"):
    print("⚠️ WARNING: GOOGLE_GEMINI_API_KEY not found!")

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.3,
    google_api_key=os.getenv("GOOGLE_GEMINI_API_KEY"),
    safety_settings={
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    }
)

# ---------------- Memory Functions ---------------- #
def save_memory(user_id: str, text: str):
    """Save user preferences into Qdrant."""
    keywords = ["prefer", "like", "love", "hate", "use", "don't use"]

    if any(k in text.lower() for k in keywords):
        vector = embeddings.embed_query(text)

        qdrant.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                PointStruct(
                    id=int(time.time() * 1000),
                    vector=vector,
                    payload={"user_id": user_id, "text": text},
                )
            ],
        )
        print(f"💾 Saved preference for {user_id}")


def get_memory(user_id: str, query: str):
    """Retrieve relevant past preferences using new Qdrant API."""
    vector = embeddings.embed_query(query)

    try:
        results = qdrant.query_points(
            collection_name=COLLECTION_NAME,
            query=vector,
            limit=2,
            with_payload=True,
            query_filter=Filter(
                must=[
                    FieldCondition(
                        key="user_id",
                        match=MatchValue(value=user_id),
                    )
                ]
            ),
        )

        memories = [
            point.payload["text"]
            for point in results.points
            if point.payload
        ]

        return "\n".join(memories)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Qdrant query error: {e}")

# ---------------- Request Model ---------------- #
class ResearchRequest(BaseModel):
    query: str
    mode: str = "quick"
    user_id: str = "default_user"

# ---------------- Retry Wrapper ---------------- #
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=8))
def call_ai_with_retry(messages):
    return llm.invoke(messages)

# ---------------- API Endpoint ---------------- #
# @app.post("/api/research")
# async def research_endpoint(request: ResearchRequest):
#     try:
#         # 1️⃣ Save user preference
#         save_memory(request.user_id, request.query)

#         # 2️⃣ Retrieve memory
#         past_preferences = get_memory(request.user_id, request.query)
#         print(f"🧠 Memory: {past_preferences}")

#         if request.mode == "quick":
#             # 3️⃣ Web search
#             search_docs = tavily_tool.invoke(request.query)
#             context_text = "\n".join([d["content"] for d in search_docs])

#             # 4️⃣ Prompt
#             system_prompt = f"""
# You are a Senior Research Engineer.

# USER MEMORY:
# {past_preferences}

# WEB CONTEXT:
# {context_text}

# INSTRUCTIONS:
# Answer the user's question.
# Respect their preferences (e.g., if they like Python, use Python).
# """

#             messages = [
#                 SystemMessage(content=system_prompt),
#                 HumanMessage(content=request.query),
#             ]

#             # 5️⃣ LLM response
#             ai_msg = call_ai_with_retry(messages)

#             return {
#                 "answer": ai_msg.content,
#                 "sources": [d["url"] for d in search_docs],
#                 "cost": 0.0002,
#                 "latency": 1.2,
#             }

#     except Exception as e:
#         print(f"❌ Error: {e}")
#         raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/research")
async def research_endpoint(request: ResearchRequest):
    try:
        start_time = time.time()
        
        # 1. Memory Retrieval
        save_memory(request.user_id, request.query)
        past_preferences = get_memory(request.user_id, request.query)
        print(f"🧠 Context: {past_preferences}")

        if request.mode == "quick":
            # --- QUICK MODE (Simple RAG) ---
            search_docs = tavily_tool.invoke(request.query)
            context_text = "\n".join([d['content'] for d in search_docs])
            
            system_prompt = f"""
            You are a Senior Research Engineer.
            USER MEMORY: {past_preferences}
            CONTEXT: {context_text}
            """
            
            messages = [SystemMessage(content=system_prompt), HumanMessage(content=request.query)]
            ai_msg = call_ai_with_retry(messages)
            
            return {
                "answer": ai_msg.content,
                "sources": [d['url'] for d in search_docs],
                "cost": 0.0002,
                "latency": round(time.time() - start_time, 2)
            }

        elif request.mode == "deep":
            # --- DEEP MODE (Iterative Research Loop) ---
            print("🕵️‍♂️ Starting Deep Research...")
            
            # Iteration 1: Broad Search
            search_q1 = f"{request.query} technical details trade-offs"
            docs_1 = tavily_tool.invoke(search_q1)
            
            # Iteration 2: Targeted Search (Simulating "Reasoning")
            # In a real app, an LLM would decide this query. For hackathon, we append 'code examples' or 'benchmark'.
            search_q2 = f"{request.query} code examples performance benchmarks"
            docs_2 = tavily_tool.invoke(search_q2)
            
            # Combine all findings
            all_docs = docs_1 + docs_2
            unique_docs = {d['url']: d for d in all_docs}.values() 
            
            context_text = "\n\n".join([f"Source ({d['url']}):\n{d['content']}" for d in unique_docs])
            
            # Deep Research Prompt
            system_prompt = f"""
            You are a Principal Engineer writing a technical deep-dive report.
            
            USER MEMORY: {past_preferences}
            
            GOAL: Write a structured report on: "{request.query}"
            
            FORMAT REQUIREMENTS:
            1. **Executive Summary**: High-level verdict.
            2. **Technical Deep Dive**: Explain the 'how' and 'why'.
            3. **Code Examples**: Provide Python/React snippets if relevant.
            4. **Trade-offs**: Pros vs Cons table.
            
            RESEARCH DATA:
            {context_text}
            """
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content="Write the report now.")
            ]
            
            ai_msg = call_ai_with_retry(messages)
            
            return {
                "answer": ai_msg.content,
                "sources": [d['url'] for d in unique_docs],
                "cost": 0.0005, # Higher cost for deep mode
                "latency": round(time.time() - start_time, 2)
            }

    except Exception as e:
        print(f"❌ Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ---------------- Run Server ---------------- #
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
