import streamlit as st

def main():
    st.title("質問箱")
    question = st.text_area("質問を入力してください", "")
    if question:
        pass

if __name__ == "__main__":
    main()
