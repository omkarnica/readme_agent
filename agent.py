"""LangGraph agent for analyzing code changes and generating README updates."""

from typing import List, Dict, Any, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from models import DiffAnalysis, READMEUpdate, AgentResponse
import json


class AgentState(TypedDict):
    """State for the LangGraph agent."""
    diff_data: List[Dict[str, Any]]
    current_readme: str
    analysis: List[DiffAnalysis]
    readme_updates: List[READMEUpdate]
    confidence_score: float
    recommendations: List[str]


class READMEAgent:
    """LangGraph agent for README analysis and generation."""
    
    def __init__(self):
        """Initialize the agent with Groq LLM."""
        from config import settings
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0.1,
            groq_api_key=settings.groq_api_key
        )
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("analyze_diff", self._analyze_diff)
        workflow.add_node("generate_readme_updates", self._generate_readme_updates)
        workflow.add_node("calculate_confidence", self._calculate_confidence)
        workflow.add_node("generate_recommendations", self._generate_recommendations)
        
        # Add edges
        workflow.set_entry_point("analyze_diff")
        workflow.add_edge("analyze_diff", "generate_readme_updates")
        workflow.add_edge("generate_readme_updates", "calculate_confidence")
        workflow.add_edge("calculate_confidence", "generate_recommendations")
        workflow.add_edge("generate_recommendations", END)
        
        return workflow.compile()
    
    def _analyze_diff(self, state: AgentState) -> AgentState:
        """Analyze the diff and extract relevant information."""
        diff_data = state["diff_data"]
        analysis = []
        
        for file_diff in diff_data:
            # Extract file information
            file_path = file_diff.get("filename", "unknown")
            patch = file_diff.get("patch", "")
            
            # Determine change type
            if file_diff.get("status") == "added":
                change_type = "added"
            elif file_diff.get("status") == "deleted":
                change_type = "deleted"
            else:
                change_type = "modified"
            
            # Count lines
            lines_added = patch.count("\n+") if patch else 0
            lines_removed = patch.count("\n-") if patch else 0
            
            # Use LLM to analyze content
            analysis_prompt = f"""
            Analyze this code change for documentation impact:
            
            File: {file_path}
            Change Type: {change_type}
            Patch:
            {patch[:2000]}  # Limit patch size
            
            Provide:
            1. A brief summary of what changed
            2. Whether this affects documentation (API changes, new features, etc.)
            3. Which README sections might need updates
            """
            
            response = self.llm.invoke([HumanMessage(content=analysis_prompt)])
            content = response.content
            
            # Parse LLM response (simplified)
            content_summary = self._extract_summary(content)
            doc_impact = self._extract_doc_impact(content)
            suggested_sections = self._extract_suggested_sections(content)
            
            analysis.append(DiffAnalysis(
                file_path=file_path,
                change_type=change_type,
                lines_added=lines_added,
                lines_removed=lines_removed,
                content_summary=content_summary,
                documentation_impact=doc_impact,
                suggested_readme_sections=suggested_sections
            ))
        
        state["analysis"] = analysis
        return state
    
    def _generate_readme_updates(self, state: AgentState) -> AgentState:
        """Generate specific README update suggestions."""
        analysis = state["analysis"]
        current_readme = state["current_readme"]
        readme_updates = []
        
        for diff_analysis in analysis:
            if diff_analysis.documentation_impact.lower() != "none":
                # Generate specific README updates for this change
                update_prompt = f"""
                Based on this code change analysis:
                
                File: {diff_analysis.file_path}
                Summary: {diff_analysis.content_summary}
                Impact: {diff_analysis.documentation_impact}
                Suggested Sections: {', '.join(diff_analysis.suggested_readme_sections)}
                
                Current README content:
                {current_readme[:1000]}  # Limit for context
                
                Generate specific README update suggestions. For each suggestion, provide:
                1. Section name
                2. Current content (if any)
                3. Suggested new content
                4. Reasoning
                5. Priority (high/medium/low)
                """
                
                response = self.llm.invoke([HumanMessage(content=update_prompt)])
                updates = self._parse_readme_updates(response.content)
                readme_updates.extend(updates)
        
        state["readme_updates"] = readme_updates
        return state
    
    def _calculate_confidence(self, state: AgentState) -> AgentState:
        """Calculate confidence score for the analysis."""
        analysis = state["analysis"]
        updates = state["readme_updates"]
        
        # Simple confidence calculation based on analysis quality
        total_changes = len(analysis)
        documented_changes = len([a for a in analysis if a.documentation_impact.lower() != "none"])
        high_priority_updates = len([u for u in updates if u.priority == "high"])
        
        if total_changes == 0:
            confidence = 0.0
        else:
            confidence = min(1.0, (documented_changes / total_changes) + (high_priority_updates * 0.1))
        
        state["confidence_score"] = confidence
        return state
    
    def _generate_recommendations(self, state: AgentState) -> AgentState:
        """Generate final recommendations."""
        analysis = state["analysis"]
        updates = state["readme_updates"]
        recommendations = []
        
        # Generate recommendations based on analysis
        if not analysis:
            recommendations.append("No code changes detected for analysis.")
        else:
            documented_changes = [a for a in analysis if a.documentation_impact.lower() != "none"]
            if documented_changes:
                recommendations.append(f"Found {len(documented_changes)} changes that require documentation updates.")
            
            high_priority = [u for u in updates if u.priority == "high"]
            if high_priority:
                recommendations.append(f"Priority: Update {len(high_priority)} high-priority sections first.")
            
            recommendations.append("Review all suggestions before applying to ensure accuracy.")
        
        state["recommendations"] = recommendations
        return state
    
    def _extract_summary(self, content: str) -> str:
        """Extract summary from LLM response."""
        # Simple extraction - in production, use more sophisticated parsing
        lines = content.split('\n')
        for line in lines:
            if 'summary' in line.lower() or 'changed' in line.lower():
                return line.strip()
        return content[:100] + "..." if len(content) > 100 else content
    
    def _extract_doc_impact(self, content: str) -> str:
        """Extract documentation impact from LLM response."""
        content_lower = content.lower()
        if 'api' in content_lower or 'interface' in content_lower:
            return "API changes detected"
        elif 'feature' in content_lower or 'new' in content_lower:
            return "New features added"
        elif 'fix' in content_lower or 'bug' in content_lower:
            return "Bug fixes"
        else:
            return "Minor changes"
    
    def _extract_suggested_sections(self, content: str) -> List[str]:
        """Extract suggested README sections from LLM response."""
        sections = []
        content_lower = content.lower()
        
        if 'installation' in content_lower or 'setup' in content_lower:
            sections.append("Installation")
        if 'usage' in content_lower or 'example' in content_lower:
            sections.append("Usage")
        if 'api' in content_lower or 'reference' in content_lower:
            sections.append("API Reference")
        if 'changelog' in content_lower or 'version' in content_lower:
            sections.append("Changelog")
        
        return sections if sections else ["General"]
    
    def _parse_readme_updates(self, content: str) -> List[READMEUpdate]:
        """Parse README update suggestions from LLM response."""
        # Simplified parsing - in production, use more sophisticated parsing
        updates = []
        
        # This is a simplified version - in production, you'd parse the LLM response more carefully
        lines = content.split('\n')
        current_section = None
        current_content = None
        suggested_content = None
        reasoning = ""
        priority = "medium"
        
        for line in lines:
            line = line.strip()
            if line.startswith('Section:'):
                current_section = line.replace('Section:', '').strip()
            elif line.startswith('Current:'):
                current_content = line.replace('Current:', '').strip()
            elif line.startswith('Suggested:'):
                suggested_content = line.replace('Suggested:', '').strip()
            elif line.startswith('Reasoning:'):
                reasoning = line.replace('Reasoning:', '').strip()
            elif line.startswith('Priority:'):
                priority = line.replace('Priority:', '').strip().lower()
        
        if current_section and suggested_content:
            updates.append(READMEUpdate(
                section=current_section,
                current_content=current_content,
                suggested_content=suggested_content,
                reasoning=reasoning,
                priority=priority
            ))
        
        return updates
    
    def process_diff(self, diff_data: List[Dict[str, Any]], current_readme: str = "") -> AgentResponse:
        """Process diff data and generate README updates."""
        initial_state = {
            "diff_data": diff_data,
            "current_readme": current_readme,
            "analysis": [],
            "readme_updates": [],
            "confidence_score": 0.0,
            "recommendations": []
        }
        
        final_state = self.graph.invoke(initial_state)
        
        return AgentResponse(
            analysis=final_state["analysis"],
            readme_updates=final_state["readme_updates"],
            confidence_score=final_state["confidence_score"],
            recommendations=final_state["recommendations"]
        )
