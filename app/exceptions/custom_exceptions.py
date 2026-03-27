class NotFoundException(Exception):
    def __init__(self, resource: str, resource_id: int | str):
        self.resource = resource
        self.resource_id = resource_id
        super().__init__(f"{resource} with id '{resource_id}' not found")


class ValidationException(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class BusinessRuleException(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class UnauthorizedException(Exception):
    def __init__(self, message: str = "Unauthorized action"):
        super().__init__(message)


class DuplicateException(Exception):
    def __init__(self, resource: str, field: str, value: str):
        super().__init__(f"{resource} with {field} '{value}' already exists")
