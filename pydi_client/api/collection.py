# Copyright Hewlett Packard Enterprise Development LP

from typing import Any, Dict, Optional, Union, List, Type
from pydantic import ValidationError

from pydi_client.sessions.authenticated_session import AuthenticatedSession
from pydi_client.sessions.session import Session
from pydi_client.data.collection_manager import (
    V1CollectionResponse,
    V1CreateCollection,
    V1DeleteCollectionResponse,
    ListCollection,
)
from pydi_client.data.pipeline import BucketUpdateResponse, SourceUpdateResponse
from pydi_client.api.utils import execute_with_retry, build_response, raise_for_admin_error
from pydi_client.errors import (
    CollectionValidationError,
    normalize_collection_argument_errors,
)
from pydi_client.logger import get_logger  # Importing the logger utility

# Initialize logger for this module
logger = get_logger()


class MethodFactory:
    BASE_URL = "/api/v1/collections"

    def create_collection(self):
        return self._build("post", f"{self.BASE_URL}")

    def get_collection(self, name):
        return self._build("get", f"{self.BASE_URL}/{name}")

    def get_collections(self):
        return self._build("get", f"{self.BASE_URL}")

    def delete_collection(self, name):
        return self._build("delete", f"{self.BASE_URL}/{name}")

    def assign_buckets(self, name):
        return self._build("post", f"{self.BASE_URL}/{name}/assignBuckets")

    def unassign_buckets(self, name):
        return self._build("post", f"{self.BASE_URL}/{name}/unassignBuckets")

    def assign_sources(self, name):
        return self._build("post", f"{self.BASE_URL}/{name}/assignSources")

    def unassign_sources(self, name):
        return self._build("post", f"{self.BASE_URL}/{name}/unassignSources")

    def _build(self, method, endpoint):
        return {"method": method, "url": endpoint}


class DataModelFactory:

    @staticmethod
    def get_collection() -> Type[V1CollectionResponse]:
        return V1CollectionResponse

    @staticmethod
    def get_collections() -> Type[ListCollection]:
        return ListCollection

    @staticmethod
    def create_collection() -> Type[V1CollectionResponse]:
        return V1CollectionResponse

    @staticmethod
    def assign_buckets() -> Type[BucketUpdateResponse]:
        return BucketUpdateResponse

    @staticmethod
    def unassign_buckets() -> Type[BucketUpdateResponse]:
        return BucketUpdateResponse

    @staticmethod
    def assign_sources() -> Type[SourceUpdateResponse]:
        return SourceUpdateResponse

    @staticmethod
    def unassign_sources() -> Type[SourceUpdateResponse]:
        return SourceUpdateResponse

    @staticmethod
    def delete_collection() -> Type[V1DeleteCollectionResponse]:
        return V1DeleteCollectionResponse


def _build_sources_payload(
    *, paths: Optional[List[str]], buckets: Optional[List[str]]
) -> Dict[str, List[str]]:
    if paths is None and buckets is None:
        raise CollectionValidationError(
            errors=[
                {
                    "type": "value_error",
                    "loc": [],
                    "msg": "Exactly one of 'paths' or 'buckets' must be provided",
                }
            ],
            source="client",
        )
    if paths is not None and buckets is not None:
        raise CollectionValidationError(
            errors=[
                {
                    "type": "value_error",
                    "loc": [],
                    "msg": "Provide either 'paths' or 'buckets', not both",
                }
            ],
            source="client",
        )
    if buckets is not None:
        return {"buckets": buckets}
    return {"paths": paths}


