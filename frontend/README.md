# AI FAQ Assistant Frontend (Streamlit)

This is the frontend for the AI FAQ Assistant, built with Streamlit.  
It connects to the FastAPI backend to ingest FAQ CSVs and answer user questions using Gemini and ChromaDB.

## Features

- Upload FAQ CSV files
- Ask questions and get AI-powered answers
- View retrieved FAQs used for each answer

## Getting Started

### 1. Install dependencies

```sh
pip install -r requirements.txt
```
*(If you don’t have a requirements.txt, use: `pip install streamlit requests`)*

### 2. Run the app

```sh
streamlit run app.py
```

### 3. Usage

- Open your browser at [http://localhost:8501](http://localhost:8501)
- Upload your FAQ CSV and ask questions

## Configuration

- Make sure the FastAPI backend is running and accessible.
- Update the backend API URL in `app.py` if needed.

## Folder Structure

```
frontend/
  app.py
  README.md
```

## License

MIT