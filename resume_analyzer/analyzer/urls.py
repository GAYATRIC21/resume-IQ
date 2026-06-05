from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.upload_resume, name='upload_resume'),
    path('results/<int:pk>/', views.results, name='results'),
    path('history/', views.history, name='history'),
    path('delete/<int:pk>/', views.delete_analysis, name='delete_analysis'),
]
