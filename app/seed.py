"""Seed data and the `flask seed` command.

Running ``flask seed`` fills the database with a starter set of vocabulary,
grammar topics, quiz questions and writing prompts so the app is useful the
moment it is cloned. It is safe to run repeatedly (it resets the content
tables first).
"""

from __future__ import annotations

from flask import Flask
from sqlalchemy import func

from app.extensions import db
from app.models import (
    GrammarTopic,
    QuizQuestion,
    Word,
    WritingPrompt,
)

WORDS: list[dict[str, str]] = [
    # A1
    {
        "german": "Haus",
        "english": "house",
        "article": "das",
        "plural": "Häuser",
        "example_de": "Das Haus ist groß.",
        "example_en": "The house is big.",
        "cefr_level": "A1",
        "category": "home",
    },
    {
        "german": "Frau",
        "english": "woman / Mrs",
        "article": "die",
        "plural": "Frauen",
        "example_de": "Die Frau liest ein Buch.",
        "example_en": "The woman is reading a book.",
        "cefr_level": "A1",
        "category": "people",
    },
    {
        "german": "Mann",
        "english": "man",
        "article": "der",
        "plural": "Männer",
        "example_de": "Der Mann trinkt Kaffee.",
        "example_en": "The man is drinking coffee.",
        "cefr_level": "A1",
        "category": "people",
    },
    {
        "german": "Wasser",
        "english": "water",
        "article": "das",
        "plural": "",
        "example_de": "Ich trinke Wasser.",
        "example_en": "I drink water.",
        "cefr_level": "A1",
        "category": "food",
    },
    {
        "german": "essen",
        "english": "to eat",
        "article": "",
        "plural": "",
        "example_de": "Wir essen um sieben Uhr.",
        "example_en": "We eat at seven o'clock.",
        "cefr_level": "A1",
        "category": "verbs",
    },
    {
        "german": "Schule",
        "english": "school",
        "article": "die",
        "plural": "Schulen",
        "example_de": "Die Schule beginnt um acht.",
        "example_en": "School starts at eight.",
        "cefr_level": "A1",
        "category": "education",
    },
    # A2
    {
        "german": "Reise",
        "english": "journey / trip",
        "article": "die",
        "plural": "Reisen",
        "example_de": "Die Reise war lang.",
        "example_en": "The trip was long.",
        "cefr_level": "A2",
        "category": "travel",
    },
    {
        "german": "Bahnhof",
        "english": "train station",
        "article": "der",
        "plural": "Bahnhöfe",
        "example_de": "Der Bahnhof ist im Zentrum.",
        "example_en": "The station is in the centre.",
        "cefr_level": "A2",
        "category": "travel",
    },
    {
        "german": "gesund",
        "english": "healthy",
        "article": "",
        "plural": "",
        "example_de": "Obst ist gesund.",
        "example_en": "Fruit is healthy.",
        "cefr_level": "A2",
        "category": "health",
    },
    {
        "german": "Termin",
        "english": "appointment",
        "article": "der",
        "plural": "Termine",
        "example_de": "Ich habe einen Termin beim Arzt.",
        "example_en": "I have a doctor's appointment.",
        "cefr_level": "A2",
        "category": "daily life",
    },
    {
        "german": "einkaufen",
        "english": "to shop",
        "article": "",
        "plural": "",
        "example_de": "Am Samstag gehe ich einkaufen.",
        "example_en": "On Saturday I go shopping.",
        "cefr_level": "A2",
        "category": "verbs",
    },
    # B1
    {
        "german": "Umwelt",
        "english": "environment",
        "article": "die",
        "plural": "",
        "example_de": "Wir müssen die Umwelt schützen.",
        "example_en": "We must protect the environment.",
        "cefr_level": "B1",
        "category": "society",
    },
    {
        "german": "Erfahrung",
        "english": "experience",
        "article": "die",
        "plural": "Erfahrungen",
        "example_de": "Er hat viel Erfahrung.",
        "example_en": "He has a lot of experience.",
        "cefr_level": "B1",
        "category": "work",
    },
    {
        "german": "empfehlen",
        "english": "to recommend",
        "article": "",
        "plural": "",
        "example_de": "Ich empfehle dieses Buch.",
        "example_en": "I recommend this book.",
        "cefr_level": "B1",
        "category": "verbs",
    },
    {
        "german": "Meinung",
        "english": "opinion",
        "article": "die",
        "plural": "Meinungen",
        "example_de": "Meiner Meinung nach ist das falsch.",
        "example_en": "In my opinion that is wrong.",
        "cefr_level": "B1",
        "category": "communication",
    },
    # B2
    {
        "german": "Herausforderung",
        "english": "challenge",
        "article": "die",
        "plural": "Herausforderungen",
        "example_de": "Das ist eine große Herausforderung.",
        "example_en": "That is a big challenge.",
        "cefr_level": "B2",
        "category": "abstract",
    },
    {
        "german": "Zusammenhang",
        "english": "connection / context",
        "article": "der",
        "plural": "Zusammenhänge",
        "example_de": "In diesem Zusammenhang ist das wichtig.",
        "example_en": "In this context that is important.",
        "cefr_level": "B2",
        "category": "abstract",
    },
    {
        "german": "berücksichtigen",
        "english": "to take into account",
        "article": "",
        "plural": "",
        "example_de": "Wir müssen alle Faktoren berücksichtigen.",
        "example_en": "We must take all factors into account.",
        "cefr_level": "B2",
        "category": "verbs",
    },
]

