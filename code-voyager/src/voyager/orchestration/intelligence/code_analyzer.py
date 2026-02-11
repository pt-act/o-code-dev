"""
Code Intelligence - Advanced Code Analysis
============================================
Semantic code analysis, pattern detection, and code quality assessment.

Features:
- Semantic code search
- Security issue detection
- Code quality assessment
- Pattern recognition
- Dependency analysis
"""
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import json


@dataclass
class CodeIssue:
    """Represents a code issue or finding"""
    issue_id: str
    category: str
    description: str
    severity: str  # low, medium, high, critical
    location: str
    line_number: Optional[int] = None
    suggestion: Optional[str] = None


@dataclass
class CodeQualityReport:
    """Code quality assessment report"""
    total_issues: int = 0
    issues_by_severity: Dict[str, int] = field(default_factory=dict)
    issues_by_category: Dict[str, int] = field(default_factory=dict)
    quality_score: float = 0.0
    files_analyzed: int = 0
    issues: List[CodeIssue] = field(default_factory=list)


class CodeIntelligence:
    """
    Advanced code intelligence for analysis and understanding.
    
    Provides:
    - Semantic code search
    - Security analysis
    - Quality assessment
    - Pattern detection
    """
    
    def __init__(self, project_path: str = "."):
        """
        Initialize code intelligence
        
        Args:
            project_path: Path to project root
        """
        self.project_path = Path(project_path)
        self.codebase_index: Dict[str, Any] = {}
        
    async def index_project(
        self,
        language_filter: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Index the codebase for search and analysis.
        
        Args:
            language_filter: Filter by programming languages
            
        Returns:
            Index statistics
        """
        indexed_files = 0
        file_types = {}
        
        # Simple file discovery (expand in production)
        for path in self.project_path.rglob("*"):
            if path.is_file() and not path.name.startswith("."):
                ext = path.suffix.lower()
                if ext:
                    file_types[ext] = file_types.get(ext, 0) + 1
                    indexed_files += 1
        
        self.codebase_index = {
            "files_count": indexed_files,
            "file_types": file_types,
            "languages": list(file_types.keys()),
            "indexed_at": datetime.now().isoformat()
        }
        
        return self.codebase_index
    
    async def search_for_pattern(
        self,
        pattern: str,
        semantic: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Search for patterns in the codebase.
        
        Args:
            pattern: Search pattern
            semantic: Use semantic search (placeholder)
            
        Returns:
            List of matching files and contexts
        """
        results = []
        
        # Simple file search (expand in production)
        for path in self.project_path.rglob("*"):
            if path.is_file():
                try:
                    content = path.read_text()
                    if pattern.lower() in content.lower():
                        results.append({
                            "file": str(path),
                            "match": pattern,
                            "type": path.suffix
                        })
                except Exception:
                    continue
        
        return results
    
    async def find_security_issues(
        self,
        categories: Optional[List[str]] = None
    ) -> List[CodeIssue]:
        """
        Find potential security issues in the codebase.
        
        Args:
            categories: Security categories to check
            
        Returns:
            List of security issues found
        """
        issues = []
        
        # Security patterns to check
        security_patterns = [
            ("Hardcoded API key", r"(api[_-]?key|apikey)\s*[:=]\s*[\"'][^\"']+[\"']"),
            ("Hardcoded password", r"(password|passwd|pwd)\s*[:=]\s*[\"'][^\"']+[\"']"),
            ("SQL injection risk", r"(execute|query)\s*\(\s*[\"'].*%\s*[\"']"),
            ("Insecure random", r"random\.(randint|random)\s*\(\s*\d+\s*,\s*\d+\s*\)"),
            ("Debug mode enabled", r"debug\s*=\s*True"),
        ]
        
        categories = categories or ["api_key", "password", "sql_injection", "random", "debug"]
        
        for path in self.project_path.rglob("*.py"):
            try:
                content = path.read_text()
                lines = content.split('\n')
                
                for i, line in enumerate(lines, 1):
                    for pattern_name, pattern_regex in security_patterns:
                        if pattern_name.lower() in [c.lower() for c in categories]:
                            if pattern_regex in line or (pattern_name.lower() in line.lower() and "regex" not in line.lower()):
                                issues.append(CodeIssue(
                                    issue_id=f"sec_{len(issues) + 1}",
                                    category=pattern_name,
                                    description=f"Potential {pattern_name} found",
                                    severity="high",
                                    location=str(path),
                                    line_number=i
                                ))
            except Exception:
                continue
        
        return issues
    
    async def assess_code_quality(self) -> CodeQualityReport:
        """
        Assess overall code quality.
        
        Returns:
            CodeQualityReport with findings
        """
        report = CodeQualityReport()
        files_analyzed = 0
        
        # Quality metrics
        total_lines = 0
        max_lines_per_file = 0
        issues_by_category = {}
        
        for path in self.project_path.rglob("*.py"):
            if path.is_file():
                try:
                    content = path.read_text()
                    lines = content.split('\n')
                    file_lines = len(lines)
                    total_lines += file_lines
                    max_lines_per_file = max(max_lines_per_file, file_lines)
                    files_analyzed += 1
                    
                    # Check for common issues
                    if file_lines > 400:
                        issues_by_category["large_file"] = issues_by_category.get("large_file", 0) + 1
                    
                    if "print(" in content and "debug" not in path.name:
                        issues_by_category["debug_statement"] = issues_by_category.get("debug_statement", 0) + 1
                    
                    if "pass" in lines:
                        issues_by_category["empty_blocks"] = issues_by_category.get("empty_blocks", 0) + 1
                        
                except Exception:
                    continue
        
        report.files_analyzed = files_analyzed
        report.issues_by_category = issues_by_category
        report.quality_score = max(0.0, min(100.0, 100 - len(issues_by_category) * 5))
        report.total_issues = sum(issues_by_category.values())
        
        return report
    
    async def find_related_code(self, query: str) -> List[Dict[str, str]]:
        """
        Find code related to a query.
        
        Args:
            query: Query to search for
            
        Returns:
            List of related code sections
        """
        results = []
        
        for path in self.project_path.rglob("*.py"):
            if path.is_file():
                try:
                    content = path.read_text()
                    lines = content.split('\n')
                    
                    for i, line in enumerate(lines):
                        if query.lower() in line.lower():
                            # Get context (3 lines before and after)
                            start = max(0, i - 3)
                            end = min(len(lines), i + 4)
                            context = lines[start:end]
                            
                            results.append({
                                "file": str(path),
                                "line": str(i + 1),
                                "context": "\n".join(context)
                            })
                except Exception:
                    continue
        
        return results
    
    def get_project_structure(self) -> Dict[str, Any]:
        """
        Get project structure overview.
        
        Returns:
            Project structure with file counts
        """
        structure = {
            "total_files": 0,
            "by_type": {},
            "directories": []
        }
        
        for item in self.project_path.iterdir():
            if item.is_dir():
                file_count = len(list(item.rglob("*"))) if item.is_dir() else 0
                structure["directories"].append({
                    "name": item.name,
                    "files": file_count
                })
            elif item.is_file():
                ext = item.suffix.lower()
                structure["by_type"][ext] = structure["by_type"].get(ext, 0) + 1
                structure["total_files"] += 1
        
        return structure
