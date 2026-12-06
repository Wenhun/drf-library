from datetime import date

from borrowings.models import Borrowing
from borrowings.tests.tests_borrowing_create import (
    AbstractBorrowingTestCase,
    BORROWING_URL,
)


class BorrowingFilterTests(AbstractBorrowingTestCase):

    def setUp(self) -> None:
        super().setUp()

        self.payload_user = {
            "user": self.user,
            "book": self.book,
            "expected_return_date": date.today(),
        }

        self.payload_admin = {
            "user": self.admin,
            "book": self.book,
            "expected_return_date": date.today(),
        }

    def test_filter_by_is_active_returns_only_active_borrowings(self) -> None:
        self.client.force_authenticate(user=self.admin)

        active_borrowing = Borrowing.objects.create(**self.payload_user)

        Borrowing.objects.create(**self.payload_user, actual_return_date=date.today())

        response = self.client.get(BORROWING_URL, {"is_active": "true"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        self.assertEqual(response.json()[0]["id"], active_borrowing.id)

    def test_admin_sees_all_borrowings_without_user_filter(self) -> None:
        self.client.force_authenticate(user=self.admin)

        Borrowing.objects.create(**self.payload_user)

        Borrowing.objects.create(**self.payload_admin)

        response = self.client.get(BORROWING_URL)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)

    def test_admin_can_filter_borrowings_by_user_id(self) -> None:
        self.client.force_authenticate(user=self.admin)

        Borrowing.objects.create(**self.payload_user)

        Borrowing.objects.create(**self.payload_admin)

        response = self.client.get(BORROWING_URL, {"user_id": self.user.id})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        self.assertEqual(response.json()[0]["user_id"], self.user.id)

    def test_regular_user_cannot_filter_by_user_id(self) -> None:
        Borrowing.objects.create(**self.payload_user)

        Borrowing.objects.create(**self.payload_admin)

        self.client.force_authenticate(user=self.user)

        response = self.client.get(BORROWING_URL, {"user_id": self.admin.id})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        self.assertEqual(response.json()[0]["user_id"], self.user.id)

    def test_regular_user_sees_only_own_borrowings(self) -> None:
        Borrowing.objects.create(**self.payload_user)

        Borrowing.objects.create(**self.payload_admin)

        response = self.client.get(BORROWING_URL)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        self.assertEqual(response.json()[0]["user_id"], self.user.id)
