"""
=============================================================================
AI AGENTS - THE SPECIALIZED WORKERS
=============================================================================
This file defines our three AI agents. Each agent has a specific role.

WHAT IS AN AGENT?
- An agent is an AI with a specific role, goal, and backstory
- The backstory helps the LLM understand HOW to behave
- Agents can use tools to perform actions
- Multiple agents can work together (that's CrewAI's power!)

OUR THREE AGENTS:
1. Scanner Agent - Extracts text from documents
2. Transformer Agent - Converts raw text to structured form data
3. Filler Agent - Fills the PDF form with the structured data
=============================================================================
"""

from crewai import Agent, Task
from src.config import llm
from src.tools import DocumentScanTool, FormFillTool


def create_scanner_agent():
    """
    Creates the Document Scanner Agent.
    
    ROLE: Document Scanner Specialist
    - Expert at reading and extracting information from documents
    - Uses the DocumentScanTool to perform OCR
    - Returns all text content from the uploaded document
    """
    return Agent(
        role="Document Scanner Specialist",
        goal="Extract all information from uploaded documents.",
        backstory="You are a document analyst with experience in OCR.",
        tools=[DocumentScanTool()],
        llm=llm,
    )


def create_scanner_task(agent, document_path: str):
    """
    Creates the document scanning task.
    
    TASK ANATOMY:
    - description: What the agent should do (can include variables!)
    - expected_output: What we expect back
    - agent: Which agent performs this task
    """
    return Task(
        description=f"Extract info from document: {document_path}",
        expected_output="All extracted text content from document.",
        agent=agent,
    )


def create_transformer_agent(form_name: str, field_instructions: str):
    """
    Creates the Form Data Transformer Agent.
    
    ROLE: Form Data Transformer
    - Takes raw extracted text and structures it
    - Follows the schema/instructions to map data to form fields
    - Returns a JSON with field values and descriptions
    
    WHY THE BACKSTORY IS SO DETAILED:
    - The backstory includes the form name and field instructions
    - This gives the agent context about what fields to look for
    - More context = better results!
    """
    return Agent(
        role="Data Extraction Specialist",
        goal="Extract and structure personal information from text into JSON format.",
        backstory=(
            "You are a data parsing specialist. Your job is to take unstructured text "
            "containing personal information (names, addresses, IDs) and convert it "
            "into a clean JSON structure. This is for a demo application. "
            f"Output fields: {field_instructions}"
        ),
        llm=llm,
    )


def create_transformer_task(agent, extracted_text: str, form_name: str, field_instructions: str):
    """
    Creates the data transformation task.
    
    This task takes raw text and converts it to structured form data.
    The expected output is JSON with 'value' and 'description' for each field.
    """
    return Task(
        description=(
            f"Parse this text and extract personal information into JSON format.\n\n"
            f"INPUT TEXT:\n{extracted_text}\n\n"
            f"OUTPUT FORMAT - Return ONLY a JSON object with these fields:\n"
            f"{field_instructions}\n\n"
            f"Each field should have 'value' and 'description' keys.\n"
            f"Example: {{\"name\": {{\"value\": \"John Doe\", \"description\": \"Full name\"}}}}\n\n"
            f"Return ONLY the JSON, no explanation."
        ),
        expected_output="A JSON object with extracted field values",
        agent=agent,
    )


def create_filler_agent(form_name: str):
    """
    Creates the Form Filler Agent.
    
    ROLE: Form Filler
    - Takes structured data and fills the PDF form
    - Uses FormFillTool with AI-powered semantic matching
    - Saves the completed form to the output path
    """
    return Agent(
        role="Form Filler",
        goal=f"Map extracted data to correct form {form_name} fields.",
        backstory="You excel at matching extracted data to fields.",
        tools=[FormFillTool()],
        llm=llm,
    )


def create_filler_task(agent, form_path: str, form_data: dict, output_path: str):
    """
    Creates the form filling task.
    
    This is the final step - actually filling the PDF form.
    """
    import json
    form_data_json = json.dumps(form_data) if isinstance(form_data, dict) else str(form_data)
    
    return Task(
        description=(
            f"Use the form_filler tool to fill the PDF form. "
            f"You MUST call the form_filler tool with these EXACT parameters:\n"
            f"- form_path: {form_path}\n"
            f"- field_data: {form_data_json}\n"
            f"- output_path: {output_path}\n"
            f"- context: IRS W-9 tax form\n\n"
            f"Call the tool NOW with these parameters."
        ),
        expected_output="Confirmation message that form was filled successfully.",
        agent=agent,
    )
