from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("screenings/<int:pk>/", views.screening_detail, name="screening_detail"),
]
