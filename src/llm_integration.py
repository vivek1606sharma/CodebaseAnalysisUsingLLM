"""Module for LLM integration and token management."""
import tiktoken
from typing import List, Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage


class LLMIntegration:
    """Handles LLM interactions with token management."""
    
    def __init__(self, model_name: str, api_key: str, max_tokens: int, temperature: float):
        self.model_name = model_name
        self.max_tokens = max_tokens
        self.temperature = temperature
        
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            openai_api_key=api_key
        )
        
        # Initialize tokenizer
        try:
            self.encoding = tiktoken.encoding_for_model(model_name)
        except KeyError:
            self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in a text string."""
        return len(self.encoding.encode(text))
    
    def chunk_content(self, content: str, max_tokens: int) -> List[str]:
        """Split content into chunks that fit within token limits."""
        tokens = self.encoding.encode(content)
        chunks = []
        
        for i in range(0, len(tokens), max_tokens):
            chunk_tokens = tokens[i:i + max_tokens]
            chunk_text = self.encoding.decode(chunk_tokens)
            chunks.append(chunk_text)
        
        return chunks
    
    def analyze_code_chunk(self, code_content: str, file_info: Dict[str, str]) -> Dict:
        """Analyze a single code chunk using the LLM."""
        system_prompt = """You are an expert code analyzer. Analyze the provided code and extract:
1. Purpose and functionality
2. Key components (tables, functions, procedures, classes, methods)
3. Dependencies and relationships
4. Complexity indicators
5. Notable patterns or practices

Provide structured, concise analysis in JSON format."""
        
        user_prompt = f"""Analyze this code file:

File: {file_info['path']}
Type: {file_info['extension']}

Code:
```
{code_content}
```

Provide analysis as JSON with keys: purpose, components, dependencies, complexity, notes."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        try:
            response = self.llm.invoke(messages)
            return {
                "file": file_info['path'],
                "analysis": response.content,
                "tokens_used": self.count_tokens(code_content)
            }
        except Exception as e:
            return {
                "file": file_info['path'],
                "error": str(e),
                "tokens_used": 0
            }
    
    def synthesize_project_overview(self, file_analyses: List[Dict]) -> str:
        """Create a high-level project overview from individual analyses."""
        system_prompt = """You are an expert at understanding software projects. 
Given analyses of individual files, create a comprehensive project overview including:
1. Project purpose and domain
2. Architecture and structure
3. Key technologies and patterns
4. Main components and their relationships

Provide a clear, structured summary."""
        
        # Prepare summary of analyses
        analyses_summary = "\n\n".join([
            f"File: {a['file']}\nAnalysis: {a.get('analysis', 'N/A')[:500]}"
            for a in file_analyses[:20]  # Limit to avoid token overflow
        ])
        
        user_prompt = f"""Based on these file analyses, provide a project overview:

{analyses_summary}

Provide a comprehensive project summary."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            return f"Error generating overview: {str(e)}"
