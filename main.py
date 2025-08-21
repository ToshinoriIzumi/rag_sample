import streamlit as st
import uuid
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_community.chat_message_histories import SQLChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_community.vectorstores import Chroma
from client import client
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)

def load_vector_store():
    embeddings = OpenAIEmbeddings()
    
    vector_store = Chroma(
        embedding_function=embeddings,
        persist_directory="./data/rag_data",
        client=client,
    )
    return vector_store

def main():
    st.title("質問箱")

    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    
    if "history" not in st.session_state:
        st.session_state.history = SQLChatMessageHistory(
            session_id=st.session_state.session_id,
            connection_string="sqlite:///./data/chat_history.db",
        )

    if "vector_store" not in st.session_state:
        st.session_state.vector_store = load_vector_store()

    if "chain" not in st.session_state:
        prompt = ChatPromptTemplate.from_template("""
        あなたは参考文書を基に質問に回答するアシスタントです。
        以下の参考文書の内容を基に、ユーザーの質問に回答してください。

        参考文書:
        {context}

        質問:
        {question}
        """)
        st.session_state.chain = {
            "question": RunnablePassthrough(),
            "context": st.session_state.vector_store.as_retriever()
        } | prompt | llm

    if st.button("チャット履歴をクリア"):
        st.session_state.history.clear()
        
    for message in st.session_state.history.messages:
        with st.chat_message(message.type):
            st.markdown(message.content)
                
    if question := st.chat_input("質問を入力してください"):
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            response = st.write_stream(
                st.session_state.chain.stream(question)
            )
            st.session_state.history.add_user_message(question)
            st.session_state.history.add_ai_message(response)
            

if __name__ == "__main__":
    main()
