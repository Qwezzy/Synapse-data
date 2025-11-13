"""
Response formatting module for the Pipeline Trigger Function.

This module provides consistent JSON response formatting for both
success and error responses.
"""

import json
import azure.functions as func


class ResponseFormatter:
    """
    Formatter for creating consistent HTTP responses.
    
    All responses are returned as JSON with appropriate status codes
    and Content-Type headers.
    """
    
    @staticmethod
    def success(run_id: str, pipeline_name: str) -> func.HttpResponse:
        """
        Create a success response for a triggered pipeline.
        
        Args:
            run_id: The unique identifier for the pipeline run
            pipeline_name: Name of the triggered pipeline
            
        Returns:
            HTTP response with status 200 and success details
        """
        response_body = {
            "status": "success",
            "runId": run_id,
            "pipelineName": pipeline_name
        }
        
        return func.HttpResponse(
            body=json.dumps(response_body),
            mimetype="application/json",
            status_code=200
        )
    
    @staticmethod
    def error(error_msg: str, error_type: str, status_code: int) -> func.HttpResponse:
        """
        Create an error response.
        
        Args:
            error_msg: Descriptive error message
            error_type: Type/category of the error
            status_code: HTTP status code (400, 401, 500, 502, 503, etc.)
            
        Returns:
            HTTP response with the specified status code and error details
        """
        response_body = {
            "status": "error",
            "error": error_msg,
            "errorType": error_type
        }
        
        return func.HttpResponse(
            body=json.dumps(response_body),
            mimetype="application/json",
            status_code=status_code
        )
