from sentence_transformers import SentenceTransformer
import chromadb

# =====================================================
# CONFIG
# =====================================================

VECTOR_DB_PATH = "vector_db"

COLLECTION_NAME = "steelmind_knowledge"

TOP_K = 5

# =====================================================
# LOAD CHROMADB
# =====================================================

print("=" * 60)
print("LOADING VECTOR STORE")
print("=" * 60)

client = chromadb.PersistentClient(
    path=VECTOR_DB_PATH
)

collection = client.get_collection(
    COLLECTION_NAME
)

print(
    f"Knowledge Chunks Available: "
    f"{collection.count()}"
)

# =====================================================
# LOAD EMBEDDING MODEL
# =====================================================

print("\nLoading Embedding Model...")

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# =====================================================
# QUERY FUNCTION
# =====================================================

def retrieve(query, top_k=TOP_K):

    print("\n" + "=" * 60)
    print("USER QUERY")
    print("=" * 60)

    print(query)

    query_embedding = model.encode(
        query
    ).tolist()

    results = collection.query(

        query_embeddings=[
            query_embedding
        ],

        n_results=top_k
    )

    print("\n" + "=" * 60)
    print("RETRIEVED RESULTS")
    print("=" * 60)

    documents = results["documents"][0]
    metadata = results["metadatas"][0]

    for idx, (doc, meta) in enumerate(
        zip(documents, metadata),
        start=1
    ):

        print(
            f"\nRESULT #{idx}"
        )

        print(
            f"Source: "
            f"{meta['source']}"
        )

        print("-" * 40)

        preview = doc[:500]

        print(preview)

        print("-" * 40)

# =====================================================
# TEST QUERIES
# =====================================================

test_queries = [

    "Bearing failure in motor with high vibration",

    "Motor overheating and temperature above 110 degree",

    "Hydraulic leakage troubleshooting",

    "Pressure spike in compressor",

    "Critical spare parts risk"

]

for q in test_queries:

    retrieve(q)