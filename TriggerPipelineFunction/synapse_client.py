"""
Azure Synapse client wrapper for the Pipeline Trigger Function.

This module provides a wrapper around the Azure Synapse Artifacts SDK
for triggering pipelines.
"""

from typing import Optional
from azure.synapse.artifacts import ArtifactsClient
from azure.identity import DefaultAzureCredential
from .config import SynapseConfig


class SynapsePipelineClient:
    """
    Wrapper for Azure Synapse pipeline operations.
    
    This class handles authentication and pipeline triggering using
    the Azure Synapse Artifacts SDK.
    """
    
    def __init__(self, config: SynapseConfig):
        """
        Initialize the Synapse pipeline client.
        
        Args:
            config: SynapseConfig instance with workspace details
        """
        self.config = config
        self.credential = DefaultAzureCredential()
        
        # Initialize ArtifactsClient with only credential and endpoint
        self.client = ArtifactsClient(
            credential=self.credential,
            endpoint=config.endpoint
        )
    
    def trigger_pipeline(self, pipeline_name: str, parameters: Optional[dict] = None) -> str:
        """
        Trigger a Synapse pipeline.
        
        Args:
            pipeline_name: Name of the pipeline to trigger
            parameters: Optional dictionary of parameters to pass to the pipeline
            
        Returns:
            The run ID of the triggered pipeline
            
        Raises:
            Azure SDK exceptions (HttpResponseError, ServiceRequestError, etc.)
        """
        # Trigger pipeline with or without parameters
        if parameters is not None:
            run = self.client.pipeline.create_pipeline_run(
                pipeline_name=pipeline_name,
                parameters=parameters
            )
        else:
            run = self.client.pipeline.create_pipeline_run(
                pipeline_name=pipeline_name
            )
        
        # Extract and return the run ID
        return run.run_id