class CollectionAPI:
    """
    CollectionAPI - a class to manage collections
    This class provides methods to create, update, and delete collections, assign/unassign buckets to collection
    It uses the Session or AuthenticatedSession class to make HTTP requests to the server.
    """

    def __init__(self, session: Union[AuthenticatedSession, Session]):
        self._session = session
        logger.info(
            "CollectionAPI initialized with session: %s", type(session).__name__
        )

    @normalize_collection_argument_errors
    def create_collection(
        self,
        *,
        name: str,
        pipeline: str,
        buckets: Optional[Union[Any, List[str]]] = [],
        output_store: Optional[str] = None,
        indexing_mode: Optional[str] = None,
        paths: Optional[List[str]] = None,
    ) -> V1CollectionResponse:
        logger.info("Creating collection with name: %s, pipeline: %s", name, pipeline)
        try:
            body = V1CreateCollection(
                name=name,
                pipeline=pipeline,
                buckets=buckets,
                outputStore=output_store,
                indexingMode=indexing_mode,
                paths=paths,
            )
        except ValidationError as error:
            raise CollectionValidationError(
                errors=error.errors(), source="client"
            ) from error

        kwargs: Dict[str, Any] = MethodFactory().create_collection()
        kwargs["json"] = body.model_dump(exclude_none=True)

        logger.debug("Request payload for create_collection: %s", kwargs)
        response = execute_with_retry(
            session=self._session,
            request_func=self._session.get_httpx_client().request,
            **kwargs,
        )
        raise_for_admin_error(response, CollectionValidationError)
        result = build_response(
            response=response, response_cls=DataModelFactory.create_collection()
        )
        logger.info("Collection created successfully: %s", name)
        return result

    def get_collections(
        self,
    ) -> ListCollection:
        logger.info("Fetching all collections")
        kwargs: Dict[str, Any] = MethodFactory().get_collections()

        logger.debug("Request payload for get_collections: %s", kwargs)
        response = execute_with_retry(
            session=self._session,
            request_func=self._session.get_httpx_client().request,
            **kwargs,
        )
        result = build_response(
            response=response, response_cls=DataModelFactory.get_collections()
        )
        logger.info("Fetched all collections successfully")
        return result

    def get_collection(self, *, name: str) -> V1CollectionResponse:
        logger.info("Fetching collection with name: %s", name)
        kwargs: Dict[str, Any] = MethodFactory().get_collection(name=name)

        logger.debug("Request payload for get_collection: %s", kwargs)
        response = execute_with_retry(
            session=self._session,
            request_func=self._session.get_httpx_client().request,
            **kwargs,
        )
        result = build_response(
            response=response, response_cls=DataModelFactory.get_collection()
        )
        logger.info("Fetched collection successfully: %s", name)
        return result

    @normalize_collection_argument_errors
    def delete_collection(self, *, name: str) -> V1DeleteCollectionResponse:
        logger.info("Deleting collection with name: %s", name)
        kwargs: Dict[str, Any] = MethodFactory().delete_collection(name=name)

        logger.debug("Request payload for delete_collection: %s", kwargs)
        response = execute_with_retry(
            session=self._session,
            request_func=self._session.get_httpx_client().request,
            **kwargs,
        )
        raise_for_admin_error(response, CollectionValidationError)
        result = build_response(
            response=response, response_cls=DataModelFactory.delete_collection()
        )
        logger.info("Deleted collection successfully: %s", name)
        return result

    @normalize_collection_argument_errors
    def assign_buckets_to_collection(
        self, *, collection_name: str, buckets: List[str]
    ) -> BucketUpdateResponse:
        logger.info("Assigning buckets to collection: %s", collection_name)
        kwargs: Dict[str, Any] = MethodFactory().assign_buckets(name=collection_name)
        kwargs["json"] = {"buckets": buckets}

        logger.debug("Request payload for assign_buckets_to_collection: %s", kwargs)
        response = execute_with_retry(
            session=self._session,
            request_func=self._session.get_httpx_client().request,
            **kwargs,
        )
        raise_for_admin_error(response, CollectionValidationError)
        result = build_response(
            response=response, response_cls=DataModelFactory.assign_buckets()
        )
        logger.info("Buckets assigned successfully to collection: %s", collection_name)
        return result

    @normalize_collection_argument_errors
    def unassign_buckets_from_collection(
        self, *, collection_name: str, buckets: List[str]
    ) -> BucketUpdateResponse:
        logger.info("Unassigning buckets from collection: %s", collection_name)
        kwargs: Dict[str, Any] = MethodFactory().unassign_buckets(name=collection_name)
        kwargs["json"] = {"buckets": buckets}

        logger.debug("Request payload for unassign_buckets_from_collection: %s", kwargs)
        response = execute_with_retry(
            session=self._session,
            request_func=self._session.get_httpx_client().request,
            **kwargs,
        )
        raise_for_admin_error(response, CollectionValidationError)
        result = build_response(
            response=response, response_cls=DataModelFactory.unassign_buckets()
        )
        logger.info(
            "Buckets unassigned successfully from collection: %s", collection_name
        )
        return result

    @normalize_collection_argument_errors
    def assign_sources_to_collection(
        self,
        *,
        collection_name: str,
        paths: Optional[List[str]] = None,
        buckets: Optional[List[str]] = None,
    ) -> SourceUpdateResponse:
        logger.info("Assigning sources to collection: %s", collection_name)
        kwargs: Dict[str, Any] = MethodFactory().assign_sources(name=collection_name)
        kwargs["json"] = _build_sources_payload(paths=paths, buckets=buckets)

        logger.debug("Request payload for assign_sources_to_collection: %s", kwargs)
        response = execute_with_retry(
            session=self._session,
            request_func=self._session.get_httpx_client().request,
            **kwargs,
        )
        raise_for_admin_error(response, CollectionValidationError)
        result = build_response(
            response=response, response_cls=DataModelFactory.assign_sources()
        )
        logger.info("Sources assigned successfully to collection: %s", collection_name)
        return result

    @normalize_collection_argument_errors
    def unassign_sources_from_collection(
        self,
        *,
        collection_name: str,
        paths: Optional[List[str]] = None,
        buckets: Optional[List[str]] = None,
    ) -> SourceUpdateResponse:
        logger.info("Unassigning sources from collection: %s", collection_name)
        kwargs: Dict[str, Any] = MethodFactory().unassign_sources(name=collection_name)
        kwargs["json"] = _build_sources_payload(paths=paths, buckets=buckets)

        logger.debug("Request payload for unassign_sources_from_collection: %s", kwargs)
        response = execute_with_retry(
            session=self._session,
            request_func=self._session.get_httpx_client().request,
            **kwargs,
        )
        raise_for_admin_error(response, CollectionValidationError)
        result = build_response(
            response=response, response_cls=DataModelFactory.unassign_sources()
        )
        logger.info(
            "Sources unassigned successfully from collection: %s", collection_name
        )
        return result
