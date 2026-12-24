from sqlalchemy.orm import Session

from backend.database import engine, SessionLocal
from backend.models import Base, Story
from backend.services.gemini_service import generate_with_gemini

Base.metadata.create_all(bind=engine)


def generate_story(preferences):

    genre = preferences["genre"]
    language = preferences["language"]
    theme = preferences.get("theme")
    ending_type = preferences["ending_type"]
    story_length = preferences["story_length"]
    story_hints = preferences.get("story_hints", "")
    ai_decide_theme = preferences.get("let_ai_decide_theme", False)

    if ai_decide_theme or not theme:
        theme_instruction = "Choose a creative and suitable theme yourself."
    else:
        theme_instruction = f"Use this theme: {theme}"

    prompt = f"""
    You are a professional creative fiction writer.

    Write an original and engaging story using these preferences:

    Genre: {genre}
    Language: {language}
    Theme: {theme_instruction}
    Ending: {ending_type}
    Story Length: {story_length}
    Story Hints: {story_hints}

    Requirements:
    1. Follow the selected genre and language.
    2. Use the user's story hints meaningfully.
    3. Create interesting characters and a coherent plot.
    4. Maintain consistency throughout the story.
    5. Follow the requested ending type.
    6. Match the requested story length.
    7. Give the story an appropriate title.
    8. Do not unnecessarily divide a short story into chapters.

    Generate only the complete story.
    """

    generated_story = generate_with_gemini(prompt)

    database: Session = SessionLocal()

    try:
        new_story = Story(
            genre=genre,
            language=language,
            theme=theme,
            ending_type=ending_type,
            story_length=story_length,
            let_ai_decide_theme=ai_decide_theme,
            generated_story=generated_story
        )

        database.add(new_story)
        database.commit()
        database.refresh(new_story)

        return {
            "story_id": new_story.id,
            "generated_story": generated_story
        }

    finally:
        database.close()


def get_all_stories():

    database: Session = SessionLocal()

    try:
        stories = database.query(Story).order_by(Story.id.desc()).all()

        return [
            {
                "id": story.id,
                "genre": story.genre,
                "language": story.language,
                "theme": story.theme,
                "ending_type": story.ending_type,
                "story_length": story.story_length,
                "generated_story": story.generated_story
            }
            for story in stories
        ]

    finally:
        database.close()
