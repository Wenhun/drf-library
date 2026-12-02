from rest_framework import routers

from borrowings.views import BorrowingViewSet

app_name = "borrowing"

default_router = routers.DefaultRouter()
default_router.register(r"borrowing", BorrowingViewSet, basename="borrowing")


urlpatterns = default_router.urls
