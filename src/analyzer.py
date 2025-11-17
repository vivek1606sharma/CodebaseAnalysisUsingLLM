"""Main analyzer orchestrator."""
from typing import List, Dict
from .code_reader import CodeReader
from .llm_integration import LLMIntegration
from .knowledge_extractor import KnowledgeExtractor


class CodebaseAnalyzer:
    """Orchestrates the codebase analysis process."""
    
    def __init__(self, config):
        self.config = config
        self.code_reader = CodeReader(
            root_path=config.TARGET_CODEBASE,
            include_extensions=config.INCLUDE_EXTENSIONS,
            exclude_patterns=config.EXCLUDE_PATTERNS
        )
        self.llm = LLMIntegration(
            model_name=config.MODEL_NAME,
            api_key=config.OPENAI_API_KEY,
            max_tokens=config.MAX_TOKENS_PER_CHUNK,
            temperature=config.TEMPERATURE
        )
        self.extractor = KnowledgeExtractor()
    
    def analyze(self) -> Dict:
        """
        Execute the full analysis pipeline.
        
        Returns:
            Structured knowledge dictionary
        """
        print("Step 1: Reading codebase...")
        files_data = self.code_reader.read_codebase()
        print(f"Found {len(files_data)} files to analyze")
        
        print("\nStep 2: Analyzing files with LLM...")
        file_analyses = self._analyze_files(files_data)
        print(f"Analyzed {len(file_analyses)} files")
        
        print("\nStep 3: Generating project overview...")
        project_overview = self.llm.synthesize_project_overview(file_analyses)
        
        print("\nStep 4: Extracting and structuring knowledge...")
        knowledge = self.extractor.extract_knowledge(
            file_analyses=file_analyses,
            project_overview=project_overview,
            files_data=files_data
        )
        
        print("\nStep 5: Saving results...")
        self.extractor.save_to_json(knowledge, self.config.OUTPUT_FILE)
        
        return knowledge
    
    def _analyze_files(self, files_data: List[Dict]) -> List[Dict]:
        """Analyze each file with token management."""
        analyses = []
        
        for idx, file_data in enumerate(files_data, 1):
            print(f"  Analyzing {idx}/{len(files_data)}: {file_data['path']}")
            
            content = file_data['content']
            token_count = self.llm.count_tokens(content)
            
            # If content is too large, chunk it
            if token_count > self.config.MAX_TOKENS_PER_CHUNK:
                print(f"    File too large ({token_count} tokens), chunking...")
                chunks = self.llm.chunk_content(content, self.config.MAX_TOKENS_PER_CHUNK)
                
                # Analyze first chunk only for efficiency
                analysis = self.llm.analyze_code_chunk(chunks[0], file_data)
                analysis['chunked'] = True
                analysis['total_chunks'] = len(chunks)
            else:
                analysis = self.llm.analyze_code_chunk(content, file_data)
                analysis['chunked'] = False
            
            analyses.append(analysis)
        
        return analyses
