"""
UI Utilities Module
===================

Helper functions for UI visualization in Streamlit.
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from typing import List, Dict, Any, Tuple


def draw_bounding_boxes(
    image: Image.Image,
    boxes: List[Dict[str, Any]],
    color: Tuple[int, int, int] = (0, 255, 0),
    thickness: int = 2,
    show_labels: bool = True,
    show_confidence: bool = True
) -> Image.Image:
    """
    Draw bounding boxes on an image.
    
    Args:
        image: Input PIL Image
        boxes: List of box dictionaries with 'bbox', 'text', 'confidence'
        color: RGB color tuple for boxes
        thickness: Line thickness
        show_labels: Whether to show text labels
        show_confidence: Whether to show confidence scores
        
    Returns:
        PIL Image with drawn bounding boxes
    """
    # Convert to OpenCV format
    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    
    for box_data in boxes:
        bbox = box_data.get("bbox", {})
        
        # Extract coordinates
        x_min = bbox.get("x_min", 0)
        y_min = bbox.get("y_min", 0)
        x_max = bbox.get("x_max", 100)
        y_max = bbox.get("y_max", 100)
        
        # Draw rectangle
        cv2.rectangle(
            img_cv,
            (x_min, y_min),
            (x_max, y_max),
            color,
            thickness
        )
        
        # Prepare label
        if show_labels:
            label_parts = []
            
            if "text" in box_data:
                text = box_data["text"]
                # Truncate long text
                if len(text) > 30:
                    text = text[:27] + "..."
                label_parts.append(text)
            
            if show_confidence and "confidence" in box_data:
                conf = box_data["confidence"]
                label_parts.append(f"{conf:.2f}")
            
            if label_parts:
                label = " | ".join(label_parts)
                
                # Draw background for text
                (text_width, text_height), baseline = cv2.getTextSize(
                    label,
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    1
                )
                
                cv2.rectangle(
                    img_cv,
                    (x_min, y_min - text_height - 10),
                    (x_min + text_width, y_min),
                    color,
                    -1  # Filled
                )
                
                # Draw text
                cv2.putText(
                    img_cv,
                    label,
                    (x_min, y_min - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),  # White text
                    1,
                    cv2.LINE_AA
                )
    
    # Convert back to PIL
    img_rgb = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
    return Image.fromarray(img_rgb)


def create_entity_badges(entities: List[Dict[str, Any]]) -> str:
    """
    Create HTML badges for entities.
    
    Args:
        entities: List of entity dictionaries
        
    Returns:
        HTML string with styled badges
    """
    colors = {
        "PERSON": "#FF6B6B",
        "ORGANIZATION": "#4ECDC4",
        "DATE": "#45B7D1",
        "MONEY": "#96CEB4",
        "LOCATION": "#FFEAA7",
        "DEFAULT": "#DFE6E9"
    }
    
    html_parts = []
    
    for entity in entities:
        entity_type = entity.get("entity_type", "UNKNOWN")
        text = entity.get("text", "")
        confidence = entity.get("confidence", 0.0)
        
        color = colors.get(entity_type, colors["DEFAULT"])
        
        badge_html = f"""
        <span style="
            display: inline-block;
            padding: 5px 12px;
            margin: 5px;
            background-color: {color};
            color: white;
            border-radius: 15px;
            font-size: 14px;
            font-weight: bold;
        ">
            {entity_type}: {text} ({confidence:.2%})
        </span>
        """
        html_parts.append(badge_html)
    
    return "".join(html_parts)


def format_qa_results(qa_results: List[Dict[str, Any]]) -> str:
    """
    Format QA results as HTML table.
    
    Args:
        qa_results: List of QA result dictionaries
        
    Returns:
        HTML table string
    """
    if not qa_results:
        return "<p>No QA results available</p>"
    
    html = """
    <table style="width: 100%; border-collapse: collapse; margin: 10px 0;">
        <thead>
            <tr style="background-color: #3498db; color: white;">
                <th style="padding: 10px; text-align: left; border: 1px solid #ddd;">Question</th>
                <th style="padding: 10px; text-align: left; border: 1px solid #ddd;">Answer</th>
                <th style="padding: 10px; text-align: center; border: 1px solid #ddd; width: 100px;">Confidence</th>
            </tr>
        </thead>
        <tbody>
    """
    
    for i, qa in enumerate(qa_results):
        question = qa.get("question", "N/A")
        answer = qa.get("answer", "N/A")
        confidence = qa.get("confidence", 0.0)
        
        # Alternate row colors
        bg_color = "#f8f9fa" if i % 2 == 0 else "white"
        
        html += f"""
        <tr style="background-color: {bg_color};">
            <td style="padding: 10px; border: 1px solid #ddd;">{question}</td>
            <td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{answer}</td>
            <td style="padding: 10px; border: 1px solid #ddd; text-align: center;">
                <span style="color: {'green' if confidence > 0.8 else 'orange'};">
                    {confidence:.2%}
                </span>
            </td>
        </tr>
        """
    
    html += """
        </tbody>
    </table>
    """
    
    return html


def create_metrics_dashboard(result_data: Dict[str, Any]) -> str:
    """
    Create a metrics dashboard HTML.
    
    Args:
        result_data: Extraction result data
        
    Returns:
        HTML dashboard string
    """
    # Extract metrics
    total_entities = len(result_data.get("extracted_data", {}).get("entities", []))
    total_blocks = len(result_data.get("extracted_data", {}).get("text_blocks", []))
    total_qa = len(result_data.get("extracted_data", {}).get("qa_results", []))
    confidence = result_data.get("confidence_score", 0.0)
    proc_time = result_data.get("processing_time", 0.0)
    
    # Determine confidence color
    if confidence >= 0.9:
        conf_color = "#27ae60"  # Green
    elif confidence >= 0.7:
        conf_color = "#f39c12"  # Orange
    else:
        conf_color = "#e74c3c"  # Red
    
    html = f"""
    <div style="display: flex; justify-content: space-around; margin: 20px 0;">
        <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; min-width: 150px;">
            <div style="font-size: 36px; font-weight: bold;">{total_entities}</div>
            <div style="font-size: 14px; margin-top: 5px;">Entities</div>
        </div>
        <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; min-width: 150px;">
            <div style="font-size: 36px; font-weight: bold;">{total_blocks}</div>
            <div style="font-size: 14px; margin-top: 5px;">Text Blocks</div>
        </div>
        <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; min-width: 150px;">
            <div style="font-size: 36px; font-weight: bold;">{total_qa}</div>
            <div style="font-size: 14px; margin-top: 5px;">QA Results</div>
        </div>
        <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, {conf_color} 0%, {conf_color}dd 100%); border-radius: 10px; color: white; min-width: 150px;">
            <div style="font-size: 36px; font-weight: bold;">{confidence:.1%}</div>
            <div style="font-size: 14px; margin-top: 5px;">Confidence</div>
        </div>
        <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); border-radius: 10px; color: white; min-width: 150px;">
            <div style="font-size: 36px; font-weight: bold;">{proc_time:.1f}s</div>
            <div style="font-size: 14px; margin-top: 5px;">Process Time</div>
        </div>
    </div>
    """
    
    return html


def highlight_text_regions(
    image: Image.Image,
    text_blocks: List[Dict[str, Any]]
) -> Image.Image:
    """
    Highlight text regions with semi-transparent overlays.
    
    Args:
        image: Input PIL Image
        text_blocks: List of text block dictionaries
        
    Returns:
        PIL Image with highlighted regions
    """
    # Create a copy for drawing
    img_with_overlay = image.copy()
    overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Color palette for different block types
    colors = {
        "TITLE": (255, 0, 0, 80),       # Red
        "PARAGRAPH": (0, 255, 0, 60),   # Green
        "KEY_VALUE": (0, 0, 255, 70),   # Blue
        "CAPTION": (255, 255, 0, 60),   # Yellow
        "DEFAULT": (128, 128, 128, 50)  # Gray
    }
    
    for block in text_blocks:
        bbox = block.get("bbox", {})
        block_type = block.get("block_type", "DEFAULT")
        
        x_min = bbox.get("x_min", 0)
        y_min = bbox.get("y_min", 0)
        x_max = bbox.get("x_max", 100)
        y_max = bbox.get("y_max", 100)
        
        color = colors.get(block_type, colors["DEFAULT"])
        
        # Draw semi-transparent rectangle
        draw.rectangle(
            [(x_min, y_min), (x_max, y_max)],
            fill=color,
            outline=color[:3] + (255,),
            width=2
        )
    
    # Composite the overlay
    img_with_overlay = Image.alpha_composite(
        img_with_overlay.convert('RGBA'),
        overlay
    ).convert('RGB')
    
    return img_with_overlay
