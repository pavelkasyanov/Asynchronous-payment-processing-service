from core.exceptions.base import NotFoundError


class PaymentNotFoundError(NotFoundError):
    code = "payment_not_found"
