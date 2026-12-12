from pydantic import BaseModel, ConfigDict


class BaseDatabaseParams(BaseModel):
    host: str
    port: int
    username: str
    password: str
    db_name: str

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
    )


class VectorDatabaseParams(BaseModel):
    host: str
    port: int
    collection: str
    vector_size: int

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
    )
