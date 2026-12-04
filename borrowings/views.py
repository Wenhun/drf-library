from django.db.models import QuerySet

from borrowings.serializers import *
from rest_framework import viewsets, status
from borrowings.models import Borrowing
from rest_framework.serializers import ModelSerializer
from rest_framework.permissions import IsAuthenticated

from typing import Type


class BorrowingViewSet(viewsets.ModelViewSet):
    queryset = Borrowing.objects.select_related("book", "user")
    serializer_class = BorrowingDetailSerializer
    permission_classes = (IsAuthenticated,)

    def get_serializer_class(self) -> Type[ModelSerializer]:
        """Return the appropriate serializer class based on the request."""

        if self.action == "list":
            return BorrowingListSerializer

        if self.action == "retrieve":
            return BorrowingDetailSerializer

        if self.action == "create":
            return BorrowingCreateSerializer

        return super().get_serializer_class()

    def perform_create(self, serializer: ModelSerializer) -> None:
        borrowing = serializer.save(user=self.request.user)

        book = borrowing.book
        book.inventory -= 1
        book.save()

    def get_queryset(self) -> QuerySet:
        queryset = Borrowing.objects.select_related("user", "book")

        if self.request.user.is_staff:
            return queryset

        return queryset.filter(user=self.request.user)
