"""Domain exceptions raised by services and mapped to HTTP responses in main.py."""


class NotFoundError(Exception):
    def __init__(self, resource: str, resource_id: int | str):
        super().__init__(f"{resource} {resource_id} not found")
        self.resource = resource
        self.resource_id = resource_id


class ConflictError(Exception):
    """Raised when a request conflicts with existing data (e.g. duplicate name)."""
