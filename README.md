# ✨ TaleCraft – AI-Powered Multi-Agent Story Generation Platform

TaleCraft is an AI-powered story-generation application that transforms user ideas into creative stories using a multi-agent AI architecture.

Users can customize their stories by selecting genre, language, theme, ending type, story length, and writing format.

## 🚀 Features

- AI-powered story generation
- Multi-agent architecture
- Story planning and character development
- Automated story writing and reviewing
- Story length validation and correction
- Normal and dialogue-based story formats
- User authentication
- StoryVault to save and revisit generated stories
- AI-generated story illustrations through Story Flashcards

## 🧠 Multi-Agent Workflow

TaleCraft uses four specialized AI agents:

1. **Story Planner Agent** – Creates the story blueprint.
2. **Character Agent** – Develops character profiles.
3. **Story Writer Agent** – Generates the complete story.
4. **Story Reviewer Agent** – Reviews and improves the generated story.

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini API
- Google GenAI SDK
- SQLite
- SQLAlchemy

## 📁 Project Structure

```text
TaleCraft-Story-Pipeline/
│
├── app.py
├── requirements.txt
├── backend/
│   ├── agents/
│   ├── services/
│   ├── workflow/
│   ├── database.py
│   ├── models.py
│   └── auth.py
│
└── .gitignore
```

## ⚙️ Installation and Setup

1. Clone the repository:

   `git clone https://github.com/Nivethika-cloud/TaleCraft-Story-Pipeline.git`

2. Navigate into the project folder:

   `cd TaleCraft-Story-Pipeline`

3. Install the dependencies:

   `pip install -r requirements.txt`

4. Create a `.env` file in the project root and add your Gemini API key:

   `GEMINI_API_KEY=your_api_key_here`

5. Run the application:

   `python -m streamlit run app.py`

## 🔐 Security

API credentials and environment variables should be stored locally in `.env` and must not be uploaded to GitHub.

## 👩‍💻 Developed By

**Nivethika Sivakumar**

AI-Powered Multi-Agent Story Generation Project
