from django.urls import path
from apis.views.test_console import TestConsoleView
from apis.views.consume_views import ConsumeAPIView
from apis.views.publish_views import (
    MyAPIsView,
    CreateAPIView,
    APIDetailView,
    SubmitForApprovalView,
)

urlpatterns = [
    # Test console
    path("test/", TestConsoleView.as_view()),
    
    # Consume APIs
    path("consume/", ConsumeAPIView.as_view()),
    
    # Publish APIs (seller)
    path("my/", MyAPIsView.as_view()),
    path("create/", CreateAPIView.as_view()),
    path("<int:api_id>/", APIDetailView.as_view()),
    path("<int:api_id>/submit/", SubmitForApprovalView.as_view()),
]