GRAMMAR: list[dict[str, str]] = [
    {
        "title": "Definite articles (der, die, das)",
        "cefr_level": "A1",
        "summary": "Every German noun has a gender: masculine (der), feminine (die) or neuter (das).",
        "explanation": (
            "German nouns are grouped into three genders. The article changes with the "
            "gender: der Mann (m), die Frau (f), das Kind (n). Because the gender is often "
            "not predictable, it is best to learn every noun together with its article."
        ),
        "tips": (
            "Always memorise the article with the word (say 'das Haus', not just 'Haus'). "
            "Many words ending in -ung, -heit, -keit are feminine (die)."
        ),
        "example": "der Tisch, die Lampe, das Fenster",
    },
    {
        "title": "Present tense of regular verbs",
        "cefr_level": "A1",
        "summary": "Regular verbs follow a fixed set of endings in the present tense.",
        "explanation": (
            "Take the verb stem (spielen -> spiel-) and add the endings: ich -e, du -st, "
            "er/sie/es -t, wir -en, ihr -t, sie/Sie -en."
        ),
        "tips": "Learn the endings as a small table and practise with common verbs like machen and lernen.",
        "example": "ich spiele, du spielst, er spielt, wir spielen",
    },
    {
        "title": "Accusative case",
        "cefr_level": "A2",
        "summary": "The accusative marks the direct object; only the masculine article changes.",
        "explanation": (
            "In the accusative, der becomes den, while die, das and plural die stay the same. "
            "Use it for the object of many verbs: Ich sehe den Mann."
        ),
        "tips": "Remember the phrase 'den for masculine'. Verbs like haben, sehen, kaufen take the accusative.",
        "example": "Ich habe einen Bruder. Er kauft den Apfel.",
    },
    {
        "title": "Perfect tense (Perfekt)",
        "cefr_level": "A2",
        "summary": "The everyday past tense in spoken German: haben/sein + past participle.",
        "explanation": (
            "Form the Perfekt with a helper verb (haben or sein) and the past participle at "
            "the end: Ich habe gespielt. Ich bin gegangen. Verbs of movement usually take sein."
        ),
        "tips": "Movement/change verbs (gehen, kommen, fahren) use sein; most others use haben.",
        "example": "Wir haben gegessen. Sie ist nach Berlin gefahren.",
    },
    {
        "title": "Subordinate clauses with 'weil'",
        "cefr_level": "B1",
        "summary": "After 'weil', the conjugated verb goes to the end of the clause.",
        "explanation": (
            "Conjunctions like weil, dass and wenn send the verb to the end: "
            "Ich lerne Deutsch, weil ich in Deutschland studieren möchte."
        ),
        "tips": "Say the main clause, then 'weil', then keep the verb for the very end.",
        "example": "Ich bleibe zu Hause, weil ich krank bin.",
    },
    {
        "title": "Passive voice (Passiv)",
        "cefr_level": "B2",
        "summary": "Focus on the action, not who does it: werden + past participle.",
        "explanation": (
            "The passive is formed with werden plus the past participle: "
            "Das Haus wird gebaut. In the past: Das Haus wurde gebaut."
        ),
        "tips": "Use the passive when the 'doer' is unknown or unimportant, common in formal writing.",
        "example": "Die Rechnung wird morgen bezahlt.",
    },
]

