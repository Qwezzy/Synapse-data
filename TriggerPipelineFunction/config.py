"""
Configuration management for the Pipeline Trigger Function.

This module handles loading and validating Azure Synapse configuration
from environment variables.
"""

import os
from dataclasses import dataclass
from typing import Optional
from .exceptions import ConfigurationError


@dataclass
class SynapseConfig:
    """
    Configuration for Azure Synapse workspace connection.
    
    Attributes:
        workspace_name: Name of the Synapse workspace
        subscription_id: Azure subscription ID
        resource_group_name: Resource group containing the workspace
    """
    workspace_name: str
    subscription_id: str
    resource_group_name: str
    
    @property
    def endpoint(self) -> str:
        """
        Construct the Synapse endpoint URL.
        
        Returns:
            The full endpoint URL for the Synapse workspace
        """
        return f"https://{self.workspace_name}.dev.azuresynapse.net"
    
    @staticmethod
    def from_environment() -> 'SynapseConfig':
        """
        Load configuration from environment variables.
        
        Required environment variables:
            - SYNAPSE_WORKSPACE_NAME: Name of the Synapse workspace
            - AZURE_SUBSCRIPTION_ID: Azure subscription ID
            - SYNAPSE_RESOURCE_GROUP: Resource group name
        
        Returns:
            SynapseConfig instance with loaded values
            
        Raises:
            ConfigurationError: If any required environment variable is missing
        """
        workspace_name = os.getenv('SYNAPSE_WORKSPACE_NAME')
        subscription_id = os.getenv('AZURE_SUBSCRIPTION_ID')
        resource_group_name = os.getenv('SYNAPSE_RESOURCE_GROUP')
        
        missing_vars = []
        if not workspace_name:
            missing_vars.append('SYNAPSE_WORKSPACE_NAME')
        if not subscription_id:
            missing_vars.append('AZURE_SUBSCRIPTION_ID')
        if not resource_group_name:
            missing_vars.append('SYNAPSE_RESOURCE_GROUP')
        
        if missing_vars:
            raise ConfigurationError(
                f"Missing required environment variables: {', '.join(missing_vars)}"
            )
        
        config = SynapseConfig(
            workspace_name=workspace_name,
            subscription_id=subscription_id,
            resource_group_name=resource_group_name
        )
        
        config.validate()
        return config
    
    def validate(self) -> None:
        """
        Validate that all required configuration fields are present and non-empty.
        
        Raises:
            ConfigurationError: If any required field is empty
        """
        if not self.workspace_name or not self.workspace_name.strip():
            raise ConfigurationError("Workspace name cannot be empty")
        if not self.subscription_id or not self.subscription_id.strip():
            raise ConfigurationError("Subscription ID cannot be empty")
        if not self.resource_group_name or not self.resource_group_name.strip():
            raise ConfigurationError("Resource group name cannot be empty")


# Module-level cache for configuration
_config_cache: Optional[SynapseConfig] = None


def get_config() -> SynapseConfig:
    """
    Get the cached configuration or load it from environment.
    
    This function caches the configuration at module level to optimize
    performance for warm starts in Azure Functions.
    
    Returns:
        SynapseConfig instance
        
    Raises:
        ConfigurationError: If configuration cannot be loaded
    """
    global _config_cache
    if _config_cache is None:
        _config_cache = SynapseConfig.from_environment()
    return _config_cache
