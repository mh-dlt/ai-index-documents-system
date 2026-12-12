from pydantic import BaseModel, ConfigDict, field_serializer


class OperationDetail(BaseModel):
    status: bool
    request: str
    message: str | None = None


class OperationResult(BaseModel):
    id: int | str | None = None
    operations: list[OperationDetail] = []

    model_config = ConfigDict(
        from_attributes=True,
    )

    @field_serializer("id")
    def id_serializer(
        self,
        var,
    ):
        try:
            return int(var)
        except:
            pass

        return str(var) if var else None