QUIZZES: list[dict[str, object]] = [
    {
        "skill": "vocab",
        "cefr_level": "A1",
        "question": "Which article belongs to 'Haus'?",
        "choices": ["der", "die", "das"],
        "correct_index": 2,
        "explanation": "It is 'das Haus'.",
    },
    {
        "skill": "vocab",
        "cefr_level": "A1",
        "question": "What does 'Frau' mean?",
        "choices": ["man", "woman", "child"],
        "correct_index": 1,
        "explanation": "'Frau' means woman.",
    },
    {
        "skill": "grammar",
        "cefr_level": "A1",
        "question": "Complete: 'du ___' (spielen)",
        "choices": ["spielst", "spielt", "spielen"],
        "correct_index": 0,
        "explanation": "With 'du' the ending is -st.",
    },
    {
        "skill": "grammar",
        "cefr_level": "A2",
        "question": "Accusative: 'Ich sehe ___ Mann.'",
        "choices": ["der", "den", "dem"],
        "correct_index": 1,
        "explanation": "Masculine 'der' becomes 'den'.",
    },
    {
        "skill": "grammar",
        "cefr_level": "A2",
        "question": "Perfekt of 'gehen': 'Ich ___ gegangen.'",
        "choices": ["habe", "bin", "werde"],
        "correct_index": 1,
        "explanation": "Movement verbs use 'sein'.",
    },
    {
        "skill": "vocab",
        "cefr_level": "A2",
        "question": "What is a 'Bahnhof'?",
        "choices": ["airport", "train station", "bus"],
        "correct_index": 1,
        "explanation": "'Bahnhof' is a train station.",
    },
    {
        "skill": "vocab",
        "cefr_level": "B1",
        "question": "'empfehlen' means...",
        "choices": ["to forbid", "to recommend", "to repeat"],
        "correct_index": 1,
        "explanation": "'empfehlen' = to recommend.",
    },
    {
        "skill": "grammar",
        "cefr_level": "B1",
        "question": "Where does the verb go after 'weil'?",
        "choices": ["second position", "at the end", "first position"],
        "correct_index": 1,
        "explanation": "'weil' sends the verb to the end.",
    },
    {
        "skill": "vocab",
        "cefr_level": "B1",
        "question": "Which article belongs to 'Umwelt'?",
        "choices": ["der", "die", "das"],
        "correct_index": 1,
        "explanation": "It is 'die Umwelt'.",
    },
    {
        "skill": "grammar",
        "cefr_level": "B2",
        "question": "Passive: 'Das Haus ___ gebaut.'",
        "choices": ["wird", "hat", "ist"],
        "correct_index": 0,
        "explanation": "The passive uses 'werden'.",
    },
    {
        "skill": "vocab",
        "cefr_level": "B2",
        "question": "'Herausforderung' means...",
        "choices": ["holiday", "challenge", "agreement"],
        "correct_index": 1,
        "explanation": "'Herausforderung' = challenge.",
    },
    {
        "skill": "vocab",
        "cefr_level": "B2",
        "question": "'berücksichtigen' means...",
        "choices": ["to ignore", "to take into account", "to postpone"],
        "correct_index": 1,
        "explanation": "'berücksichtigen' = to take into account.",
    },
]

WRITING_PROMPTS: list[dict[str, object]] = [
    {
        "title": "Introduce yourself",
        "cefr_level": "A1",
        "min_words": 30,
        "prompt": "Write a short text about yourself: your name, age, where you live and your hobbies.",
    },
    {
        "title": "An email to a friend",
        "cefr_level": "A2",
        "min_words": 40,
        "prompt": "Write an email inviting a friend to your birthday party. Say when and where it is.",
    },
    {
        "title": "Your opinion: city vs. countryside",
        "cefr_level": "B1",
        "min_words": 80,
        "prompt": "Do you prefer living in a city or in the countryside? Give reasons for your opinion.",
    },
    {
        "title": "Formal complaint",
        "cefr_level": "B2",
        "min_words": 120,
        "prompt": "Write a formal letter to a hotel complaining about problems during your stay and ask for a solution.",
    },
]


def seed_database() -> dict[str, int]:
    """Reset content tables and insert the starter data. Returns counts."""
    QuizQuestion.query.delete()
    GrammarTopic.query.delete()
    WritingPrompt.query.delete()
    # Words have progress rows attached; delete via ORM so cascades apply.
    for word in Word.query.all():
        db.session.delete(word)
    db.session.commit()

    db.session.add_all(Word(**data) for data in WORDS)
    db.session.add_all(GrammarTopic(**data) for data in GRAMMAR)
    db.session.add_all(QuizQuestion(**data) for data in QUIZZES)
    db.session.add_all(WritingPrompt(**data) for data in WRITING_PROMPTS)
    db.session.commit()

    # Report the real row counts (queried after commit) so the summary always
    # reflects what is actually stored in the database.
    def _count(model: type) -> int:
        return db.session.scalar(db.select(func.count()).select_from(model)) or 0

    return {
        "words": _count(Word),
        "grammar_topics": _count(GrammarTopic),
        "quiz_questions": _count(QuizQuestion),
        "writing_prompts": _count(WritingPrompt),
    }


def register_cli(app: Flask) -> None:
    @app.cli.command("seed")
    def seed() -> None:
        """Populate the database with starter learning content."""
        counts = seed_database()
        summary = ", ".join(f"{value} {key}" for key, value in counts.items())
        print(f"Seeded: {summary}.")
