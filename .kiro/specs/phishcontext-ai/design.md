# Design Document

## Overview

PhishContext AI is a web-based application that leverages Large Language Models (LLMs) to provide rapid, intelligent analysis of phishing emails. The system follows a client-server architecture with a React frontend, Python backend, and integration with external AI services. The design prioritizes speed, security, and usability for SOC analysts working in high-pressure environments.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    A[React Frontend] --> B[Python Backend API]
    B --> C[LLM Service Provider]
    B --> D[IOC Extraction Engine]
    B --> E[Email Parser]
    C --> F[OpenAI/Anthropic/Google API]
    D --> G[VirusTotal Integration]
    
    subgraph "Security Layer"
        H[Input Validation]
        I[Data Sanitization]
        J[Secure Communication]
    end
    
    B --> H
    B --> I
    B --> J
```

### Technology Stack

**Frontend:**
- React 18+ with TypeScript for type safety
- Tailwind CSS for responsive, clean UI design
- Axios for HTTP client communication
- React Query for state management and caching

**Backend:**
- FastAPI (Python) for high-performance async API
- Pydantic for data validation and serialization
- httpx for async HTTP client operations
- python-multipart for handling file uploads

**External Services:**
- Primary LLM: OpenAI GPT-4 or Anthropic Claude
- Fallback LLM: Google Gemini (for redundancy)
- IOC Enrichment: VirusTotal API integration

## Components and Interfaces

### Frontend Components

#### EmailAnalysisForm
- **Purpose:** Main input interface for email content
- **Props:** None (stateful component)
- **State:** 
  - `emailContent: string` - Raw email text
  - `isAnalyzing: boolean` - Loading state
  - `analysisResult: AnalysisResult | null` - API response
- **Methods:**
  - `handleSubmit()` - Validates input and calls API
  - `clearForm()` - Resets form state

#### AnalysisResults
- **Purpose:** Displays AI analysis results in organized sections
- **Props:** 
  - `result: AnalysisResult` - Analysis data from API
- **Sections:**
  - Intent classification with confidence
  - Deception indicators list
  - Risk score visualization
  - IOC extraction results

#### IOCList
- **Purpose:** Renders extracted IOCs with VirusTotal links
- **Props:**
  - `iocs: IOC[]` - Array of extracted indicators
- **Features:**
  - Categorized display (URLs, IPs, Domains)
  - Direct VirusTotal integration links
  - Copy-to-clipboard functionality

### Backend API Endpoints

#### POST /api/analyze
- **Purpose:** Main analysis endpoint
- **Input:** `EmailAnalysisRequest`
- **Output:** `AnalysisResult`
- **Processing Flow:**
  1. Input validation and sanitization
  2. Email parsing and header extraction
  3. IOC extraction using regex patterns
  4. LLM API call with engineered prompt
  5. Response parsing and validation
  6. Result compilation and return

#### GET /api/health
- **Purpose:** Health check endpoint
- **Output:** System status and API availability

### Core Services

#### EmailParser
```python
class EmailParser:
    def parse_headers(self, raw_email: str) -> EmailHeaders
    def extract_body(self, raw_email: str) -> str
    def validate_email_format(self, raw_email: str) -> bool
```

#### IOCExtractor
```python
class IOCExtractor:
    def extract_urls(self, content: str) -> List[str]
    def extract_ips(self, content: str) -> List[str]
    def extract_domains(self, content: str) -> List[str]
    def generate_vt_links(self, iocs: List[str]) -> List[IOCLink]
```

#### LLMAnalyzer
```python
class LLMAnalyzer:
    def __init__(self, provider: str, api_key: str)
    def analyze_email(self, email_data: EmailData) -> AnalysisResult
    def build_analysis_prompt(self, email_data: EmailData) -> str
    def parse_llm_response(self, response: str) -> AnalysisResult
```

## Data Models

### Core Data Structures

```typescript
interface EmailAnalysisRequest {
  emailContent: string;
  analysisOptions?: {
    includeIOCs: boolean;
    confidenceThreshold: number;
  };
}

interface AnalysisResult {
  intent: {
    primary: string;
    confidence: 'High' | 'Medium' | 'Low';
    alternatives?: string[];
  };
  deceptionIndicators: DeceptionIndicator[];
  riskScore: {
    score: number; // 1-10
    confidence: 'High' | 'Medium' | 'Low';
    reasoning: string;
  };
  iocs: {
    urls: IOCItem[];
    ips: IOCItem[];
    domains: IOCItem[];
  };
  processingTime: number;
  timestamp: string;
}

interface DeceptionIndicator {
  type: 'spoofing' | 'urgency' | 'authority' | 'suspicious_links' | 'grammar';
  description: string;
  evidence: string;
  severity: 'High' | 'Medium' | 'Low';
}

interface IOCItem {
  value: string;
  type: 'url' | 'ip' | 'domain';
  vtLink: string;
  context?: string;
}
```

### LLM Prompt Engineering

#### System Prompt Template
```
You are a cybersecurity expert specializing in phishing email analysis. Analyze the provided email and respond with a JSON object containing:

