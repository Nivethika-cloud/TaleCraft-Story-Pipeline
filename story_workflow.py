from backend.agents.story_planner import story_planner_agent
from backend.agents.character_agent import character_agent
from backend.agents.story_writer import story_writer_agent
from backend.agents.story_reviewer import story_reviewer_agent
from backend.services.gemini_service import generate_with_gemini
import re


def split_title_and_body(text):
    if not text:
        return "", ""
    lines = text.strip().splitlines()
    for i, line in enumerate(lines):
        if line.strip():
            match = re.match(r"^TITLE\s*:\s*(.+)$", line.strip(), re.IGNORECASE)
            if match:
                title = match.group(1).strip().strip('"\'“”‘’*_ ')
                return title, "\n".join(lines[i + 1:]).strip()
            break
    return "", text.strip()


def count_words(text):
    return len(text.split())


def get_dialogue_format_instructions(dialogue_format, story_length="Short Story"):
    if dialogue_format:
        turns = {"Short Story": "8-10", "Medium Story": "14-18", "Long Story": "22-30"}.get(story_length, "8-10")
        return f'''Preserve alternating descriptive narration and dialogue paragraphs. Every spoken line must be its own paragraph and follow EXACTLY: CHARACTER NAME IN UPPERCASE: "Spoken words." Use approved character names. Include meaningful narration between exchanges. This is prose, not a screenplay. Aim for at least {turns} meaningful spoken turns and approximately 25-35% dialogue where appropriate. Do not flatten dialogue into narration or remove meaningful conversations.'''
    return '''Use traditional narrative prose with natural quoted dialogue and dialogue tags. Do not prefix dialogue with uppercase character labels and colons.'''


def correct_story_length(story, preferences, minimum_words, maximum_words):
    title, body = split_title_and_body(story)
    body = body or story
    words = count_words(body)
    if minimum_words <= words <= maximum_words:
        return story

    action = (
        f"Expand naturally to {minimum_words}-{maximum_words} words with meaningful scenes, character development and conversations, not filler."
        if words < minimum_words else
        f"Shorten carefully to {minimum_words}-{maximum_words} words. Remove repetition first; preserve plot, emotional moments and meaningful dialogue exchanges."
    )
    dialogue_instructions = get_dialogue_format_instructions(
        preferences.get("dialogue_format", False),
        preferences.get("story_length", "Short Story")
    )
    prompt = f'''You are TaleCraft's professional story editor. Revise the story body to meet the requested word count without damaging its structure.
Original idea: {preferences.get('story_hints', '')}
Genre: {preferences.get('genre', '')}
Language: {preferences.get('language', 'English')}
Theme: {preferences.get('theme', '')}
Ending: {preferences.get('ending_type', '')}
Story length: {preferences.get('story_length', '')}
Existing title (preserve exactly): {title}
Current story body:
{body}
Required word count: {minimum_words}-{maximum_words}
Action: {action}
Selected dialogue format: {dialogue_instructions}
Preserve essential events, character identities, genre, theme, ending and continuity. Do not remove dialogue simply to reduce length. Do not merge speaker dialogue into narration. Return only:
TITLE: {title or '[Create an original title]'}

[Revised story body]'''
    revised = generate_with_gemini(prompt)
    return revised.strip() if revised and revised.strip() else story


def generate_story_workflow(preferences):
    preferences = preferences.copy()
    preferences.setdefault("dialogue_format", False)

    plan = story_planner_agent(preferences)
    characters = character_agent(plan, preferences)
    written = story_writer_agent(plan, characters, preferences)
    reviewed = story_reviewer_agent(written, plan, characters, preferences)

    limits = {
        "Short Story": (300, 500),
        "Medium Story": (800, 1200),
        "Long Story": (1800, 2500)
    }
    selected = preferences.get("story_length")
    if selected not in limits:
        return reviewed

    low, high = limits[selected]
    final = reviewed
    for _ in range(2):
        _, body = split_title_and_body(final)
        if low <= count_words(body or final) <= high:
            break
        final = correct_story_length(final, preferences, low, high)
    return final
