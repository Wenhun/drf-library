import requests

from django.conf import settings
from borrowings.models import Borrowing


class TelegramNotificationService:
    @staticmethod
    def _send_telegram_message(message: str) -> bool:
        url = (
            f"https://api.telegram.org/bot" f"{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
        )

        payload = {
            "chat_id": settings.TELEGRAM_CHAT_ID,
            "text": message,
        }

        response = requests.post(
            url,
            json=payload,
            timeout=10,
        )

        return response.status_code == 200

    @classmethod
    def send_create_borrowing_notification(
            cls,
            borrowing: Borrowing,
    ) -> None:
        message = (
            f"📚 New borrowing created\n\n"
            f"User: {borrowing.user.email}\n"
            f"Book: {borrowing.book.title}\n"
            f"Borrow date: {borrowing.borrow_date}\n"
            f"Expected return date: "
            f"{borrowing.expected_return_date}"
        )

        cls._send_telegram_message(message)

    @classmethod
    def send_return_borrowing_notification(
            cls,
            borrowing: Borrowing,
    ) -> None:
        message = (
            f"📚 Book returned successfully!\n\n"
            f"User: {borrowing.user.email}\n"
            f"Book: {borrowing.book.title}\n"
            f"Date: {borrowing.actual_return_date}\n"
        )

        cls._send_telegram_message(message)

    @classmethod
    def send_overdue_borrowing_notification(
            cls,
            borrowing: Borrowing,
    ) -> None:
        message = (
            "⚠️ Overdue borrowing detected!\n\n"
            f"User: {borrowing.user.email}\n"
            f"Book: {borrowing.book.title}\n"
            f"Borrow date: {borrowing.borrow_date}\n"
            f"Expected return date: "
            f"{borrowing.expected_return_date}"
        )

        cls._send_telegram_message(message)

    @classmethod
    def send_no_overdue_borrowings_notification(
            cls,
    ) -> None:
        cls._send_telegram_message("✅ No borrowings overdue today!")
