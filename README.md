# Indian Legal & Policy Assistant

A multi-agent AI system for analyzing Indian legal clauses using collaborative reasoning with Gemini API.

## Overview

This project implements a multi-agent system that analyzes legal clauses in Indian contracts. It provides:

- **Law References**: Relevant statutes and case law
- **Clause Analysis**: Structured breakdown of the clause components
- **Comparison & Risk Assessment**: Evaluation against standard practices
- **Recommendations**: Actionable legal advice

The system uses a modular architecture with specialized agents working together through a coordinated pipeline.

## Architecture

```
legal-assistant/
├─ backend/
│   ├─ main.py            # FastAPI: REST API endpoint orchestration
│   ├─ agents.py          # Agent classes: Law, Analysis, Comparison, Advisory
│   ├─ pipeline.py        # Multi-agent orchestration pipeline
│   ├─ utils.py           # Gemini API client, FAISS search, JSON utils
│   └─ requirements.txt   # Dependencies
├─ data/
│   ├─ indian_laws.json   # Indian statutes, sections, keywords
│   ├─ case_laws.json     # Case law summaries
│   └─ standard_clauses.json # Template clauses for Indian contracts
├─ frontend/
│   └─ app.py             # Streamlit UI
├─ tests/
│   └─ test_pipeline.py   # Basic pipeline validation
└─ README.md              # This file
```

## Setup

### Prerequisites

- Python 3.8+
- Gemini API key

### Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd legal-assistant
   ```

2. Set up environment variables:
   Create a `.env` file in both the `backend` and `frontend` directories with:
   ```
   GEMINI_API_KEY=your_gemini_api_key
   ```
   
   In the `frontend/.env` file, also add:
   ```
   API_URL=http://localhost:8000
   ```

3. Install backend dependencies:
   ```
   cd backend
   pip install -r requirements.txt
   ```

4. Install frontend dependencies:
   ```
   cd ../frontend
   pip install -r requirements.txt
   ```

## Running the Application

1. Start the backend server:
   ```
   cd backend
   uvicorn main:app --reload
   ```

2. Start the frontend application:
   ```
   cd ../frontend
   streamlit run app.py
   ```

3. Open your browser and navigate to:
   ```
   http://localhost:8501
   ```

## Example Usage

Input:
```
The employee shall not work with any competitor for 3 years after leaving the company within the territory of India.
```

Output:
- **Law References**: Section 27 of Indian Contract Act, relevant case law on non-compete clauses
- **Clause Analysis**: Subject=Employee, Action=Non-compete, Restriction=3 years, Post-employment
- **Comparison & Risk**: Typical Indian non-compete clauses limited to 12 months; 3 years is excessive
- **Recommendations**: Negotiate reduction of non-compete duration; clause likely void under Indian law

## Extending the System

### Adding New Laws

Add new entries to `data/indian_laws.json` following the existing format:
```json
{
  "section": "27",
  "act": "Indian Contract Act",
  "text": "...",
  "keywords": ["restraint", "trade"]
}
```

### Adding New Case Laws

Add new entries to `data/case_laws.json` following the existing format:
```json
{
  "title": "Case Name",
  "facts": "...",
  "holding": "...",
  "keywords": ["keyword1", "keyword2"]
}
```

### Adding Standard Clauses

Add new entries to `data/standard_clauses.json` following the existing format:
```json
{
  "type": "Non-Compete",
  "clause": "...",
  "keywords": ["keyword1", "keyword2"]
}
```

## Testing

Run the tests with:
```
cd tests
python -m unittest test_pipeline.py
```

## License

This project is open-source and available for research and educational purposes.

## Acknowledgments

- This system uses Google's Gemini API for natural language processing
- Built with FastAPI and Streamlit