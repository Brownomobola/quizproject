from time import timezone
from django.shortcuts import get_object_or_404, render, redirect
from django.views.decorators.http import require_http_methods
from django.utils import timezone
import re
import random
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
from sumy.utils import get_stop_words
from sumy.nlp.stemmers import Stemmer
from sklearn.feature_extraction.text import TfidfVectorizer
import nltk
from .models import Summary, Question, Quiz

# Download the required nltk tokenizer for the summarization
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)


def home(request):
    """Display the home page with input form and the recent summaries."""
    recent_summaries = Summary.objects.all()[:10]
    return render(request, 'summarizer/home.html', {
        'recent_summaries': recent_summaries
    })


def generate_summary(text, num_sentences=5):
    """
    Generate a summary of the input text using LSA.
    
    Parameters:
        text (str): The input text to summarize
        num_sentences (int): Number of sentences in summary
    
    Returns:
        str: The generated summary
    """
    if not text.strip():
        raise ValueError("Input text cannot be empty")
    if not isinstance(num_sentences, int) or num_sentences <= 0:
        raise ValueError("Number of sentences must be a positive integer")

    parser = PlaintextParser.from_string(text, Tokenizer("english"))
    summarizer = LsaSummarizer(Stemmer("english"))
    summarizer.stop_words = get_stop_words("english")
    
    summary_sentences = summarizer(parser.document, num_sentences)
    summary = ' '.join(str(sentence) for sentence in summary_sentences)
    
    return summary


def generate_quiz(text, num_questions=3):
    """
    Generate fill-in-the-blank quiz questions from text.
    
    Parameters:
        text (str): The input text
        num_questions (int): Number of questions to generate
    
    Returns:
        list: List of question dictionaries
    """
    sentences = re.split(r'(?<=[.?!]) +', text)
    sentences = [s for s in sentences if s.strip()]
    random.shuffle(sentences)
    quiz = []

    if not sentences:
        return quiz

    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(sentences)
    feature_names = vectorizer.get_feature_names_out()

    for i, sentence in enumerate(sentences[:num_questions * 3]):  # Check more sentences
        if len(quiz) >= num_questions:
            break
            
        words = sentence.split()
        if len(words) < 5:
            continue

        row = tfidf_matrix[i].toarray()[0] # type: ignore
        top_3_indices = row.argsort()[-3:][::-1]
        
        if len(top_3_indices) == 0:
            continue
            
        random_choice = random.choice(top_3_indices)
        answer = feature_names[random_choice]

        question = re.sub(rf'\b{answer}\b', '_____', sentence, flags=re.IGNORECASE)
        
        quiz.append({
            "question": question,
            "answer": answer
        })

    return quiz


@require_http_methods(["GET", "POST"])
def generate_summary_view(request):
    """Handle summary generation from text or file upload."""
    if request.method == 'POST':
        text = request.POST.get('text', '')
        uploaded_file = request.FILES.get('file')
        num_sentences = int(request.POST.get('num_sentences', 5))
        
        # Handle file upload
        if uploaded_file:
            text = uploaded_file.read().decode('utf-8')
        
        if not text.strip():
            recent_summaries = Summary.objects.all()[:10]
            return render(request, 'summarizer/home.html', {
                'error': 'Please provide text or upload a file.',
                'recent_summaries': recent_summaries
            })
        
        try:
            summary_text = generate_summary(text, num_sentences)
            
            # Save to database
            summary = Summary.objects.create(
                original_text = text,
                summary_text = summary_text,
                num_sentences=num_sentences,
                original_word_count=len(text.split()),
                summary_word_count=len(summary_text.split())
            )

            # Store summary ID in session
            request.session['summary_id'] = summary.id
            
            
            return render(request, 'summarizer/summary.html', {
                'summary': summary,
            })
        
        except Exception as e:
            recent_summaries = Summary.objects.all()[:10]
            return render(request, 'summarizer/home.html', {
                'error': f'Error generating summary: {str(e)}',
                'recent_summaries': recent_summaries
            })
    
    return redirect('summarizer:home')


