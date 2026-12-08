from rest_framework import serializers
from library.serializers import BookBorrowingSerializer
from user.serializers import UserBorrowingSerializer
from borrowings.models import Borrowing
from library.models import Book

from datetime import date


class BorrowingDetailSerializer(serializers.ModelSerializer):
    user = UserBorrowingSerializer(read_only=True)
    book = BookBorrowingSerializer(read_only=True)

    class Meta:
        model = Borrowing
        fields = (
            "id",
            "user",
            "book",
            "borrow_date",
            "expected_return_date",
            "actual_return_date",
        )


class BorrowingListSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id", read_only=True)
    book_title = serializers.CharField(source="book.title", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Borrowing
        fields = (
            "id",
            "user_id",
            "user_email",
            "book_title",
            "actual_return_date"
        )


class BorrowingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = (
            "book",
            "expected_return_date",
        )

    def validate_book(self, value: Book) -> Book:
        if value.inventory < 1:
            raise serializers.ValidationError("Book is not available.")

        return value

    def validate_expected_return_date(self, value: date) -> date:
        if value < date.today():
            raise serializers.ValidationError("Expected return date must be in future.")

        return value
