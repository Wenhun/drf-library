from datetime import date, timedelta

from rest_framework.test import APIClient
from django.test import TestCase
from django.urls import reverse

from borrowings.models import Borrowing
from library.models import Book
from user.models import User

BORROWING_URL = reverse("borrowing:borrowing-list")


class BorrowingTests(TestCase):

    def setUp(self) -> None:
        self.client = APIClient()

        self.user = User.objects.create_user(
            email="user@test.com",
            password="test12345",
        )

        self.admin = User.objects.create_superuser(
            email="admin@test.com",
            password="test12345",
        )

        self.book = Book.objects.create(
            title="Test book",
            inventory=5,
        )

        self.payload = {
            "book": self.book.id,
            "expected_return_date": (date.today() + timedelta(days=7)),
        }

        self.client.force_authenticate(user=self.user)

    def test_create_borrowing_attaches_current_user(self) -> None:
        response = self.client.post(BORROWING_URL, data=self.payload)

        borrowing = Borrowing.objects.first()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(borrowing.user, self.user)

    def test_create_borrowing_decreases_book_inventory(self) -> None:
        self.client.post(BORROWING_URL, data=self.payload)

        self.book.refresh_from_db()

        self.assertEqual(self.book.inventory, 4)

    def test_cannot_create_borrowing_if_inventory_is_zero(self) -> None:
        self.book.inventory = 0
        self.book.save()

        response = self.client.post(BORROWING_URL, data=self.payload)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Borrowing.objects.count(), 0)

    def test_cannot_create_borrowing_with_past_return_date(self) -> None:
        self.payload.update(
            {"expected_return_date": (date.today() - timedelta(days=1))}
        )

        response = self.client.post(BORROWING_URL, data=self.payload)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Borrowing.objects.count(), 0)

    def test_regular_user_sees_only_own_borrowings(self) -> None:
        Borrowing.objects.create(
            user=self.user, book=self.book, expected_return_date=date.today()
        )

        Borrowing.objects.create(
            user=self.admin, book=self.book, expected_return_date=date.today()
        )

        response = self.client.get(BORROWING_URL)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        self.assertEqual(response.json()[0]["user_id"], self.user.id)

    def test_admin_sees_all_borrowings(self) -> None:
        self.client.force_authenticate(user=self.admin)

        Borrowing.objects.create(
            user=self.user, book=self.book, expected_return_date=date.today()
        )

        Borrowing.objects.create(
            user=self.admin, book=self.book, expected_return_date=date.today()
        )

        self.client.force_login(self.admin)

        response = self.client.get(BORROWING_URL)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)

    def test_no_auth_forbidden(self) -> None:
        self.client.logout()

        response = self.client.get(BORROWING_URL)
        self.assertEqual(response.status_code, 401)
