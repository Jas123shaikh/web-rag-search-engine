import chromadb
from  crawler import crawl_website
from langchain_text_splitters import RecursiveCharacterTextSplitter

def ingest_websites(urls: list[str], max_pages: int = 10):
    # crawl the websites
    all_pages = []
    for url in urls:
        pages = crawl_website(url, max_pages=max_pages)
        all_pages.extend(pages)

# split text into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks, metadatas, ids = [], [], []

    for i, page in enumerate(all_pages):
        for j, text in enumerate(splitter.split_text(page["content"])):
            chunks.append(text)
            metadatas.append({"source": page["url"]})
            ids.append(f"page_{i}_chunk_{j}")

    if not chunks:
        print("No text extracted! Check your crawler or URLs. ")
        return        

# connect to ChromaDB running inside docker
    client = chromadb.HttpClient(host="localhost", port=8000)
    collection = client.get_or_create_collection(name="web_rag")
    collection.upsert(documents=chunks, metadatas=metadatas, ids=ids)

    print(
        f"\nSuccess! Saved {len(chunks)} chunks from {len(all_pages)} page(s)"
        "into Docker ChromaDB!"
    )        

if __name__ == "__main__":
    websites = ["https://tiangolo.com", "https://python.org"]
    ingest_websites(websites, max_pages=5)    
