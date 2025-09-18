import streamlit as st
import requests

# Backend URL
BACKEND_URL = "http://localhost:8000"

st.title("🤖 AI FAQ Assistant")
st.write("Upload FAQs and ask questions.")

# File uploader
uploaded_file = st.file_uploader("Upload your FAQ CSV", type=["csv"])

if uploaded_file:
    if st.button("Ingest CSV"):
        files = {"file": uploaded_file.getvalue()}
        resp = requests.post(f"{BACKEND_URL}/ingest", files={"file": uploaded_file})

        if resp.status_code == 200:
            data = resp.json()
            if "rows_ingested" in data:
                st.success(f"✅ Ingested {data['rows_ingested']} rows successfully!")
            else:
                st.warning(f"⚠️ Response received but no row count: {data}")
        else:
            st.error(f"❌ Error: {resp.text}")

st.write("---")

# Ask a question
question = st.text_input("Ask a question:")

if st.button("Submit Question"):
    if not question:
        st.warning("Please enter a question.")
    else:
        payload = {"question": question}
        resp = requests.post(f"{BACKEND_URL}/ask", json=payload)

        if resp.status_code == 200:
            data = resp.json()
            st.subheader("Answer:")
            st.write(data["answer"])

            with st.expander("Retrieved Context"):
                for i, doc in enumerate(data["retrieved"], 1):
                    st.write(f"**FAQ {i}:** {doc}")
        else:
            st.error(f"❌ Error: {resp.text}")
