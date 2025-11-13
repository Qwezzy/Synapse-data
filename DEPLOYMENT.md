# Azure Function Deployment Guide

## Prerequisites

- Azure CLI installed and logged in
- Azure Functions Core Tools installed
- Python 3.9 or higher
- Access to Azure subscription: Azure subscription 1 (2d5273ef-b491-446f-8879-4edc2c4a5cc1)
- Contributor permissions on resource group: GoscorIT

## Step 1: Request Azure Permissions (If Needed)

Contact your Azure administrator to grant you "Contributor" role on the GoscorIT resource group.

OR have them create the Function App with these specifications:

```
Subscription: Azure subscription 1 (2d5273ef-b491-446f-8879-4edc2c4a5cc1)
Resource Group: GoscorIT
Function App Name: synapse-pipeline-trigger (or any unique name)
Runtime Stack: Python
Version: 3.9 or higher
Region: South Africa North
Plan Type: Consumption (Serverless)
Operating System: Linux

Required Environment Variables:
- SYNAPSE_WORKSPACE_NAME: autolineanalytics
- AZURE_SUBSCRIPTION_ID: 2d5273ef-b491-446f-8879-4edc2c4a5cc1
- SYNAPSE_RESOURCE_GROUP: GoscorIT
```

## Step 2: Create Azure Function App

### Option A: Via Azure CLI

1. Set the correct subscription:
```cmd
az account set --subscription "2d5273ef-b491-446f-8879-4edc2c4a5cc1"
```

2. Create a storage account:
```cmd
az storage account create --name synapsepipefunc --location southafricanorth --resource-group GoscorIT --sku Standard_LRS
```

3. Create the Function App:
```cmd
az functionapp create --resource-group GoscorIT --consumption-plan-location southafricanorth --runtime python --runtime-version 3.9 --functions-version 4 --name synapse-pipeline-trigger --storage-account synapsepipefunc --os-type Linux
```

### Option B: Via Azure Portal

1. Go to Azure Portal (https://portal.azure.com)
2. Click "Create a resource"
3. Search for "Function App" and click Create
4. Fill in the details:
   - Subscription: Azure subscription 1
   - Resource Group: GoscorIT
   - Function App name: synapse-pipeline-trigger
   - Runtime stack: Python
   - Version: 3.9 or higher
   - Region: South Africa North
   - Operating System: Linux
   - Plan type: Consumption
5. Click Review + Create, then Create

## Step 3: Configure Environment Variables

### Via Azure CLI:
```cmd
az functionapp config appsettings set --name synapse-pipeline-trigger --resource-group GoscorIT --settings SYNAPSE_WORKSPACE_NAME=autolineanalytics AZURE_SUBSCRIPTION_ID=2d5273ef-b491-446f-8879-4edc2c4a5cc1 SYNAPSE_RESOURCE_GROUP=GoscorIT
```

### Via Azure Portal:
1. Go to your Function App
2. Click Configuration under Settings
3. Click + New application setting for each variable
4. Click Save

## Step 4: Configure Managed Identity

### Enable System-Assigned Managed Identity:

Via Azure CLI:
```cmd
az functionapp identity assign --name synapse-pipeline-trigger --resource-group GoscorIT
```

Via Azure Portal:
1. Go to your Function App
2. Click Identity under Settings
3. Under System assigned, toggle Status to On
4. Click Save
5. Copy the Object (principal) ID

### Grant Synapse Permissions:

1. Open Synapse Studio for workspace "autolineanalytics"
2. Go to Manage (toolbox icon) → Access control
3. Click + Add
4. Select role: Synapse Contributor
5. Search for your Function App name: synapse-pipeline-trigger
6. Select it and click Apply

## Step 5: Deploy Your Code

### Via Azure Functions Core Tools:

1. Navigate to your project directory:
```cmd
cd C:\Users\KFLATELA\OneDrive - Bud\Documents\GitHub\Synapse-data
```

2. Deploy the function:
```cmd
func azure functionapp publish synapse-pipeline-trigger
```

3. Wait for deployment to complete

### Via VS Code:

1. Install the Azure Functions extension
2. Open the project folder in VS Code
3. Click the Azure icon in the sidebar
4. Sign in to Azure
5. Right-click on your Function App
6. Select Deploy to Function App
7. Confirm the deployment

## Step 6: Get Your Function URL

### Via Azure Portal:
1. Go to your Function App
2. Click Functions in the left menu
3. Click TriggerPipelineFunction
4. Click Get Function Url button at the top
5. Copy the complete URL (includes the function key)

SAVE THIS URL - You'll need it for Excel!

## Step 7: Test the Deployment

Test using PowerShell:

```powershell
$url = "https://synapse-pipeline-trigger.azurewebsites.net/api/TriggerPipelineFunction?code=YOUR_FUNCTION_KEY"
$body = @{
    pipelineName = "A_Lai_Accounts"
} | ConvertTo-Json

Invoke-RestMethod -Uri $url -Method Post -Body $body -ContentType "application/json"
```

Expected response:
```json
{
  "status": "success",
  "runId": "some-guid-here",
  "pipelineName": "A_Lai_Accounts"
}
```

## Step 8: Update Excel VBA Code

1. Open excel/TriggerPipeline.bas
2. Update line 14 with your Function URL
3. Save the file

## Troubleshooting

### Deployment Fails
- Ensure you're logged into the correct Azure subscription
- Check you have Contributor permissions
- Verify the Function App name is globally unique

### Function Returns 401 Unauthorized
- Check that Managed Identity is enabled
- Verify Synapse RBAC permissions are granted
- Ensure environment variables are set correctly

### Function Returns 500 Configuration Error
- Verify all three environment variables are set

### Function Returns 502 Azure Service Error
- Check that the pipeline name exists in Synapse
- Verify Managed Identity has Synapse Contributor role

## Quick Reference

Your Configuration:
- Subscription: Azure subscription 1 (2d5273ef-b491-446f-8879-4edc2c4a5cc1)
- Resource Group: GoscorIT
- Synapse Workspace: autolineanalytics
- Pipeline: A_Lai_Accounts
- Function App: synapse-pipeline-trigger
- Region: South Africa North
