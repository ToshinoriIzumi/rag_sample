import streamlit as st
import os
import tempfile
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from client import client

st.title("RAGデータ登録")

uploaded_file = st.file_uploader("ファイルを選択")
if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
        temp_file.write(uploaded_file.read())
        temp_file_path = temp_file.name

    # データディレクトリがない場合は作成
    if os.path.isdir('./data') == False:
        os.makedirs('./data')

    # ベクトルデータを登録
    loader = PyPDFLoader(temp_file_path)
    docs = loader.load()
    text_splitter = CharacterTextSplitter(
        chunk_size=500,      # チャンクサイズを小さく
        chunk_overlap=100,   # オーバーラップを調整
        separator="\n\n"     # 段落区切りで分割
    )
    chunks = text_splitter.split_documents(docs)
    embeddings = OpenAIEmbeddings()
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory='./data/rag_data',
        client=client
    )
    vectorstore.persist()
    st.write("ベクトルデータを登録しました")