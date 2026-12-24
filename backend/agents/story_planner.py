from backend.services.gemini_service import generate_with_gemini


def story_planner_agent(preferences):

    story_hints = preferences.get("story_hints", "")
    genre = preferences.get("genre", "Fantasy")
    language = preferences.get("language", "English")
    theme = preferences.get("theme", "")
    ending_type = preferences.get("ending_type", "Happy Ending")
    story_length = preferences.get("story_length", "Short Story")
    let_ai_decide_theme = preferences.get("let_ai_decide_theme", False)

    length_structure = {
        "Short Story": "One central conflict with a focused beginning, middle and ending.",
        "Medium Story": "A developed storyline with multiple connected scenes, meaningful character development and a gradual resolution.",
        "Long Story": "A detailed storyline with several connected stages, developed subplots, meaningful turning points and a gradual conclusion.",
        "Novel": "An extended multi-chapter storyline with a central plot, developed characters and connected subplots."
    }

    genre_instructions = {
        "Fantasy": "Maintain an imaginative atmosphere with suitable magical or mythical elements.",
        "Romance": "Focus on believable romantic relationships and emotional development.",
        "Mystery": "Build a central mystery using clues, investigation and a logical revelation.",
        "Thriller": "Maintain suspense, urgency, danger and high-stakes conflicts.",
        "Adventure": "Focus on exploration, challenges, discoveries and overcoming obstacles.",
        "Science Fiction": "Connect scientific, futuristic or technological concepts to the central storyline.",
        "Horror": "Maintain fear, suspense and a consistently frightening atmosphere.",
        "Comedy": "Maintain humor through entertaining situations, dialogue and character interactions.",
        "Drama": "Focus on emotional conflicts, personal struggles and believable character development.",
        "Historical Fiction": "Maintain a believable historical setting with appropriate traditions, events and details.",
        "Fiction": "Develop an original and engaging storyline while preserving the user's central idea."
    }

    genre_instruction = genre_instructions.get(
        genre,
        "Maintain consistency with the selected genre."
    )

    if let_ai_decide_theme or not theme:
        theme_instruction = "Choose a meaningful theme that naturally emerges from the original story idea."
    else:
        theme_instruction = f"Use the selected theme: {theme}"

    prompt = f"""
You are the Story Planner Agent of TaleCraft.

Your responsibility is to create a detailed story blueprint.
The blueprint will be used by the Character Agent, Story Writer
and Story Reviewer.

ORIGINAL USER STORY IDEA:

{story_hints}

USER REQUIREMENTS:

Genre: {genre}
Language: {language}
Theme: {theme_instruction}
Ending: {ending_type}
Length: {story_length}

STORY STRUCTURE:

{length_structure.get(story_length)}

GENRE REQUIREMENT:

{genre_instruction}

CRITICAL ORIGINAL IDEA PRESERVATION:

1. Treat the user's original story idea as the foundation.
2. Identify its central character, situation, conflict and purpose.
3. Preserve every important name, location, relationship and event
   mentioned by the user.
4. Do not replace the central storyline with a different story.
5. Do not introduce a completely unrelated central conflict.
6. Creative additions must develop the original idea, not replace it.
7. Do not interpret a short story hint as permission to invent
   an entirely different storyline.

STORY CONTINUITY REQUIREMENTS:

1. Plan events in a clear chronological or logically justified order.
2. Explain why every important event happens.
3. Ensure every major action produces a believable consequence.
4. Establish the reasons behind important discoveries.
5. Establish how characters obtain necessary information.
6. Avoid coincidences that conveniently solve major conflicts.
7. Maintain consistent character motivations.
8. Maintain consistent locations and timelines.
9. Ensure the conclusion follows naturally from earlier events.
10. Do not introduce unexplained objects, abilities or information
    that suddenly become important.

STORY DEVELOPMENT:

For Medium and Long stories:

- Develop the original conflict gradually.
- Include multiple connected scenes.
- Give important characters meaningful development.
- Introduce secondary conflicts only when they support the main plot.
- Ensure every additional scene contributes to the central storyline.
- Do not add unrelated incidents simply to increase length.

ENDING:

Plan the conclusion according to the selected ending type:

{ending_type}

Do not change the requested ending.

OUTPUT FORMAT:

1. Original Story Foundation
2. Central Conflict
3. Setting and Timeline
4. Main Characters and Their Roles
5. Important Story Events
6. Cause-and-Effect Connections
7. Beginning
8. Middle
9. Major Turning Points
10. Conclusion
11. Theme Integration
12. Genre Consistency
13. Important Details That Must Not Be Changed

For every important event, explain:

- What happens?
- Why does it happen?
- What is its consequence?
- How does it connect to the next event?

Write the complete blueprint in {language}.

Return only the detailed story blueprint.
Do not write the complete story.
"""

    story_plan = generate_with_gemini(prompt)

    return story_plan.strip()
