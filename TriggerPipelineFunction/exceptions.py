"""
Custom exception classes for the Pipeline Trigger Function.

This module defines custom exceptions used throughout the application
for validation, configuration, and error handling purposes.
"""


class ValidationError(Exception):
    """
    Raised when request validation fails.
    
    This includes invalid HTTP methods, malformed JSON, missing required fields,
    invalid pipeline names, or invalid parameter types.
    """
    pass


class ConfigurationError(Exception):
    """
    Raised when required configuration is missing or invalid.
    
    This includes missing environment variables or invalid configuration values
    needed to initialize the Azure Synapse client.
    """
    pass
