"""
Unit tests for the configuration module.
"""

import unittest
import os
from unittest.mock import patch
from TriggerPipelineFunction.config import SynapseConfig, get_config
from TriggerPipelineFunction.exceptions import ConfigurationError


class TestSynapseConfig(unittest.TestCase):
    """Test cases for SynapseConfig class."""
    
    def test_endpoint_property(self):
        """Test that endpoint URL is constructed correctly."""
        config = SynapseConfig(
            workspace_name="test-workspace",
            subscription_id="sub-123",
            resource_group_name="test-rg"
        )
        expected_endpoint = "https://test-workspace.dev.azuresynapse.net"
        self.assertEqual(config.endpoint, expected_endpoint)
    
    def test_validate_success(self):
        """Test validation passes with valid configuration."""
        config = SynapseConfig(
            workspace_name="test-workspace",
            subscription_id="sub-123",
            resource_group_name="test-rg"
        )
        # Should not raise any exception
        config.validate()
    
    def test_validate_empty_workspace_name(self):
        """Test validation fails with empty workspace name."""
        config = SynapseConfig(
            workspace_name="",
            subscription_id="sub-123",
            resource_group_name="test-rg"
        )
        with self.assertRaises(ConfigurationError) as context:
            config.validate()
        self.assertIn("Workspace name cannot be empty", str(context.exception))
    
    def test_validate_empty_subscription_id(self):
        """Test validation fails with empty subscription ID."""
        config = SynapseConfig(
            workspace_name="test-workspace",
            subscription_id="",
            resource_group_name="test-rg"
        )
        with self.assertRaises(ConfigurationError) as context:
            config.validate()
        self.assertIn("Subscription ID cannot be empty", str(context.exception))
    
    def test_validate_empty_resource_group(self):
        """Test validation fails with empty resource group name."""
        config = SynapseConfig(
            workspace_name="test-workspace",
            subscription_id="sub-123",
            resource_group_name=""
        )
        with self.assertRaises(ConfigurationError) as context:
            config.validate()
        self.assertIn("Resource group name cannot be empty", str(context.exception))
    
    def test_validate_whitespace_only_values(self):
        """Test validation fails with whitespace-only values."""
        config = SynapseConfig(
            workspace_name="   ",
            subscription_id="sub-123",
            resource_group_name="test-rg"
        )
        with self.assertRaises(ConfigurationError) as context:
            config.validate()
        self.assertIn("Workspace name cannot be empty", str(context.exception))
    
    @patch.dict(os.environ, {
        'SYNAPSE_WORKSPACE_NAME': 'test-workspace',
        'AZURE_SUBSCRIPTION_ID': 'sub-123',
        'SYNAPSE_RESOURCE_GROUP': 'test-rg'
    })
    def test_from_environment_success(self):
        """Test successful loading from environment variables."""
        config = SynapseConfig.from_environment()
        self.assertEqual(config.workspace_name, 'test-workspace')
        self.assertEqual(config.subscription_id, 'sub-123')
        self.assertEqual(config.resource_group_name, 'test-rg')
    
    @patch.dict(os.environ, {
        'AZURE_SUBSCRIPTION_ID': 'sub-123',
        'SYNAPSE_RESOURCE_GROUP': 'test-rg'
    }, clear=True)
    def test_from_environment_missing_workspace_name(self):
        """Test error when SYNAPSE_WORKSPACE_NAME is missing."""
        with self.assertRaises(ConfigurationError) as context:
            SynapseConfig.from_environment()
        self.assertIn("SYNAPSE_WORKSPACE_NAME", str(context.exception))
    
    @patch.dict(os.environ, {
        'SYNAPSE_WORKSPACE_NAME': 'test-workspace',
        'SYNAPSE_RESOURCE_GROUP': 'test-rg'
    }, clear=True)
    def test_from_environment_missing_subscription_id(self):
        """Test error when AZURE_SUBSCRIPTION_ID is missing."""
        with self.assertRaises(ConfigurationError) as context:
            SynapseConfig.from_environment()
        self.assertIn("AZURE_SUBSCRIPTION_ID", str(context.exception))
    
    @patch.dict(os.environ, {
        'SYNAPSE_WORKSPACE_NAME': 'test-workspace',
        'AZURE_SUBSCRIPTION_ID': 'sub-123'
    }, clear=True)
    def test_from_environment_missing_resource_group(self):
        """Test error when SYNAPSE_RESOURCE_GROUP is missing."""
        with self.assertRaises(ConfigurationError) as context:
            SynapseConfig.from_environment()
        self.assertIn("SYNAPSE_RESOURCE_GROUP", str(context.exception))
    
    @patch.dict(os.environ, {}, clear=True)
    def test_from_environment_all_missing(self):
        """Test error when all environment variables are missing."""
        with self.assertRaises(ConfigurationError) as context:
            SynapseConfig.from_environment()
        error_msg = str(context.exception)
        self.assertIn("SYNAPSE_WORKSPACE_NAME", error_msg)
        self.assertIn("AZURE_SUBSCRIPTION_ID", error_msg)
        self.assertIn("SYNAPSE_RESOURCE_GROUP", error_msg)


class TestGetConfig(unittest.TestCase):
    """Test cases for get_config function."""
    
    def setUp(self):
        """Reset the config cache before each test."""
        import TriggerPipelineFunction.config as config_module
        config_module._config_cache = None
    
    @patch.dict(os.environ, {
        'SYNAPSE_WORKSPACE_NAME': 'cached-workspace',
        'AZURE_SUBSCRIPTION_ID': 'cached-sub',
        'SYNAPSE_RESOURCE_GROUP': 'cached-rg'
    })
    def test_get_config_caching(self):
        """Test that configuration is cached across calls."""
        config1 = get_config()
        config2 = get_config()
        # Should return the same instance
        self.assertIs(config1, config2)
    
    @patch.dict(os.environ, {
        'SYNAPSE_WORKSPACE_NAME': 'test-workspace',
        'AZURE_SUBSCRIPTION_ID': 'test-sub',
        'SYNAPSE_RESOURCE_GROUP': 'test-rg'
    })
    def test_get_config_loads_from_environment(self):
        """Test that get_config loads configuration from environment."""
        config = get_config()
        self.assertEqual(config.workspace_name, 'test-workspace')
        self.assertEqual(config.subscription_id, 'test-sub')
        self.assertEqual(config.resource_group_name, 'test-rg')


if __name__ == '__main__':
    unittest.main()
