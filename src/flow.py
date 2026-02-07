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
        """
        Step 1: Initialize the workflow.
        This is the entry point - sets up the state.
        """
        print("🚀 Starting Form Filling Flow...")
        print(f"   Document: {self.state.document_file}")
        print(f"   Form: {self.state.blank_form_path}")
        self.state.status = "initialized"
    
    @listen(initialize)
    def extract_document_data(self, prev):
        """
        Step 2: Extract text from the source document.
        
        WHAT HAPPENS:
        1. Create the scanner agent and task
        2. Run the crew (just one agent here)
        3. Store extracted text in state
        """
        print("📄 Extracting document data...")
        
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
        print("✅ Document data extracted!")
    
    @listen(extract_document_data)
    def transform_to_form_data(self, prev):
        """
        Step 3: Transform raw text to structured form data.
        
        WHAT HAPPENS:
        1. Get form name and field instructions from schema
        2. Create transformer agent with this context
        3. Run the task to get structured JSON data
        """
        print("🔄 Transforming data to form format...")
        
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
        
        # Store structured data
        self.state.tax_data = result.pydantic if hasattr(result, 'pydantic') else {"raw": str(result)}
        self.state.status = "tax_ready"
        print("✅ Data transformed!")
    
    @listen(transform_to_form_data)
    def fill_form(self, prev):
        """
        Step 4: Fill the PDF form with structured data.
        
        WHAT HAPPENS:
        1. Create filler agent with FormFillTool
        2. Pass the structured data and form path
        3. Agent uses Datalab to fill the form
        """
        print("📝 Filling the form...")
        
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
        print(f"✅ Form filled! Saved to: {self.state.output_path}")
    
    @listen(fill_form)
    def finalize(self, prev):
        """
        Step 5: Finalize and return the result.
        """
        print("🎉 Flow completed successfully!")
        return {
            "success": True,
            "status": self.state.status,
            "output_path": self.state.out
        }
