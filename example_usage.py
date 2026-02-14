"""
Sentra-IDP Example Usage
=========================

Example script demonstrating programmatic usage of Sentra-IDP.
"""

from pathlib import Path
from PIL import Image
import json

from src.ingestion import load_image, load_pdf, get_best_frame
from src.engines import LayoutEngine, VQAEngine
from src.schemas.output import create_extraction_result


def example_1_basic_image_processing():
    """Example 1: Process a single image."""
    print("\n" + "="*60)
    print("Example 1: Basic Image Processing")
    print("="*60)
    
    # Initialize engines (mock mode for this example)
    layout_engine = LayoutEngine(mock_mode=True)
    vqa_engine = VQAEngine(mock_mode=True)
    
    # Create a dummy image
    image = Image.new('RGB', (800, 600), color='white')
    
    # Process with layout engine
    print("\n1. Processing with Layout Engine...")
    layout_results = layout_engine.process(image)
    print(f"   Found {len(layout_results['text_blocks'])} text blocks")
    
    # Process with VQA engine
    print("\n2. Processing with VQA Engine...")
    vqa_results = vqa_engine.process(image)
    print(f"   Extracted {len(vqa_results['entities'])} entities")
    print(f"   Generated {len(vqa_results['qa_results'])} Q&A pairs")
    
    # Create final result
    result = create_extraction_result(
        filename="example.jpg",
        entities=vqa_results['entities'],
        text_blocks=layout_results['text_blocks'],
        qa_results=vqa_results['qa_results'],
        confidence_score=0.92,
        processing_time=1.5
    )
    
    # Display summary
    print("\n3. Results:")
    print(result.summary())
    
    # Save to JSON
    output_path = Path("example_output.json")
    with open(output_path, 'w') as f:
        f.write(result.to_json())
    
    print(f"\n✅ Results saved to: {output_path}")


def example_2_custom_questions():
    """Example 2: Using custom questions with VQA."""
    print("\n" + "="*60)
    print("Example 2: Custom Questions")
    print("="*60)
    
    # Initialize VQA engine
    vqa_engine = VQAEngine(mock_mode=True)
    
    # Create image
    image = Image.new('RGB', (800, 600), color='lightblue')
    
    # Define custom questions
    custom_questions = [
        "What is the document type?",
        "What is the invoice number?",
        "What is the total amount?",
        "Who is the vendor?",
        "What is the payment due date?"
    ]
    
    print(f"\nAsking {len(custom_questions)} custom questions...")
    
    # Ask questions
    qa_results = vqa_engine.ask_custom_questions(image, custom_questions)
    
    # Display results
    print("\nAnswers:")
    for i, qa in enumerate(qa_results, 1):
        print(f"{i}. Q: {qa['question']}")
        print(f"   A: {qa['answer']} (confidence: {qa['confidence']:.2%})")
    
    print("\n✅ Custom Q&A complete")


def example_3_batch_processing():
    """Example 3: Process multiple images."""
    print("\n" + "="*60)
    print("Example 3: Batch Processing")
    print("="*60)
    
    # Initialize engines
    layout_engine = LayoutEngine(mock_mode=True)
    vqa_engine = VQAEngine(mock_mode=True)
    
    # Simulate batch of images
    image_files = [
        ("invoice_001.jpg", Image.new('RGB', (800, 600), 'white')),
        ("invoice_002.jpg", Image.new('RGB', (800, 600), 'lightgray')),
        ("invoice_003.jpg", Image.new('RGB', (800, 600), 'lightblue')),
    ]
    
    print(f"\nProcessing {len(image_files)} images...")
    
    results = []
    
    for filename, image in image_files:
        print(f"\n  Processing: {filename}")
        
        # Process
        layout_res = layout_engine.process(image)
        vqa_res = vqa_engine.process(image)
        
        # Create result
        result = create_extraction_result(
            filename=filename,
            entities=vqa_res['entities'],
            text_blocks=layout_res['text_blocks'],
            qa_results=vqa_res['qa_results'],
            confidence_score=0.88,
            processing_time=1.2
        )
        
        results.append(result)
        print(f"    ✓ Extracted {len(result.get_entities())} entities")
    
    # Save batch results
    batch_output = {
        "total_processed": len(results),
        "results": [json.loads(r.to_json()) for r in results]
    }
    
    output_path = Path("batch_results.json")
    with open(output_path, 'w') as f:
        json.dump(batch_output, f, indent=2)
    
    print(f"\n✅ Batch processing complete! Results saved to: {output_path}")


def example_4_production_mode():
    """Example 4: Using production mode (commented out)."""
    print("\n" + "="*60)
    print("Example 4: Production Mode (Commented)")
    print("="*60)
    
    print("""
    To use production mode, uncomment the model loading code in:
    - src/engines/layout_engine.py
    - src/engines/vqa_engine.py
    
    Then run:
    
    from src.engines import LayoutEngine, VQAEngine
    from src.ingestion import load_image
    
    # Initialize with real models
    layout_engine = LayoutEngine(mock_mode=False)
    vqa_engine = VQAEngine(mock_mode=False)
    
    # Load image
    image = load_image("path/to/document.jpg")
    
    # Process with real AI models
    layout_results = layout_engine.process(image)
    vqa_results = vqa_engine.process(image)
    
    Note: Requires ~2GB of model downloads and more RAM.
    """)


def example_5_video_processing():
    """Example 5: Extract best frame from video (requires video file)."""
    print("\n" + "="*60)
    print("Example 5: Video Processing (Requires Video File)")
    print("="*60)
    
    print("""
    To process a video file:
    
    from src.ingestion import get_best_frame
    from src.engines import LayoutEngine, VQAEngine
    
    # Extract best frame from video
    best_frame, metadata = get_best_frame(
        "path/to/video.mp4",
        return_metadata=True
    )
    
    print(f"Best frame: #{metadata['frame_number']}")
    print(f"Blur score: {metadata['blur_score']:.2f}")
    
    # Process the extracted frame
    layout_engine = LayoutEngine(mock_mode=True)
    vqa_engine = VQAEngine(mock_mode=True)
    
    layout_results = layout_engine.process(best_frame)
    vqa_results = vqa_engine.process(best_frame)
    
    The video processor uses Laplacian Variance to detect
    and select the sharpest frame automatically.
    """)


def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("SENTRA-IDP EXAMPLE SCRIPTS")
    print("="*60)
    
    try:
        example_1_basic_image_processing()
        example_2_custom_questions()
        example_3_batch_processing()
        example_4_production_mode()
        example_5_video_processing()
        
        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
