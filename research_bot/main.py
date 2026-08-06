from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

app = FastAPI()

# Enable CORS so your web widget can make requests to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Vector DB and Local LLM
embeddings = OllamaEmbeddings(model="nomic-embed-text")
vector_db = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
llm = OllamaLLM(model="qwen2.5:7b")

retriever = vector_db.as_retriever(search_kwargs={"k": 3})  # fetches top 3 relevant chunks

prompt = ChatPromptTemplate.from_template("""
You are a research assistant for PIDE (Pakistan Institute of Development Economics).
Answer the question using only the context provided below. If the answer isn't in the
context, say you don't have enough information from the available research documents.

Context:
{context}

Question: {question}
""")


def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


# Build the RAG chain using LCEL (LangChain Expression Language)
# This replaces the deprecated RetrievalQA / create_retrieval_chain helpers,
# which no longer exist in langchain.chains as of LangChain 1.x
rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)


class QueryRequest(BaseModel):
    question: str


@app.post("/chat")
async def chat(request: QueryRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        answer = rag_chain.invoke(request.question)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating answer: {e}")