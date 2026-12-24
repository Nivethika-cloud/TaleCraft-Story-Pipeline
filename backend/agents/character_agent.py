from backend.services.gemini_service import generate_with_gemini


def character_agent(story_plan, preferences):

    story_hints = preferences.get("story_hints", "")
    genre = preferences.get("genre", "Fantasy")
    language = preferences.get("language", "English")

    prompt = f"""
You are the Character Development Agent of TaleCraft.

Your responsibility is to create consistent character profiles
based strictly on the approved story blueprint.

ORIGINAL STORY IDEA:

{story_hints}

APPROVED STORY BLUEPRINT:

{story_plan}

SELECTED GENRE:

{genre}

CHARACTER DEVELOPMENT REQUIREMENTS:

1. Preserve all characters already established in the story blueprint.
2. Do not change the identity or role of important characters.
3. Do not introduce unnecessary characters.
4. Give each important character a clear purpose.
5. Establish believable motivations and goals.
6. Ensure character actions match their personalities.
7. Maintain consistent ages, names and relationships.
8. Establish relevant character backgrounds.
9. Ensure character development supports the central conflict.
10. Do not introduce abilities or knowledge without an explanation.
11. Do not change the original story idea.
12. Do not introduce new conflicts that contradict the blueprint.

CHARACTER CONTINUITY:

Create a fixed reference for each important character.

The Story Writer must follow these details throughout
the entire story.

Do not change:

- Names
- Ages
- Personalities
- Relationships
- Backgrounds
- Motivations
- Important abilities
- Character roles

LANGUAGE:

Write all character profiles in {language}.

OUTPUT FORMAT:

For each important character:

1. Name
2. Age
3. Role
4. Personality
5. Background
6. Motivation
7. Goals
8. Relationships
9. Important Character Traits
10. Character Development Throughout the Story

Also include a short section titled:

CHARACTER CONTINUITY RULES

List the details that must remain unchanged throughout the story.

Return only the character profiles.
Do not write the complete story.
"""

    characters = generate_with_gemini(prompt)

    return characters.strip()
