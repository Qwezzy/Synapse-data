"""
Request validation module for the Pipeline Trigger Function.

This module handles parsing and validating incoming HTTP requests,
including HTTP method validation, JSON parsing, and pipeline name validation.
"""

import json
import re
from dataclasses import dataclass
from typing import Optional
import azure.functions as func
from .exceptions import ValidationError


@dataclass
class PipelineRequest:
    """
    Validated pipeline trigger request.
    
    Attributes:
        pipeline_name: Name of the pipeline to trigger
        parameters: Optional dictionary of parameters to pass to the pipeline
    """
    pipeline_name: str
    parameters: Optional[dict] = None
    
    @staticmethod
    def from_http_request(req: func.HttpRequest) -> 'PipelineRequest':
        """
        Parse and validate an HTTP request.
        
        Args:
            req: Azure Functions HTTP request object
            
        Returns:
            PipelineRequest instance with validated data
            
        Raises:
            ValidationError: If the request is invalid
        """
        # Validate HTTP method
        if req.method != 'POST':
            raise ValidationError(
                f"Invalid HTTP method '{req.method}'. Only POST requests are allowed."
            )
        
        # Parse JSON body
        try:
            body = req.get_json()
        except ValueError as e:
            raise ValidationError(f"Invalid JSON in request body: {str(e)}")
        
        if not body:
            raise ValidationError("Request body cannot be empty")
        
        # Extract pipeline name
        if 'pipelineName' not in body:
            raise ValidationError("Missing required field 'pipelineName' in request body")
        
        pipeline_name = body.get('pipelineName')
        if not pipeline_name or (isinstance(pipeline_name, str) and not pipeline_name.strip()):
            raise ValidationError("Pipeline name cannot be empty")
        
        # Validate pipeline name
        PipelineRequest.validate_pipeline_name(pipeline_name)
        
        # Extract and validate parameters
        parameters = body.get('parameters')
        if parameters is not None:
            if not isinstance(parameters, dict):
                raise ValidationError(
                    f"Field 'parameters' must be a JSON object, got {type(parameters).__name__}"
                )
        
        return PipelineRequest(
            pipeline_name=pipeline_name,
            parameters=parameters
        )
    
    @staticmethod
    def validate_pipeline_name(name: str) -> None:
        """
        Validate pipeline name format.
        
        Pipeline names must:
        - Be between 1 and 260 characters
        - Contain only alphanumeric characters, hyphens, and underscores
        
        Args:
            name: Pipeline name to validate
            
        Raises:
            ValidationError: If the pipeline name is invalid
        """
        if not isinstance(name, str):
            raise ValidationError(
                f"Pipeline name must be a string, got {type(name).__name__}"
            )
        
        if not name or len(name) == 0:
            raise ValidationError("Pipeline name cannot be empty")
        
        if len(name) > 260:
            raise ValidationError(
                f"Pipeline name exceeds maximum length of 260 characters (got {len(name)})"
            )
        
        # Check for valid characters (alphanumeric, hyphens, underscores)
        if not re.match(r'^[a-zA-Z0-9_-]+$', name):
            raise ValidationError(
                "Pipeline name can only contain alphanumeric characters, hyphens, and underscores"
            )
