"""
Integration tests for the Pipeline Trigger Function.
Tests end-to-end flow with mocked Azure SDK.
"""

import unittest
import os
import json
from unittest.mock import Mock, patch, MagicMock
import azure.functions as func
from azure.core.exceptions import HttpResponseError, ServiceRequestError, ClientAuthenticationError

from TriggerPipelineFunction import main


class TestIntegrationEndToEnd(unittest.TestCase):
    """Integration tests for end-to-end pipeline trigger flow."""
    
    def setUp(self):
        """Set up test environment."""
        # Set up environment variables
        self.env_patcher = patch.dict(os.environ, {
            'SYNAPSE_WORKSPACE_NAME': 'test-workspace',
            'AZURE_SUBSCRIPTION_ID': 'test-sub-123',
            'SYNAPSE_RESOURCE_GROUP': 'test-rg'
        })
        self.env_patcher.start()
        
        # Reset config cache
        import TriggerPipelineFunction.config as config_module
        config_module._config_cache = None
    
    def tearDown(self):
        """Clean up after tests."""
        self.env_patcher.stop()
        
        # Reset config cache
        import TriggerPipelineFunction.config as config_module
        config_module._config_cache = None
    
    def _create_mock_request(self, method='POST', body=None):
        """Helper to create a mock HTTP request."""
        req = Mock(spec=func.HttpRequest)
        req.method = method
        if body is not None:
            req.get_json.return_value = body
        else:
            req.get_json.side_effect = ValueError("No JSON body")
        return req
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_successful_pipeline_trigger(self, mock_artifacts_client, mock_credential):
        """Test end-to-end successful pipeline trigger without parameters."""
        # Setup mocks
        mock_run = Mock()
        mock_run.run_id = "test-run-id-123"
        
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.return_value = mock_run
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        # Create request
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline'
        })
        
        # Execute function
        response = main(req)
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/json')
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'success')
        self.assertEqual(body['runId'], 'test-run-id-123')
        self.assertEqual(body['pipelineName'], 'TestPipeline')
        
        # Verify Azure SDK was called correctly
        mock_pipeline.create_pipeline_run.assert_called_once_with(
            pipeline_name='TestPipeline'
        )
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_successful_pipeline_trigger_with_parameters(self, mock_artifacts_client, mock_credential):
        """Test end-to-end successful pipeline trigger with parameters."""
        # Setup mocks
        mock_run = Mock()
        mock_run.run_id = "test-run-id-456"
        
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.return_value = mock_run
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        # Create request with parameters
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline',
            'parameters': {
                'inputPath': '/data/input.csv',
                'outputPath': '/data/output.csv'
            }
        })
        
        # Execute function
        response = main(req)
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'success')
        self.assertEqual(body['runId'], 'test-run-id-456')
        self.assertEqual(body['pipelineName'], 'TestPipeline')
        
        # Verify Azure SDK was called with parameters
        mock_pipeline.create_pipeline_run.assert_called_once_with(
            pipeline_name='TestPipeline',
            parameters={
                'inputPath': '/data/input.csv',
                'outputPath': '/data/output.csv'
            }
        )
    
    def test_invalid_request_missing_pipeline_name(self):
        """Test handling of request with missing pipeline name."""
        req = self._create_mock_request(body={
            'parameters': {'key': 'value'}
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.mimetype, 'application/json')
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'ValidationError')
        self.assertIn('pipelineName', body['error'])
    
    def test_invalid_request_invalid_json(self):
        """Test handling of request with invalid JSON."""
        req = Mock(spec=func.HttpRequest)
        req.method = 'POST'
        req.get_json.side_effect = ValueError("Invalid JSON syntax")
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 400)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'ValidationError')
        self.assertIn('Invalid JSON', body['error'])
    
    def test_invalid_request_wrong_http_method(self):
        """Test handling of request with wrong HTTP method."""
        req = self._create_mock_request(method='GET', body={
            'pipelineName': 'TestPipeline'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 400)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'ValidationError')
        self.assertIn('POST', body['error'])
    
    def test_invalid_request_invalid_pipeline_name(self):
        """Test handling of request with invalid pipeline name."""
        req = self._create_mock_request(body={
            'pipelineName': 'invalid pipeline name!'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 400)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'ValidationError')
        self.assertIn('alphanumeric', body['error'].lower())
    
    def test_invalid_request_parameters_not_dict(self):
        """Test handling of request with invalid parameters type."""
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline',
            'parameters': 'not-a-dict'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 400)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'ValidationError')


