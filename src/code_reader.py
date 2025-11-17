"""Module for reading and processing codebase files."""
import os
from pathlib import Path
from typing import List, Dict, Tuple
import pathspec


class CodeReader:
    """Handles reading and organizing codebase files."""
    
    def __init__(self, root_path: str, include_extensions: List[str], 
                 exclude_patterns: List[str]):
        self.root_path = Path(root_path)
        self.include_extensions = include_extensions
        self.exclude_spec = pathspec.PathSpec.from_lines(
            'gitwildmatch', exclude_patterns
        )
    
    def read_codebase(self) -> List[Dict[str, str]]:
        """
        Read all relevant files from the codebase.
        
        Returns:
            List of dictionaries containing file information.
        """
        files_data = []
        
        for file_path in self._get_relevant_files():
            try:
                content = self._read_file_content(file_path)
                relative_path = file_path.relative_to(self.root_path)
                
                files_data.append({
                    "path": str(relative_path),
                    "name": file_path.name,
                    "extension": file_path.suffix,
                    "content": content,
                    "size": len(content)
                })
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
        
        return files_data
    
    def _get_relevant_files(self) -> List[Path]:
        """Get all files matching inclusion criteria."""
        relevant_files = []
        
        for root, dirs, files in os.walk(self.root_path):
            root_path = Path(root)
            
            # Filter directories
            dirs[:] = [d for d in dirs if not self._should_exclude(root_path / d)]
            
            for file in files:
                file_path = root_path / file
                
                if (file_path.suffix in self.include_extensions and 
                    not self._should_exclude(file_path)):
                    relevant_files.append(file_path)
        
        return relevant_files
    
    def _should_exclude(self, path: Path) -> bool:
        """Check if path should be excluded."""
        try:
            relative_path = path.relative_to(self.root_path)
            return self.exclude_spec.match_file(str(relative_path))
        except ValueError:
            return True
    
    def _read_file_content(self, file_path: Path) -> str:
        """Read file content with encoding fallback."""
        encodings = ['utf-8', 'latin-1', 'cp1252']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        return f"[Unable to decode file: {file_path}]"
    
    def group_files_by_type(self, files_data: List[Dict[str, str]]) -> Dict[str, List[Dict]]:
        """Group files by their extension/type."""
        grouped = {}
        
        for file_data in files_data:
            ext = file_data["extension"]
            if ext not in grouped:
                grouped[ext] = []
            grouped[ext].append(file_data)
        
        return grouped
