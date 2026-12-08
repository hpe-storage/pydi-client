# Copyright Hewlett Packard Enterprise Development LP

from pydi_client.sessions.session import Session
from pydi_client.sessions.authenticated_session import AuthenticatedSession
from pydi_client.api.collection import CollectionAPI
from pydi_client.api.pipeline import PipelineAPI
from pydi_client.api.model import ModelAPI
from pydi_client.api.schema import SchemaAPI
from pydi_client.api.search import SimilaritySearchAPI
from pydi_client.api.auth import AuthAPI
from pydi_client.data.model import ModelTags
from pydi_client.errors import (
    UnexpectedResponse,
    UnexpectedStatus,
    normalize_collection_argument_errors,
    normalize_schema_argument_errors,
    normalize_pipeline_argument_errors,
)
from pydi_client.utils.utils import deprecated

from pydi_client.data.collection_manager import (
    ListCollection,
    ListPipelines,
    V1PipelineResponse,
    V1CollectionResponse,
    V1DeleteCollectionResponse,
)
from pydi_client.data.pipeline import (
    BucketUpdateResponse,
    SearchFilters,
    SourceUpdateResponse,
    V1CreatePipelineResponse,
    V1DeletePipelineResponse,
)

from pydi_client.data.model import (
    V1ModelsResponse,
    V1ListModelsResponse,
)

from pydi_client.data.schema import (
    V1SchemasResponse,
    V1ListSchemasResponse,
    V1CreateSchemaResponse,
    SchemaItem,
    V1DeleteSchemaResponse,
)

from typing import Union, Any, List, Dict, Optional


