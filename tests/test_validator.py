"""
Unit tests for the request validation module.
"""

import unittest
from unittest.mock import Mock
import azure.functions as func
from TriggerPipelineFunction.validator import PipelineRequest
from TriggerPipelineFunction.exceptions import ValidationError


class TestPipelineRequestValidation(unittest.TestCase):
    """Test cases for PipelineRequest validation."""
    
    def test_validate_pipeline_name_success(self):
        """Test validation passes with valid pipeline names."""
        valid_names = [
            "ValidPipeline",
            "pipeline-with-hyphens",
            "pipeline_with_underscores",
            "Pipeline123",
            "a",  # Single character
            "A" * 260  # Maximum length
        ]
        for name in valid_names:
            # Should not raise any exception
            PipelineRequest.validate_pipeline_name(name)
    
    def test_validate_pipeline_name_empty(self):
        """Test validation fails with empty pipeline name."""
        with self.assertRaises(ValidationError) as context:
            PipelineRequest.validate_pipeline_name("")
        self.assertIn("cannot be empty", str(context.exception))
    
    def test_validate_pipeline_name_too_long(self):
        """Test validation fails when pipeline name exceeds 260 characters."""
        long_name = "A" * 261
        with self.assertRaises(ValidationError) as context:
            PipelineRequest.validate_pipeline_name(long_name)
        self.assertIn("exceeds maximum length", str(context.exception))
        self.assertIn("260", str(context.exception))
    
    def test_validate_pipeline_name_invalid_characters(self):
        """Test validation fails with invalid characters."""
        invalid_names = [
            "pipeline with spaces",
            "pipeline@special",
            "pipeline.dot",
            "pipeline/slash",
            "pipeline\\backslash",
            "pipeline!exclamation"
        ]
        for name in invalid_names:
            with self.assertRaises(ValidationError) as context:
                PipelineRequest.validate_pipeline_name(name)
            self.assertIn("alphanumeric", str(context.exception).lower())
    
    def test_validate_pipeline_name_not_string(self):
        """Test validation fails when pipeline name is not a string."""
        invalid_types = [123, None, [], {}]
        for value in invalid_types:
            with self.assertRaises(ValidationError) as context:
                PipelineRequest.validate_pipeline_name(value)
            self.assertIn("must be a string", str(context.exception))


class TestPipelineRequestParsing(unittest.TestCase):
    """Test cases for parsing HTTP requests."""
    
    def _create_mock_request(self, method='POST', body=None):
        """Helper to create a mock HTTP request."""
        req = Mock(spec=func.HttpRequest)
        req.method = method
        if body is not None:
            req.get_json.return_value = body
        else:
            req.get_json.side_effect = ValueError("No JSON body")
        return req
    
    def test_from_http_request_success(self):
        """Test successful parsing of valid request."""
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline',
            'parameters': {'key': 'value'}
        })
        
        result = PipelineRequest.from_http_request(req)
        
        self.assertEqual(result.pipeline_name, 'TestPipeline')
        self.assertEqual(result.parameters, {'key': 'value'})
    
    def test_from_http_request_without_parameters(self):
        """Test parsing request without parameters field."""
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline'
        })
        
        result = PipelineRequest.from_http_request(req)
        
        self.assertEqual(result.pipeline_name, 'TestPipeline')
        self.assertIsNone(result.parameters)
    
    def test_from_http_request_invalid_method(self):
        """Test error when HTTP method is not POST."""
        invalid_methods = ['GET', 'PUT', 'DELETE', 'PATCH']
        for method in invalid_methods:
            req = self._create_mock_request(method=method, body={
                'pipelineName': 'TestPipeline'
            })
            
            with self.assertRaises(ValidationError) as context:
                PipelineRequest.from_http_request(req)
            self.assertIn("POST", str(context.exception))
            self.assertIn(method, str(context.exception))
    
    def test_from_http_request_invalid_json(self):
        """Test error when request body is not valid JSON."""
        req = Mock(spec=func.HttpRequest)
        req.method = 'POST'
        req.get_json.side_effect = ValueError("Invalid JSON syntax")
        
        with self.assertRaises(ValidationError) as context:
            PipelineRequest.from_http_request(req)
        self.assertIn("Invalid JSON", str(context.exception))
    
    def test_from_http_request_empty_body(self):
        """Test error when request body returns None."""
        req = Mock(spec=func.HttpRequest)
        req.method = 'POST'
        req.get_json.return_value = None
        
        with self.assertRaises(ValidationError) as context:
            PipelineRequest.from_http_request(req)
        self.assertIn("Request body cannot be empty", str(context.exception))
    
    def test_from_http_request_missing_pipeline_name(self):
        """Test error when pipelineName field is missing."""
        req = self._create_mock_request(body={
            'parameters': {'key': 'value'}
        })
        
        with self.assertRaises(ValidationError) as context:
            PipelineRequest.from_http_request(req)
        self.assertIn("pipelineName", str(context.exception))
        self.assertIn("Missing", str(context.exception))
    
    def test_from_http_request_empty_pipeline_name(self):
        """Test error when pipelineName is empty string."""
        req = self._create_mock_request(body={
            'pipelineName': ''
        })
        
        with self.assertRaises(ValidationError) as context:
            PipelineRequest.from_http_request(req)
        self.assertIn("cannot be empty", str(context.exception))
    
    def test_from_http_request_invalid_pipeline_name(self):
        """Test error when pipelineName contains invalid characters."""
        req = self._create_mock_request(body={
            'pipelineName': 'invalid pipeline name!'
        })
        
        with self.assertRaises(ValidationError) as context:
            PipelineRequest.from_http_request(req)
        self.assertIn("alphanumeric", str(context.exception).lower())
    
    def test_from_http_request_parameters_not_dict(self):
        """Test error when parameters is not a dictionary."""
        invalid_parameters = [
            "string",
            123,
            ["list"],
            True
        ]
        
        for params in invalid_parameters:
            req = self._create_mock_request(body={
                'pipelineName': 'TestPipeline',
                'parameters': params
            })
            
            with self.assertRaises(ValidationError) as context:
                PipelineRequest.from_http_request(req)
            self.assertIn("parameters", str(context.exception).lower())
            self.assertIn("object", str(context.exception).lower())
    
    def test_from_http_request_with_empty_parameters(self):
        """Test parsing request with empty parameters dictionary."""
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline',
            'parameters': {}
        })
        
        result = PipelineRequest.from_http_request(req)
        
        self.assertEqual(result.pipeline_name, 'TestPipeline')
        self.assertEqual(result.parameters, {})
    
    def test_from_http_request_with_complex_parameters(self):
        """Test parsing request with complex nested parameters."""
        req = self._create_mock_request(body={
            'pipelineName': 'TestPipeline',
            'parameters': {
                'inputPath': '/data/input.csv',
                'outputPath': '/data/output.csv',
                'config': {
                    'nested': 'value'
                },
                'count': 42
            }
        })
        
        result = PipelineRequest.from_http_request(req)
        
        self.assertEqual(result.pipeline_name, 'TestPipeline')
        self.assertEqual(result.parameters['inputPath'], '/data/input.csv')
        self.assertEqual(result.parameters['config']['nested'], 'value')
        self.assertEqual(result.parameters['count'], 42)


if __name__ == '__main__':
    unittest.main()
