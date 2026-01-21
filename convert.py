"""
JSONL to TXT Converter for Dify Manual Upload
Converts JSONL book files to TXT files with page-accurate chunking ready for Dify upload
"""

import json
import logging
import sys
from pathlib import Path
from typing import Dict, List

import config


# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('converter.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class JsonlToTxtConverter:
    """Converter class for transforming JSONL files to TXT files for manual Dify upload"""
    
    def __init__(self, single_file: str = None, output_dir: str = None):
        """
        Initialize the converter
        
        Args:
            single_file: If provided, only convert this specific file
            output_dir: Directory to save converted TXT files (uses config if not specified)
        """
        self.single_file = single_file
        self.output_dir = Path(output_dir if output_dir else config.OUTPUT_DIRECTORY)
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(exist_ok=True)
        
        # Statistics
        self.total_files = 0
        self.successful_conversions = 0
        self.failed_conversions = 0
        
    def read_jsonl_file(self, file_path: Path) -> List[Dict]:
        """
        Read and parse a JSONL file
        
        Args:
            file_path: Path to the JSONL file
            
        Returns:
            List of page dictionaries with 'page' and 'text' keys
        """
        pages = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        data = json.loads(line)
                        
                        # Extract page number and text
                        page_num = data.get('page', line_num)
                        text = data.get('text', '')
                        
                        if text:  # Only include pages with content
                            pages.append({
                                'page': page_num,
                                'text': text
                            })
                        else:
                            logger.warning(f"Skipping empty page {page_num} in {file_path.name}")
                            
                    except json.JSONDecodeError as e:
                        logger.warning(f"Failed to parse line {line_num} in {file_path.name}: {e}")
                        continue
                        
        except Exception as e:
            logger.error(f"Error reading file {file_path.name}: {e}")
            return []
        
        return pages
    
    def format_text_with_boundaries(self, pages: List[Dict], source_filename: str) -> str:
        """
        Format pages with page boundaries and metadata embedded in content
        Uses the same logic as the main loader for consistency
        
        Args:
            pages: List of page dictionaries
            source_filename: Name of the source JSONL file
            
        Returns:
            Formatted text string with page boundaries and embedded metadata
        """
        formatted_parts = []
        
        for page in pages:
            # Add page boundary separator
            formatted_parts.append(config.PAGE_SEPARATOR)
            
            # Embed metadata as the FIRST LINE of content
            metadata_line = f"[หน้า {page['page']} | ไฟล์: {source_filename}]"
            
            # Combine metadata with actual content
            content_with_metadata = f"{metadata_line}\n\n{page['text']}"
            formatted_parts.append(content_with_metadata)
            
            # Add spacing between pages
            formatted_parts.append("")
        
        return "\n".join(formatted_parts)
    
    def save_txt_file(self, output_path: Path, formatted_text: str) -> bool:
        """
        Save formatted text to TXT file
        
        Args:
            output_path: Path where the TXT file will be saved
            formatted_text: The formatted text content
            
        Returns:
            True if save successful, False otherwise
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(formatted_text)
            logger.info(f"✓ Successfully saved: {output_path.name}")
            return True
        except Exception as e:
            logger.error(f"Error saving file {output_path.name}: {e}")
            return False
    
    def convert_file(self, file_path: Path) -> bool:
        """
        Convert a single JSONL file to TXT format
        
        Args:
            file_path: Path to the JSONL file
            
        Returns:
            True if conversion successful, False otherwise
        """
        logger.info(f"\n{'='*80}")
        logger.info(f"Converting: {file_path.name}")
        logger.info(f"{'='*80}")
        
        # Step 1: Read and parse JSONL file
        logger.info("Step 1: Reading JSONL file...")
        pages = self.read_jsonl_file(file_path)
        
        if not pages:
            logger.warning(f"No valid pages found in {file_path.name}, skipping...")
            return False
        
        logger.info(f"Found {len(pages)} pages")
        
        # Step 2: Format text with page boundaries
        logger.info("Step 2: Formatting text with page boundaries...")
        formatted_text = self.format_text_with_boundaries(pages, file_path.name)
        
        # Step 3: Save to TXT file
        logger.info("Step 3: Saving to TXT file...")
        output_filename = file_path.stem + ".txt"
        output_path = self.output_dir / output_filename
        
        success = self.save_txt_file(output_path, formatted_text)
        
        if success:
            logger.info(f"Output: {output_path}")
            logger.info(f"Pages: {len(pages)}")
            logger.info(f"Size: {len(formatted_text):,} characters")
        
        return success
    
    def convert_all_files(self):
        """Convert all JSONL files in the input directory"""
        input_dir = Path(config.INPUT_DIRECTORY)
        
        # Check if input directory exists
        if not input_dir.exists():
            logger.error(f"Input directory not found: {input_dir}")
            return
        
        # Get list of JSONL files
        if self.single_file:
            jsonl_files = [input_dir / self.single_file]
            if not jsonl_files[0].exists():
                logger.error(f"File not found: {jsonl_files[0]}")
                return
        else:
            jsonl_files = sorted(input_dir.glob("*.jsonl"))
        
        self.total_files = len(jsonl_files)
        
        if self.total_files == 0:
            logger.warning(f"No JSONL files found in {input_dir}")
            return
        
        logger.info(f"\nFound {self.total_files} JSONL file(s) to convert")
        logger.info(f"Output directory: {self.output_dir.absolute()}")
        logger.info("")
        
        # Process each file
        for i, file_path in enumerate(jsonl_files, 1):
            logger.info(f"\n[{i}/{self.total_files}] Converting file: {file_path.name}")
            
            try:
                success = self.convert_file(file_path)
                
                if success:
                    self.successful_conversions += 1
                else:
                    self.failed_conversions += 1
                    
            except Exception as e:
                logger.error(f"Unexpected error converting {file_path.name}: {e}")
                self.failed_conversions += 1
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print conversion summary"""
        logger.info(f"\n{'='*80}")
        logger.info("CONVERSION SUMMARY")
        logger.info(f"{'='*80}")
        logger.info(f"Total files processed:     {self.total_files}")
        logger.info(f"Successful conversions:    {self.successful_conversions}")
        logger.info(f"Failed conversions:        {self.failed_conversions}")
        logger.info(f"Output directory:          {self.output_dir.absolute()}")
        logger.info(f"{'='*80}")
        
        if self.successful_conversions == self.total_files:
            logger.info("✓ All files converted successfully!")
            logger.info("\nNext steps:")
            logger.info("1. Go to your Dify dataset")
            logger.info("2. Upload the TXT files from the output folder")
            logger.info("3. Configure segmentation settings in Dify as needed")
        elif self.failed_conversions > 0:
            logger.warning(f"⚠ {self.failed_conversions} file(s) failed to convert")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='JSONL to TXT Converter for Dify Manual Upload')
    parser.add_argument('--file', type=str, 
                       help='Convert only this specific file (filename only, not full path)')
    parser.add_argument('--output-dir', type=str,
                       help='Output directory for converted TXT files (overrides config.OUTPUT_DIRECTORY)')
    
    args = parser.parse_args()
    
    # Create converter instance
    converter = JsonlToTxtConverter(single_file=args.file, output_dir=args.output_dir)
    
    # Convert files
    try:
        converter.convert_all_files()
    except KeyboardInterrupt:
        logger.info("\n\nProcess interrupted by user")
        converter.print_summary()
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n\nFatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()