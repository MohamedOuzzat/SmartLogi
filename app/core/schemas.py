from pydantic import BaseModel, model_validator


class PatchModel(BaseModel):
    """Base of PATCH bodies: a field may be omitted, but never sent as null."""

    @model_validator(mode="before")
    @classmethod
    def _no_explicit_null(cls, data):
        if isinstance(data, dict):
            nulls = [k for k, v in data.items() if v is None]
            if nulls:
                raise ValueError(f"null is not allowed for: {', '.join(nulls)}")
        return data
