# Copyright Hewlett Packard Enterprise Development LP

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, model_validator
from typing import List, Dict, Any, Optional


class V1DeletePipelineResponse(BaseModel):

    """
    Response model for deleting a pipeline.
    This model contains fields to indicate the status of the delete operation,
    any errors that occurred, and a message providing additional information.

    Attributes:
        status (Optional[str]): Status of the delete operation.
        Status (Optional[str]): Alternative case for status of the delete operation.
        Error (Optional[Dict[Any, Any]]): Error message if the delete operation fails.
        success (Optional[bool]): Indicates if the delete operation was successful.
        message (Optional[str]): Message providing additional information about the operation.
    """
    status: Optional[str] = Field(
        default_factory=str, description="Status of the delete operation"
    )
    Status: Optional[str] = Field(
        default_factory=str,
        description="Status of the delete operation (alternative case)",
    )
    Error: Optional[Dict[Any, Any]] = Field(
        default_factory=dict, description="Error message if the delete operation fails"
    )
    success: Optional[bool] = Field(
        default=None, description="Indicates if the delete operation was successful"
    )
    message: Optional[str] = Field(
        default=None, description="Message providing additional information about the operation"
    )


class FilterItem(BaseModel):
    """
    Represents a filter item used in event filtering for pipelines.
    Attributes:
        objectSuffix (List[str]): List of suffixes for objects to filter.
        maxObjectSize (int): Maximum size of the object to filter.
    """
    objectSuffix: List[str]
    maxObjectSize: Optional[int] = Field(default=None)


class V1CreatePipeline(BaseModel):
    """
    Represents a request to create a pipeline.
    Attributes:
        name (str): Name of the pipeline.
        type (str): Type of the pipeline.
        model (Optional[str]): Optional model associated with the pipeline.
        eventFilter (FilterItem): Event filter criteria for the pipeline.
        schema_name (Optional[str]): Schema for the pipeline (serialized as 'schema').
            Optional for status-only ``custom-function`` pipelines; required for other
            pipeline types.
        customFunction (Optional[str]): Optional custom function for the pipeline.
        prompt (Optional[str]): Prompt for transcribe pipelines (e.g., 'transcribe-metadata' type).
        chunkSize (Optional[int]): Chunk size for RAG pipelines.
        chunkOverlap (Optional[int]): Chunk overlap for RAG pipelines.
    """
    model_config = ConfigDict(populate_by_name=True)

    name: str
    type: str
    model: Optional[str]
    eventFilter: FilterItem
    schema_name: Optional[str] = Field(
        default=None, validation_alias="schema", serialization_alias="schema"
    )
    customFunction: Optional[str]
    prompt: Optional[str] = Field(
        default=None,
        description="Prompt for transcribe pipelines",
    )
    chunkSize: Optional[int] = Field(
        default=None,
        description="Chunk size for RAG pipelines",
    )
    chunkOverlap: Optional[int] = Field(
        default=None,
        description="Chunk overlap for RAG pipelines",
    )

    @model_validator(mode="after")
    def _require_schema_unless_custom_function(self) -> "V1CreatePipeline":
        if self.type != "custom-function" and self.schema_name is None:
            raise ValueError("schema is required unless type is 'custom-function'")
        return self


class V1CreatePipelineResponse(BaseModel):
    """
    Response model for creating a pipeline.
    This model contains fields to indicate the success of the creation operation
    and a message providing additional information.

    Attributes:
        success (bool): Indicates if the pipeline creation was successful.
        message (str): Message providing additional information about the operation.
    """
    success: bool
    message: str


class BucketUpdateResponse(BaseModel):
    """
    Response model for updating buckets in a collection.
    This model contains fields to indicate the success of the update operation
    and a message providing additional information.
    Attributes:
        success (bool): Indicates if the bucket update was successful.
        message (str): Message providing additional information about the operation.
    """
    success: bool
    message: str


class SourceUpdateResponse(BaseModel):
    """
    Response model for assigning or unassigning sources (S3 buckets or filesystem paths) of a collection.
    Attributes:
        success (bool): Indicates if the source update was successful.
        message (str): Message providing additional information about the operation.
    """
    success: bool
    message: str


class SearchObjectRef(BaseModel):
    """
    Reference to a source S3 object used to scope a similarity search.

    Attributes:
        bucketName (str): Bucket of the source object.
        objectKey (str): Key of the source object.
        versionId (Optional[str]): Restrict to one object version; matches all
            versions when omitted.
    """

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    bucketName: str = Field(
        ...,
        min_length=1,
        validation_alias=AliasChoices("bucketName", "bucket_name"),
        description="Bucket of the source object",
    )
    objectKey: str = Field(
        ...,
        min_length=1,
        validation_alias=AliasChoices("objectKey", "object_key"),
        description="Key of the source object",
    )
    versionId: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("versionId", "version_id"),
        description="Restrict to one object version; all versions when omitted",
    )


class SearchFilters(BaseModel):
    """
    Filters to restrict the scope of a similarity search.

    Attributes:
        objects (Optional[List[SearchObjectRef]]): Restrict the search to chunks
            of these source S3 objects (1 to 1024 entries; bucket-sourced
            collections only).
    """

    model_config = ConfigDict(extra="forbid")

    objects: Optional[List[SearchObjectRef]] = Field(
        default=None,
        min_length=1,
        max_length=1024,
        description="Restrict the search to chunks of these source objects (bucket-sourced collections only)",
    )


class NodeWithScore(BaseModel):
    """
    Represents a node with its associated score and metadata.
    Attributes:
        score (float): Score associated with the node.
        dataChunk (str): Data chunk associated with the node.
        chunkMetadata (Optional[Dict[str, Any]]): Optional metadata associated with the data chunk
    """
    score: float
    dataChunk: str
    chunkMetadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class V1SimilaritySearchResponse(BaseModel):
    """
    Response model for similarity search in a collection.
    This model contains fields to indicate the success of the search operation,
    a message providing additional information, and the results of the search.
    Attributes:
        success (bool): Indicates if the similarity search was successful.
        message (str): Message providing additional information about the operation.
        results (Optional[List[NodeWithScore]]): List of nodes with their scores returned by the search.
    """
    success: bool
    message: str
    results: Optional[List[NodeWithScore]] = Field(default_factory=list)

