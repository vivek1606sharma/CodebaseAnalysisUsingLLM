"""Test script to verify the analyzer setup without API calls."""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.code_reader import CodeReader
import config


def test_code_reader():
    """Test the code reader functionality."""
    print("Testing CodeReader...")
    print(f"Target: {config.TARGET_CODEBASE}")
    
    reader = CodeReader(
        root_path=config.TARGET_CODEBASE,
        include_extensions=config.INCLUDE_EXTENSIONS,
        exclude_patterns=config.EXCLUDE_PATTERNS
    )
    
    files_data = reader.read_codebase()
    
    print(f"\nFound {len(files_data)} files")
    print("\nFile breakdown by type:")
    
    grouped = reader.group_files_by_type(files_data)
    for ext, files in sorted(grouped.items()):
        print(f"  {ext}: {len(files)} files")
    
    print("\nSample files:")
    for file_data in files_data[:5]:
        print(f"  - {file_data['path']} ({file_data['size']} bytes)")
    
    print("\n✓ CodeReader test passed!")
    return files_data


def test_token_counting():
    """Test token counting without API calls."""
    print("\n" + "="*60)
    print("Testing Token Counting...")
    
    try:
        import tiktoken
        encoding = tiktoken.get_encoding("cl100k_base")
        
        sample_text = "SELECT * FROM actor WHERE actor_id = 1;"
        tokens = len(encoding.encode(sample_text))
        
        print(f"Sample text: {sample_text}")
        print(f"Token count: {tokens}")
        print("\n✓ Token counting test passed!")
        
    except ImportError:
        print("⚠ tiktoken not installed, skipping token test")


def main():
    """Run all tests."""
    print("="*60)
    print("Codebase Analyzer - Setup Verification")
    print("="*60)
    
    try:
        files_data = test_code_reader()
        test_token_counting()
        
        print("\n" + "="*60)
        print("✓ All tests passed!")
        print("="*60)
        print("\nReady to run: python main.py")
        print("(Make sure to set OPENAI_API_KEY in .env first)")
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
