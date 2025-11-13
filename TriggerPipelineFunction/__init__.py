import logging
import azure.functions as func
from azure.core.exceptions import HttpResponseError, ServiceRequestError, ClientAuthenticationError

from .config import get_config
from .validator import PipelineRequest
from .synapse_client import SynapsePipelineClient
from .response import ResponseFormatter
from .exceptions import ValidationError, ConfigurationError


def main(req: func.HttpRequest) -> func.HttpResponse:
    """
    Azure Function entry point for triggering Synapse pipelines.
    
    Args:
        req: HTTP request containing pipeline name and optional parameters
        
    Returns:
        HTTP response with success or error details
    """
    logging.info('Pipeline trigger function invoked')
    
    try:
        # Validate request
        logging.info(f'Validating request: method={req.method}')
        request_data = PipelineRequest.from_http_request(req)
        logging.info(f'Request validated: pipeline={request_data.pipeline_name}')
        
        # Load configuration
        logging.info('Loading configuration from environment')
        config = get_config()
        logging.info(f'Configuration loaded: workspace={config.workspace_name}')
        
        # Initialize Synapse client
        logging.info('Initializing Synapse client')
        client = SynapsePipelineClient(config)
        logging.info('Synapse client initialized successfully')
        
        # Trigger pipeline
        logging.info(f'Triggering pipeline: {request_data.pipeline_name}')
        run_id = client.trigger_pipeline(
            pipeline_name=request_data.pipeline_name,
            parameters=request_data.parameters
        )
        logging.info(f'Pipeline triggered successfully: run_id={run_id}')
        
        # Return success response
        return ResponseFormatter.success(
            run_id=run_id,
            pipeline_name=request_data.pipeline_name
        )
        
    except ValidationError as e:
        logging.error(f'Validation error: {str(e)}')
        return ResponseFormatter.error(
            error_msg=str(e),
            error_type='ValidationError',
            status_code=400
        )
        
    except ClientAuthenticationError as e:
        logging.error(f'Authentication error: {str(e)}')
        return ResponseFormatter.error(
            error_msg=str(e),
            error_type='AuthenticationError',
            status_code=401
        )
        
    except HttpResponseError as e:
        logging.error(f'Azure service error: {str(e)}')
        return ResponseFormatter.error(
            error_msg=str(e),
            error_type='AzureServiceError',
            status_code=502
        )
        
    except ServiceRequestError as e:
        logging.error(f'Connectivity error: {str(e)}')
        return ResponseFormatter.error(
            error_msg=str(e),
            error_type='ConnectivityError',
            status_code=503
        )
        
    except ConfigurationError as e:
        logging.error(f'Configuration error: {str(e)}')
        return ResponseFormatter.error(
            error_msg=str(e),
            error_type='ConfigurationError',
            status_code=500
        )
        
    except Exception as e:
        logging.error(f'Unexpected error: {str(e)}')
        return ResponseFormatter.error(
            error_msg=str(e),
            error_type='GeneralError',
            status_code=500
        )