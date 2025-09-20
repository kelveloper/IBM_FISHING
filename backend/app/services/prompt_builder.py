"""
Prompt building service for LLM analysis
"""
import json
from typing import Dict, Any
from ..models.analysis_models import (
    IntentType, 
    DeceptionIndicatorType, 
    ConfidenceLevel, 
    SeverityLevel,
    IOCType
)


class PromptBuilder:
    """Builds comprehensive prompts for phishing email analysis"""
    
    def __init__(self):
        self.system_prompt = self._build_system_prompt()
        self.json_schema = self._build_json_schema()
    
    def build_analysis_prompt(self, email_content: str, email_headers: Dict[str, Any] = None) -> str:
        """
        Build optimized analysis prompt for faster processing
        
        Args:
            email_content: Raw email content to analyze
            email_headers: Parsed email headers (optional)
            
        Returns:
            Optimized prompt string for LLM analysis
        """
        # Optimize email content for speed
        optimized_content = self._optimize_email_content(email_content)
        
        # Build minimal header context
        header_context = ""
        if email_headers:
            header_context = self._build_minimal_header_context(email_headers)
        
        # Build streamlined prompt for faster processing
        prompt = f"""Analyze this email for phishing. Respond with JSON only:

{optimized_content}{header_context}

Required JSON format:
{self._get_compact_schema()}"""
        
        return prompt
    
    def _build_system_prompt(self) -> str:
        """Build optimized system prompt for faster processing"""
        return """Cybersecurity expert: analyze email for phishing. Focus on:
- Intent: credential_theft, wire_transfer, malware_delivery, reconnaissance, other
- Deception: spoofing, urgency, authority, suspicious_links, grammar
- Risk: 1-10 score with reasoning
Provide specific evidence. Respond JSON only."""

    def _build_json_schema(self) -> str:
        """Build the JSON schema template for LLM responses"""
        schema = {
            "intent": {
                "primary": f"One of: {', '.join([intent.value for intent in IntentType])}",
                "confidence": f"One of: {', '.join([conf.value for conf in ConfidenceLevel])}",
                "alternatives": ["Optional array of alternative intent types"]
            },
            "deception_indicators": [
                {
                    "type": f"One of: {', '.join([dec.value for dec in DeceptionIndicatorType])}",
                    "description": "Brief description of the deception technique",
                    "evidence": "Specific text or element from the email that demonstrates this indicator",
                    "severity": f"One of: {', '.join([sev.value for sev in SeverityLevel])}"
                }
            ],
            "risk_score": {
                "score": "Integer from 1-10",
                "confidence": f"One of: {', '.join([conf.value for conf in ConfidenceLevel])}",
                "reasoning": "Detailed explanation of the risk score assessment"
            }
        }
        
        return json.dumps(schema, indent=2)
    
    def _format_headers(self, headers: Dict[str, Any]) -> str:
        """Format email headers for inclusion in prompt"""
        if not headers:
            return "No headers available"
        
        # Focus on security-relevant headers
        important_headers = [
            'From', 'To', 'Subject', 'Date', 'Reply-To', 'Return-Path',
            'Received', 'Message-ID', 'X-Originating-IP', 'Authentication-Results',
            'DKIM-Signature', 'SPF', 'DMARC'
        ]
        
        formatted_headers = []
        for header in important_headers:
            if header in headers:
                value = headers[header]
                if isinstance(value, list):
                    value = '; '.join(str(v) for v in value)
                formatted_headers.append(f"{header}: {value}")
        
        # Add any other headers not in the important list
        for header, value in headers.items():
            if header not in important_headers:
                if isinstance(value, list):
                    value = '; '.join(str(v) for v in value)
                formatted_headers.append(f"{header}: {value}")
        
        return '\n'.join(formatted_headers)
    
    def _optimize_email_content(self, email_content: str) -> str:
        """
        Optimize email content for faster LLM processing
        Removes redundant information while preserving analysis-critical elements
        """
        import re
        
        # Aggressive truncation for speed (6000 chars max)
        max_length = 6000
        if len(email_content) > max_length:
            # Prioritize important content
            lines = email_content.split('\n')
            important_lines = []
            current_length = 0
            
            for line in lines:
                line_lower = line.lower()
                # Keep headers, URLs, and body content
                if (any(h in line_lower for h in ['from:', 'to:', 'subject:', 'reply-to:']) or
                    'http' in line_lower or 'www.' in line_lower or
                    (len(line.strip()) > 0 and current_length < max_length * 0.8)):
                    
                    important_lines.append(line)
                    current_length += len(line)
                    
                    if current_length > max_length:
                        break
            
            email_content = '\n'.join(important_lines)[:max_length] + "\n[Truncated]"
        
        # Clean up excessive whitespace
        email_content = re.sub(r'\n\s*\n\s*\n', '\n\n', email_content)
        email_content = re.sub(r'[ \t]+', ' ', email_content)
        
        return email_content.strip()
    
    def _build_minimal_header_context(self, headers: Dict[str, Any]) -> str:
        """Build minimal header context for faster processing"""
        critical_headers = ['From', 'Subject', 'Reply-To']
        header_parts = []
        
        for header in critical_headers:
            if header in headers and headers[header]:
                value = str(headers[header])[:100]  # Truncate long values
                header_parts.append(f"{header}: {value}")
        
        return f"\nHeaders: {'; '.join(header_parts)}" if header_parts else ""
    
    def _get_compact_schema(self) -> str:
        """Get compact JSON schema for faster processing"""
        return """{
  "intent": {"primary": "credential_theft|wire_transfer|malware_delivery|reconnaissance|other", "confidence": "high|medium|low"},
  "deception_indicators": [{"type": "spoofing|urgency|authority|suspicious_links|grammar", "description": "brief", "evidence": "specific text", "severity": "high|medium|low"}],
  "risk_score": {"score": 1-10, "confidence": "high|medium|low", "reasoning": "brief"}
}"""
    
    def validate_response_format(self, response_text: str) -> bool:
        """
        Fast validation of LLM response format
        Optimized for speed with minimal checks
        
        Args:
            response_text: Raw response from LLM
            
        Returns:
            True if response is valid JSON with required fields
        """
        try:
            data = json.loads(response_text)
            
            # Quick structural validation
            return (
                isinstance(data, dict) and
                'intent' in data and 'deception_indicators' in data and 'risk_score' in data and
                isinstance(data['intent'], dict) and 'primary' in data['intent'] and
                isinstance(data['risk_score'], dict) and 'score' in data['risk_score'] and
                isinstance(data['risk_score']['score'], int) and
                1 <= data['risk_score']['score'] <= 10
            )
            
        except (json.JSONDecodeError, KeyError, TypeError):
            return False
    
    def extract_json_from_response(self, response: str) -> str:
        """
        Fast JSON extraction from LLM response
        
        Args:
            response: Raw LLM response
            
        Returns:
            Extracted JSON string
        """
        # Quick JSON boundary detection
        start = response.find('{')
        if start == -1:
            return response.strip()
        
        # Find matching closing brace
        brace_count = 0
        end = start
        
        for i, char in enumerate(response[start:], start):
            if char == '{':
                brace_count += 1
            elif char == '}':
                brace_count -= 1
                if brace_count == 0:
                    end = i + 1
                    break
        
        return response[start:end] if end > start else response.strip()