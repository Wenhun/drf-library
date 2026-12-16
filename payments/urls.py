from rest_framework import routers

from payments.views import PaymentViewSet

app_name = "payments"

default_router = routers.DefaultRouter()
default_router.register(r"payments", PaymentViewSet, basename="payments")

urlpatterns = default_router.urls
