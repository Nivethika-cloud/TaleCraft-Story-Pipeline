from backend.services.gemini_service import generate_with_gemini


def story_writer_agent(story_plan, characters, preferences):
    story_hints = preferences.get("story_hints", "")
    genre = preferences.get("genre", "Fantasy")
    language = preferences.get("language", "English")
    theme = preferences.get("theme", "")
    ending_type = preferences.get("ending_type", "Happy Ending")
    story_length = preferences.get("story_length", "Short Story")
    ai_theme = preferences.get("let_ai_decide_theme", False)
    dialogue_format = preferences.get("dialogue_format", False)

    lengths = {
        "Short Story": "300-500 words, with a focused beginning, middle and conclusion.",
        "Medium Story": "800-1200 words, with several developed connected scenes.",
        "Long Story": "1800-2500 words, with detailed character development and connected scenes.",
        "Novel": "An extended novel-style narrative divided into meaningful chapters."
    }
    theme_instruction = (
        "Follow the theme in the approved blueprint."
        if ai_theme or not theme else f"Use the selected theme: {theme}."
    )

    if dialogue_format:
        format_instruction = """DIALOGUE STORY FORMAT — STRICT REQUIREMENT.
Write a prose story that alternates descriptive narration paragraphs with character dialogue paragraphs. Every spoken line MUST be its own paragraph and follow exactly: CHARACTER NAME IN UPPERCASE: \"Spoken words.\" Use exact character names from the approved profiles. After one or two dialogue paragraphs, add narration showing actions, expressions, reactions, setting or movement before the next exchange. Never embed spoken lines inside narration paragraphs. This is prose, NOT a screenplay. Do not include camera directions or stage cues.
DIALOGUE QUANTITY: Dialogue must be a substantial part of the story, not just one or two exchanges. For Short Story include at least 8-10 distinct spoken turns; Medium 14-18; Long 22-30. Aim for approximately 25-35% of the story's words as spoken dialogue where appropriate. Include conversations at important moments such as introduction, conflict, discovery and climax/resolution. Every exchange must reveal character, advance the plot, build tension or convey emotion; do not add filler conversations.
Example:
The floorboards creaked beneath Mira's shoes. She raised the lantern toward the staircase.
MIRA: \"Who is upstairs? I heard someone moving.\"
Daniel stepped between her and the stairs, listening carefully.
DANIEL: \"Stay behind me. That sound came from the locked room.\"
A second thud shook dust from the ceiling, and both turned toward the hallway.
Continue this alternating structure throughout the complete story."""
    else:
        format_instruction = """NORMAL STORY FORMAT. Write traditional narrative prose in well-developed paragraphs. Use natural dialogue with quotation marks and dialogue tags. Do not prefix speech with uppercase character labels and colons. Keep a natural balance of narration and conversation."""

    prompt = f'''You are TaleCraft's Story Writer Agent. Create a polished, engaging and coherent story from the approved plan.

ORIGINAL USER IDEA:
{story_hints}

SELECTED GENRE (must be followed): {genre}
SELECTED LANGUAGE: {language}
SELECTED THEME: {theme_instruction}
SELECTED ENDING: {ending_type}
STORY LENGTH: {story_length} ({lengths.get(story_length, lengths["Short Story"])})

APPROVED STORY BLUEPRINT:
{story_plan}

APPROVED CHARACTER PROFILES:
{characters}

SELECTED STORY FORMAT:
{format_instruction}

STORY QUALITY RULES:
1. Keep the original user idea as the foundation. Preserve its premise, central conflict and important events.
2. Follow the selected genre. A haunted-house idea with Horror selected must feel genuinely frightening and suspenseful.
3. Follow the blueprint and maintain event order, motivations, setting, timeline and consequences.
4. Use the exact approved character names and personalities.
5. Build tension and emotion through scenes, sensory details and believable reactions.
6. Avoid filler, repetition, abrupt jumps and unrelated subplots.
7. Use readable paragraphs and natural transitions.
8. Create an original, memorable title reflecting the actual story. Never use a generic title.

MANDATORY OUTPUT:
TITLE: [Creative story title]

[Complete story begins here]

Return only the title and story in {language}. Keep the title on its own first line. Do not use Markdown bold markers, HTML entities, code fences, explanations, planning notes or word counts. Check that the first character of the story body is complete. In Dialogue Story mode, verify the required number of clearly labelled spoken turns before returning.
'''
    result = generate_with_gemini(prompt)
    if not result or not result.strip():
        raise ValueError("The Story Writer Agent returned an empty story.")
    return result.strip()
