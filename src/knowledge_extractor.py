"""Module for extracting and structuring knowledge from code analysis."""
import json
import re
from typing import List, Dict, Any
from datetime import datetime


class KnowledgeExtractor:
    """Extracts and structures knowledge from LLM analysis results."""
    
    def __init__(self):
        self.extraction_timestamp = datetime.now().isoformat()
    
    def extract_knowledge(self, file_analyses: List[Dict], 
                         project_overview: str,
                         files_data: List[Dict]) -> Dict[str, Any]:
        """
        Extract structured knowledge from analysis results.
        
        Args:
            file_analyses: List of individual file analyses
            project_overview: High-level project summary
            files_data: Original file data
            
        Returns:
            Structured knowledge dictionary
        """
        knowledge = {
            "metadata": self._create_metadata(files_data),
            "project_overview": self._parse_overview(project_overview),
            "files": self._structure_file_analyses(file_analyses),
            "statistics": self._calculate_statistics(files_data, file_analyses),
            "extraction_info": {
                "timestamp": self.extraction_timestamp,
                "total_files_analyzed": len(file_analyses)
            }
        }
        
        return knowledge
    
    def _create_metadata(self, files_data: List[Dict]) -> Dict[str, Any]:
        """Create metadata about the codebase."""
        extensions = {}
        total_size = 0
        
        for file_data in files_data:
            ext = file_data["extension"]
            extensions[ext] = extensions.get(ext, 0) + 1
            total_size += file_data["size"]
        
        return {
            "total_files": len(files_data),
            "file_types": extensions,
            "total_size_bytes": total_size,
            "file_paths": [f["path"] for f in files_data]
        }
    
    def _parse_overview(self, overview: str) -> Dict[str, Any]:
        """Parse the project overview into structured format."""
        return {
            "summary": overview,
            "key_points": self._extract_key_points(overview)
        }
    
    def _extract_key_points(self, text: str) -> List[str]:
        """Extract key points from text."""
        # Simple extraction based on numbered lists or bullet points
        points = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if re.match(r'^[\d\-\*\•]\s*\.?\s+', line):
                points.append(re.sub(r'^[\d\-\*\•]\s*\.?\s+', '', line))
        
        return points if points else [text[:200]]
    
    def _structure_file_analyses(self, file_analyses: List[Dict]) -> List[Dict[str, Any]]:
        """Structure individual file analyses."""
        structured = []
        
        for analysis in file_analyses:
            if "error" in analysis:
                structured.append({
                    "file": analysis["file"],
                    "status": "error",
                    "error": analysis["error"]
                })
                continue
            
            # Try to parse JSON from analysis
            parsed_analysis = self._parse_analysis_content(analysis.get("analysis", ""))
            
            structured.append({
                "file": analysis["file"],
                "status": "success",
                "tokens_used": analysis.get("tokens_used", 0),
                "analysis": parsed_analysis
            })
        
        return structured
    
    def _parse_analysis_content(self, content: str) -> Dict[str, Any]:
        """Parse analysis content, attempting JSON extraction."""
        # Try to find JSON in the content
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        
        # Fallback: return as text
        return {
            "raw_analysis": content,
            "parsed": False
        }
    
    def _calculate_statistics(self, files_data: List[Dict], 
                             file_analyses: List[Dict]) -> Dict[str, Any]:
        """Calculate statistics about the analysis."""
        total_tokens = sum(a.get("tokens_used", 0) for a in file_analyses)
        successful = sum(1 for a in file_analyses if "error" not in a)
        
        return {
            "total_tokens_processed": total_tokens,
            "successful_analyses": successful,
            "failed_analyses": len(file_analyses) - successful,
            "average_file_size": sum(f["size"] for f in files_data) / len(files_data) if files_data else 0
        }
    
    def save_to_json(self, knowledge: Dict[str, Any], output_path: str):
        """Save extracted knowledge to JSON file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(knowledge, f, indent=2, ensure_ascii=False)
        
        print(f"Knowledge saved to: {output_path}")
