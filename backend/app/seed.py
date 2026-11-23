"""Fill the database with demo content and accounts.

Run from the backend folder with:  python -m app.seed
"""
from app import models
from app.database import Base, SessionLocal, engine
from app.security import hash_password

# Each question: (question text, [options], index of the correct option, explanation)
CONTENT = {
    "Maths": [
        {
            "title": "Fractions",
            "lesson": (
                "A fraction shows a part of a whole.\n\n"
                "In 3/4, the top number (3) is the NUMERATOR. It tells how many parts we have.\n"
                "The bottom number (4) is the DENOMINATOR. It tells how many equal parts the whole is cut into.\n\n"
                "Adding fractions with the same denominator: add the numerators and keep the denominator.\n"
                "Example: 1/5 + 2/5 = 3/5\n\n"
                "Equivalent fractions show the same amount: 1/2 = 2/4 = 4/8."
            ),
            "questions": [
                ("In the fraction 3/7, what is the denominator?", ["3", "7", "10", "4"], 1,
                 "The denominator is the bottom number. It is 7."),
                ("What is 2/9 + 5/9?", ["7/18", "7/9", "3/9", "10/9"], 1,
                 "Same denominator: add the numerators (2 + 5 = 7) and keep 9. So 7/9."),
                ("Which fraction is equal to 1/2?", ["2/3", "3/6", "1/4", "2/5"], 1,
                 "3/6 means 3 out of 6 parts, which is half."),
                ("A pizza is cut into 8 equal slices. Ali eats 3. What fraction did he eat?",
                 ["3/8", "8/3", "5/8", "3/5"], 0,
                 "He ate 3 parts out of 8 equal parts, so 3/8."),
                ("Which fraction is the biggest?", ["1/4", "2/4", "3/4", "1/2"], 2,
                 "1/2 is the same as 2/4. With the same denominator, the biggest numerator wins: 3/4."),
            ],
        },
        {
            "title": "Decimals",
            "lesson": (
                "A decimal is another way to write a fraction.\n\n"
                "The dot is called the DECIMAL POINT.\n"
                "The first place after the point is TENTHS: 0.3 = 3/10.\n"
                "The second place is HUNDREDTHS: 0.07 = 7/100.\n\n"
                "To add decimals, line up the decimal points and add like normal numbers.\n"
                "Example: 2.5 + 1.3 = 3.8"
            ),
            "questions": [
                ("How do you write 7/10 as a decimal?", ["7.0", "0.07", "0.7", "70"], 2,
                 "7 tenths is written as 0.7."),
                ("What is 2.4 + 1.5?", ["3.9", "3.19", "4.9", "39"], 0,
                 "Line up the points: 2.4 + 1.5 = 3.9."),
                ("In 5.36, which digit is in the tenths place?", ["5", "3", "6", "36"], 1,
                 "The first digit after the decimal point is the tenths place: 3."),
                ("Which number is the biggest?", ["0.5", "0.45", "0.09", "0.4"], 0,
                 "0.5 is the same as 0.50, which is bigger than 0.45, 0.40 and 0.09."),
                ("What is 0.25 written as a fraction?", ["25/10", "25/100", "2/5", "25/1000"], 1,
                 "Two places after the point means hundredths, so 0.25 = 25/100."),
            ],
        },
    ],
    "English": [
        {
            "title": "Nouns",
            "lesson": (
                "A NOUN is a naming word. It names a person, place, animal or thing.\n\n"
                "Person: teacher, Ayesha    Place: school, Lahore\n"
                "Animal: cat, horse          Thing: book, pencil\n\n"
                "COMMON nouns are general names: city, boy, river.\n"
                "PROPER nouns are special names and always start with a capital letter: Karachi, Ali, Indus.\n\n"
                "Plural means more than one: book -> books, box -> boxes, child -> children."
            ),
            "questions": [
                ("Which word is a noun?", ["run", "happy", "garden", "quickly"], 2,
                 "A garden is a place, so it is a noun."),
                ("Which of these is a proper noun?", ["city", "Islamabad", "river", "school"], 1,
                 "Islamabad is the special name of a city, so it is a proper noun."),
                ("What is the plural of 'child'?", ["childs", "childes", "children", "childrens"], 2,
                 "'Child' has a special plural: children."),
                ("Find the noun: 'The dog barked loudly.'", ["The", "dog", "barked", "loudly"], 1,
                 "'Dog' names an animal, so it is the noun."),
                ("What is the plural of 'box'?", ["boxs", "boxes", "boxies", "box"], 1,
                 "Words ending in x add -es: boxes."),
            ],
        },
        {
            "title": "Adjectives",
            "lesson": (
                "An ADJECTIVE is a describing word. It tells us more about a noun.\n\n"
                "It can describe colour (red), size (big), number (three), feeling (happy) or quality (kind).\n"
                "Example: 'She has a RED bag.' Red describes the bag.\n\n"
                "Comparing with adjectives:\n"
                "tall -> taller -> tallest\n"
                "big -> bigger -> biggest\n"
                "good -> better -> best"
            ),
            "questions": [
                ("Which word is an adjective?", ["jump", "beautiful", "teacher", "slowly"], 1,
                 "'Beautiful' describes a noun, so it is an adjective."),
                ("Find the adjective: 'Sara wore a blue dress.'", ["Sara", "wore", "blue", "dress"], 2,
                 "'Blue' describes the dress."),
                ("Complete: 'An elephant is ___ than a cat.'", ["big", "bigger", "biggest", "more big"], 1,
                 "We compare two things with -er: bigger."),
                ("Which is correct?", ["gooder", "more good", "better", "bestest"], 2,
                 "'Good' changes to 'better' when comparing two things."),
                ("Complete: 'Mount Everest is the ___ mountain in the world.'",
                 ["high", "higher", "highest", "most high"], 2,
                 "When comparing more than two, use -est: highest."),
            ],
        },
    ],
}


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(models.Subject).first():
            print("Database already has content. Nothing to do.")
            return

        # Demo accounts (passwords are stored as hashes, never as plain text)
        parent = models.User(
            full_name="Mr. Khan",
            username="parent",
            password_hash=hash_password("parent123"),
            role="parent",
        )
        db.add(parent)
        db.flush()  # gives the parent an id so the student can point to it

        student = models.User(
            full_name="Ali Khan",
            username="ali",
            password_hash=hash_password("student123"),
            role="student",
            parent_id=parent.id,
        )
        db.add(student)

        # Subjects, topics, questions and options
        for subject_name, topics in CONTENT.items():
            subject = models.Subject(name=subject_name)
            db.add(subject)

            for position, topic_data in enumerate(topics, start=1):
                topic = models.Topic(
                    subject=subject,
                    title=topic_data["title"],
                    lesson_content=topic_data["lesson"],
                    order_number=position,
                )
                db.add(topic)

                for text, options, correct_index, explanation in topic_data["questions"]:
                    question = models.Question(topic=topic, text=text, explanation=explanation)
                    db.add(question)
                    for index, option_text in enumerate(options):
                        db.add(models.Option(
                            question=question,
                            text=option_text,
                            is_correct=(index == correct_index),
                        ))

        db.commit()
        print("Done! Added 2 users, 2 subjects, 4 topics and 20 questions.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
