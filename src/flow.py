"""
=============================================================================
CREWAI FLOW - ORCHESTRATING THE AGENTS
=============================================================================
This file creates the workflow that connects all three agents together.

WHAT IS A FLOW?
- A Flow is a way to orchestrate multiple agents in a sequence
- Each step "listens" to the previous step and runs when it completes
- State is passed between steps automatically

THE WORKFLOW:
1. Initialize - Set up the initial state
2. Extract Document Data - Scanner agent extracts text from document
3. Transform to Form Data - Transformer agent structures the data
4. Fill Form - Filler agent fills the PDF form
5. Finalize - Return the result

HOW @listen WORKS:
- @listen(previous_function) means "run this after previous_function completes"
- This creates a chain: initialize -> extract -> transform -> fill -> finalize
=============================================================================
"""

from typing import Optional
from pydantic import BaseModel
from crewai.flow.flow import Flow, start, listen
from crewai import Crew

from src.agents import (
    create_scanner_agent, create_scanner_task,
    create_transformer_agent, create_transformer_task,
    create_filler_agent, create_filler_task
)


class FormFillingFlowState(BaseModel):
    """
    State object that travels through the flow.
    
    WHY USE STATE?
    - Stores data between steps
    - Each step can read from and write to state
    - Makes it easy to track progress
    """
    # Inputs
    document_file: str = ""
    blank_form_path: str = ""
    form_schema: dict = {}
    output_path: str = ""
    
    # Intermediate data
    doc_data: str = ""  # Extracted text from document
    tax_data: dict = {}  # Structured form data
    
    # Status tracking
    status: str = "initialized"
    out: str = ""


class FormFillingFlow(Flow[FormFillingFlowState]):
    """
    The main workflow that orchestrates all three agents.
    
    FLOW STEPS:
    1. initialize() - @start decorator means this runs first
    2. extract_document_data() - Runs after initialize
    3. transform_to_form_data() - Runs after extract
    4. fill_form() - Runs after transform
    5. finalize() - Runs after fill, returns final result
    """
    
    @start()
    def initialize(self):

        print("Starting Form Filling Flow...")
        print(f"   Document: {self.state.document_file}")
        print(f"   Form: {self.state.blank_form_path}")
        self.state.status = "initialized"
    
    @listen(initialize)
    def extract_document_data(self, prev):
        print("Extracting document data...")
        
        # Create agent and task
        scanner_agent = create_scanner_agent()
        scan_task = create_scanner_task(
            scanner_agent, 
            document_path=self.state.document_file
        )
        
        # Create a crew with just this agent/task
        crew = Crew(agents=[scanner_agent], tasks=[scan_task])
        
        # Run the crew and get result
        result = crew.kickoff()
        
        # Store in state for next step
        self.state.doc_data = str(result)
        self.state.status = "data_extracted"
        print("Document data extracted!")
    
    @listen(extract_document_data)
    def transform_to_form_data(self, prev):
        print("Transforming data to form format...")
        
        # Get schema info
        form_name = self.state.form_schema.get("form_name", "Tax Form")
        field_instructions = self.state.form_schema.get("fields", "")
        
        # Create agent and task
        transformer_agent = create_transformer_agent(form_name, str(field_instructions))
        transform_task = create_transformer_task(
            transformer_agent,
            extracted_text=self.state.doc_data,
            form_name=form_name,
            field_instructions=str(field_instructions)
        )
        
        # Run the crew
        crew = Crew(agents=[transformer_agent], tasks=[transform_task])
        result = crew.kickoff()
        
        # Parse the result - try to extract JSON from the LLM output
        result_str = str(result)
        
        # Try to parse JSON from result
        import json
        import re
        
        parsed_data = None
        
        # Method 1: Look for JSON in markdown code block
        code_block_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', result_str, re.DOTALL)
        if code_block_match:
            try:
                parsed_data = json.loads(code_block_match.group(1))
            except json.JSONDecodeError:
                pass
        
        # Method 2: Find the largest JSON object (likely the complete one)
        if not parsed_data:
            # Find all potential JSON starts
            json_start = result_str.find('{')
            if json_start != -1:
                # Find matching closing brace
                depth = 0
                json_end = json_start
                for i, char in enumerate(result_str[json_start:], json_start):
                    if char == '{':
                        depth += 1
                    elif char == '}':
                        depth -= 1
                        if depth == 0:
                            json_end = i + 1
                            break
                
                try:
                    json_str = result_str[json_start:json_end]
                    parsed_data = json.loads(json_str)
                except json.JSONDecodeError:
                    pass
        
        if parsed_data:
            self.state.tax_data = parsed_data
        else:
            self.state.tax_data = {"raw": result_str}
        self.state.status = "tax_ready"
        print("Data transformed!")
    
    @listen(transform_to_form_data)
    def fill_form(self, prev):
        print("Filling the form...")
        
        form_name = self.state.form_schema.get("form_name", "Tax Form")
        
        # Create agent and task
        filler_agent = create_filler_agent(form_name)
        fill_task = create_filler_task(
            filler_agent,
            form_path=self.state.blank_form_path,
            form_data=self.state.tax_data,
            output_path=self.state.output_path
        )
        
        # Run the crew
        crew = Crew(agents=[filler_agent], tasks=[fill_task])
        crew.kickoff()
        
        # Update state
        self.state.out = self.state.output_path
        self.state.status = "done"
        print(f"Form filled! Saved to: {self.state.output_path}")
    
    @listen(fill_form)
    def finalize(self, prev):
        print("Flow completed successfully!")
        return {
            "success": True,
            "status": self.state.status,
            "output_path": self.state.out
        }
