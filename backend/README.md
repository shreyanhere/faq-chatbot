# AI FAQ Assistant

This project is an AI-powered FAQ assistant built using FastAPI, ChromaDB, and the Gemini model via the OpenAI client. It allows users to ingest FAQs from a CSV file and query the assistant for answers based on the ingested data.

## Project Structure

```
ai-faq-backend
├── app
│   ├── __init__.py
│   ├── main.py               # Entry point for the FastAPI application
│   ├── api
│   │   ├── __init__.py
│   │   └── routes.py         # API endpoints for ingesting FAQs and asking questions
│   ├── core
│   │   ├── __init__.py
│   │   └── config.py         # Configuration settings and environment variable loading
│   ├── models
│   │   ├── __init__.py
│   │   └── schemas.py        # Pydantic models for request and response validation
│   ├── services
│   │   ├── __init__.py
│   │   ├── chroma.py         # Functions for ChromaDB operations
│   │   └── gemini.py         # Functions for interacting with the Gemini model
│   └── utils
│       ├── __init__.py
│       └── prompt.py         # Utility functions for building prompts
├── requirements.txt           # Project dependencies
├── .env                       # Environment variables
└── README.md                  # Project documentation
```

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd ai-faq-backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   Create a `.env` file in the root directory and add your API keys and other configurations:
   ```
   GEMINI_API_KEY=your_api_key
   OPENAI_BASE_URL=your_base_url
   GEMINI_MODEL=gemini-2.5-flash
   TOP_K=3
   ```

## Usage

To run the FastAPI application, use the following command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

You can then access the API documentation at `http://localhost:8000/docs`.

## API Endpoints

- **POST /ingest**: Upload and ingest a CSV file containing FAQs.
- **POST /ask**: Ask a question and receive an answer based on the ingested FAQs.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any improvements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for details.