"""
Unit tests for the Synapse client wrapper.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
from TriggerPipelineFunction.synapse_client import SynapsePipelineClient
from TriggerPipelineFunction.config import SynapseConfig


class TestSynapsePipelineClient(unittest.TestCase):
    """Test cases for SynapsePipelineClient class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = SynapseConfig(
            workspace_name="test-workspace",
            subscription_id="test-sub-123",
            resource_group_name="test-rg"
        )
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_client_initialization(self, mock_artifacts_client, mock_credential):
        """Test that client is initialized with correct parameters."""
        mock_cred_instance = Mock()
        mock_credential.return_value = mock_cred_instance
        
        client = SynapsePipelineClient(self.config)
        
        # Verify DefaultAzureCredential was called
        mock_credential.assert_called_once()
        
        # Verify ArtifactsClient was initialized with credential and endpoint only
        mock_artifacts_client.assert_called_once_with(
            credential=mock_cred_instance,
            endpoint="https://test-workspace.dev.azuresynapse.net"
        )
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_trigger_pipeline_without_parameters(self, mock_artifacts_client, mock_credential):
        """Test triggering pipeline without parameters."""
        # Setup mocks
        mock_run = Mock()
        mock_run.run_id = "test-run-id-123"
        
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.return_value = mock_run
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        # Create client and trigger pipeline
        client = SynapsePipelineClient(self.config)
        run_id = client.trigger_pipeline("TestPipeline")
        
        # Verify pipeline was triggered correctly
        mock_pipeline.create_pipeline_run.assert_called_once_with(
            pipeline_name="TestPipeline"
        )
        
        # Verify run ID was extracted
        self.assertEqual(run_id, "test-run-id-123")
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_trigger_pipeline_with_parameters(self, mock_artifacts_client, mock_credential):
        """Test triggering pipeline with parameters."""
        # Setup mocks
        mock_run = Mock()
        mock_run.run_id = "test-run-id-456"
        
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.return_value = mock_run
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        # Create client and trigger pipeline with parameters
        client = SynapsePipelineClient(self.config)
        params = {
            "inputPath": "/data/input.csv",
            "outputPath": "/data/output.csv"
        }
        run_id = client.trigger_pipeline("TestPipeline", parameters=params)
        
        # Verify pipeline was triggered with parameters
        mock_pipeline.create_pipeline_run.assert_called_once_with(
            pipeline_name="TestPipeline",
            parameters=params
        )
        
        # Verify run ID was extracted
        self.assertEqual(run_id, "test-run-id-456")
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_trigger_pipeline_with_empty_parameters(self, mock_artifacts_client, mock_credential):
        """Test triggering pipeline with empty parameters dictionary."""
        # Setup mocks
        mock_run = Mock()
        mock_run.run_id = "test-run-id-789"
        
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.return_value = mock_run
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        # Create client and trigger pipeline with empty parameters
        client = SynapsePipelineClient(self.config)
        run_id = client.trigger_pipeline("TestPipeline", parameters={})
        
        # Verify pipeline was triggered with empty parameters
        mock_pipeline.create_pipeline_run.assert_called_once_with(
            pipeline_name="TestPipeline",
            parameters={}
        )
        
        # Verify run ID was extracted
        self.assertEqual(run_id, "test-run-id-789")
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_trigger_pipeline_with_complex_parameters(self, mock_artifacts_client, mock_credential):
        """Test triggering pipeline with complex nested parameters."""
        # Setup mocks
        mock_run = Mock()
        mock_run.run_id = "test-run-id-complex"
        
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.return_value = mock_run
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        # Create client and trigger pipeline with complex parameters
        client = SynapsePipelineClient(self.config)
        params = {
            "config": {
                "nested": {
                    "value": "test"
                }
            },
            "list": [1, 2, 3],
            "count": 42
        }
        run_id = client.trigger_pipeline("TestPipeline", parameters=params)
        
        # Verify pipeline was triggered with complex parameters
        mock_pipeline.create_pipeline_run.assert_called_once_with(
            pipeline_name="TestPipeline",
            parameters=params
        )
        
        # Verify run ID was extracted
        self.assertEqual(run_id, "test-run-id-complex")
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_run_id_extraction(self, mock_artifacts_client, mock_credential):
        """Test that run ID is correctly extracted from response."""
        # Setup mocks with different run ID formats
        test_run_ids = [
            "simple-id",
            "uuid-12345678-1234-1234-1234-123456789abc",
            "run_with_underscores",
            "run-with-hyphens-123"
        ]
        
        for expected_run_id in test_run_ids:
            mock_run = Mock()
            mock_run.run_id = expected_run_id
            
            mock_pipeline = Mock()
            mock_pipeline.create_pipeline_run.return_value = mock_run
            
            mock_client_instance = Mock()
            mock_client_instance.pipeline = mock_pipeline
            mock_artifacts_client.return_value = mock_client_instance
            
            # Create client and trigger pipeline
            client = SynapsePipelineClient(self.config)
            run_id = client.trigger_pipeline("TestPipeline")
            
            # Verify run ID was extracted correctly
            self.assertEqual(run_id, expected_run_id)
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_exception_propagation(self, mock_artifacts_client, mock_credential):
        """Test that Azure SDK exceptions are propagated."""
        from azure.core.exceptions import HttpResponseError
        
        # Setup mock to raise exception
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.side_effect = HttpResponseError("Test error")
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        # Create client and verify exception is propagated
        client = SynapsePipelineClient(self.config)
        
        with self.assertRaises(HttpResponseError):
            client.trigger_pipeline("TestPipeline")
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_config_endpoint_used(self, mock_artifacts_client, mock_credential):
        """Test that the endpoint from config is used correctly."""
        configs = [
            SynapseConfig("workspace1", "sub1", "rg1"),
            SynapseConfig("workspace2", "sub2", "rg2"),
            SynapseConfig("my-test-workspace", "sub3", "rg3")
        ]
        
        for config in configs:
            mock_artifacts_client.reset_mock()
            client = SynapsePipelineClient(config)
            
            # Verify correct endpoint was used
            call_args = mock_artifacts_client.call_args
            self.assertEqual(
                call_args.kwargs['endpoint'],
                f"https://{config.workspace_name}.dev.azuresynapse.net"
            )


if __name__ == '__main__':
    unittest.main()
