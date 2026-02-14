# Flexible Mode UI Component
# This code should be inserted into app/main.py after file upload

# ============================================================================
# FLEXIBLE MODE PROCESSING
# ============================================================================

if st.session_state.extraction_mode == "Flexible (AI-Powered)" and uploaded_file is not None:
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
                    if file_extension in ['.jpg', '.jpeg', '.png', '.bmp']:
                        image = load_image(uploaded_file)
                    elif file_extension == '.pdf':
                        image = load_pdf(uploaded_file)[0]
                    else:
                        st.error("Unsupported file type for Flexible Mode")
                        st.stop()
                    
                    # Initialize OCR engine
                    ocr_engine = OCREngine(mock_mode=use_mock)
                    
                    # Extract text
                    ocr_result = ocr_engine.process(image)
                    st.session_state.raw_ocr_text = ocr_result['raw_text']
                    st.session_state.processed_image = image
                    
                    st.success(f"✅ Extracted {ocr_result['total_words']} words!")
                    
                except Exception as e:
                    st.error(f"❌ Error extracting text: {e}")
    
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
                        llm_extractor = LLMExtractor()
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
                placeholder="NIK\\nNama Lengkap\\nAlamat\\nTanggal Lahir",
                height=150
            )
            
            if columns_input:
                # Parse columns
                if ',' in columns_input:
                    columns = [c.strip() for c in columns_input.split(',') if c.strip()]
                else:
                    columns = [c.strip() for c in columns_input.split('\\n') if c.strip()]
                
                st.success(f"✅ {len(columns)} columns defined")
                
                # Extract button
                if st.button("📊 Extract Fields", type="primary"):
                    with st.spinner(f"Extracting {len(columns)} fields with AI..."):
                        try:
                            llm_extractor = LLMExtractor()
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