class DIClient:
    """
    DIClient
    The `DIClient` class serves as a client interface for interacting with the Data Intelligence (DI) solution.
    It provides methods to retrieve and interact with various data entities such as collections, pipelines,
    and models. Additionally, it supports performing similarity searches within collections.
    This class is designed for general-purpose usage and is intended for scenarios where non-administrative
    operations are required. For administrative operations, such as managing users, permissions, or system-level
    configurations, the `DIAdminClient` class should be used instead.

    Purpose:
    --------
    The `DIClient` class simplifies the interaction with the DI solution by abstracting the underlying API calls
    and providing a Pythonic interface for common operations. It is particularly useful for developers and data
    scientists who need to work with DI collections, pipelines, and models in their workflows.

    Key Features:
    -------------
    1. Retrieve specific or all collections, pipelines and models.
    2. Perform similarity searches within a specified collection.
    3. Provides a session object for managing API interactions.

    Usage:
    ------
    - Use this class for non-administrative tasks such as querying collections, retrieving pipelines, or performing
        similarity searches.
    - Avoid using this class for administrative tasks. For such operations, use the `DIAdminClient` class.
    """

    def __init__(self, *, uri=None) -> None:
        self._session = Session(uri=uri)  # type: ignore

    @property
    def session(self) -> Session:
        """
        Property to get the session object.

        Returns:
            Session: The session object used for making API requests. This session is initialized with the provided URI.

        """
        return self._session

    def get_collection(self, *, name: str) -> V1CollectionResponse:
        """
        Retrieve a collection by its name.

        Args:
            name (str): The name of the collection to retrieve. This is a required keyword-only argument.

        Returns:
            V1CollectionResponse: The collection object corresponding to the
            specified name.

        Example usage:
            ```python
            client = DIClient(uri="https://example.com")
            collection = client.get_collection(name="example_collection")
            print(collection)
            # Output: V1CollectionResponse(
            #     name="example_collection",
            #     pipeline="rag-pipeline",
            #     buckets=["bucket-1", "bucket-2"],
            #     outputStore=None,
            #     indexingMode="HNSW"
            # )
            ```
        """
        return CollectionAPI(self.session).get_collection(name=name)

    def get_all_collections(self) -> ListCollection:
        """
        Retrieves all collections available in the system.

        Returns:
            ListCollection: A response object containing a list of
            collections available in the system.

        Example usage:
            ```python
            client = DIClient(uri="https://example.com")
            collections = client.get_all_collections()
            for collection in collections.root:
                print(collection.name)
            # Output:
            # ListCollection(
            #     root=[
            #         ListCollectionItem(id="1", name="collection1"),
            #         ListCollectionItem(id="2", name="collection2")
            #     ]
            # )
            ```
        """

        return CollectionAPI(self.session).get_collections()

    def get_pipeline(self, *, name: str) -> V1PipelineResponse:
        """
        Retrieve a pipeline by its name.
        This method fetches a pipeline object from the PipelineAPI using the provided name.

        Args:
            name (str): The name of the pipeline to retrieve. This is a required keyword-only argument.

        Returns:
            V1PipelineResponse: The response object containing details about the pipeline.

        Example usage:
            ```python
            client = DIClient(uri="https://example.com")
            pipeline = client.get_pipeline(name="example_pipeline")
            print(pipeline)
            # Output: V1PipelineResponse(
            #     name="example_pipeline",
            #     type="rag",
            #     model="example_model",
            #     customFunction=None,
            #     eventFilter={"objectSuffix": ["*.txt", "*.pdf"],
            #                  "maxObjectSize": 10485760},
            #     schema_name="example_schema",
            #     prompt=None,
            #     chunkSize=512,
            #     chunkOverlap=50
            # )
            ```

        Note:
            The schema is exposed as the ``schema_name`` attribute because ``schema`` collides with a
            reserved Pydantic attribute. It is serialized and deserialized as ``schema``.
        """
        return PipelineAPI(self.session).get_pipeline(name=name)

    def get_all_pipelines(self) -> ListPipelines:
        """
        Retrieves all pipelines available in the system.

        Returns:
            ListPipelines: A response object containing a list of
            pipelines available in the system.

        Example usage:
            ```python
            client = DIClient(uri="https://example.com")
            pipelines = client.get_all_pipelines()
            for pipeline in pipelines.root:
                print(pipeline.name)
            # Output:
            # ListPipelines(
            #     root=[
            #         ListPipeline(id="1", name="pipeline1"),
            #         ListPipeline(id="2", name="pipeline2")
            #     ]
            # )
            ```
        """
        return PipelineAPI(self.session).get_pipelines()

    def similarity_search(
        self,
        *,
        collection_name: str,
        query: str,
        top_k: int,
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        file_username: Optional[str] = None,
        file_password: Optional[str] = None,
        search_parameters: Union[Any, Dict[str, Any]] = None,
        filters: Optional[Union[SearchFilters, Dict[str, Any]]] = None,
    ) -> Union[Any, List[Dict[str, Any]]]:
        """
        Perform a similarity search on a specified collection using the provided query.
        This method interacts with the SimilaritySearchAPI to retrieve the most relevant
        results from a collection based on the given query. The results are ranked by
        similarity, and the top `k` results are returned.

        The credentials to supply depend on the collection's source:

        - Collections with S3 bucket sources: `access_key` and `secret_key`. Only data the
          S3 credentials are authorized for is returned.
        - Collections with a filesystem source: `file_username` and `file_password` of a file
          user created by the administrator with `dictl fileusers`. Only chunks from files that
          user can open on the filesystem are returned, so fewer than `top_k` results may come
          back.

        Both pairs may be supplied; the server uses the one that matches the collection.
        Credentials are checked on every request. No login is needed, so this method is
        available on `DIClient`.

        Args:
            query (str): The search query string used to find similar items in the collection.
            collection_name (str): The name of the collection to search within.
            top_k (int): The number of top similar results to retrieve.
            access_key (Optional[str]): S3 access key, for collections with bucket sources.
            secret_key (Optional[str]): S3 secret key, for collections with bucket sources.
            file_username (Optional[str]): File user name, for collections with a filesystem source.
            file_password (Optional[str]): File user password, for collections with a filesystem source.
            search_parameters (Optional[Union[Any, Dict[str, Any]]]): Additional search parameters
                that can be passed to the API for fine-tuning the search behavior.
            filters (Optional[Union[SearchFilters, Dict[str, Any]]]): Optional filters to restrict
                the search scope. Pass a `SearchFilters` instance or matching dictionary (for example,
                `SearchFilters(objects=[SearchObjectRef(bucketName="bucket", objectKey="key")])`
                to rank only chunks from the listed S3 objects in bucket-sourced collections).
                Omit to search the whole collection.

        Returns:
            Union[Any, List[Dict[str, Any]]]: A list of dictionaries containing the top `k` similar results, or another data type depending on the API's response.
                `chunkMetadata["sourceType"]` is `"S3"` for bucket sources (with `bucketName`,
                `objectKey` and `versionId`) or `"FILE"` for filesystem sources (with `filePath`).

        Raises:
            ValueError: If a credential pair is incomplete, no credentials are given, or
                `filters` is invalid.
            FileUserAuthenticationError: If the file user credentials are missing, unknown or wrong.
                The request is not retried.
            SimilaritySearchFailureException: If the search failed for any other reason.
                `FileUserAuthenticationError` is a subclass of it.

        Example usage:
            ```python
            from pydi_client import DIClient, SearchFilters, SearchObjectRef

            client = DIClient(uri="https://example.com")
            results = client.similarity_search(
                query="machine learning",
                collection_name="research_papers",
                top_k=5,
                access_key="your_access_key",
                secret_key="your_secret_key",
                search_parameters={"metric": "cosine", "ef_search": "100"},
                filters=SearchFilters(
                    objects=[
                        SearchObjectRef(bucketName="papers", objectKey="2024/ml.pdf"),
                        SearchObjectRef(
                            bucketName="papers",
                            objectKey="2024/dl.pdf",
                            versionId="v2",
                        ),
                    ]
                ),
            )
            print(results)
            # Output:
            # [
            #     {
            #         "dataChunk": "chunk1",
            #         "score": 0.9,
            #         "chunkMetadata": {
            #             "sourceType": "S3",
            #             "objectKey": "value",
            #             "startCharIdx": 1,
            #             "endCharIdx": 2,
            #             "bucketName": "string",
            #             "pageLabel": "string",
            #             "versionId": "string",
            #         }
            #     }
            # ]

            # Collection with a filesystem source
            results = client.similarity_search(
                query="quarterly plan",
                collection_name="fs_collection",
                top_k=5,
                file_username="alice",
                file_password="alice_password",
            )
            print(results)
            # Output:
            # [
            #     {
            #         "dataChunk": "chunk1",
            #         "score": 0.9,
            #         "chunkMetadata": {
            #             "sourceType": "FILE",
            #             "filePath": "/file/fs1/projects/q3-plan.docx",
            #             "startCharIdx": 0,
            #             "endCharIdx": 512,
            #             "pageLabel": 1,
            #         }
            #     }
            # ]
            ```
        """
        return SimilaritySearchAPI(self.session).search(
            query=query,
            collection_name=collection_name,
            top_k=top_k,
            access_key=access_key,
            secret_key=secret_key,
            file_username=file_username,
            file_password=file_password,
            search_parameters=search_parameters,
            filters=filters,
        )

    def get_model(self, *, name: str) -> V1ModelsResponse:
        """
        Retrieve a model by its name.
        This method fetches a model object from the ModelAPI using the provided name.

        Args:
            name (str): The name of the model to retrieve. This is a required keyword-only argument.

        Returns:
            V1ModelsResponse: The response object containing details about the model.

        Example usage:
            ```python
            client = DIClient(uri="https://example.com")
            model = client.get_model(name="example_model")
            print(model)
            # Output: V1ModelsResponse(
            #     name="example_model",
            #     modelName="...",
            #     capabilities=["..."],
            #     version="...",
            #     communicationType="...", # e.g. Ollama API
            #     dimension=...,  # e.g., 768
            #     contextLength=...,  # e.g., 1024
            #     temperature=...,  # e.g., 0.7
            #     topK=...,  # e.g., 40
            #     topP=...,  # e.g., 0.9
            #     maximumTokens=...,  # e.g., 512
            #     timeout=...,  # e.g., 300
            #     language="...",  # e.g., "en-US"
            #     sampleRate=...,  # e.g., 16000
            #     automaticPunctuation=...,  # e.g., True
            #     endpoint="...",  # custom-function models only
            # )
            ```
        """
        return ModelAPI(self.session).get_model(name=name)

    def get_all_models(self) -> V1ListModelsResponse:
        """
        Retrieves all models available in the system.

        Returns:
            V1ListModelsResponse: A response object containing a list of
            models available in the system.

        Example usage:
            ```python
            client = DIClient(uri="https://example.com")
            models = client.get_all_models()
            print(models)
            # Output: V1ListModelsResponse(
            #     models=[ModelRecordSummary(id="1", name="example_model")]
            # )

            for model in models.models:
                print(model.name)
            ```
        """
        return ModelAPI(self.session).get_models()


