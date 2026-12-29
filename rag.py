import os
import time
import chromadb
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

def ask_question(question: str) -> dict:
    start_time = time.time()
    # connect to docker chromadb
    chroma_client = chromadb.PersistentClient(path="./chroma_db")
    collection = chroma_client.get_or_create_collection(name="web_rag")

    # Retrieve the top 3 most relevent webpage chunks
    retrieval_start = time.time()
    results = collection.query(query_texts=[question], n_results=3)
    retrieval_ms = round((time.time() - retrieval_start) * 1000, 2)

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    # number each source, [2], [3] for inline citations
    unique_urls = list(dict.fromkeys(meta["source"] for meta in metadatas))
    url_to_index = {url: idx + 1 for idx, url in enumerate(unique_urls)}

    numbered_context = []
    for doc, meta in zip(documents,metadatas):
        idx = url_to_index[meta["source"]]
        numbered_context.append(f"[{idx}] (Source: {meta['source']})\n{doc}")

    context_str = "\n\n".join(numbered_context)

    # strict anti-hallucination prompt with inline citations
    groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    prompt = f"""You are a strict search-engine assistant.
    Rules:
    1. Answer ONLY using facts explicitly stated in the Context below.
    2. Cite the source number inline like [1] or [2] after every claim.
    3. Do NOT use outside knowledge or guess. If the answer is missing, reply ONLY: "I could not find this in the crawled websites."

Context:
{context_str}

Question: {question}
Answer:"""
    
    llm_start = time.time()
    chat_completion = groq_client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="openai/gpt-oss-120b",
        temperature=0.0,  # 0.0 minimizes hallucinations
    )

    llm_ms = round((time.time() - llm_start) * 1000, 2)
    total_ms = round((time.time() - start_time) * 1000, 2)

    # track token usage & estimated cost (approx $0.15/1M input, $0.75/1M output)
    usage = chat_completion.usage
    est_cost_usd = round(
        (usage.prompt_tokens * 0.15 + usage.completion_tokens *0.75) / 1_000_000,
        6,
    )

    return {
        "answer": chat_completion.choices[0].message.content,
        "sources": [
            {"id": idx, "url": url} for url, idx in url_to_index.items()
            ],
           "metrics": {
               "retrieval_ms": retrieval_ms,
               "llm_ms": llm_ms,
               "total_ms": total_ms,
               "prompt_tokens": usage.prompt_tokens,
               "completion_tokens": usage.completion_tokens,
               "estimated_cost_usd":  est_cost_usd,
            },
    }

if __name__ == "__main__":
    response = ask_question("What is Python and what is FastAPI?")
    print("\n--- AI answer ---")
    print(response["answer"])
    print("\n--- Citations ---")
    for s in response["sources"]:
        print(f"[{s['id']}] {s['url']}")
    print("\n--- Metrics ---")
    print(response["metrics"])    
