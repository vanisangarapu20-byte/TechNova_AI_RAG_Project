from backend.rag import build_index

if __name__ == "__main__":
    result = build_index()
    print("RAG index created successfully:")
    for key, value in result.items():
        print(f"{key}: {value}")
