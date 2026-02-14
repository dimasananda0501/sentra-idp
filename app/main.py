"""
Sentra-IDP Streamlit Application
=================================

Main entry point for the Streamlit web interface.
"""

import streamlit as st
from pathlib import Path
import time
import json
from PIL import Image
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import (
    PAGE_TITLE,
    PAGE_ICON,
    LAYOUT,
    USE_MOCK_MODELS,
    MAX_FILE_SIZE_MB,
    SUPPORTED_IMAGE_FORMATS,
    SUPPORTED_VIDEO_FORMATS,
    SUPPORTED_DOCUMENT_FORMATS,
)
from src.ingestion import load_image, load_pdf, get_best_frame
from src.engines import LayoutEngine, VQAEngine
from src.engines.ocr_engine import OCREngine
from src.engines.llm_extractor import LLMExtractor
from src.schemas.output import create_extraction_result
from app.utils_ui import (
    draw_bounding_boxes,
    create_entity_badges,
    format_qa_results,
    create_metrics_dashboard,
)


# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT,
    initial_sidebar_state="expanded"
)


# ============================================================================
# CUSTOM CSS
# ============================================================================

st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
        border: none;
        padding: 0.75rem;
        border-radius: 10px;
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    .info-box {
        padding: 1rem;
        background-color: #f0f2f6;
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
    
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border-radius: 10px;
        border-left: 4px solid #28a745;
    }
    
    .warning-box {
        padding: 1rem;
        background-color: #fff3cd;
        border-radius: 10px;
        border-left: 4px solid #ffc107;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

if 'processed_results' not in st.session_state:
    st.session_state.processed_results = None

if 'processed_image' not in st.session_state:
    st.session_state.processed_image = None

# Flexible Mode session state
if 'extraction_mode' not in st.session_state:
    st.session_state.extraction_mode = "Flexible (AI-Powered)"

if 'raw_ocr_text' not in st.session_state:
    st.session_state.raw_ocr_text = None

if 'cleaned_text' not in st.session_state:
    st.session_state.cleaned_text = None

if 'extracted_fields' not in st.session_state:
    st.session_state.extracted_fields = None

# Track current file to detect changes
if 'current_filename' not in st.session_state:
    st.session_state.current_filename = None


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

@st.cache_resource
def load_engines(mock_mode: bool):
    """Load AI engines with caching."""
    layout_engine = LayoutEngine(mock_mode=mock_mode)
    vqa_engine = VQAEngine(mock_mode=mock_mode)
    return layout_engine, vqa_engine


def process_document(
    file,
    layout_engine: LayoutEngine,
    vqa_engine: VQAEngine,
    custom_questions: list = None
) -> tuple:
    """
    Process uploaded file and extract information.
    
    Returns:
        (ExtractionResult, PIL.Image)
    """
    start_time = time.time()
    
    # Determine file type
    file_extension = Path(file.name).suffix.lower()
    
    # Load appropriate image
    with st.spinner("Loading file..."):
        if file_extension in SUPPORTED_IMAGE_FORMATS:
            image = load_image(file)
            
        elif file_extension in SUPPORTED_DOCUMENT_FORMATS:
            image = load_pdf(file, first_page_only=True)
            
        elif file_extension in SUPPORTED_VIDEO_FORMATS:
            # Save temp file for video processing
            temp_path = Path("/tmp") / file.name
            with open(temp_path, "wb") as f:
                f.write(file.read())
            
            image, metadata = get_best_frame(temp_path, return_metadata=True)
            st.info(f"📹 Extracted best frame (#{metadata['frame_number']}) "
                   f"with blur score: {metadata['blur_score']:.2f}")
            
            # Clean up
            temp_path.unlink()
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
    
    # Process with Layout Engine
    with st.spinner("Analyzing document layout..."):
        layout_results = layout_engine.process(image)
    
    # Process with VQA Engine
    with st.spinner("Performing visual question answering..."):
        vqa_results = vqa_engine.process(image, questions=custom_questions)
    
    # Combine results
    processing_time = time.time() - start_time
    
    # Calculate overall confidence
    layout_confidences = [
        block.get("confidence", 1.0) 
        for block in layout_results.get("text_blocks", [])
    ]
    vqa_confidences = [
        qa.get("confidence", 1.0)
        for qa in vqa_results.get("qa_results", [])
    ]
    
    all_confidences = layout_confidences + vqa_confidences
    avg_confidence = sum(all_confidences) / len(all_confidences) if all_confidences else 0.5
    
    # Create extraction result
    result = create_extraction_result(
        filename=file.name,
        entities=vqa_results.get("entities", []),
        text_blocks=layout_results.get("text_blocks", []),
        qa_results=vqa_results.get("qa_results", []),
        confidence_score=avg_confidence,
        processing_time=processing_time
    )
    
    return result, image


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application function."""
    
    # Header
    st.markdown('<h1 class="main-header">📄 Sentra-IDP</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Intelligent Document Processing with Hybrid AI</p>',
        unsafe_allow_html=True
    )
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Production Mode Only
        use_mock = False  # Always use production models
        
        st.divider()
        
        # Extraction Mode
        st.subheader("🎯 Extraction Mode")
        extraction_mode = st.radio(
            "Select Mode",
            ["Flexible (AI-Powered)", "Static (Template)"],
            index=0,
            help="Flexible: Extract any fields using AI | Static: Pre-defined templates (KTP, SIM, etc.)"
        )
        st.session_state.extraction_mode = extraction_mode
        
        if extraction_mode == "Static (Template)":
            st.warning("⚠️ Static mode is under development. Please use Flexible mode.")
        
        st.divider()
        
        # API Configuration (for Flexible Mode)
        if extraction_mode == "Flexible (AI-Powered)":
            st.subheader("🔑 API Configuration")
            deepseek_api_key = st.text_input(
                "DeepSeek API Key",
                type="password",
                help="Enter your DeepSeek API key for AI-powered extraction. Get one at: https://platform.deepseek.com"
            )
            
            if not deepseek_api_key:
                st.warning("⚠️ Please enter your DeepSeek API key to use Flexible Mode")
            else:
                st.success("✅ API key configured")
        else:
            deepseek_api_key = None
        
        st.divider()
        
        # Custom questions
        st.subheader("Custom Questions")
        enable_custom_qa = st.checkbox("Ask Custom Questions", value=False)
        
        custom_questions = None
        if enable_custom_qa:
            questions_text = st.text_area(
                "Enter questions (one per line):",
                height=150,
                placeholder="What is the invoice number?\nWhat is the total amount?\nWho is the customer?"
            )
            
            if questions_text:
                custom_questions = [q.strip() for q in questions_text.split('\n') if q.strip()]
                st.success(f"✅ {len(custom_questions)} questions configured")
        
        st.divider()
        
        # Info
        st.subheader("ℹ️ About")
        st.info(
            f"""
            **Mode:** {'Mock' if use_mock else 'Production'}
            
            **Supported Formats:**
            - Images: JPG, PNG, BMP
            - Documents: PDF
            - Videos: MP4, AVI, MOV
            
            **Max File Size:** {MAX_FILE_SIZE_MB} MB
            """
        )
        
        # Instructions
        with st.expander("📖 How to Use"):
            st.markdown("""
            1. **Upload** your document/image/video
            2. **Wait** for processing to complete
            3. **Review** the extracted information
            4. **Download** results as JSON
            
            **Tips:**
            - Use mock mode for instant testing
            - Switch to production mode for real AI
            - Add custom questions for specific needs
            """)
    
    # Load engines
    layout_engine, vqa_engine = load_engines(mock_mode=use_mock)
    
    # File upload
    st.subheader("📤 Upload Document")
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["jpg", "jpeg", "png", "pdf", "mp4", "avi", "mov"],
        help=f"Maximum file size: {MAX_FILE_SIZE_MB} MB"
    )
    
    if uploaded_file is not None:
        # Check if this is a new file (different from previously uploaded)
        if st.session_state.current_filename != uploaded_file.name:
            # Clear all cached results when new file is uploaded
            st.session_state.raw_ocr_text = None
            st.session_state.cleaned_text = None
            st.session_state.extracted_fields = None
            st.session_state.processed_results = None
            st.session_state.processed_image = None
            st.session_state.current_filename = uploaded_file.name
            st.info(f"🔄 New file detected: {uploaded_file.name} - Previous cache cleared")
        
        # Check file size
        file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
        
        if file_size_mb > MAX_FILE_SIZE_MB:
            st.error(f"❌ File size ({file_size_mb:.1f} MB) exceeds limit ({MAX_FILE_SIZE_MB} MB)")
            return
        
        st.success(f"✅ File uploaded: {uploaded_file.name} ({file_size_mb:.2f} MB)")
        
        # ====================================================================
        # FLEXIBLE MODE PROCESSING
        # ====================================================================
        
        if st.session_state.extraction_mode == "Flexible (AI-Powered)":
            st.divider()
            st.header("🤖 Flexible AI Extraction")
            
            # Step 1: OCR Extraction
            st.subheader("Step 1: Extract Text")
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.info("📄 Extract all text from the document using OCR")
            with col2:
                if st.button("🔍 Extract Text", type="primary"):
                    with st.spinner("Extracting text..."):
                        try:
                            # Load image
                            file_extension = Path(uploaded_file.name).suffix.lower()
                            print(f"Processing file: {uploaded_file.name}, extension: {file_extension}")
                            
                            if file_extension in ['.jpg', '.jpeg', '.png', '.bmp']:
                                print("Loading as image...")
                                image = load_image(uploaded_file)
                            elif file_extension == '.pdf':
                                print("Loading as PDF...")
                                try:
                                    # Read PDF as bytes
                                    pdf_bytes = uploaded_file.read()
                                    print(f"PDF bytes read: {len(pdf_bytes)} bytes")
                                    image = load_pdf(pdf_bytes, first_page_only=True)
                                    print("PDF converted to image successfully")
                                except Exception as pdf_error:
                                    if "poppler" in str(pdf_error).lower():
                                        st.error("❌ PDF support requires Poppler")
                                        st.warning("""
                                        **Poppler belum terinstall!**
                                        
                                        Untuk menggunakan PDF, install Poppler:
                                        1. Download: https://github.com/oschwartz10612/poppler-windows/releases/
                                        2. Extract ke folder (misal: C:\\poppler)
                                        3. Tambahkan ke PATH: C:\\poppler\\Library\\bin
                                        
                                        **Alternatif:** Convert PDF ke image (JPG/PNG) dulu, lalu upload.
                                        """)
                                        st.stop()
                                    else:
                                        raise pdf_error
                            else:
                                st.error(f"Unsupported file type: {file_extension}")
                                st.info("Supported formats: JPG, PNG, BMP, PDF")
                                st.stop()
                            
                            print("Initializing OCR engine...")
                            # Initialize OCR engine
                            ocr_engine = OCREngine(mock_mode=use_mock)
                            
                            print("Running OCR...")
                            # Extract text
                            ocr_result = ocr_engine.process(image)
                            st.session_state.raw_ocr_text = ocr_result['raw_text']
                            st.session_state.processed_image = image
                            
                            st.success(f"✅ Extracted {ocr_result['total_words']} words!")
                            
                        except Exception as e:
                            import traceback
                            error_details = traceback.format_exc()
                            print(f"Error details:\n{error_details}")
                            st.error(f"❌ Error extracting text: {str(e)}")
                            with st.expander("🔍 Error Details (for debugging)"):
                                st.code(error_details)
            
            # Display raw OCR text
            if st.session_state.raw_ocr_text:
                with st.expander("📝 Raw OCR Text", expanded=True):
                    st.text_area(
                        "Extracted Text",
                        value=st.session_state.raw_ocr_text,
                        height=200,
                        disabled=True
                    )
                
                # Step 2: Clean Text with AI
                st.divider()
                st.subheader("Step 2: Beautify with AI")
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.info("✨ Clean and structure the text using DeepSeek AI")
                with col2:
                    if st.button("✨ Beautify Text", type="primary"):
                        with st.spinner("Cleaning text with AI..."):
                            try:
                                llm_extractor = LLMExtractor(api_key=deepseek_api_key)
                                cleaned = llm_extractor.clean_text(st.session_state.raw_ocr_text)
                                st.session_state.cleaned_text = cleaned
                                st.success("✅ Text cleaned successfully!")
                            except Exception as e:
                                st.error(f"❌ Error cleaning text: {e}")
                
                # Display cleaned text
                if st.session_state.cleaned_text:
                    with st.expander("✨ Cleaned Text", expanded=True):
                        st.text_area(
                            "Cleaned & Structured Text",
                            value=st.session_state.cleaned_text,
                            height=200,
                            disabled=True
                        )
                    
                    # Step 3: Extract Fields
                    st.divider()
                    st.subheader("Step 3: Extract Custom Fields")
                    
                    st.info("📊 Define which fields you want to extract from the document")
                    
                    # Column input
                    columns_input = st.text_area(
                        "Enter column names (one per line or comma-separated)",
                        placeholder="NIK\nNama Lengkap\nAlamat\nTanggal Lahir",
                        height=150
                    )
                    
                    if columns_input:
                        # Parse columns
                        if ',' in columns_input:
                            columns = [c.strip() for c in columns_input.split(',') if c.strip()]
                        else:
                            columns = [c.strip() for c in columns_input.split('\n') if c.strip()]
                        
                        st.success(f"✅ {len(columns)} columns defined")
                        
                        # Extract button
                        if st.button("📊 Extract Fields", type="primary"):
                            with st.spinner(f"Extracting {len(columns)} fields with AI..."):
                                try:
                                    llm_extractor = LLMExtractor(api_key=deepseek_api_key)
                                    extracted = llm_extractor.extract_fields(
                                        st.session_state.cleaned_text,
                                        columns
                                    )
                                    st.session_state.extracted_fields = extracted
                                    st.success("✅ Fields extracted successfully!")
                                except Exception as e:
                                    st.error(f"❌ Error extracting fields: {e}")
                    
                    # Display extracted fields
                    if st.session_state.extracted_fields:
                        st.divider()
                        st.subheader("📊 Extracted Fields")
                        
                        # Create a nice table view
                        import pandas as pd
                        
                        data = []
                        for col, field_data in st.session_state.extracted_fields.items():
                            data.append({
                                "Column": col,
                                "Value": field_data['value'] if field_data['value'] else "NULL",
                                "Confidence": f"{field_data['confidence']:.0%}"
                            })
                        
                        df = pd.DataFrame(data)
                        
                        # Color code by confidence
                        def highlight_confidence(row):
                            conf = float(row['Confidence'].strip('%')) / 100
                            if conf >= 0.8:
                                return ['background-color: #d4edda'] * len(row)
                            elif conf >= 0.5:
                                return ['background-color: #fff3cd'] * len(row)
                            else:
                                return ['background-color: #f8d7da'] * len(row)
                        
                        styled_df = df.style.apply(highlight_confidence, axis=1)
                        st.dataframe(styled_df, use_container_width=True)
                        
                        # JSON output
                        with st.expander("💾 JSON Output"):
                            st.json(st.session_state.extracted_fields)
                        
                        # Download button
                        json_str = json.dumps(st.session_state.extracted_fields, indent=2, ensure_ascii=False)
                        st.download_button(
                            label="📥 Download JSON",
                            data=json_str,
                            file_name=f"extracted_fields_{uploaded_file.name}.json",
                            mime="application/json"
                        )
        
        # ====================================================================
        # STANDARD MODE PROCESSING (Original functionality)
        # ====================================================================
        
        else:
            # Process button
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col2:
                if st.button("🚀 Process Document", type="primary"):
                    try:
                        # Process
                        result, image = process_document(
                            uploaded_file,
                            layout_engine,
                            vqa_engine,
                            custom_questions=custom_questions
                        )
                        
                        # Store in session state
                        st.session_state.processed_results = result
                        st.session_state.processed_image = image
                        
                        st.success("✅ Processing complete!")
                        
                    except Exception as e:
                        st.error(f"❌ Error processing file: {str(e)}")
                        st.exception(e)
    
    # Display results
    if st.session_state.processed_results is not None:
        st.divider()
        st.header("📊 Extraction Results")
        
        result = st.session_state.processed_results
        image = st.session_state.processed_image
        
        # Metrics dashboard
        st.markdown(create_metrics_dashboard(result.model_dump()), unsafe_allow_html=True)
        
        # Tabs for different views
        tab1, tab2, tab3, tab4 = st.tabs([
            "🖼️ Visualization",
            "📝 Entities",
            "❓ Q&A Results",
            "💾 JSON Output"
        ])
        
        with tab1:
            st.subheader("Document with Annotations")
            
            # Get text blocks for visualization
            text_blocks = result.extracted_data.get("text_blocks", [])
            
            if text_blocks:
                # Draw bounding boxes
                annotated_image = draw_bounding_boxes(
                    image,
                    text_blocks,
                    color=(0, 255, 0),
                    thickness=2,
                    show_labels=True
                )
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.image(image, caption="Original", width="stretch")
                
                with col2:
                    st.image(annotated_image, caption="With Annotations", width="stretch")
            else:
                st.image(image, caption="Processed Image", width="stretch")
                st.info("No bounding boxes to display")
        
        with tab2:
            st.subheader("Extracted Entities")
            
            entities = result.extracted_data.get("entities", [])
            
            if entities:
                st.markdown(create_entity_badges(entities), unsafe_allow_html=True)
                
                # Detailed table
                st.markdown("#### Detailed Entity Information")
                for i, entity in enumerate(entities, 1):
                    with st.expander(f"{i}. {entity['entity_type']}: {entity['text']}"):
                        st.json(entity)
            else:
                st.info("No entities extracted")
        
        with tab3:
            st.subheader("Visual Question Answering")
            
            qa_results = result.extracted_data.get("qa_results", [])
            
            if qa_results:
                st.markdown(format_qa_results(qa_results), unsafe_allow_html=True)
            else:
                st.info("No Q&A results available")
        
        with tab4:
            st.subheader("Complete JSON Output")
            
            # Display JSON
            json_str = result.to_json()
            st.json(json.loads(json_str))
            
            # Download button
            st.download_button(
                label="📥 Download JSON",
                data=json_str,
                file_name=f"sentra_idp_{result.filename}.json",
                mime="application/json"
            )
            
            # Display summary
            st.markdown("#### Summary")
            st.code(result.summary())


# ============================================================================
# RUN APPLICATION
# ============================================================================

if __name__ == "__main__":
    main()
