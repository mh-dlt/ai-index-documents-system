from typing import TypeVar

import beanie.exceptions
import pydantic_core
from beanie import Document

from shared.infra.exceptions.exceptions import (
    EntityNotFoundError,
    OperationFailureException,
)
from shared.infra.utils.convert_id import convert_database_id
from shared.infra.utils.custom_base_model import (
    CustomBaseModel,
)
from shared.schemas.filter.base_filter_criteria import (
    BaseFilterCriteria,
)

Model = TypeVar("Model", bound=CustomBaseModel)
DocumentType = TypeVar("DocumentType", bound=Document)


class BaseRepository[Model: CustomBaseModel, DocumentType: Document]:

    def __init__(
        self,
        model: type[Model],
        document: type[DocumentType],
    ):
        self.model = model
        self.document = document

    async def create(
        self,
        document: Model,
    ) -> Model:

        try:
            new_document = await self.document(
                **document.model_dump_for_db(
                    dump_for="create"
                ),
            ).insert()
            return self.model.model_validate(
                new_document, from_attributes=True
            )
        except pydantic_core.ValidationError:
            raise
            raise OperationFailureException(
                status_code=500,
                message="document validation error",
            )
        except beanie.exceptions.ApplyChangesException:
            raise OperationFailureException(
                status_code=500,
                message="document apply changes error",
            )

    async def get_by_id(
        self,
        document_id: str,
    ) -> Model:

        try:
            document_id = convert_database_id(document_id)

            document = await self.document.find_one(
                self.document.id == document_id,
            )

            if not document:
                raise beanie.exceptions.DocumentNotFound

            return self.model.model_validate(
                document, from_attributes=True
            )

        except pydantic_core.ValidationError:
            raise OperationFailureException(
                status_code=500,
                message="document validation error",
            )
        except beanie.exceptions.DocumentNotFound:
            raise EntityNotFoundError(
                status_code=404,
                message="document not found",
            )

    async def update(
        self,
        document: Model,
    ) -> Model:

        try:
            to_update: dict = document.model_dump_for_db(
                dump_for="update",
                exclude_none=True,
            )

            await self.document.find(
                self.document.id == convert_database_id(document.id),
            ).update(
                {
                    "$set": to_update,
                },
            )

            return await self.get_by_id(document.id)

        except beanie.exceptions.DocumentNotFound:
            raise EntityNotFoundError(
                status_code=404,
                message="document not found",
            )

    async def delete_by_id(
        self,
        document_id: str,
    ) -> bool:

        try:
            document_id = convert_database_id(document_id)

            delete_document = await self.document.find(
                self.document.id == document_id,
            ).delete()

            return bool(delete_document.deleted_count)
        except beanie.exceptions.DocumentNotFound:
            raise EntityNotFoundError(
                status_code=404,
                message="document not found",
            )

    async def get_all(
        self,
        criteria: BaseFilterCriteria = BaseFilterCriteria(),
    ) -> list[Model]:

        try:
            documents = (
                await self.document.find_all()
                .skip(criteria.page * criteria.limit)
                .limit(criteria.limit)
                .sort(
                    self.document.id
                    if criteria.order == "asc"
                    else -self.document.id
                )
                .to_list()
            )
            return [
                self.model.model_validate(
                    d, from_attributes=True
                )
                for d in documents
            ]
        except beanie.exceptions.DocumentNotFound:
            raise EntityNotFoundError(
                status_code=404,
                message="document not found",
            )

    async def delete_all(
        self,
    ) -> bool:

        status = await self.document.delete_all()
        return bool(status.deleted_count)
