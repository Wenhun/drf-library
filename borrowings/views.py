from datetime import date

from django.db.models import QuerySet
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response

from borrowings.serializers import *
from rest_framework import viewsets, status
from borrowings.models import Borrowing
from rest_framework.serializers import ModelSerializer
from rest_framework.permissions import IsAuthenticated

from typing import Type

from library.models import Book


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

        is_active = self.request.query_params.get("is_active")
        user_id = self.request.query_params.get("user_id")

        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)

        if is_active == "true":
            queryset = queryset.filter(actual_return_date__isnull=True)

        if self.request.user.is_staff and user_id:
            queryset = queryset.filter(user_id=user_id)

        return queryset

    @action(methods=["PATCH"], detail=True, url_path="return", url_name="return")
    def return_borrowing(self, request: Request, pk: int = None) -> Response:
        borrowing = self.get_object()

        if borrowing.actual_return_date:
            return Response(
                {"detail": "Book has already been returned"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        borrowing.actual_return_date = date.today()

        book = borrowing.book
        book.inventory += 1

        borrowing.save()
        book.save()

        return Response(
            {"detail": "Book returned successfully"}, status=status.HTTP_200_OK
        )