@require_http_methods(["GET", "POST"])
def quiz_view(request):
    """Display quiz questions."""
    if request.method == 'POST':
        num_questions = int(request.POST.get('num_questions', 3))
        summary_id = request.session.get('summary_id')
        
        from_history = request.POST.get('from_history')
        if from_history:
            summary_id = int(from_history)
            request.session['summary_id'] = summary_id
        else:
            summary_id = request.session.get('summary_id')

        if not summary_id:
            return redirect('summarizer:home')
        
        summary = get_object_or_404(Summary, id=summary_id)

        try:
            questions_data = generate_quiz(summary.summary_text, num_questions)
            
            if not questions_data:
                return render(request, 'summarizer/summary.html', {
                    'summary': summary,
                    'error': 'Unable to generate quiz questions. The text may be too short.'
                })
            
            # Create Quiz in database
            quiz = Quiz.objects.create(
                summary=summary,
                num_questions=len(questions_data),
                score=0
            )
            
            # Create Question objects
            for q_data in questions_data:
                Question.objects.create(
                    quiz=quiz,
                    question_text=q_data['question'],
                    correct_answer=q_data['answer']
                )
            
            # Store quiz ID in session
            request.session['quiz_id'] = quiz.id
            request.session['current_question_index'] = 0
            
            first_question = quiz.questions.first()
            
            return render(request, 'summarizer/quiz.html', {
                'question': first_question,
                'question_num': 1,
                'total_questions': quiz.num_questions,
            })
        
        except Exception as e:
            return render(request, 'summarizer/summary.html', {
                'summary': summary,
                'error': f'Error generating quiz: {str(e)}'
            })
    
    # GET request - display current question
    quiz_id = request.session.get('quiz_id')
    current_index = request.session.get('current_question_index', 0)
    
    if not quiz_id:
        return redirect('summarizer:home')
    
    quiz = get_object_or_404(Quiz, id=quiz_id)
    questions = list(quiz.questions.all())
    
    if current_index >= len(questions):
        return redirect('summarizer:home')
    
    return render(request, 'summarizer/quiz.html', {
        'question': questions[current_index],
        'question_num': current_index + 1,
        'total_questions': len(questions),
    })
    

@require_http_methods(["POST"])
def submit_answer(request):
    """Handle quiz answer submission."""
    quiz_id = request.session.get('quiz_id')
    current_index = request.session.get('current_question_index', 0)
    
    if not quiz_id:
        return redirect('summarizer:home')
    
    quiz = get_object_or_404(Quiz, id=quiz_id)
    questions = list(quiz.questions.all())
    
    if current_index >= len(questions):
        return redirect('summarizer:home')
    
    current_question = questions[current_index]
    user_answer = request.POST.get('answer', '').strip()
    
    # Update attempts
    current_question.attempts += 1
    
    # Check answer
    is_correct = user_answer.lower() == current_question.correct_answer.lower()
    
    if is_correct:
        current_question.is_correct = True
        current_question.user_answer = user_answer
        current_question.answered_at = timezone.now()
        current_question.save()
        
        # Update quiz score
        quiz.score += 1
        quiz.save()
        
        # Move to next question
        request.session['current_question_index'] = current_index + 1
        
        # Check if quiz is complete
        if current_index + 1 >= len(questions):
            quiz.completed_at = timezone.now()
            quiz.save()
            return redirect('summarizer:quiz_results')
        
        # Next question
        next_question = questions[current_index + 1]
        return render(request, 'summarizer/quiz.html', {
            'question': next_question,
            'question_num': current_index + 2,
            'total_questions': len(questions),
            'message': 'Correct! 🎉',
            'message_type': 'success'
        })
    
    else:
        # Wrong answer
        if current_question.attempts >= 3:
            # Max attempts reached
            current_question.user_answer = user_answer
            current_question.answered_at = timezone.now()
            current_question.save()
            
            # Move to next question
            request.session['current_question_index'] = current_index + 1
            
            if current_index + 1 >= len(questions):
                quiz.completed_at = timezone.now()
                quiz.save()
                return redirect('summarizer:quiz_results')
            
            next_question = questions[current_index + 1]
            return render(request, 'summarizer/quiz.html', {
                'question': next_question,
                'question_num': current_index + 2,
                'total_questions': len(questions),
                'message': f'The correct answer was: {current_question.correct_answer}',
                'message_type': 'error'
            })
        else:
            # Allow retry
            current_question.save()
            return render(request, 'summarizer/quiz.html', {
                'question': current_question,
                'question_num': current_index + 1,
                'total_questions': len(questions),
                'message': f'Incorrect, try again. You have {int(3 - current_question.attempts)} attempts left.',
                'message_type': 'warning'
            })


def quiz_results(request):
    """Display quiz results."""
    quiz_id = request.session.get('quiz_id')
    
    if not quiz_id:
        return redirect('summarizer:home')
    
    quiz = get_object_or_404(Quiz, id=quiz_id)
    questions = quiz.questions.all()
    
    # Clear quiz session data
    request.session.pop('quiz_id', None)
    request.session.pop('current_question_index', None)
    
    return render(request, 'summarizer/results.html', {
        'quiz': quiz,
        'questions': questions,
    })


def view_summary(request, summary_id):
    """View a specific summary and its quiz history."""
    summary = get_object_or_404(Summary, id=summary_id)
    quizzes = summary.quizzes.all()
    
    request.session['summary_id'] = summary.id

    return render(request, 'summarizer/view_summary.html', {
        'summary': summary,
        'quizzes': quizzes,
    })


def summary_history(request):
    """View all summaries."""
    summaries = Summary.objects.all()
    return render(request, 'summarizer/history.html', {
        'summaries': summaries,
    })

def quiz_detail(request, quiz_id):
    """View details of a specific quiz attempt."""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    questions = quiz.questions.all()
    
    return render(request, 'summarizer/quiz_detail.html', {
        'quiz': quiz,
        'questions': questions,
    })