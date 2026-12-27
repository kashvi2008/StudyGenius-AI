
import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

MAX_RETRIES = 3


def _is_transient_error(exc):
    message = str(exc).upper()

    return (
        "503" in message
        or "UNAVAILABLE" in message
        or "SERVICE UNAVAILABLE" in message
        or "TIMEOUT" in message
        or "TIMED OUT" in message
    )


def _generate_with_retry(client, prompt):
    last_error = None

    for attempt in range(MAX_RETRIES):
        try:
            print(
                f"GEMINI REQUEST STARTED - ATTEMPT {attempt + 1}/{MAX_RETRIES}",
                flush=True
            )

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )

            print("GEMINI RESPONSE RECEIVED", flush=True)

            return response

        except Exception as exc:
            last_error = exc

            print(
                f"GEMINI ERROR: {exc}",
                flush=True
            )

            if not _is_transient_error(exc):
                raise

            if attempt < MAX_RETRIES - 1:
                wait_time = 1.5 * (2 ** attempt)

                print(
                    f"RETRYING IN {wait_time} SECONDS",
                    flush=True
                )

                time.sleep(wait_time)

    raise RuntimeError(
        "The study generation service is temporarily busy. "
        "Please try again in a moment."
    ) from last_error


def _clean_json(text):
    text = (text or "").strip()

    if text.startswith("```"):
        text = re.sub(
            r"^```(?:json)?\s*",
            "",
            text,
            count=1,
            flags=re.IGNORECASE
        )

        text = re.sub(
            r"\s*```$",
            "",
            text,
            count=1
        )

    return text.strip()


def _validate_result(data, flashcard_count, quiz_count):

    if not isinstance(data, dict):
        raise ValueError("AI returned an invalid response.")

    data.setdefault("summary", "")
    data.setdefault("revision_notes", [])
    data.setdefault("flashcards", [])
    data.setdefault("quiz", [])

    if not isinstance(data["revision_notes"], list):
        data["revision_notes"] = []

    if not isinstance(data["flashcards"], list):
        data["flashcards"] = []

    if not isinstance(data["quiz"], list):
        data["quiz"] = []

    valid_flashcards = []

    for card in data["flashcards"]:

        if (
            isinstance(card, dict)
            and card.get("question")
            and card.get("answer")
        ):
            valid_flashcards.append({
                "question": str(card["question"]).strip(),
                "answer": str(card["answer"]).strip(),
            })

    valid_quiz = []

    for question in data["quiz"]:

        if not isinstance(question, dict):
            continue

        options = question.get("options")
        answer = question.get("answer")

        if (
            question.get("question")
            and isinstance(options, list)
            and len(options) == 4
            and answer in options
        ):
            valid_quiz.append({
                "question": str(question["question"]).strip(),
                "options": [
                    str(option).strip()
                    for option in options
                ],
                "answer": str(answer).strip(),
            })

    if len(valid_flashcards) < flashcard_count:
        raise ValueError(
            f"AI returned only {len(valid_flashcards)} valid flashcards; "
            f"{flashcard_count} were requested."
        )

    if len(valid_quiz) < quiz_count:
        raise ValueError(
            f"AI returned only {len(valid_quiz)} valid quiz questions; "
            f"{quiz_count} were requested."
        )

    data["flashcards"] = valid_flashcards[:flashcard_count]
    data["quiz"] = valid_quiz[:quiz_count]

    data["revision_notes"] = [
        str(note).strip()
        for note in data["revision_notes"]
        if str(note).strip()
    ]

    data["summary"] = str(data["summary"]).strip()

    return data


