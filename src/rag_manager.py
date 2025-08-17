import lancedb
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
import os

# --- Configuration ---
DB_PATH = "database/lancedb"
TABLE_NAME = "properties_kb"
KNOWLEDGE_BASE_PATH = "knowledge_base"

class RAGManager:
    def __init__(self):
        """Initializes the RAG Manager."""
        print("Initializing RAG Manager...")
        self.db = lancedb.connect(DB_PATH)
        self.table = self._create_or_load_vector_store()
        self.retriever = None
        if self.table:
            # This is a simplified retriever. Langchain has more advanced ones.
            self.retriever = self.table

    def _create_or_load_vector_store(self):
        """
        Creates a new vector store if it doesn't exist, otherwise loads it.
        """
        if TABLE_NAME in self.db.table_names():
            print(f"Loading existing vector store table: {TABLE_NAME}")
            return self.db.open_table(TABLE_NAME)

        print(f"No existing vector store found. Creating new one at: {DB_PATH}/{TABLE_NAME}")

        if not os.path.exists(KNOWLEDGE_BASE_PATH) or not os.listdir(KNOWLEDGE_BASE_PATH):
            print(f"Knowledge base directory is empty or does not exist: {KNOWLEDGE_BASE_PATH}")
            return None

        # Load documents
        print("Loading documents...")
        loader = DirectoryLoader(KNOWLEDGE_BASE_PATH, glob="**/*.txt", loader_cls=TextLoader)
        documents = loader.load()

        if not documents:
            print("No documents found in the knowledge base.")
            return None

        # Split documents into chunks
        print("Splitting documents into chunks...")
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = text_splitter.split_documents(documents)

        # Initialize embedding model
        print("Initializing embedding model...")
        embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

        # Prepare data for LanceDB
        data = [
            {
                "vector": embeddings.embed_query(chunk.page_content),
                "text": chunk.page_content,
                "source": chunk.metadata.get("source", "unknown")
            }
            for chunk in chunks
        ]

        # Create LanceDB table
        print("Creating LanceDB table and adding data...")
        try:
            table = self.db.create_table(TABLE_NAME, data=data)
            print("Vector store created successfully.")
            return table
        except Exception as e:
            print(f"Error creating LanceDB table: {e}")
            return None

    def query_knowledge_base(self, query: str, k: int = 3):
        """
        Queries the knowledge base for relevant context.
        """
        if not self.retriever:
            print("Retriever not available.")
            return ""

        print(f"Querying knowledge base for: '{query}'")

        # Create embedding for the query
        query_embedding = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2").embed_query(query)

        # Perform similarity search
        try:
            results = self.retriever.search(query_embedding).limit(k).to_list()

            if not results:
                print("No relevant context found in the knowledge base.")
                return ""

            # Format the context
            context = "\n---\n".join([result['text'] for result in results])
            print(f"Found context:\n{context}")
            return context
        except Exception as e:
            print(f"Error during knowledge base search: {e}")
            return ""

# Example of how to run this to create the DB from the command line
if __name__ == "__main__":
    print("Running RAG Manager setup...")
    rag_manager = RAGManager()
    if rag_manager.table:
        print("RAG Manager setup complete. Vector store is ready.")
        # Test query
        test_query = "Tell me about the apartment on Sunnyvale Ave"
        context = rag_manager.query_knowledge_base(test_query)
        if context:
            print(f"\n--- Test Query ---")
            print(f"Query: {test_query}")
            print(f"Retrieved Context:\n{context}")
            print("--------------------\n")
    else:
        print("RAG Manager setup failed.")
