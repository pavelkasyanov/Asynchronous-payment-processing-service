from enum import StrEnum


class OutboxStatus(StrEnum):
    NEW = "new"
    PROCESSING = "processing"
    PUBLISHED = "published"
    FAILED = "failed"


class PaymentStatus(StrEnum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
