"""
=============================================================================
STREAMLIT WEB UI - FORM AUTOMATION AGENT
=============================================================================
This file creates a beautiful web interface for the form filling system.

WHAT IS STREAMLIT?
- Streamlit is a Python library for building web apps
- Write Python, get a web app! No HTML/CSS/JS needed
- Perfect for ML/AI demos and dashboards

HOW TO RUN:
    streamlit run app.py

FEATURES:
- Select form type from dropdown
- Upload source document (PDF)
- Upload blank form (PDF) 
- Click "Run Agent" to process
- View and download the filled form
=============================================================================
"""

import os
import yaml
import tempfile
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
# Set up the page title, icon, and layout

st.set_page_config(
    page_title="Form Automation Agent",
    page_icon="📄",
    layout="wide"
)


# =============================================================================
# CUSTOM STYLING
# =============================================================================
# Add some custom CSS to make it look nice

st.markdown("""
<style>
    /* Main header styling */
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    
    /* Subtitle styling */
    .subtitle {
        color: #888;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    
    /* Success message box */
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.5rem;
        color: #155724;
    }
    
    /* Info box */
    .info-box {
        padding: 1rem;
        background-color: #e7f3ff;
        border: 1px solid #b8daff;
        border-radius: 0.5rem;
        color: #004085;
    }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def load_schemas() -> dict:
    """
    Load all available form schemas from the schemas/ folder.
    Returns a dict mapping form names to their schema data.
    """
    schemas = {}
    schema_dir = Path("schemas")
    
    if schema_dir.exists():
        for schema_file in schema_dir.glob("*.yaml"):
            with open(schema_file, 'r') as f:
                schema_data = yaml.safe_load(f)
                form_name = schema_data.get("form_name", schema_file.stem)
                schemas[form_name] = schema_data
    
    return schemas


def save_uploaded_file(uploaded_file, destination: str) -> str:
    """
    Save an uploaded file to a temporary location.
    Returns the path to the saved file.
    """
    # Create documents folder if it doesn't exist
    Path("documents").mkdir(exist_ok=True)
    
    file_path = f"documents/{uploaded_file.name}"
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return file_path


# =============================================================================
# MAIN UI
# =============================================================================

def main():
    """Main function that creates the Streamlit UI."""
    
    # -------------------------------------------------------------------------
    # HEADER
    # -------------------------------------------------------------------------
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown('<p class="main-header">📄 Form Automation Agent</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="subtitle">Powered by <strong>Datalab</strong> and <strong>CrewAI</strong></p>', 
            unsafe_allow_html=True
        )
    
    # -------------------------------------------------------------------------
    # SIDEBAR - File Uploads and Settings
    # -------------------------------------------------------------------------
    with st.sidebar:
        st.header("⚙️ Form Schema")
        
        # Load available schemas
        schemas = load_schemas()
        schema_names = list(schemas.keys())
        
        if schema_names:
            # Dropdown to select form type
            selected_schema = st.selectbox(
                "Select Form Type",
                options=schema_names,
                help="Choose the type of form you want to fill"
            )
            
            # Show schema details
            with st.expander("📋 Schema Details"):
                if selected_schema:
                    schema_data = schemas[selected_schema]
                    st.write(f"**Description:** {schema_data.get('form_description', 'N/A')}")
                    
                    # Show fields
                    fields = schema_data.get('fields', [])
                    if fields:
                        st.write("**Fields:**")
                        for field in fields:
                            required = "✅" if field.get('required') else "⬜"
                            st.write(f"- {required} {field.get('name')}: {field.get('description', '')[:50]}...")
        else:
            st.warning("No schemas found in schemas/ folder")
            selected_schema = None
        
        # Custom schema upload
        st.markdown("---")
        custom_schema = st.file_uploader(
            "Or upload custom schema (YAML)",
            type=["yaml", "yml"],
            help="Upload your own form schema"
        )
        
        st.markdown("---")
        st.header("📁 Documents")
        
        # Source document upload
        source_doc = st.file_uploader(
            "Source document (PDF)",
            type=["pdf"],
            help="Upload the document to extract information from"
        )
        
        # Blank form upload
        blank_form = st.file_uploader(
            "Blank form (PDF)",
            type=["pdf"],
            help="Upload the blank form to fill"
        )
    
    # -------------------------------------------------------------------------
    # MAIN CONTENT AREA
    # -------------------------------------------------------------------------
    
    # Check if API keys are configured
    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
    datalab_key = os.environ.get("DATALAB_API_KEY", "")
    
    if not openrouter_key or openrouter_key == "sk-or-v1-your-key-here":
        st.warning("⚠️ Please configure your OPENROUTER_API_KEY in the .env file")
    
    if not datalab_key or datalab_key == "your-datalab-key-here":
        st.warning("⚠️ Please configure your DATALAB_API_KEY in the .env file")
    
    # Instructions
    if selected_schema:
        st.info(f"""
        📋 Ready to fill **{selected_schema}**. 
        Upload your source document and blank form in sidebar, then click **Run Agent** to start.
        """)
    
    # -------------------------------------------------------------------------
    # RUN BUTTON
    # -------------------------------------------------------------------------
    
    if st.button("🚀 Run Agent", type="primary", disabled=(source_doc is None or blank_form is None)):
        if source_doc and blank_form:
            with st.spinner("🤖 Processing... This may take a minute..."):
                try:
                    # Save uploaded files
                    source_path = save_uploaded_file(source_doc, "documents")
                    form_path = save_uploaded_file(blank_form, "documents")
                    
                    # Create output path
                    output_path = f"output/{Path(blank_form.name).stem}_filled.pdf"
                    Path("output").mkdir(exist_ok=True)
                    
                    # Get schema data
                    schema_data = schemas.get(selected_schema, {})
                    
                    # Import and run the flow
                    from src.flow import FormFillingFlow
                    
                    flow = FormFillingFlow()
                    flow.state.document_file = source_path
                    flow.state.blank_form_path = form_path
                    flow.state.form_schema = schema_data
                    flow.state.output_path = output_path
                    
                    # Run the flow
                    result = flow.kickoff()
                    
                    if result.get("success"):
                        st.success("✅ Form filled successfully!")
                        
                        # Show download button
                        if Path(output_path).exists():
                            with open(output_path, "rb") as f:
                                st.download_button(
                                    label="📥 Download Filled Form",
                                    data=f,
                                    file_name=Path(output_path).name,
                                    mime="application/pdf"
                                )
                    else:
                        st.error(f"❌ Error: {result.get('status')}")
                
                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
                    st.exception(e)
    
    # -------------------------------------------------------------------------
    # FOOTER
    # -------------------------------------------------------------------------
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #888; font-size: 0.8rem;">
        Built with ❤️ using CrewAI, Datalab, and Streamlit
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
