<img src="assets/logo.png" alt="LectMint Logo" width="70" />

# LectMint — AI Study Workspace

Turn any YouTube lecture into structured study notes, 3D flashcards, and AI-graded quizzes.

**Live Demo:** [lectmint.streamlit.app](https://lectmint.streamlit.app)

---

## About

LectMint is a Python and Generative AI web app that converts YouTube lectures into structured, active-recall study kits using the Google Gemini API. I built it as my final certification capstone project for the Python & Generative AI course by Ganitank, which I joined before starting my first year of Computer Engineering. Originally scoped as *LectureLab*, I built the core backend from scratch and rebranded it into LectMint.

## Features

- **Structured Study Notes:** Paste any YouTube lecture URL to generate an executive summary, timestamped chapters, and key terms.
- **3D Flashcards:** Interactive flipping flashcard deck with a configurable card count (5–20 cards).
- **AI-Graded Quiz:** Practice quiz generator (3–15 questions) with automated grading and instant feedback.
- **Custom Output Controls:** Sidebar settings to choose the output language and difficulty level.
- **Usage Tracking:** Dedicated Usage tab displaying total API calls, tokens consumed, and response times.

## Tech Stack

- **Python** — Core application logic and data parsing
- **Streamlit** — Web framework, session state management, and hosting
- **Google Gemini API** — Study notes, flashcards, and quiz evaluation
- **HTML, CSS & JavaScript** — Custom dark-mode UI and interactive components

> **Note on Ownership:** I built the core Python and Gemini backend from scratch (`app.py`, `gemini_client.py`, `helpers.py`, `config.py`). The custom dark-mode frontend (`ui.py` and the `assets/` folder—including `styles.css`, `interactions.js`, HTML templates, and `logo.png`) was designed and built with AI assistance.

## Run Locally

1. **Clone the repository**
   ```bash
   git clone [https://github.com/farhan-kaptan/lectmint.git](https://github.com/farhan-kaptan/lectmint.git)
   cd lectmint
   ```

2. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate

   pip install -r requirements.txt
   ```

3. **Add your Gemini API key**

   Create a `.streamlit/secrets.toml` file in the project root:
   ```toml
   GEMINI_API_KEY = "your_gemini_api_key_here"
   ```

4. **Start the app**
   ```bash
   streamlit run app.py
   ```

## Acknowledgments

Built as the final certification project for the **Python & Generative AI** course by **Ganitank**. Thanks to **Sanket Sir** and the Ganitank team for the guidance and foundation behind this project.