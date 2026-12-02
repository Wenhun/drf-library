from borrowings.serializers import *
from library.permissions import IsAdminOrIfAuthenticatedReadOnly
from rest_framework import viewsets, status
from borrowings.models import Borrowing
from rest_framework.serializers import ModelSerializer
from rest_framework.permissions import IsAdminUser

from typing import Type


class BorrowingViewSet(viewsets.ModelViewSet):
    queryset = Borrowing.objects.prefetch_related("book", "user")
    serializer_class = BorrowingDetailSerializer
    permission_classes = (IsAdminUser,)

    def get_serializer_class(self) -> Type[ModelSerializer]:
        """Return the appropriate serializer class based on the request."""

        if self.action == "list":
            return BorrowingListSerializer

        if self.action == "retrieve":
            return BorrowingDetailSerializer

        return super().get_serializer_class()
