import yaml
from pathlib import Path
from src.flow import FormFillingFlow


def load_schema(schema_path: str) -> dict:
    """
    Load a form schema from a YAML file.
    
    YAML files are easy to read and edit!
    """
    with open(schema_path, 'r') as f:
        return yaml.safe_load(f)


def main():
    """
    Main function - runs the form filling workflow.
    """
    
    # Source document (the document to extract info from)
    source_document = "documents/user-identity.pdf"
    
    # Blank form (the PDF form to fill)
    blank_form = "documents/fw9.pdf"
    
    # Schema (defines what fields to extract)  
    schema_path = "schemas/w9.yaml"
    
    # Output (where to save the filled form)
    output_path = "output/fw9_completed.pdf"
    
    
    if not Path(source_document).exists():
        print(f"❌ Source document not found: {source_document}")
        print("   Please add your identity document to the 'documents' folder.")
        return
    
    if not Path(blank_form).exists():
        print(f"❌ Blank form not found: {blank_form}")
        print("   Please add the blank W-9 form to the 'documents' folder.")
        return
    

    print(f"\n📋 Loading schema: {schema_path}")
    schema = load_schema(schema_path)
    print(f"   Form: {schema.get('form_name', 'Unknown')}")
    
    flow = FormFillingFlow()
    
    # Set the state with our file paths
    flow.state.document_file = source_document
    flow.state.blank_form_path = blank_form
    flow.state.form_schema = schema
    flow.state.output_path = output_path
    
    
    print("\n" + "=" * 60)
    result = flow.kickoff()
    print("=" * 60)
    
    if result.get("success"):
        print(f"\n✅ SUCCESS! Your filled form is at: {result.get('output_path')}")
    else:
        print(f"\n❌ Something went wrong. Status: {result.get('status')}")


if __name__ == "__main__":
    main()
