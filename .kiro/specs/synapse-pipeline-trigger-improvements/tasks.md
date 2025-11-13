# Implementation Plan

- [x] 1. Create custom exception classes



  - Create `TriggerPipelineFunction/exceptions.py` with custom exception classes for validation, configuration, and error handling
  - Define `ValidationError`, `ConfigurationError` exception classes
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [x] 2. Implement configuration management module


  - [x] 2.1 Create configuration dataclass and environment loader


    - Create `TriggerPipelineFunction/config.py` with `SynapseConfig` dataclass
    - Implement `from_environment()` static method to load `SYNAPSE_WORKSPACE_NAME`, `AZURE_SUBSCRIPTION_ID`, `SYNAPSE_RESOURCE_GROUP`
    - Implement `endpoint` property to construct Synapse URL
    - Implement `validate()` method to check required fields
    - Add configuration caching at module level
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_
  - [x] 2.2 Write unit tests for configuration module


    - Test successful configuration loading from environment
    - Test missing environment variable handling
    - Test endpoint URL construction
    - _Requirements: 1.1, 1.2, 1.3, 1.4_

- [x] 3. Implement request validation module


  - [x] 3.1 Create request validator and parser


    - Create `TriggerPipelineFunction/validator.py` with `PipelineRequest` dataclass
    - Implement `from_http_request()` to parse JSON body and extract `pipelineName` and `parameters`
    - Implement `validate_pipeline_name()` to check format (1-260 chars, alphanumeric plus hyphens/underscores)
    - Implement HTTP method validation (POST only)
    - Add JSON parsing error handling
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.3, 3.4, 3.5, 7.1, 7.2, 7.3, 7.4, 7.5_
  - [x] 3.2 Write unit tests for request validation


    - Test valid request parsing
    - Test missing pipeline name handling
    - Test invalid JSON handling
    - Test pipeline name validation rules
    - Test parameters validation
    - Test HTTP method validation
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 7.1, 7.2, 7.3, 7.4, 7.5_

- [x] 4. Implement response formatting module


  - [x] 4.1 Create response formatter with success and error methods


    - Create `TriggerPipelineFunction/response.py` with `ResponseFormatter` class
    - Implement `success()` method returning JSON with status, runId, pipelineName
    - Implement `error()` method returning JSON with status, error, errorType
    - Set Content-Type header to application/json for all responses
    - Use appropriate HTTP status codes
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_
  - [x] 4.2 Write unit tests for response formatter


    - Test success response structure and status code
    - Test error response structure and status codes
    - Test JSON serialization
    - Test Content-Type headers
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

- [x] 5. Implement Synapse client wrapper


  - [x] 5.1 Create Synapse pipeline client wrapper


    - Create `TriggerPipelineFunction/synapse_client.py` with `SynapsePipelineClient` class
    - Initialize `ArtifactsClient` with credential and endpoint only (no subscription_id, resource_group_name, retry_total)
    - Use `DefaultAzureCredential` for authentication
    - Implement `trigger_pipeline()` method calling `create_pipeline_run(pipeline_name, parameters=parameters)`
    - Extract and return run_id from response
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  - [x] 5.2 Write unit tests for Synapse client


    - Test client initialization with correct parameters
    - Test pipeline triggering without parameters
    - Test pipeline triggering with parameters
    - Test run ID extraction
    - Mock Azure SDK calls
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

- [x] 6. Refactor main function handler


  - [x] 6.1 Update main function to orchestrate all components


    - Update `TriggerPipelineFunction/__init__.py` to import all new modules
    - Implement request validation using `PipelineRequest.from_http_request()`
    - Load configuration using cached `get_config()` function
    - Initialize `SynapsePipelineClient` with configuration
    - Call `trigger_pipeline()` with validated request data
    - Use `ResponseFormatter` for all responses
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3, 4.3, 4.4_

  - [ ] 6.2 Implement comprehensive error handling
    - Add try-except blocks for all error categories
    - Handle `ValidationError` with 400 status
    - Handle `ClientAuthenticationError` with 401 status
    - Handle `HttpResponseError` with 502 status
    - Handle `ServiceRequestError` with 503 status
    - Handle `ConfigurationError` with 500 status
    - Handle generic `Exception` with 500 status

    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_
  - [ ] 6.3 Add comprehensive logging
    - Log request received with pipeline name at INFO level
    - Log configuration loading at INFO level
    - Log successful authentication at INFO level
    - Log successful pipeline trigger with run ID at INFO level
    - Log all errors at ERROR level with error type and message
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 7. Update configuration files


  - [x] 7.1 Update function.json to accept POST only


    - Modify `TriggerPipelineFunction/function.json` to only include "post" in methods array
    - _Requirements: 7.1, 7.2_
  - [x] 7.2 Update local.settings.json with new environment variables


    - Add `SYNAPSE_WORKSPACE_NAME` with value "my-excel-test-workspace-123"
    - Add `SYNAPSE_RESOURCE_GROUP` with value "Excel-Test-RG"
    - Keep existing `AZURE_SUBSCRIPTION_ID`
    - _Requirements: 1.1, 1.2, 1.3_

- [x] 8. Create integration tests




  - Create integration test file with mocked Azure SDK
  - Test end-to-end successful pipeline trigger
  - Test end-to-end with parameters
  - Test invalid request handling
  - Test missing configuration handling
  - Test authentication errors
  - Test Azure service errors
  - _Requirements: All requirements_
