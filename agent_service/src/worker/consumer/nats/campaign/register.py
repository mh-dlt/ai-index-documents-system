from typing import Annotated

from faststream import Depends

from agent_service.src.schemas.campaign.register_campaign_input import RegisterCampaignInput
from shared.infra.exceptions.exceptions import AppBaseException
from shared.repo.interface.campaign.i_campaign_repo import ICampaignRepo
from shared.repo.interface.campaign.i_event_repo import IEventRepo
from shared.repo.interface.campaign.i_vector_repo import IVectorRepo
from shared.repo.interface.campaign.Ifile_repo import IFileRepo
from shared.repo.interface.storage.i_storage_repo import IStorageRepo
from src.usecases.campaign.run import RunAgent
from src.worker.consumer.nats.broker import client
from src.worker.depends.repo_depend import campaign_file_repo_depend, campaign_repo_depend, event_repo_depend, vector_repo_depend
from src.worker.depends.storage_depend import storage_repo_depend

routing_key = "agent_service.campaign.register-campaign"

@client.broker.subscriber(
    subject=routing_key,
)
async def register(
    entity: RegisterCampaignInput,
    campaign_repo: Annotated[ICampaignRepo, Depends(campaign_repo_depend)],
    vector_repo: Annotated[IVectorRepo, Depends(vector_repo_depend)],
    event_repo: Annotated[IEventRepo, Depends(event_repo_depend)],
    storage_repo: Annotated[IStorageRepo, Depends(storage_repo_depend)],
    file_repo: Annotated[IFileRepo, Depends(campaign_file_repo_depend)],
):
    try:
        run_agent = RunAgent(campaign_repo, vector_repo, event_repo, storage_repo, file_repo)
        await run_agent.execute(entity.campaign_id, entity.pipeline)
    except AppBaseException as ex:
        print(ex)
        return ex.model_dump()
    except Exception as ex:
        print(ex)
        return AppBaseException(status_code=500, message="Error....").model_dump()
