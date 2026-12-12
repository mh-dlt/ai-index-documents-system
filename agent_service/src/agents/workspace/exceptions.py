class WorkspaceError(Exception):
    pass


class UnsafePathError(WorkspaceError):
    pass


class FileTooLargeError(WorkspaceError):
    pass
