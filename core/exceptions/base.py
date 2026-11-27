class AppError(Exception):
    code = "app_error"


class NotFoundError(AppError):
    code = "not_found"
