import re
import random
import os
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
from sumy.utils import get_stop_words
from sumy.nlp.stemmers import Stemmer
from sklearn.feature_extraction.text import TfidfVectorizer
import nltk

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)

def main():
    """
    Main function that orchestrates the text summarization and quiz generation workflow.
    
    Prompts the user for input text or file, generates a summary, and optionally
    creates and administers a quiz based on the summary content.
    
    Parameters:
        None
    
    Returns:
        None
    """
    # Load the file
    file = input("What would you like to summarize? ")
    if os.path.isfile(file):
        text = load_file(file)
    else:
        text = file

    # Generate the summary
    num_sentences = int(input("How many sentences do you want in your summary? "))
    summary = generate_summary(text, num_sentences)
    print("\n----Summary----")
    print(summary)

    # Generate the quiz if the user wants
    condition = input("\nWould you like to take a quiz to test you knowledge? (Yes/No): ")
    if condition.lower() == "yes":
        num_questions = int(input("How many question would you like in the quiz? "))
        questions = generate_quiz(summary, num_questions)
        print(ask_quiz(questions))

def load_file(filename: str) -> str:
    """
    Load and read the contents of a text file.
    
    Parameters:
        filename (str): The path to the file to be read.
    
    Returns:
        str: The complete text content of the file.
    
    Raises:
        FileNotFoundError: If the specified file does not exist.
    """
    try:
        with open(filename, encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"{filename} not found")


def generate_summary(text: str, num_sentences: int = 5) -> str:
    """
    Generate a summary of the input text using Latent Semantic Analysis (LSA).
    
    Uses the LSA algorithm to extract the most important sentences from the text
    and combine them into a concise summary.
    
    Parameters:
        text (str): The input text to be summarized.
        num_sentences (int, optional): The number of sentences to include in the summary.
            Defaults to 5.
    
    Returns:
        str: A summary containing the specified number of key sentences from the input text.
    
    Raises:
        ValueError: If the text is empty or contains only whitespace.
        ValueError: If num_sentences is not a positive integer.
    """
    if not text.strip():
        raise ValueError("Input file cannot be empty")
    if not isinstance(num_sentences, int) or num_sentences <= 0:
        raise ValueError("Number of Sentences must be a positive integer")

    # Initialize the parser
    parser = PlaintextParser.from_string(text, Tokenizer("english"))

    # Initialize the Summarizer
    summarizer = LsaSummarizer(Stemmer("english"))
    summarizer.stop_words = get_stop_words("english")

    # Generate summary
    summary_sentence = summarizer(parser.document, num_sentences)
    summary = ' '.join(str(sentence) for sentence in summary_sentence)

    return summary


def generate_quiz(text: str, num_questions: int = 3) -> list:
    """
    Generate fill-in-the-blank quiz questions from the input text.
    
    Uses TF-IDF (Term Frequency-Inverse Document Frequency) to identify important
    words in sentences and creates questions by replacing these keywords with blanks.
    Only sentences with 5 or more words are used to ensure meaningful questions.
    
    Parameters:
        text (str): The input text from which to generate quiz questions.
        num_questions (int, optional): The maximum number of questions to generate.
            Defaults to 3.
    
    Returns:
        list: A list of dictionaries, where each dictionary contains:
            - 'question' (str): The sentence with a keyword replaced by '_____'
            - 'answer' (str): The keyword that was removed from the sentence
    
    Note:
        The actual number of questions returned may be less than num_questions
        if there aren't enough suitable sentences (sentences with 5+ words).
    """
    sentences = re.split(r'(?<=[.?!]) +', text)
    random.shuffle(sentences)
    quiz = []

    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(sentences)
    feature_names = vectorizer.get_feature_names_out()

    for i, sentence in enumerate(sentences[:num_questions]):
        words = sentence.split()
        if len(words) < 5:  
            continue

        # Find the row with the highest TF-IDF in the sentence
        row = tfidf_matrix[i].toarray()[0] # type: ignore
        top_3_indices = row.argsort()[-3:][::-1]
        random_choice = random.choice(top_3_indices)
        answer = feature_names[random_choice]

        # Replace the word with a blank space
        question = re.sub(rf'\b{answer}\b', '_____', sentence, flags=re.IGNORECASE)
        quiz.append({
            "question": question,
            "answer": answer
        })

    return quiz

def ask_quiz(questions: list) -> str:
    """
    Administer a quiz by presenting questions to the user and tracking their score.
    
    Presents each question to the user with up to 3 attempts per question.
    Answers are case-insensitive. If the user fails all 3 attempts, the correct
    answer is displayed before moving to the next question.
    
    Parameters:
        questions (list): A list of question dictionaries, where each dictionary contains:
            - 'question' (str): The question text with a blank to fill
            - 'answer' (str): The correct answer for the question
    
    Returns:
        str: A formatted string showing the final score (e.g., "You scored 3/5.").
    
    Raises:
        ValueError: If the user provides invalid input (though currently caught and re-raised).
    """
    score = 0
    random.shuffle(questions) # Shuffle the questions

    for question in questions:
        for attempt in range(3):
            try:
                user_answer = input(f'{question["question"]}: ')
                if user_answer.lower() == question["answer"].lower():
                    print("Correct!")
                    score += 1
                    break
                else:
                    print("Incorrect. Try again.")
            except ValueError:
                raise ValueError("Invalid input. Please input the correct answer.")

            if attempt == 2:
                print(f'The correct answer is {question["answer"]}.')

    return f"You scored {score}/{len(questions)}."


if __name__ == "__main__":
    main()