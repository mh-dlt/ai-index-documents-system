from datetime import UTC, datetime
from typing import Any, Literal, Self

from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, model_validator


class CustomBaseModel(BaseModel):
    model_config = ConfigDict(
        use_enum_values=True,
        json_encoders={
            ObjectId: str,
        },
    )

    @model_validator(mode="before")
    @classmethod
    def validate_values_before(
        cls,
        data,
    ):

        if isinstance(data, dict) and "id" in data:
            for k, v in data.copy().items():
                if isinstance(v, ObjectId):
                    data[k] = str(v)

        elif isinstance(data, BaseModel):
            data_dict = data.model_dump()
            for k, v in data_dict.copy().items():
                if isinstance(v, ObjectId):
                    data_dict[k] = str(v)

            data = data.model_copy(update=data_dict, deep=True)

        return data


    @model_validator(mode="after")
    def validate_values_after(self) -> Self:

        if "updated_at" not in self.model_fields_set and hasattr(self, "created_at") and hasattr(self, "updated_at"):
            self.updated_at = self.created_at

        return self

    @model_validator(mode="after")
    def normalize_datetimes_to_utc(self) -> Self:
        # MongoDB (PyMongo) returns naive UTC datetimes. Without a timezone,
        # JSON serialization emits offset-less ISO strings that browsers parse
        # as LOCAL time, shifting every displayed timestamp. Stamp them UTC.
        for name in type(self).model_fields:
            value = getattr(self, name, None)
            if isinstance(value, datetime) and value.tzinfo is None:
                setattr(self, name, value.replace(tzinfo=UTC))

        return self

    def model_dump_for_db(
        self,
        dump_for: Literal["create", "update"],
        exclude_unset: bool = False,
        exclude_none: bool = False,
        exclude: set | None = None,
        mode: Literal["python", "json"] = "python",
    ) -> dict[str, Any]:

        exclude = (exclude or set()) | {"id", "_id"}

        if dump_for == "update":
            exclude.add("created_at")

        return self.model_dump(
            exclude_unset=exclude_unset,
            exclude_none=exclude_none,
            exclude=exclude,
            mode=mode,
        )
