# Web-RAG Search Engine

A simple full-stack AI search engine that lets you index any website URL and ask questions about its content using Retrieval-Augmented Generation (RAG).

Live Demo: https://web-rag-search-engine.vercel.app/

## What It Does
1. Crawl & Index: Enter any website URL and choose how many pages to crawl (1 to 50). The app scrapes the text, splits it into chunks, and saves embeddings in ChromaDB.
2. Ask Questions: Type any question about the indexed websites. The app searches ChromaDB for relevant text and uses an LLM to generate an answer with source links.

## Tech Stack
1. Frontend: React (Vite) hosted on Vercel
2. Backend: FastAPI (Python) hosted on Render
3. Vector Database: ChromaDB
4. LLM: OpenAI / Groq (`openai/gpt-oss-120b`)

## Project Structure
1. app.py – FastAPI routes (`/ingest` and `/ask`)
2. crawler.py – Scrapes text and links from web pages
3. ingest.py – Splits text into chunks and saves them to ChromaDB
4. rag.py – Searches ChromaDB and generates answers using the LLM
5. frontend/ – React user interface

## How to Run Locally
 1. Backend Setup
```bash
# Clone the repository
git clone https://github.com/Jas123shaikh/web-rag-search-engine.git
cd web-rag-search-engine

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

Create a `.env` file in the root folder and add your API key:
```env
GROQ_API_KEY=your_api_key_here
```

Start the FastAPI server:
```bash
uvicorn app:app --port 8001 --reload
```

 2. Frontend Setup
Open a new terminal:
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

## Run Backend with Docker (Optional)
```bash
docker build -t web-rag-backend .
docker run -p 8001:8001 --env-file .env web-rag-backend
```

## License & Copyright

© 2026 Jasmeen Shaikh. All Rights Reserved.

This repository is publicly visible for portfolio and interview demonstration purposes only. Unauthorized copying, modification, distribution, or commercial use of this code without explicit written permission from the author is strictly prohibited.
