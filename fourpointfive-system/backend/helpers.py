def has_unique_error(errors):
    return any(
        getattr(err, "code", None) == "unique"
        for field_errors in errors.values()
        for err in field_errors
    )