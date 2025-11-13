# Configuration Guide

## Azure Function Configuration

Your Azure Function is deployed at:
- **Function App Name**: PipelineTrigger
- **URL**: https://pipelinetrigger-bpbzera6dufpahfq.southafricanorth-01.azurewebsites.net
- **Resource Group**: GoscorIT
- **Subscription**: Azure subscription 1

## Environment Variables (Already Set in Azure)

The following environment variables are configured in the Azure Function App:
- `SYNAPSE_WORKSPACE_NAME`: autolineanalytics
- `AZURE_SUBSCRIPTION_ID`: 2d5273ef-b491-446f-8879-4edc2c4a5cc1
- `SYNAPSE_RESOURCE_GROUP`: GoscorIT

## Getting Your Function Key

To get your function key for Excel:

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to Function App: **PipelineTrigger**
3. Click **Functions** → **TriggerPipelineFunction**
4. Click **Get Function Url**
5. Copy the complete URL (includes the key)

## Excel VBA Configuration

Update the `FUNCTION_URL` in `excel/TriggerPipeline.bas` with your complete function URL including the key.

**Note**: Never commit the actual function key to source control. Keep it secure!

## Managed Identity

The Function App uses System-Assigned Managed Identity with the following permissions:
- **Principal ID**: 5586d57f-3388-46eb-abe1-f14d327f420d
- **Synapse Role**: Synapse Administrator on workspace "autolineanalytics"

## Testing

Test the function using:
```powershell
$url = "YOUR_COMPLETE_FUNCTION_URL_WITH_KEY"
$body = @{ pipelineName = "A_Lai_Accounts" } | ConvertTo-Json
Invoke-RestMethod -Uri $url -Method Post -Body $body -ContentType "application/json"
```
