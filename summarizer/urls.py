from django.urls import path
from . import views

app_name = 'summarizer'

urlpatterns = [
    path('', views.home, name='home'),
    path('generate-summary/', views.generate_summary_view, name='generate_summary'),
    path('quiz/', views.quiz_view, name='quiz'),
    path('submit-answer/', views.submit_answer, name='submit_answer'),
    path('quiz-results/', views.quiz_results, name='quiz_results'),
    path('summary/<int:summary_id>/', views.view_summary, name='view_summary'),
    path('history/', views.summary_history, name='history'),
    path('quiz/<int:quiz_id>/', views.quiz_detail, name='quiz_detail'),
]