class TestIntegrationConfigurationErrors(unittest.TestCase):
    """Integration tests for configuration error handling."""
    
    def setUp(self):
        """Reset config cache before each test."""
        import TriggerPipelineFunction.config as config_module
        config_module._config_cache = None
    
    def tearDown(self):
        """Reset config cache after each test."""
        import TriggerPipelineFunction.config as config_module
        config_module._config_cache = None
    
    def _create_mock_request(self, method='POST', body=None):
        """Helper to create a mock HTTP request."""
        req = Mock(spec=func.HttpRequest)
        req.method = method
        if body is not None:
            req.get_json.return_value = body
        else:
            req.get_json.side_effect = ValueError("No JSON body")
        return req
    
    @patch.dict(os.environ, {
        'AZURE_SUBSCRIPTION_ID': 'test-sub',
        'SYNAPSE_RESOURCE_GROUP': 'test-rg'
    }, clear=True)
    def test_missing_workspace_name_configuration(self):
        """Test handling of missing SYNAPSE_WORKSPACE_NAME."""
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 500)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'ConfigurationError')
        self.assertIn('SYNAPSE_WORKSPACE_NAME', body['error'])
    
    @patch.dict(os.environ, {
        'SYNAPSE_WORKSPACE_NAME': 'test-workspace',
        'SYNAPSE_RESOURCE_GROUP': 'test-rg'
    }, clear=True)
    def test_missing_subscription_id_configuration(self):
        """Test handling of missing AZURE_SUBSCRIPTION_ID."""
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 500)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'ConfigurationError')
        self.assertIn('AZURE_SUBSCRIPTION_ID', body['error'])
    
    @patch.dict(os.environ, {
        'SYNAPSE_WORKSPACE_NAME': 'test-workspace',
        'AZURE_SUBSCRIPTION_ID': 'test-sub'
    }, clear=True)
    def test_missing_resource_group_configuration(self):
        """Test handling of missing SYNAPSE_RESOURCE_GROUP."""
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 500)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'ConfigurationError')
        self.assertIn('SYNAPSE_RESOURCE_GROUP', body['error'])


class TestIntegrationAzureErrors(unittest.TestCase):
    """Integration tests for Azure service error handling."""
    
    def setUp(self):
        """Set up test environment."""
        self.env_patcher = patch.dict(os.environ, {
            'SYNAPSE_WORKSPACE_NAME': 'test-workspace',
            'AZURE_SUBSCRIPTION_ID': 'test-sub-123',
            'SYNAPSE_RESOURCE_GROUP': 'test-rg'
        })
        self.env_patcher.start()
        
        # Reset config cache
        import TriggerPipelineFunction.config as config_module
        config_module._config_cache = None
    
    def tearDown(self):
        """Clean up after tests."""
        self.env_patcher.stop()
        
        # Reset config cache
        import TriggerPipelineFunction.config as config_module
        config_module._config_cache = None
    
    def _create_mock_request(self, method='POST', body=None):
        """Helper to create a mock HTTP request."""
        req = Mock(spec=func.HttpRequest)
        req.method = method
        if body is not None:
            req.get_json.return_value = body
        else:
            req.get_json.side_effect = ValueError("No JSON body")
        return req
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_authentication_error(self, mock_artifacts_client, mock_credential):
        """Test handling of authentication errors."""
        # Setup mock to raise authentication error
        mock_credential.side_effect = ClientAuthenticationError("Authentication failed")
        
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 401)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'AuthenticationError')
        self.assertIn('Authentication failed', body['error'])
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_azure_service_error(self, mock_artifacts_client, mock_credential):
        """Test handling of Azure service errors."""
        # Setup mocks
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.side_effect = HttpResponseError("Pipeline not found")
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        req = self._create_mock_request(body={
            'pipelineName': 'NonExistentPipeline'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 502)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'AzureServiceError')
        self.assertIn('Pipeline not found', body['error'])
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_connectivity_error(self, mock_artifacts_client, mock_credential):
        """Test handling of connectivity errors."""
        # Setup mocks
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.side_effect = ServiceRequestError("Network error")
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 503)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'ConnectivityError')
        self.assertIn('Network error', body['error'])
    
    @patch('TriggerPipelineFunction.synapse_client.DefaultAzureCredential')
    @patch('TriggerPipelineFunction.synapse_client.ArtifactsClient')
    def test_unexpected_error(self, mock_artifacts_client, mock_credential):
        """Test handling of unexpected errors."""
        # Setup mocks
        mock_pipeline = Mock()
        mock_pipeline.create_pipeline_run.side_effect = RuntimeError("Unexpected error")
        
        mock_client_instance = Mock()
        mock_client_instance.pipeline = mock_pipeline
        mock_artifacts_client.return_value = mock_client_instance
        
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline'
        })
        
        response = main(req)
        
        # Verify error response
        self.assertEqual(response.status_code, 500)
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['errorType'], 'GeneralError')
        self.assertIn('Unexpected error', body['error'])


if __name__ == '__main__':
    unittest.main()
