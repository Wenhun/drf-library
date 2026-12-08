from datetime import date
from django.urls import reverse

from borrowings.models import Borrowing
from borrowings.tests.tests_borrowing_create import AbstractBorrowingTestCase


def borrowing_return_url(borrowing_id: int) -> str:
    return reverse("borrowing:borrowing-return", args=[borrowing_id])


class BorrowingReturnTests(AbstractBorrowingTestCase):

    def setUp(self) -> None:
        super().setUp()

        self.payload_user = {
            "user": self.user,
            "book": self.book,
            "expected_return_date": date.today(),
        }

    def test_return_borrowing_successfully(self) -> None:
        borrowing = Borrowing.objects.create(**self.payload_user)

        response = self.client.patch(borrowing_return_url(borrowing.id))

        borrowing.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(borrowing.actual_return_date, date.today())

    def test_return_borrowing_increases_book_inventory(self) -> None:
        borrowing = Borrowing.objects.create(**self.payload_user)

        inventory_before = borrowing.book.inventory

        self.client.patch(borrowing_return_url(borrowing.id))

        borrowing.book.refresh_from_db()

        self.assertEqual(borrowing.book.inventory, inventory_before + 1)

    def test_cannot_return_borrowing_twice(self) -> None:
        borrowing = Borrowing.objects.create(
            **self.payload_user, actual_return_date=date.today()
        )

        response = self.client.patch(borrowing_return_url(borrowing.id))

        self.assertEqual(response.status_code, 400)
