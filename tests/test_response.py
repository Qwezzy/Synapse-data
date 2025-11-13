"""
Unit tests for the response formatting module.
"""

import unittest
import json
from TriggerPipelineFunction.response import ResponseFormatter


class TestResponseFormatter(unittest.TestCase):
    """Test cases for ResponseFormatter class."""
    
    def test_success_response_structure(self):
        """Test that success response has correct structure."""
        response = ResponseFormatter.success(
            run_id="test-run-id-123",
            pipeline_name="TestPipeline"
        )
        
        # Parse response body
        body = json.loads(response.get_body().decode('utf-8'))
        
        # Check structure
        self.assertEqual(body['status'], 'success')
        self.assertEqual(body['runId'], 'test-run-id-123')
        self.assertEqual(body['pipelineName'], 'TestPipeline')
        self.assertEqual(len(body), 3)  # Only these three fields
    
    def test_success_response_status_code(self):
        """Test that success response has status code 200."""
        response = ResponseFormatter.success(
            run_id="test-run-id",
            pipeline_name="TestPipeline"
        )
        
        self.assertEqual(response.status_code, 200)
    
    def test_success_response_content_type(self):
        """Test that success response has correct Content-Type header."""
        response = ResponseFormatter.success(
            run_id="test-run-id",
            pipeline_name="TestPipeline"
        )
        
        self.assertEqual(response.mimetype, 'application/json')
    
    def test_success_response_json_serialization(self):
        """Test that success response body is valid JSON."""
        response = ResponseFormatter.success(
            run_id="test-run-id",
            pipeline_name="TestPipeline"
        )
        
        # Should not raise any exception
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertIsInstance(body, dict)
    
    def test_error_response_structure(self):
        """Test that error response has correct structure."""
        response = ResponseFormatter.error(
            error_msg="Test error message",
            error_type="ValidationError",
            status_code=400
        )
        
        # Parse response body
        body = json.loads(response.get_body().decode('utf-8'))
        
        # Check structure
        self.assertEqual(body['status'], 'error')
        self.assertEqual(body['error'], 'Test error message')
        self.assertEqual(body['errorType'], 'ValidationError')
        self.assertEqual(len(body), 3)  # Only these three fields
    
    def test_error_response_status_codes(self):
        """Test that error response uses correct status codes."""
        test_cases = [
            (400, "ValidationError"),
            (401, "AuthenticationError"),
            (500, "ConfigurationError"),
            (502, "AzureServiceError"),
            (503, "ConnectivityError")
        ]
        
        for status_code, error_type in test_cases:
            response = ResponseFormatter.error(
                error_msg="Test error",
                error_type=error_type,
                status_code=status_code
            )
            
            self.assertEqual(response.status_code, status_code)
    
    def test_error_response_content_type(self):
        """Test that error response has correct Content-Type header."""
        response = ResponseFormatter.error(
            error_msg="Test error",
            error_type="ValidationError",
            status_code=400
        )
        
        self.assertEqual(response.mimetype, 'application/json')
    
    def test_error_response_json_serialization(self):
        """Test that error response body is valid JSON."""
        response = ResponseFormatter.error(
            error_msg="Test error",
            error_type="ValidationError",
            status_code=400
        )
        
        # Should not raise any exception
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertIsInstance(body, dict)
    
    def test_success_with_special_characters(self):
        """Test success response with special characters in values."""
        response = ResponseFormatter.success(
            run_id="run-id-with-special-chars-!@#",
            pipeline_name="Pipeline_With-Special.Chars"
        )
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['runId'], 'run-id-with-special-chars-!@#')
        self.assertEqual(body['pipelineName'], 'Pipeline_With-Special.Chars')
    
    def test_error_with_special_characters(self):
        """Test error response with special characters in error message."""
        error_msg = "Error with special chars: <>&\"'"
        response = ResponseFormatter.error(
            error_msg=error_msg,
            error_type="ValidationError",
            status_code=400
        )
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['error'], error_msg)
    
    def test_success_with_unicode(self):
        """Test success response with unicode characters."""
        response = ResponseFormatter.success(
            run_id="run-id-123",
            pipeline_name="Pipeline_测试_テスト"
        )
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['pipelineName'], 'Pipeline_测试_テスト')
    
    def test_error_with_long_message(self):
        """Test error response with long error message."""
        long_message = "A" * 1000
        response = ResponseFormatter.error(
            error_msg=long_message,
            error_type="ValidationError",
            status_code=400
        )
        
        body = json.loads(response.get_body().decode('utf-8'))
        self.assertEqual(body['error'], long_message)
        self.assertEqual(len(body['error']), 1000)


if __name__ == '__main__':
    unittest.main()
