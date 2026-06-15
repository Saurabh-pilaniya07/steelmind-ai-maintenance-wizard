from pathlib import Path
import chromadb

from sentence_transformers import SentenceTransformer

# =====================================================
# PATHS
# =====================================================

KB_DIR = Path("data/knowledge_base")

VECTOR_DB_DIR = Path("vector_db")

VECTOR_DB_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# =====================================================
# CHROMADB
# =====================================================

client = chromadb.PersistentClient(
    path=str(VECTOR_DB_DIR)
)

collection = client.get_or_create_collection(
    name="steelmind_knowledge"
)

# =====================================================
# EMBEDDING MODEL
# =====================================================

print("=" * 60)
print("Loading Embedding Model...")
print("=" * 60)

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# =====================================================
# LOAD DOCUMENTS
# =====================================================

documents = []

for extension in ["*.md"]:

    for file in KB_DIR.rglob(extension):

        text = file.read_text(
            encoding="utf-8"
        )

        documents.append({

            "file_name":
            file.name,

            "path":
            str(file),

            "content":
            text

        })

print(
    f"\nDocuments Found: "
    f"{len(documents)}"
)

# =====================================================
# CHUNKING
# =====================================================

def chunk_text(
    text,
    chunk_size=800,
    overlap=150
):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunks.append(
            text[start:end]
        )

        start += (
            chunk_size -
            overlap
        )

    return chunks

# =====================================================
# CREATE CHUNKS
# =====================================================

all_chunks = []

for doc in documents:

    chunks = chunk_text(
        doc["content"]
    )

    for idx, chunk in enumerate(chunks):

        all_chunks.append({

            "id":
            f"{doc['file_name']}_{idx}",

            "text":
            chunk,

            "source":
            doc["file_name"]

        })

print(
    f"Chunks Created: "
    f"{len(all_chunks)}"
)

# =====================================================
# EMBEDDINGS
# =====================================================

print("\nGenerating Embeddings...")

texts = [
    c["text"]
    for c in all_chunks
]

embeddings = model.encode(
    texts,
    show_progress_bar=True
)

# =====================================================
# INSERT INTO CHROMA
# =====================================================

print("\nSaving To ChromaDB...")

collection.add(

    ids=[
        c["id"]
        for c in all_chunks
    ],

    documents=[
        c["text"]
        for c in all_chunks
    ],

    embeddings=
    embeddings.tolist(),

    metadatas=[

        {
            "source":
            c["source"]
        }

        for c in all_chunks
    ]
)

# =====================================================
# SUMMARY
# =====================================================

print("\n" + "=" * 60)

print(
    "VECTOR STORE CREATED"
)

print("=" * 60)

print(
    f"Documents: "
    f"{len(documents)}"
)

print(
    f"Chunks: "
    f"{len(all_chunks)}"
)

print(
    f"Collection: "
    f"{collection.count()}"
)

print("=" * 60)