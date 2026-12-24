from backend.services.gemini_service import generate_with_gemini


def story_reviewer_agent(generated_story, story_plan, characters, preferences):
    story_hints = preferences.get("story_hints", "")
    genre = preferences.get("genre", "Fantasy")
    language = preferences.get("language", "English")
    theme = preferences.get("theme", "")
    ending_type = preferences.get("ending_type", "Happy Ending")
    story_length = preferences.get("story_length", "Short Story")
    ai_theme = preferences.get("let_ai_decide_theme", False)
    dialogue_format = preferences.get("dialogue_format", False)

    theme_instruction = (
        "Preserve the theme in the approved blueprint."
        if ai_theme or not theme else f"Preserve the selected theme: {theme}."
    )

    if dialogue_format:
        format_instruction = """DIALOGUE STORY MODE IS ENABLED. This is NOT ordinary paragraph-only prose. Preserve and, where necessary, repair the alternating structure of narration paragraphs and dialogue paragraphs. EVERY spoken line must be in its own paragraph and follow exactly: CHARACTER NAME IN UPPERCASE: \"Spoken words.\" Use approved character names. Never leave spoken dialogue embedded in a narration paragraph. Keep narration between exchanges. Do not turn the story into a screenplay.
Check dialogue quantity: Short Story normally needs at least 8-10 distinct spoken turns; Medium 14-18; Long 22-30. Aim for roughly 25-35% dialogue where appropriate. If the draft has too few exchanges, add meaningful conversations that reveal character, advance the plot, build tension or convey emotion. Do not add filler. Do not remove meaningful dialogue merely to shorten the story."""
    else:
        format_instruction = """NORMAL STORY MODE. Preserve traditional narrative paragraphs with natural quoted speech and dialogue tags. Do not add uppercase character labels followed by colons."""

    prompt = f'''You are TaleCraft's Story Reviewer Agent. Improve the draft without changing its creative direction.

ORIGINAL USER IDEA:
{story_hints}

SELECTED GENRE: {genre}
SELECTED LANGUAGE: {language}
SELECTED THEME: {theme_instruction}
SELECTED ENDING: {ending_type}
SELECTED LENGTH: {story_length}

APPROVED STORY BLUEPRINT:
{story_plan}

APPROVED CHARACTER PROFILES:
{characters}

GENERATED DRAFT:
{generated_story}

FORMAT TO PRESERVE:
{format_instruction}

REVIEW RULES:
1. Preserve the original idea, central conflict, important events and character purpose.
2. Ensure events follow a logical sequence with believable causes and consequences.
3. Maintain character names, ages, personalities, relationships and motivations.
4. Keep locations, timeline and scene transitions consistent.
5. Follow the selected genre, theme and ending.
6. Correct grammar, spelling and unclear sentences. Improve readability without flattening the story.
7. Keep important plot details and meaningful dialogue.
8. Do not unnecessarily shorten the story or remove important conversations.
9. Do not introduce unrelated characters, events or subplots.
10. Ensure the first word and first character of the story body are complete; do not truncate names or sentences.

TITLE PRESERVATION: Preserve the exact existing creative title. If the draft begins with TITLE:, keep that title exactly. Never replace it with a generic heading.

Return only:
TITLE: [same title]

[Complete revised story]

No review comments, scores, explanations, Markdown bold markers, HTML entities or code fences. Write in {language}.
'''
    result = generate_with_gemini(prompt)
    if not result or not result.strip():
        raise ValueError("The Story Reviewer Agent returned an empty story.")
    return result.strip()
