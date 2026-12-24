from backend.services.gemini_service import generate_with_gemini

try:
    result = generate_with_gemini(
        "Write a two-sentence story about a magical college."
    )

    print("Gemini API Connection Successful!")
    print("\nGenerated Story:\n")
    print(result)

except Exception as error:
    print("Gemini API Test Failed:")
    print(error)