from datetime import date

from borrowings.models import Borrowing
from borrowings.services.telegram import (
    TelegramNotificationService,
)


def check_overdue_borrowings() -> None:
    overdue_borrowings = Borrowing.objects.select_related("user", "book").filter(
        expected_return_date__lte=date.today(),
        actual_return_date__isnull=True,
    )

    if not overdue_borrowings.exists():
        TelegramNotificationService.send_no_overdue_borrowings_notification()
        return

    for borrowing in overdue_borrowings:
        TelegramNotificationService.send_overdue_borrowing_notification(borrowing)
