#!/usr/bin/env python3
"""
Batch processor for Adobe Hackathon Round 1B
Automatically processes all PDFs from /app/input directory and generates
corresponding JSON files in /app/output directory.
"""

import os
import json
import glob
import sys
from pathlib import Path
import logging
from intelligent_document_analyzer import IntelligentDocumentAnalyzer

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_default_input_json(pdf_files):
    """Create a default input JSON structure for processing PDFs"""
    documents = []
    
    for pdf_file in pdf_files:
        filename = os.path.basename(pdf_file)
        title = filename.replace('.pdf', '').replace('.PDF', '')
        
        documents.append({
            "filename": filename,
            "title": title
        })
    
    # Create a generic input structure
    input_data = {
        "challenge_info": {
            "challenge_id": "batch_processing",
            "test_case_name": "process_all_pdfs",
            "description": "Batch processing of all PDF documents"
        },
        "documents": documents,
        "persona": {
            "role": "document analyst"
        },
        "job_to_be_done": {
            "task": "Extract and analyze content from PDF documents for general information retrieval."
        }
    }
    
    return input_data

def process_single_pdf(pdf_path, analyzer, output_dir, input_dir):
    """Process a single PDF file and generate output JSON"""
    try:
        filename = os.path.basename(pdf_path)
        base_name = filename.replace('.pdf', '').replace('.PDF', '')
        
        logger.info(f"Processing: {filename}")
        
        # Create input data for this specific PDF
        input_data = {
            "challenge_info": {
                "challenge_id": "single_pdf_processing",
                "test_case_name": f"process_{base_name}",
                "description": f"Processing {filename}"
            },
            "documents": [{
                "filename": filename,
                "title": base_name
            }],
            "persona": {
                "role": "document analyst"
            },
            "job_to_be_done": {
                "task": "Extract and analyze content from PDF document for information retrieval."
            }
        }
        
        # Process the document
        result = analyzer.analyze_documents(input_data, input_dir=input_dir)
        
        # Create output filename
        output_filename = f"{base_name}.json"
        output_path = os.path.join(output_dir, output_filename)
        
        # Save results
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Generated: {output_filename}")
        return True
        
    except Exception as e:
        logger.error(f"Error processing {pdf_path}: {str(e)}")
        return False

def main():
    """Main batch processing function"""
    # Check if running in Docker or locally by checking for Docker-specific environment
    # or if we're in the /app directory
    current_dir = os.getcwd()
    if (current_dir.endswith("/app") or current_dir.endswith("\\app")) and os.environ.get("DOCKER_CONTAINER"):
        input_dir = "/app/input"
        output_dir = "/app/output"
        cache_dir = "/app/cache"
    else:
        # Running locally - use relative paths
        input_dir = "./input"
        output_dir = "./output"
        cache_dir = "./cache"
    
    logger.info("Starting batch PDF processing...")
    logger.info(f"Input directory: {input_dir}")
    logger.info(f"Output directory: {output_dir}")
    
    # Ensure directories exist
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    
    # Find all PDF files
    pdf_patterns = [
        os.path.join(input_dir, "*.pdf"),
        os.path.join(input_dir, "*.PDF")
    ]
    
    pdf_files = []
    for pattern in pdf_patterns:
        pdf_files.extend(glob.glob(pattern))
    
    if not pdf_files:
        logger.warning("No PDF files found in input directory")
        return
    
    logger.info(f"Found {len(pdf_files)} PDF files to process")
    
    # Initialize the analyzer
    try:
        analyzer = IntelligentDocumentAnalyzer(cache_dir=cache_dir)
        logger.info("Analyzer initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize analyzer: {str(e)}")
        sys.exit(1)
    
    # Process each PDF file
    successful = 0
    failed = 0
    
    for pdf_file in pdf_files:
        if process_single_pdf(pdf_file, analyzer, output_dir, input_dir):
            successful += 1
        else:
            failed += 1
    
    # Print summary
    logger.info(f"\n{'='*60}")
    logger.info("BATCH PROCESSING COMPLETED")
    logger.info(f"{'='*60}")
    logger.info(f"Total PDFs found: {len(pdf_files)}")
    logger.info(f"Successfully processed: {successful}")
    logger.info(f"Failed to process: {failed}")
    logger.info(f"Output directory: {output_dir}")
    logger.info(f"{'='*60}")
    
    # List generated files
    output_files = glob.glob(os.path.join(output_dir, "*.json"))
    if output_files:
        logger.info("Generated output files:")
        for output_file in sorted(output_files):
            logger.info(f"  - {os.path.basename(output_file)}")
    
    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    main()
