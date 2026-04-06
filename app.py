import streamlit as st
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import gradio as gr

# Page config
st.set_page_config(page_title="PDF Chatbot", layout="wide")

# Title
st.title("📄 AI PDF Chatbot (RAG)")
st.write("Upload a PDF and ask questions from it")

# Load model (cached)
@st.cache_resource
def load_model():
    return SentenceTransformer('all-MiniLM-L6-v2')

model = load_model()

# Functions
def extract_text_from_pdf(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text

def chunk_text(text, chunk_size=500):
    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

def get_embeddings(chunks):
    return model.encode(chunks)

def create_faiss_index(embeddings):
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings))
    return index

def search(query, chunks, index):
    query_embedding = model.encode([query])
    D, I = index.search(query_embedding, k=3)
    return [chunks[i] for i in I[0]]

# Upload PDF
pdf = st.file_uploader("Upload your PDF", type="pdf")

# Main logic
if pdf:
    st.success("PDF uploaded successfully ✅")

    text = extract_text_from_pdf(pdf)

    if not text:
        st.error("No readable text found in PDF ❌")
    else:
        chunks = chunk_text(text)
        embeddings = get_embeddings(chunks)
        index = create_faiss_index(embeddings)

        # Ask question
        question = st.text_input("Ask a question from the document")

        if question:
            results = search(question, chunks, index)

            st.subheader("📌 Top Relevant Answers")

            for i, res in enumerate(r=esults):
                st.markdown(f"**Result {i+1}:**")
                st.write(res)

      