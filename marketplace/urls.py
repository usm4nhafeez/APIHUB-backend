from django.urls import path
from marketplace.views import PublicAPIListView, PublicAPIDetailView

urlpatterns = [
    path("", PublicAPIListView.as_view()),
    path("<int:api_id>/", PublicAPIDetailView.as_view()),
]