from django.urls import path
from analytics.views import APIAnalyticsView

urlpatterns = [
    path("api/<int:api_id>/", APIAnalyticsView.as_view()),
]