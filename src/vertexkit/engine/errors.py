class InvalidActionError(ValueError):
    """An action that the rules don't allow in the current situation, such as
    attacking a dead creature"""
