# User Setup Guide - Excel Pipeline Trigger

This guide is for end users who want to trigger Azure Synapse pipelines from Excel.

## Prerequisites

- Microsoft Excel (2016 or later recommended)
- Windows PC
- Network access to Azure (not blocked by firewall)
- The VBA code file: `TriggerPipeline.bas`

## Setup Steps

### Step 1: Enable Excel Macros

1. Open Excel
2. Go to **File** → **Options** → **Trust Center**
3. Click **Trust Center Settings**
4. Click **Macro Settings**
5. Select **"Enable all macros"** (or at minimum "Disable all macros with notification")
6. Check **"Trust access to the VBA project object model"**
7. Click **OK** and restart Excel

### Step 2: Show Developer Tab (if not visible)

1. Go to **File** → **Options**
2. Click **Customize Ribbon**
3. On the right side, check the box for **Developer**
4. Click **OK**

### Step 3: Import the VBA Code

1. Open Excel (create a new workbook or use an existing one)
2. Press **Alt + F11** to open the VBA Editor
3. In the VBA Editor, go to **File** → **Import File**
4. Browse to and select the `TriggerPipeline.bas` file
5. The module will appear in the Project Explorer on the left
6. Close the VBA Editor (or keep it open for the next step)

**Alternative Method (Copy/Paste):**
1. Press **Alt + F11** to open VBA Editor
2. Go to **Insert** → **Module**
3. Open `TriggerPipeline.bas` in Notepad
4. Copy all the code
5. Paste it into the module window
6. Close the VBA Editor

### Step 4: Create a Button to Trigger the Pipeline

1. In Excel, go to the **Developer** tab
2. Click **Insert** → **Button (Form Control)**
3. Draw a button on your worksheet
4. In the "Assign Macro" dialog that appears, select **TriggerPipeline**
5. Click **OK**
6. Right-click the button and select **Edit Text**
7. Change the text to something like "Trigger Pipeline" or "Run A_Lai_Accounts"

### Step 5: Test the Button

1. Click the button you just created
2. You should see a message box showing:
   - "Triggering pipeline..." (briefly)
   - Then either:
     - **Success**: "Pipeline triggered successfully!" with the Run ID
     - **Error**: An error message if something went wrong

## What Each User Needs

### Required (Already Configured):
✅ **Azure Function URL** - Already embedded in the VBA code
✅ **Function Key** - Already embedded in the VBA code
✅ **Pipeline Name** - Set to "A_Lai_Accounts" by default

### User Only Needs:
- Excel with macros enabled
- The VBA code file
- Network access to Azure

## Changing the Pipeline Name

If a user wants to trigger a different pipeline:

1. Press **Alt + F11** to open VBA Editor
2. Find the line near the top that says:
   ```vb
   Const PIPELINE_NAME As String = "A_Lai_Accounts"
   ```
3. Change `"A_Lai_Accounts"` to the desired pipeline name
4. Save and close the VBA Editor

## Troubleshooting

### "Macros have been disabled"
- Go to **File** → **Options** → **Trust Center** → **Trust Center Settings** → **Macro Settings**
- Enable macros and restart Excel

### "Compile error" or "Can't find project or library"
- The VBA code should work on all modern Excel versions
- Try closing and reopening Excel
- Make sure you copied all the code correctly

### "Error triggering pipeline: The remote server returned an error"
- Check internet connection
- Verify the user's network allows access to Azure (not blocked by firewall)
- Contact IT if corporate firewall is blocking Azure connections

### "Failed to trigger pipeline! Status Code: 401"
- The function key may have been rotated
- Contact the Azure administrator to get the updated VBA code

### "Failed to trigger pipeline! Status Code: 502"
- The pipeline name might be incorrect
- Verify the pipeline exists in Synapse workspace "autolineanalytics"

### Button doesn't appear or can't be clicked
- Make sure the worksheet is not protected
- Ensure macros are enabled
- Try recreating the button

## Security Notes

### For Users:
- The VBA code contains a function key that allows triggering pipelines
- Do not share the VBA code outside your organization
- The code can only trigger pipelines, it cannot read data or modify anything

### For Administrators:
- The function key is embedded in the VBA code
- If the key needs to be rotated, you'll need to update all users' VBA code
- Consider using Azure AD authentication for better security in production
- Monitor pipeline runs in Synapse Studio

## Distribution to Multiple Users

### Option 1: Excel Template
1. Create an Excel file with the VBA code and button already set up
2. Save it as an Excel Macro-Enabled Template (.xltm)
3. Distribute the template file to users
4. Users open the template and save their own copy

### Option 2: Excel Add-in
1. Save the workbook as an Excel Add-in (.xlam)
2. Users install the add-in (File → Options → Add-ins → Browse)
3. The macro becomes available in all their Excel workbooks

### Option 3: Individual Setup
1. Send users the `TriggerPipeline.bas` file
2. Send them this setup guide
3. Users import the code into their own workbooks

## Advanced: Adding Pipeline Parameters

If your pipeline requires parameters, users can modify the VBA code:

1. Press **Alt + F11** to open VBA Editor
2. Find the `GetPipelineParameters()` function
3. Uncomment and modify the example code to read from Excel cells
4. Example:
   ```vb
   ' Read from named cells
   Dim inputPath As String
   inputPath = Range("InputPath").Value
   
   GetPipelineParameters = "{"
   GetPipelineParameters = GetPipelineParameters & """inputPath"": """ & inputPath & """"
   GetPipelineParameters = GetPipelineParameters & "}"
   ```

## Support

For issues or questions:
- Check the troubleshooting section above
- Contact your Azure administrator
- Review the pipeline runs in Synapse Studio to see detailed error messages

## Quick Reference

**Open VBA Editor:** Alt + F11
**Run Macro:** Alt + F8, select TriggerPipeline, click Run
**Assign Macro to Button:** Developer tab → Insert → Button → Assign Macro

---

**Current Configuration:**
- Function App: pipelinetrigger-bpbzera6dufpahfq.southafricanorth-01.azurewebsites.net
- Default Pipeline: A_Lai_Accounts
- Synapse Workspace: autolineanalytics