class DIAdminClient(DIClient):
    """
    DIAdminClient
    The `DIAdminClient` class is an extension of the `DIClient` class, designed specifically for administrative operations
    within the Data Intelligence (DI) platform. This class provides methods to manage collections, pipelines, schemas,
    and their associated resources. It is intended for use cases where administrative privileges are required to perform
    operations such as creating, deleting, or modifying collections, pipelines, and schemas.

    Purpose:
    ---------
    The `DIAdminClient` is tailored for scenarios where administrative-level API interactions are necessary.
    It provides a higher level of control over the DI platform's resources, enabling administrators to configure
    and manage the system effectively.

    When to Use:
    ------------
    - Use this class when you need to perform administrative tasks such as:

        - Creating or deleting collections.

        - Assigning or unassigning buckets to/from collections.

        - Assigning or unassigning filesystem sources to/from collections.

        - Creating or deleting pipelines.

        - Creating or deleting schemas.

    - This class is specifically designed for admin APIs. For non-admin APIs, use the `DIClient` class instead.

    Initialization:
    ---------------
    The `DIAdminClient` requires authentication credentials (username and password) to establish an authenticated session
    with the DI platform. Upon initialization, it creates an authenticated session that is used for all subsequent API calls.
    --------
    """

    def __init__(self, *, uri: str, username: str, password: str) -> None:
        super().__init__(uri=uri)

        # create session with auth
        self._authenticated_session = AuthAPI.login(
            uri=uri, username=username, password=password
        )

    @property
    def authenticated_session(self) -> AuthenticatedSession:
        """
        Property to get the authenticated session object.

        Returns:
        AuthenticatedSession: The authenticated session object used for making API requests.This session is initialized with the provided URI, username, password, and token.

        """
        return self._authenticated_session

    @normalize_collection_argument_errors
    def create_collection(
        self,
        *,
        name: str,
        pipeline: str,
        buckets: Optional[List[str]] = None,
        output_store: Optional[str] = None,
        indexing_mode: Optional[str] = None,
        paths: Optional[List[str]] = None,
    ) -> V1CollectionResponse:
        """
        Creates a new collection using the specified pipeline.
        If buckets are provided, they will be associated with the collection and inline embedding generation will be triggered.
        If buckets are not provided, the collection will be created but embedding generation will be deferred until buckets are assigned to the collection.

        Args:
            name (str): The name of the collection to be created. This should be unique.
            pipeline (str): The name of the pipeline to be associated with the collection.
            buckets (Optional[List[str]], optional): A list of bucket names. Defaults to None.
            output_store (Optional[str], optional): Output bucket for transcription results. Defaults to None.
            indexing_mode (Optional[str], optional): Indexing mode for RAG collections (supported values: 'HNSW', 'GPU_CAGRA'). Auto-detected if omitted. Defaults to None.
            paths (Optional[List[str]], optional): A filesystem source path (e.g. ['/file/fs1/docs']).
                Only one filesystem path is allowed per collection, and it cannot be combined with buckets. Defaults to None.

        Returns:
            V1CollectionResponse: The created collection object.

        Example usage:
            ```python
            # Example usage of create_collection
            client = DIAdminClient(uri="https://example.com", username="admin", password="password")
            collection = client.create_collection(
                name="example_collection",
                pipeline="data_ingestion_pipeline",
                buckets=["bucket1", "bucket2"],
                output_store="output-bucket"
            )
            print(collection)
            # Sample Output:
            # V1CollectionResponse(
            #     name="example_collection",
            #     pipeline="data_ingestion_pipeline",
            #     buckets=["bucket1", "bucket2"],
            #     outputStore="output-bucket"
            # )

            # Create a metadata collection backed by a filesystem source
            collection = client.create_collection(
                name="fs-collection",
                pipeline="metadata-pipeline",
                paths=["/file/fs1/docs"]
            )
            ```
        """
        # The server rejects requests that carry both buckets and paths.
        if buckets is None and paths is None:
            buckets = []

        return CollectionAPI(session=self.authenticated_session).create_collection(
            name=name,
            buckets=buckets,
            pipeline=pipeline,
            output_store=output_store,
            indexing_mode=indexing_mode,
            paths=paths,
        )

    @normalize_collection_argument_errors
    def delete_collection(self, *, name: str) -> V1DeleteCollectionResponse:
        """
        Deletes a collection by its name.

        Args:
            name (str): The name of the collection to be deleted.

        Returns:
            V1DeleteCollectionResponse: The response object containing details about the deleted collection.

        Example Usage:
            ```python
            client = DIAdminClient(uri="https://example.com", username="admin", password="password")
            resp = client.delete_collection(name="example_collection")
            print(resp)
            # Output:
            # V1DeleteCollectionResponse(
            #     success=True,
            #     message="Collection 'example_collection' has been deleted."
            # )
            ```
        """
        return CollectionAPI(session=self.authenticated_session).delete_collection(
            name=name
        )

    @deprecated(
        message="This method is deprecated and will be removed in future versions. Please use assign_sources_to_collection(collection_name=..., buckets=...) instead."
    )
    @normalize_collection_argument_errors
    def assign_buckets_to_collection(
        self, *, collection_name: str, buckets: List[str]
    ) -> BucketUpdateResponse:
        """
        Assigns a list of buckets to a specified collection.
        This enables inline embedding generation for the specified buckets.

        .. Deprecated::
          This method is deprecated and will be removed in future versions. Please use `assign_sources_to_collection` with `buckets` instead.

        Args:
            collection_name (str): The name of the collection to which the buckets
                will be assigned.
            buckets (List[str]): A list of bucket names to be assigned to the
                specified collection.

        Returns:
            BucketUpdateResponse: The response object containing details about the
            updated collection and assigned buckets.

        Example Usage:
            ```python
            # Initialize the DIAdminClient
            client = DIAdminClient(uri="http://example.com", username="admin", password="password")
            # Define the collection name and buckets
            collection_name = "my_collection"
            buckets = ["bucket1", "bucket2", "bucket3"]
            # Assign buckets to the collection
            response = client.assign_buckets_to_collection(
                collection_name=collection_name,
                buckets=buckets
            )
            print(response)
            # Output:
            # BucketUpdateResponse(
            #     success=True,
            #     message="Buckets assigned successfully to collection 'my_collection'."
            # )
            ```
        Notes:
            - This method is typically used for enabling the user buckets for intelligence using an existing collection.
        """

        return CollectionAPI(
            session=self.authenticated_session
        ).assign_buckets_to_collection(collection_name=collection_name, buckets=buckets)

    @deprecated(
        message="This method is deprecated and will be removed in future versions. Please use unassign_sources_from_collection(collection_name=..., buckets=...) instead."
    )
    @normalize_collection_argument_errors
    def unassign_buckets_from_collection(
        self, *, collection_name: str, buckets: List[str]
    ) -> BucketUpdateResponse:
        """
        Unassigns one or more buckets from a specified collection.

        .. Deprecated::
          This method is deprecated and will be removed in future versions. Please use `unassign_sources_from_collection` with `buckets` instead.

        Args:
            collection_name (str): The name of the collection from which the buckets will be unassigned.
            buckets (List[str]): A list of bucket names to be unassigned.

        Returns:
            BucketUpdateResponse: The response object containing details about the updated collection
            after the buckets have been unassigned.

        Example usage:
            ```python
            # Example usage of unassign_buckets_from_collection
            client = DIAdminClient(uri="http://example.com", username="admin", password="password")

            # Unassign multiple buckets
            response = client.unassign_buckets_from_collection(
                collection_name="example_collection",
                buckets=["bucket_1", "bucket_2", "bucket_3"]
            )
            print(response)
            # Output:
            # BucketUpdateResponse(
            #     success=True,
            #     message="Buckets unassigned successfully from collection 'example_collection'."
            # )
            ```
        """
        return CollectionAPI(
            session=self.authenticated_session
        ).unassign_buckets_from_collection(
            collection_name=collection_name, buckets=buckets
        )

    @normalize_collection_argument_errors
    def assign_sources_to_collection(
        self,
        *,
        collection_name: str,
        paths: Optional[List[str]] = None,
        buckets: Optional[List[str]] = None,
    ) -> SourceUpdateResponse:
        """
        Assigns S3 bucket sources or a filesystem source to a specified collection.
        This enables inline ingestion and embedding generation for the specified sources.

        Args:
            collection_name (str): The name of the collection to which the sources will be assigned.
            paths (Optional[List[str]], optional): The filesystem path to assign, in the form
                '/file/<filesystem-name>/...'. Only one path is supported per collection.
                Mutually exclusive with `buckets`. Defaults to None.
            buckets (Optional[List[str]], optional): A list of S3 bucket names to assign to
                the collection. Mutually exclusive with `paths`. Defaults to None.

        Returns:
            SourceUpdateResponse: The response object indicating the result of the assignment.

        Example Usage:
            ```python
            client = DIAdminClient(uri="http://example.com", username="admin", password="password")

            # Assign S3 buckets
            response = client.assign_sources_to_collection(
                collection_name="my_collection",
                buckets=["bucket1", "bucket2"]
            )

            # Or assign a filesystem source
            response = client.assign_sources_to_collection(
                collection_name="my_fs_collection",
                paths=["/file/fs1/docs"]
            )
            print(response)
            # Output:
            # SourceUpdateResponse(
            #     success=True,
            #     message="..."
            # )
            ```
        Notes:
            - Provide either `buckets` or `paths`, not both.
            - A collection can have either bucket sources or a filesystem source, not both.
        """
        return CollectionAPI(
            session=self.authenticated_session
        ).assign_sources_to_collection(
            collection_name=collection_name, paths=paths, buckets=buckets
        )

    @normalize_collection_argument_errors
    def unassign_sources_from_collection(
        self,
        *,
        collection_name: str,
        paths: Optional[List[str]] = None,
        buckets: Optional[List[str]] = None,
    ) -> SourceUpdateResponse:
        """
        Unassigns S3 bucket sources or a filesystem source from a specified collection.

        Args:
            collection_name (str): The name of the collection from which the sources will be unassigned.
            paths (Optional[List[str]], optional): The filesystem path to unassign. It must match
                the path currently assigned to the collection. Mutually exclusive with `buckets`.
                Defaults to None.
            buckets (Optional[List[str]], optional): A list of S3 bucket names to unassign from
                the collection. Mutually exclusive with `paths`. Defaults to None.

        Returns:
            SourceUpdateResponse: The response object indicating the result of the unassignment.

        Example Usage:
            ```python
            client = DIAdminClient(uri="http://example.com", username="admin", password="password")

            # Unassign S3 buckets
            response = client.unassign_sources_from_collection(
                collection_name="my_collection",
                buckets=["bucket1", "bucket2"]
            )

            # Or unassign a filesystem source
            response = client.unassign_sources_from_collection(
                collection_name="my_fs_collection",
                paths=["/file/fs1/docs"]
            )
            print(response)
            # Output:
            # SourceUpdateResponse(
            #     success=True,
            #     message="..."
            # )
            ```
        Notes:
            - Provide either `buckets` or `paths`, not both.
        """
        return CollectionAPI(
            session=self.authenticated_session
        ).unassign_sources_from_collection(
            collection_name=collection_name, paths=paths, buckets=buckets
        )

    @normalize_pipeline_argument_errors
    def create_pipeline(
        self,
        *,
        name: str,
        pipeline_type: str,
        event_filter_object_suffix: List[str],
        schema: Optional[str] = None,
        event_filter_max_object_size: Optional[int] = None,
        model: Optional[str] = None,
        custom_func: Optional[str] = None,
        prompt: Optional[str] = None,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ) -> V1CreatePipelineResponse:
        """
        Creates a new pipeline with the specified configuration.

        Args:
            name (str): The name of the pipeline to be created.
            pipeline_type (str): The type of the pipeline ("rag", "metadata", "transcribe-metadata" or "custom-function").
            event_filter_object_suffix (List[str]): A list of file suffixes to filter events. Ex - ["*.txt", "*.pdf"]
            schema (Optional[str]): The schema definition for the pipeline. Optional for status-only
                "custom-function" pipelines whose state is owned by the function; required for other
                pipeline types.
            event_filter_max_object_size Optional (int): The maximum object size for event filtering. Ex - 10485760
            model Optional (str): The model associated with the pipeline. Required for "rag" and "custom-function" pipelines.
            custom_func Optional (str): The custom function to be used in the pipeline. Required for "metadata" pipelines.
            prompt Optional (str): The prompt for transcribe pipelines (e.g., "Transcribe the image content into text.").
            chunk_size Optional (int): Chunk size for RAG pipelines.
            chunk_overlap Optional (int): Chunk overlap for RAG pipelines.

        Returns:
            V1CreatePipelineResponse: The response object containing details of the created pipeline.

        Raises:
            PipelineValidationError: If the arguments are invalid or incomplete, or if the server rejects
                the request with an HTTP 4xx error other than 401 or 403.

        Example usage:
            ```python
            client = DIAdminClient(
                uri="http://example.com",
                username="admin",
                password="password"
            )
            pipeline_data = client.create_pipeline(
                name="example_pipeline",
                pipeline_type="rag",
                model="example_model",
                event_filter_object_suffix=["*.txt", "*.pdf"],
                event_filter_max_object_size=10485760,
                schema="example_schema"
            )
            print(pipeline_data)
            # Output: V1CreatePipelineResponse(
            #     success=true,
            #     message="Pipeline 'example_pipeline' created successfully."
            # )
            ```
        """

        return PipelineAPI(session=self.authenticated_session).create_pipeline(
            name=name,
            pipeline_type=pipeline_type,
            model=model,
            custom_func=custom_func,
            event_filter_object_suffix=event_filter_object_suffix,
            event_filter_max_object_size=event_filter_max_object_size,
            schema=schema,
            prompt=prompt,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    @normalize_pipeline_argument_errors
    def delete_pipeline(self, *, name: str) -> V1DeletePipelineResponse:
        """
        Deletes a pipeline with the specified name.

        Args:
            name (str): The name of the pipeline to be deleted.

        Returns:
            V1DeletePipelineResponse: The response object containing details about the deleted pipeline.

        Example usage:
            ```python
            # Initialize the DIAdminClient
            client = DIAdminClient(uri="http://example.com", username="admin", password="password")

            # Delete a pipeline by name
            response = client.delete_pipeline(name="example_pipeline")
            print(response)
            # Output:
            # V1DeletePipelineResponse(
            #     message="Pipeline successfully deleted",
            #     success=True,
            # )
            ```
        """
        return PipelineAPI(session=self.authenticated_session).delete_pipeline(
            name=name
        )

    def get_schema(self, *, name: str) -> V1SchemasResponse:
        """
        Retrieve a schema by its name.
        This method fetches a schema object from the SchemaAPI using the provided name.

        Args:
            name (str): The name of the schema to retrieve. This is a required keyword-only argument.

        Returns:
            V1SchemasResponse: The response object containing details about the schema.

        Example usage:
            ```python
            client = DIAdminClient(uri="https://example.com", username="admin", password="password")
            schema = client.get_schema(name="example_schema")
            print(schema)
            # Output: V1SchemasResponse(
            #     name="example_schema",
            #     type="...",
            #     schema_fields=[SchemaItem(name="id", type="varchar", nullable=False)]
            # )
            ```

        Note:
            The schema fields are exposed as the ``schema_fields`` attribute because ``schema`` collides
            with a reserved Pydantic attribute. They are serialized and deserialized as ``schema``.
        """
        return SchemaAPI(session=self.authenticated_session).get_schema(name=name)

    def get_all_schemas(self) -> V1ListSchemasResponse:
        """
        Retrieves all schemas available in the system.

        Returns:
            V1ListSchemasResponse: A response object containing a list of
            schemas available in the system.

        Example usage:
            ```python
            client = DIAdminClient(uri="https://example.com", username="admin", password="password")
            schemas = client.get_all_schemas()
            print(schemas)
            # Output: V1ListSchemasResponse(
            #     schemas=[SchemaListItem(id="1", name="example_schema")]
            # )
            ```
        """
        return SchemaAPI(session=self.authenticated_session).get_schemas()

    @deprecated(
        message="This method is deprecated and will be removed in future versions. Please use get_model() instead."
    )
    def get_embedding_model(self, *, name: str) -> V1ModelsResponse:
        """
        Retrieve an embedding model by its name.
        This method fetches an embedding model object from the ModelAPI using the provided name.

        .. Deprecated::
          This method is deprecated and will be removed in future versions. Please use `get_model` instead.

        Args:
            name (str): The name of the embedding model to retrieve. This is a required keyword-only argument.

        Returns:
            V1ModelsResponse: The response object containing details about the embedding model.

        Example usage:
            ```python
            client = DIAdminClient(uri="https://example.com", username="admin", password="password")
            model = client.get_embedding_model(name="example_model")
            print(model)
            # Output: V1ModelsResponse(
            #     name="example_model",
            #     modelName="...",
            #     capabilities=["Sentence-Similarity"],
            #     version="...",
            #     dimension=...,  # e.g., 768
            #     maximumTokens=...,  # e.g., 512
            # )
            ```
        """
        return ModelAPI(self.authenticated_session).get_model(name=name)

    @deprecated(
        message="This method is deprecated and will be removed in future versions. Please use get_all_models() instead."
    )
    def get_all_embedding_models(self) -> V1ListModelsResponse:
        """
        Retrieves all embedding models available in the system.

        .. Deprecated::
            This method is deprecated and will be removed in future versions. Please use `get_all_models` instead.

        Returns:
            V1ListModelsResponse: A response object containing a list of
            embedding models available in the system.

        Example usage:
            ```python
            client = DIAdminClient(uri="https://example.com", username="admin", password="password")
            models = client.get_all_embedding_models()
            print(models)
            # Output: V1ListModelsResponse(
            #     models=[ModelRecordSummary(id="1", name="example_embedding_model")]
            # )
            ```
        """
        try:
            model_api = ModelAPI(self.authenticated_session)
            models = model_api.get_models()
            embedding_models_list = list()
            for model in models.models:
                model_details = model_api.get_model(name=model.name)
                if any(
                    capability.lower() == ModelTags.SENTENCE_SIMILARITY.value.lower()
                    for capability in model_details.capabilities
                ):
                    embedding_models_list.append(model)
        except (UnexpectedResponse, UnexpectedStatus) as e:
            raise e

        return V1ListModelsResponse(models=embedding_models_list)

    @normalize_schema_argument_errors
    def create_schema(
        self,
        *,
        name: str,
        schema_type: str,
        schema: List[SchemaItem],
    ) -> V1CreateSchemaResponse:
        """
        Create a new schema.

        Args:
            name (str): The name of the schema to create.
            schema_type (str): The schema type (e.g., 'custom-function').
            schema (List[SchemaItem]): List of schema fields. Each field has a
                ``name`` and ``type``, and may optionally include a ``nullable``
                flag (defaults to ``True``). Set ``nullable`` to ``False`` to
                mark a field as required: the underlying database column is created
                as ``NOT NULL`` and schema validation is strict for that field,
                while fields left as ``nullable=True`` are validated non-strictly.

        Returns:
            V1CreateSchemaResponse: Response indicating success or failure.

        Example usage:
            ```python
            schema_response = client.create_schema(
                name="yolo-detection-schema",
                schema_type="custom-function",
                schema=[{"name": "id", "type": "varchar", "nullable": False},
                        {"name": "content", "type": "varchar"},
                        {"name": "embedding", "type": "array(real)", "nullable": True},
                    ]
            )
            # "id" is required (NOT NULL, strict validation); "content" and
            # "embedding" allow nulls (nullable defaults to True when omitted).
            ```
        """
        return SchemaAPI(session=self.authenticated_session).create_schema(
            name=name,
            schema_type=schema_type,
            schema=schema,
        )

    @normalize_schema_argument_errors
    def delete_schema(self, *, name: str) -> V1DeleteSchemaResponse:
        """
        Deletes a schema with the specified name.

        Args:
            name (str): The name of the schema to be deleted.

        Returns:
            V1DeleteSchemaResponse: The response object containing details about the deleted schema.

        Example usage:
            ```python
            # Initialize the DIAdminClient
            client = DIAdminClient(uri="http://example.com", username="admin", password="password")

            # Delete a schema by name
            response = client.delete_schema(name="example_schema")
            print(response)
            # Output:
            # V1DeleteSchemaResponse(
            #     message="Schema successfully deleted"
            #     success=True,
            # )
            ```
        """
        return SchemaAPI(session=self.authenticated_session).delete_schema(name=name)
