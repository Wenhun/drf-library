from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from user.models import User
from library.models import Book
from borrowings.models import Borrowing
from payments.models import Payment

PAYMENT_URL = reverse("payments:payments-list")


def payment_detail_url(payment_id: int) -> str:
    return reverse(
        "payments:payments-detail",
        args=[payment_id],
    )


class PaymentTests(TestCase):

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
            title="Test Book",
            inventory=5,
        )

        self.user_borrowing = Borrowing.objects.create(
            user=self.user,
            book=self.book,
            expected_return_date=date.today() + timedelta(days=7),
        )

        self.admin_borrowing = Borrowing.objects.create(
            user=self.admin,
            book=self.book,
            expected_return_date=date.today() + timedelta(days=7),
        )

        self.user_payment = Payment.objects.create(
            borrowing=self.user_borrowing,
            status=Payment.Status.PENDING,
            type=Payment.Type.PAYMENT,
            session_url="https://example.com/session/1",
            session_id="session_1",
            money_to_pay=100,
        )

        self.admin_payment = Payment.objects.create(
            borrowing=self.admin_borrowing,
            status=Payment.Status.PENDING,
            type=Payment.Type.PAYMENT,
            session_url="https://example.com/session/2",
            session_id="session_2",
            money_to_pay=200,
        )

        self.client.force_authenticate(user=self.user)

    def test_unauthenticated_user_cannot_access_payments(self) -> None:
        self.client.force_authenticate(user=None)
        response = self.client.get(PAYMENT_URL)

        self.assertEqual(response.status_code, 401)

    def test_user_sees_only_own_payments(self) -> None:
        response = self.client.get(PAYMENT_URL)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(
            response.json()[0]["id"],
            self.user_payment.id,
        )

    def test_admin_sees_all_payments(self) -> None:
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(PAYMENT_URL)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)

    def test_user_cannot_retrieve_another_users_payment(self) -> None:
        url = payment_detail_url(self.admin_payment.id)

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_user_can_retrieve_own_payment(self) -> None:
        url = payment_detail_url(self.user_payment.id)

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["id"],
            self.user_payment.id,
        )
