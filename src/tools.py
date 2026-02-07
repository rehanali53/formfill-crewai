"""
=============================================================================
CUSTOM TOOLS - DATALAB INTEGRATION
=============================================================================
This file defines custom tools that our AI agents can use.

WHAT ARE TOOLS?
- Tools are functions that agents can call to perform actions
- Each tool has a name, description, and input schema
- CrewAI agents decide when and how to use these tools

WE CREATE TWO TOOLS:
1. DocumentScanTool - Extracts text from PDFs using OCR
2. FormFillTool - Fills PDF forms with data using AI matching
=============================================================================
"""

import os
from typing import Type
from pathlib import Path
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from datalab_sdk import DatalabClient, ConvertOptions, FormFillingOptions
from dotenv import load_dotenv

load_dotenv()

# Tool 1: Document Scanner
class DocumentScanInput(BaseModel):
    """
    Input schema for DocumentScanTool.
    
    WHY USE PYDANTIC?
    - Validates that the agent provides correct input
    - Generates automatic documentation for the tool
    - CrewAI uses this to tell the LLM what inputs the tool expects
    """
    file_path: str = Field(..., description="Path to identity document (PDF/image)")


class DocumentScanTool(BaseTool):
    """
    Scans documents and extracts text using Datalab's OCR.
    
    HOW IT WORKS:
    1. Agent calls this tool with a file path
    2. We send the file to Datalab's Document Conversion API
    3. Datalab uses AI to extract all text (handles handwriting, complex layouts)
    4. We return the text in markdown format
    """
    name: str = "document_scanner"
    description: str = "Scans identity document and extracts all text content."
    args_schema: Type[BaseModel] = DocumentScanInput
    
    def _run(self, file_path: str) -> str:
        """Execute the document scanning."""
        # Get API key from environment
        api_key = os.environ.get("DATALAB_API_KEY")
        
        # Initialize Datalab client
        client = DatalabClient(api_key=api_key)
        
        # Configure conversion options
        # - output_format="markdown": Returns structured text
        # - mode="accurate": Uses higher quality OCR (slower but better)
        options = ConvertOptions(
            output_format="markdown",
            mode="accurate"
        )
        
        # Send file to Datalab and get extracted text
        result = client.convert(file_path, options=options)
        
        # Return the markdown text
        return result.markdown


# Tool 2: Form Filler
class FormFillInput(BaseModel):
    """
    Input schema for FormFillTool.
    
    The form filler needs:
    - form_path: The blank PDF form to fill
    - field_data: Dictionary of field names and values
    - output_path: Where to save the filled form
    - context: Description of what the form is (helps AI match fields)
    """
    form_path: str = Field(..., description="Path to blank form PDF")
    field_data: dict = Field(..., description="Field data to fill in the form")
    output_path: str = Field(..., description="Path to save completed form")
    context: str = Field(default="", description="Context description for form field matching")


class FormFillTool(BaseTool):
    """
    Fills PDF forms with data using AI-powered field matching.
    
    THE MAGIC OF SEMANTIC MATCHING:
    - You don't need to know the exact PDF field names!
    - Datalab uses AI to match your data to the right fields
    - Example: {"full_name": "John Doe"} matches to "Name (as shown on your income tax return)"
    """
    name: str = "form_filler"
    description: str = "Fills PDF form with field data and completes form."
    args_schema: Type[BaseModel] = FormFillInput
    
    def _run(self, form_path: str, field_data: dict, output_path: str, context: str = "") -> str:
        """Execute the form filling."""
        try:
            # Get API key
            api_key = os.environ.get("DATALAB_API_KEY")
            
            if not api_key:
                return "Error: DATALAB_API_KEY not set in .env"
            
            # Initialize client
            client = DatalabClient(api_key=api_key)
            
            # Skip if no field data
            if not field_data:
                return "Error: No field data provided"
            
            # Verify file exists
            if not Path(form_path).exists():
                return f"Error: Form file not found: {form_path}"
            
            # Convert field_data to Datalab format
            # Datalab requires: {"field": {"value": "x", "description": "y"}}
            formatted_data = {}
            for key, value in field_data.items():
                if isinstance(value, dict) and "value" in value:
                    # Already in correct format
                    formatted_data[key] = value
                else:
                    # Convert simple value to Datalab format
                    formatted_data[key] = {
                        "value": str(value),
                        "description": f"Value for {key}"
                    }

            # Configure form filling options
            options = FormFillingOptions(
                field_data=formatted_data,
                confidence_threshold=0.5,
                skip_cache=True,
                context=context or "IRS W-9 tax form"
            )
            
            # Fill the form
            result = client.fill(form_path, options=options)
            
            # Create output directory if it doesn't exist
            output_dir = Path(output_path).parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Save the filled form
            result.save_output(output_path)
            
            return f"Form filled successfully! Saved to: {output_path}"
        except Exception as e:
            return f"Form fill error: {str(e)}"