1. Intent classification (credential_theft, wire_transfer, malware_delivery, reconnaissance, other)
2. Deception indicators with specific evidence
3. Risk score (1-10) with confidence level and reasoning
4. Key observations about sender, content, and technical indicators

Focus on social engineering tactics, linguistic patterns, and technical red flags. Be specific and cite evidence from the email content.

Email to analyze:
{email_content}

Respond only with valid JSON in this format:
{json_schema}
```

## Error Handling

### Frontend Error Handling
- Network connectivity issues with retry mechanism
- Invalid email format validation with user feedback
- API timeout handling with progress indicators
- Graceful degradation when services are unavailable

### Backend Error Handling
- LLM API failures with fallback provider switching
- Rate limiting with queue management
- Input validation with detailed error messages
- Logging and monitoring for debugging

### Error Response Format
```json
{
  "error": {
    "code": "ANALYSIS_FAILED",
    "message": "Unable to analyze email content",
    "details": "LLM service temporarily unavailable",
    "retryable": true
  }
}
```

## Testing Strategy

### Unit Testing
- **Frontend:** Jest + React Testing Library
  - Component rendering and interaction
  - State management and API integration
  - Form validation and error handling

- **Backend:** pytest + FastAPI TestClient
  - API endpoint functionality
  - Email parsing accuracy
  - IOC extraction validation
  - LLM response parsing

### Integration Testing
- End-to-end email analysis workflow
- LLM API integration with mock responses
- VirusTotal link generation
- Error handling across service boundaries

### Performance Testing
- Concurrent user load testing (10+ simultaneous analyses)
- LLM API response time measurement
- Memory usage monitoring during processing
- Frontend responsiveness under load

### Security Testing
- Input sanitization validation
- XSS prevention in email content display
- API authentication and authorization
- Data handling and privacy compliance

### Test Data Strategy
- Curated set of real-world phishing examples (sanitized)
- Edge cases: malformed emails, extremely long content
- Various phishing types: credential theft, BEC, malware
- Performance test cases with concurrent requests

## Code Organization and File Structure

### File Size Guidelines
- **Maximum file size:** 300-400 lines of code per file
- **Single responsibility:** Each file should have one clear purpose
- **Modular design:** Break large components into smaller, focused modules

### Frontend File Structure
```
src/
├── components/
│   ├── EmailAnalysisForm/
│   │   ├── EmailAnalysisForm.tsx (300-350 lines)
│   │   ├── EmailAnalysisForm.types.ts (50-100 lines)
│   │   └── EmailAnalysisForm.test.tsx (200-300 lines)
│   ├── AnalysisResults/
│   │   ├── AnalysisResults.tsx (250-300 lines)
│   │   ├── IntentDisplay.tsx (150-200 lines)
│   │   ├── DeceptionIndicators.tsx (200-250 lines)
│   │   └── RiskScoreDisplay.tsx (100-150 lines)
│   └── IOCList/
│       ├── IOCList.tsx (200-250 lines)
│       ├── IOCItem.tsx (100-150 lines)
│       └── IOCCategories.tsx (150-200 lines)
├── services/
│   ├── api.ts (200-300 lines)
│   ├── emailAnalysis.ts (250-350 lines)
│   └── errorHandling.ts (150-200 lines)
├── types/
│   ├── analysis.types.ts (200-300 lines)
│   ├── api.types.ts (150-250 lines)
│   └── common.types.ts (100-200 lines)
└── utils/
    ├── validation.ts (200-300 lines)
    ├── formatting.ts (150-250 lines)
    └── constants.ts (100-150 lines)
```

### Backend File Structure
```
app/
├── api/
│   ├── routes/
│   │   ├── analysis.py (300-400 lines)
│   │   └── health.py (50-100 lines)
│   └── dependencies.py (150-200 lines)
├── core/
│   ├── config.py (200-300 lines)
│   ├── security.py (250-350 lines)
│   └── exceptions.py (150-200 lines)
├── services/
│   ├── email_parser.py (300-400 lines)
│   ├── ioc_extractor.py (350-400 lines)
│   ├── llm_analyzer.py (400 lines)
│   └── prompt_builder.py (250-300 lines)
├── models/
│   ├── analysis_models.py (300-350 lines)
│   ├── email_models.py (200-250 lines)
│   └── response_models.py (200-300 lines)
└── utils/
    ├── validators.py (250-300 lines)
    ├── formatters.py (200-250 lines)
    └── helpers.py (200-300 lines)
```

### Refactoring Guidelines
- **Component splitting:** When a React component exceeds 300 lines, extract sub-components
- **Service separation:** Split large service classes into focused, single-purpose modules
- **Utility functions:** Group related utilities but keep files under 400 lines
- **Type definitions:** Separate complex type definitions into dedicated files
- **Test organization:** Mirror source structure with focused test files

## Security Considerations

### Data Protection
- No persistent storage of email content
- Memory clearing after processing
- Encrypted communication with external APIs
- Sanitization of sensitive information in logs

### Input Validation
- Email content size limits (max 1MB)
- Malicious content detection and sanitization
- Rate limiting per IP address
- CORS configuration for frontend security

### API Security
- Environment-based API key management
- Request/response logging without sensitive data
- Timeout configurations for external services
- Error message sanitization to prevent information leakage