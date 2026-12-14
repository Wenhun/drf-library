from datetime import date, timedelta
from unittest.mock import patch, MagicMock

from django.test import TestCase

from borrowings.tasks import check_overdue_borrowings

from borrowings.models import Borrowing
from library.models import Book
from user.models import User
from borrowings.services.telegram import TelegramNotificationService


class TasksTests(TestCase):

    def setUp(self) -> None:
        self.user = User.objects.create_user(
            email="user@test.com",
            password="test12345",
        )

        self.book = Book.objects.create(
            title="Test book",
            inventory=5,
        )

    @patch(
        "borrowings.tasks.TelegramNotificationService."
        "send_no_overdue_borrowings_notification"
    )
    def test_no_overdue_borrowings_notification_sent(
            self,
            mocked_notification: MagicMock,
    ) -> None:
        check_overdue_borrowings()

        mocked_notification.assert_called_once()

    @patch(
        "borrowings.tasks.TelegramNotificationService."
        "send_overdue_borrowing_notification"
    )
    def test_overdue_borrowing_notification_sent(
            self,
            mocked_notification: MagicMock,
    ) -> None:
        borrowing = Borrowing.objects.create(
            user=self.user,
            book=self.book,
            expected_return_date=date.today() - timedelta(days=1),
        )

        check_overdue_borrowings()

        mocked_notification.assert_called_once_with(borrowing)

    @patch(
        "borrowings.tasks.TelegramNotificationService."
        "send_overdue_borrowing_notification"
    )
    def test_notification_sent_for_each_overdue_borrowing(
            self,
            mocked_notification: MagicMock,
    ) -> None:
        Borrowing.objects.create(
            user=self.user,
            book=self.book,
            expected_return_date=date.today() - timedelta(days=1),
        )

        Borrowing.objects.create(
            user=self.user,
            book=self.book,
            expected_return_date=date.today() - timedelta(days=2),
        )

        check_overdue_borrowings()

        self.assertEqual(mocked_notification.call_count, 2)
