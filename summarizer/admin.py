from django.contrib import admin
from .models import Summary, Quiz, Question

@admin.register(Summary)
class SummaryAdmin(admin.ModelAdmin):
    """Admin interface for Summary model"""
    list_display = ['id', 'created_at', 'num_sentences', 'original_word_count',
                    'summary_word_count', 'compression_ratio', 'quiz_count']
    list_filter = ['created_at', 'num_sentences']
    search_fields = ['original_text', 'summary_text']
    readonly_fields = ['created_at', 'compression_ratio']

    def quiz_count(self, obj):
        return obj.quizzes.count()
    quiz_count.short_description = 'Quizzes Taken'

class QuestionInline(admin.TabularInline):
    """Inline display of questions in Quiz admin"""
    model = Question
    extra = 0
    readonly_fields = ['question_text', 'correct_answer', 'user_answer', 
                      'attempts', 'is_correct', 'answered_at']

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    """Admin interface for Quiz model"""
    list_display = ['id', 'summary', 'score', 'num_questions', 'percentage', 
                    'passed', 'created_at', 'completed_at']
    list_filter = ['created_at', 'completed_at']
    search_fields = ['summary__summary_text']
    readonly_fields = ['created_at', 'completed_at', 'percentage']
    inlines = [QuestionInline]

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Admin interface for the Question model"""
    list_display = ['id', 'quiz', 'is_correct', 'attempts', 'answered_at']
    list_filter = ['is_correct', 'answered_at']
    search_fields = ['question_text', 'correct_answer']
    readonly_fields = ['answered_at']