def generate_study_material(
    text,
    difficulty="easy",
    flashcard_count=10,
    quiz_count=10,
    include_summary=True,
    include_flashcards=True,
    include_quiz=True,
    include_revision=True,
):

    api_key = GEMINI_API_KEY

    if not api_key or api_key.strip() in {
        "",
        "put_your_key_here"
    }:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. "
            "Add your Gemini API key to .env."
        )

    if not text or not text.strip():
        raise ValueError("No study text was supplied.")

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=120000
        )
    )

    print("STUDY MATERIAL GENERATION STARTED", flush=True)
    print("MODEL:", MODEL_NAME, flush=True)
    print("TEXT LENGTH:", len(text), flush=True)

    prompt = f"""
You are Chapter, an advanced academic study assistant.

Your job is to transform the supplied study material into
HIGH-QUALITY, COMPREHENSIVE, EXAM-ORIENTED study resources.

The summary is especially important.

The student should be able to read the generated summary
instead of repeatedly reading the original material.

Do NOT produce a tiny paragraph.

========================================
SUMMARY REQUIREMENTS
========================================

If summary is enabled:

Create a comprehensive summary of the entire supplied material.

The summary should:

1. Cover ALL major topics present in the material.
2. Explain concepts clearly rather than merely listing them.
3. Preserve important definitions.
4. Explain important terminology.
5. Include classifications and types where present.
6. Include advantages and disadvantages where present.
7. Include comparisons and differences where present.
8. Include algorithms or processes step-by-step where present.
9. Include formulas exactly when they appear in the material.
10. Explain what each formula is used for.
11. Include examples from the material when useful.
12. Include important conditions, assumptions and exceptions.
13. Include important diagrams conceptually in text when diagrams
    are present. Do not invent diagrams.
14. Highlight exam-important concepts.
15. Maintain the logical order of the original material.
16. Avoid unnecessary repetition.
17. Do not remove technical details simply to make the summary short.
18. Use headings and subheadings.
19. Use numbered lists and bullet points where appropriate.
20. Make the summary detailed enough for exam preparation.

The summary should generally contain:

OVERVIEW

1. Main Concepts
2. Important Definitions
3. Detailed Explanation of Concepts
4. Types / Classification
5. Working / Steps / Algorithms
6. Formulas and Important Rules
7. Examples
8. Advantages / Disadvantages
9. Comparisons
10. Exam Important Points
11. Quick Revision

Only include sections that are actually relevant
to the supplied material.

IMPORTANT:

Do not invent information.

If a topic is not present in the material,
do not add outside information.

========================================
REVISION NOTES
========================================

If revision notes are enabled:

Create concise but useful revision points.

Each point should contain an actual important fact,
concept, formula, definition, or exam point.

Do not make generic statements.

========================================
FLASHCARDS
========================================

If flashcards are enabled:

Create exactly {flashcard_count} flashcards.

Flashcards should test meaningful concepts,
definitions, formulas, applications and differences.

Avoid trivial questions.

========================================
QUIZ
========================================

If quiz is enabled:

Create exactly {quiz_count} multiple-choice questions.

Difficulty:
{difficulty}

Questions should test understanding,
not only memorization.

Each question must have exactly four options.

The answer must exactly match one option.

Do not create duplicate questions.

========================================
OUTPUT FORMAT
========================================

Return ONLY valid JSON.

Do not use Markdown code fences.

Use exactly this structure:

{{
    "summary": "Detailed structured summary",
    "revision_notes": [
        "Important revision point 1",
        "Important revision point 2"
    ],
    "flashcards": [
        {{
            "question": "Question",
            "answer": "Answer"
        }}
    ],
    "quiz": [
        {{
            "question": "Question",
            "options": [
                "Option 1",
                "Option 2",
                "Option 3",
                "Option 4"
            ],
            "answer": "Option 1"
        }}
    ]
}}

========================================
FEATURE SETTINGS
========================================

summary={include_summary}
revision={include_revision}
flashcards={include_flashcards}
quiz={include_quiz}

If summary is disabled:
"summary": ""

If revision is disabled:
"revision_notes": []

If flashcards are disabled:
"flashcards": []

If quiz is disabled:
"quiz": []

========================================
STUDY MATERIAL
========================================

{text}
"""

    response = _generate_with_retry(client, prompt)

    response_text = _clean_json(response.text)

    try:
        data = json.loads(response_text)

    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError(
            "Gemini returned invalid JSON."
        ) from exc

    result = _validate_result(
        data,
        flashcard_count if include_flashcards else 0,
        quiz_count if include_quiz else 0,
    )

    print("STUDY MATERIAL GENERATION COMPLETED", flush=True)

    return result
