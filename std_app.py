import streamlit as st

from std_graph import build_study_graph
from std_rag import create_note_search

st.title("Study Assistant")
uploaded_file = st.file_uploader("Upload your notes", type=["pdf"])
question = st.text_input("Ask a question about your notes")

if st.button("Get answer"):
    if uploaded_file is None:
        st.warning("Upload a PDF first.")
    elif not question.strip():
        st.warning("Enter a question first.")
    else:
        try:
            with st.spinner("Searching your notes and preparing an answer..."):
                retriever = create_note_search(uploaded_file.getvalue())
                result = build_study_graph().invoke({
                    "question": question.strip(),
                    "retriever": retriever,
                })
            st.write(result["answer"])
            with st.expander("Retrieved source passages"):
                for doc in result.get("sources", []):
                    st.caption(f"Page {doc.metadata.get('page', 0) + 1}")
                    st.write(doc.page_content)
        except Exception as error:
            st.error(f"Could not answer from these notes: {error}")
