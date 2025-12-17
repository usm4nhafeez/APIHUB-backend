from django.urls import path
from adminpanel.views import (
    AdminDashboardView,
    AdminAPIListView,
    APIApprovalView,
    UserListView,
    UserBlockView,
)

urlpatterns = [
    path("dashboard/", AdminDashboardView.as_view()),
    path("apis/", AdminAPIListView.as_view()),
    path("apis/<int:api_id>/review/", APIApprovalView.as_view()),
    path("users/", UserListView.as_view()),
    path("users/<int:user_id>/block/", UserBlockView.as_view()),
]