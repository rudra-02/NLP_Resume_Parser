# Smart AI Resume Analyzer - Project Explanation

## Overview
The Smart AI Resume Analyzer is a web application that uses Natural Language Processing (NLP) to extract, analyze, and summarize information from resumes. It helps users and recruiters quickly understand key details and skills from uploaded resume files.

## How It Works

### 1. **Resume Upload**
- Users upload a resume (PDF, DOCX, etc.) via the web interface.
- The app extracts raw text from the file using libraries like `pdfplumber` or `docx`.

### 2. **Text Extraction & Preprocessing**
- The extracted text is cleaned and preprocessed (removing extra spaces, line breaks, etc.).
- Preprocessing ensures the text is ready for NLP analysis.

### 3. **NLP Analysis with spaCy**
- The app uses the spaCy library and its English model (`en_core_web_sm`) for NLP tasks.
- **Key NLP tasks performed:**
  - **Named Entity Recognition (NER):** Identifies names, organizations, dates, emails, phone numbers, etc.
  - **Skill Extraction:** Uses pattern matching and entity recognition to find skills and technologies.
  - **Experience & Education Extraction:** Detects sections related to work experience and education using keywords and sentence segmentation.

### 4. **Optional: Gemini API Integration**
- If configured, the app can use Google Gemini (LLM) for advanced analysis, feedback, or scoring.
- The Gemini API key is required only for these features.
- If not provided, the app defaults to spaCy-based analysis.

### 5. **Results Display**
- The analyzed information is displayed on the web interface using Streamlit.
- Users see extracted contact info, skills, experience, and other relevant details.

## Deployment

- The app is built with **Streamlit**, a Python framework for interactive web apps.
- To deploy locally:
  1. Install dependencies (`pip install -r requirements.txt`)
  2. Download spaCy model (`python -m spacy download en_core_web_sm`)
  3. Run the app (`streamlit run app.py`)
- For cloud deployment, use platforms like Streamlit Cloud, Heroku, or Docker.

## NLP Behind the Project

- **spaCy** is the main NLP engine.
- **en_core_web_sm** model provides:
  - Tokenization
  - Part-of-speech tagging
  - Named Entity Recognition (NER)
- Custom rules and patterns are used for skill and section extraction.
- Optionally, LLMs (like Gemini) can be used for deeper semantic analysis.

## Key Features

- Fast and accurate extraction of resume data
- No need for manual parsing
- Extensible with LLMs for advanced feedback

## References

- [spaCy Documentation](https://spacy.io/)
- [Streamlit Documentation](https://streamlit.io/)
- [Google Gemini API](https://ai.google.dev/)

---

**Prepared by:**  
[Your Name]  
For NLP Viva  