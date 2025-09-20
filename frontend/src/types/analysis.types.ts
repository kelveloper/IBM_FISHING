/**
 * Core analysis types for Sentinel
 */

export type ConfidenceLevel = 'High' | 'Medium' | 'Low';

export type IntentType = 
  | 'credential_theft'
  | 'wire_transfer'
  | 'malware_delivery'
  | 'reconnaissance'
  | 'other';

export type DeceptionIndicatorType = 
  | 'spoofing'
  | 'urgency'
  | 'authority'
  | 'suspicious_links'
  | 'grammar';

export type IOCType = 'url' | 'ip' | 'domain';

export type SeverityLevel = 'High' | 'Medium' | 'Low';

export interface EmailAnalysisRequest {
  emailContent: string;
  analysisOptions?: {
    includeIOCs: boolean;
    confidenceThreshold: number;
  };
}

export interface DeceptionIndicator {
  type: DeceptionIndicatorType;
  description: string;
  evidence: string;
  severity: SeverityLevel;
}

export interface IOCItem {
  value: string;
  type: IOCType;
  vtLink: string;
  context?: string;
}

export interface AnalysisResult {
  intent: {
    primary: IntentType;
    confidence: ConfidenceLevel;
    alternatives?: IntentType[];
  };
  deceptionIndicators: DeceptionIndicator[];
  riskScore: {
    score: number; // 1-10
    confidence: ConfidenceLevel;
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