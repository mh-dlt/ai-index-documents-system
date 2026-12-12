from shared.repo.interface.campaign.Ifile_repo import IFileRepo
from shared.dto.schemas.campaign.file import FileModel
from shared.infra.database.mongodb.collections.file import FileCollection
from shared.schemas.filter.file_filter_criteria import FileFilterCriteria
from shared.infra.exceptions.exceptions import EntityNotFoundError
from shared.infra.utils.convert_id import convert_database_id


class FileMongodbRepo(IFileRepo):

    async def create(
        self,
        file: FileModel,
    ) -> FileModel:

        new_document = await FileCollection(
            **file.model_dump_for_db(dump_for="create"),
        ).insert()
        return FileModel.model_validate(new_document, from_attributes=True)

    async def get_by_id(
        self,
        file_id: str,
    ) -> FileModel:

        try:

            file_id = convert_database_id(file_id)

            file = await FileCollection.find_one(
                FileCollection.id == file_id,
            )

            return FileModel.model_validate(file, from_attributes=True)
        except:
            raise EntityNotFoundError(status_code=404, message="document not found")

    async def update(
        self,
        file: FileModel,
    ) -> FileModel:

        try:

            to_update: dict = file.model_dump_for_db(
                dump_for="update",
                exclude_none=True,
            )

            await FileCollection.find(
                FileCollection.id == file.id,
            ).update(
                {
                    "$set": to_update,
                },
            )

            return await self.get_by_id(file.id)
        except EntityNotFoundError:
            raise

    async def delete_by_id(
        self,
        file_id: str,
    ) -> bool:

        try:
            file_id = convert_database_id(file_id)
            result = await FileCollection.find(
                FileCollection.id == file_id,
            ).delete()
            return bool(result.deleted_count)
        except:
            raise EntityNotFoundError(status_code=404, message="document not found")

    async def get_by_campaign_id(
        self,
        campaign_id: str,
        criteria: FileFilterCriteria | None = None,
    ) -> list[FileModel]:

        try:
            campaign_id = convert_database_id(campaign_id)

            if criteria and criteria.is_done is not None:
                query = FileCollection.find_many(
                    FileCollection.campaign_id == campaign_id,
                    FileCollection.is_proccessed == criteria.is_done,
                )
            else:
                query = FileCollection.find_many(
                    FileCollection.campaign_id == campaign_id,
                )

            if criteria:
                query.skip(
                    criteria.page * criteria.limit
                ).limit(
                    criteria.limit
                ).sort(
                    FileCollection.id if criteria.order == "asc" else -FileCollection.id
                )

            files_list = await query.to_list()

            return [ FileModel.model_validate(file, from_attributes=True) for file in files_list ]
        except EntityNotFoundError:
            raise EntityNotFoundError(status_code=404, message="There are no documents")

    async def delete_by_campaign_id(
        self,
        campaign_id: str,
    ) -> bool:

        try:
            campaign_id = convert_database_id(campaign_id)
            result = await FileCollection.find(
                FileCollection.campaign_id == campaign_id
            ).delete()
            return bool(result.deleted_count)
        except:
            raise EntityNotFoundError(status_code=404, message="document not found")

    async def delete_all(
        self,
    ) -> bool:

        try:
            result = await FileCollection.find_all().delete()
            return bool(result.deleted_count)
        except:
            raise EntityNotFoundError(status_code=404, message="document not found")