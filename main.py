"""Main entry point for the codebase analyzer."""
import sys
import config
from src.analyzer import CodebaseAnalyzer


def main():
    """Run the codebase analysis."""
    # Validate configuration
    if not config.OPENAI_API_KEY:
        print("Error: OPENAI_API_KEY not set in environment variables")
        print("Please create a .env file with your OpenAI API key:")
        print("OPENAI_API_KEY=your_api_key_here")
        sys.exit(1)
    
    print("=" * 60)
    print("Codebase Knowledge Extraction Tool")
    print("=" * 60)
    print(f"\nConfiguration:")
    print(f"  Target: {config.TARGET_CODEBASE}")
    print(f"  Model: {config.MODEL_NAME}")
    print(f"  Max tokens per chunk: {config.MAX_TOKENS_PER_CHUNK}")
    print(f"  Output: {config.OUTPUT_FILE}")
    print("\n" + "=" * 60 + "\n")
    
    try:
        # Initialize and run analyzer
        analyzer = CodebaseAnalyzer(config)
        knowledge = analyzer.analyze()
        
        print("\n" + "=" * 60)
        print("Analysis Complete!")
        print("=" * 60)
        print(f"\nResults saved to: {config.OUTPUT_FILE}")
        print(f"Total files analyzed: {knowledge['extraction_info']['total_files_analyzed']}")
        print(f"Total tokens processed: {knowledge['statistics']['total_tokens_processed']}")
        
    except Exception as e:
        print(f"\nError during analysis: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
