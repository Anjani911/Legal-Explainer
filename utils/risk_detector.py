"""
Risk detection utilities for identifying problematic clauses in contracts
"""

import re
from typing import List, Dict, Tuple
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class RiskLevel(Enum):
    """Risk level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RiskDetector:
    """Detects risk clauses in contract text using regex patterns"""
    
    def __init__(self):
        self.risk_patterns = self._initialize_risk_patterns()
    
    def _initialize_risk_patterns(self) -> Dict[str, Dict]:
        """
        Initialize regex patterns for different types of risks
        
        Returns:
            Dictionary of risk patterns organized by category
        """
        return {
            'penalties_fines': {
                'patterns': [
                    r'(?:penalty|fine|charge|fee).*?(?:\$[\d,]+|\d+%|percent)',
                    r'(?:late|overdue|delinquent).*?(?:fee|charge|penalty)',
                    r'(?:breach|default).*?(?:penalty|fine|damage|liquidated)',
                    r'(?:liquidated|punitive).*?damage',
                    r'(?:interest|compound).*?(?:penalty|charge)',
                    r'(?:additional|extra).*?(?:fee|charge|cost)',
                    r'(?:forfeit|forfeiture).*?(?:deposit|payment|amount)',
                    r'(?:acceleration|accelerate).*?(?:payment|debt|amount)',
                ],
                'risk_level': RiskLevel.HIGH,
                'description': 'Financial penalties, fines, or charges'
            },
            
            'auto_renewal': {
                'patterns': [
                    r'(?:automatic|auto).*?(?:renew|renewal|extend|extension)',
                    r'(?:renew|extend).*?(?:automatic|automatically)',
                    r'(?:shall|will).*?(?:renew|extend).*?(?:unless|until)',
                    r'(?:continuous|perpetual).*?(?:term|agreement|contract)',
                    r'(?:evergreen|rolling).*?(?:clause|provision|term)',
                    r'(?:successive|additional).*?(?:period|term).*?(?:unless|until)',
                    r'notice.*?(?:not|fail).*?(?:renew|terminate|cancel)',
                    r'(?:opt.out|opt out).*?(?:notice|period|deadline)',
                ],
                'risk_level': RiskLevel.MEDIUM,
                'description': 'Automatic renewal clauses'
            },
            
            'termination_cancellation': {
                'patterns': [
                    r'(?:no|cannot|may not|shall not).*?(?:terminate|cancel)',
                    r'(?:irrevocable|binding|permanent)',
                    r'(?:minimum|required).*?(?:term|period|duration)',
                    r'(?:early|premature).*?(?:termination|cancellation).*?(?:fee|penalty)',
                    r'(?:notice).*?(?:\d+).*?(?:days|months|years).*?(?:terminate|cancel)',
                    r'(?:cause|breach|default).*?(?:only|sole).*?(?:terminate|cancel)',
                    r'(?:difficult|hard|impossible).*?(?:terminate|cancel|exit)',
                    r'(?:lock.in|locked|binding).*?(?:period|term|contract)',
                ],
                'risk_level': RiskLevel.HIGH,
                'description': 'Restrictive termination or cancellation terms'
            },
            
            'liability_indemnification': {
                'patterns': [
                    r'(?:unlimited|unrestricted).*?(?:liability|damages)',
                    r'(?:indemnify|indemnification|hold harmless).*?(?:all|any|unlimited)',
                    r'(?:consequential|indirect|punitive).*?(?:damages|liability)',
                    r'(?:attorney|legal).*?(?:fees|costs).*?(?:responsible|liable)',
                    r'(?:defend|defense).*?(?:all|any).*?(?:claims|suits|actions)',
                    r'(?:personal|individual).*?(?:guarantee|liability)',
                    r'(?:joint|several).*?(?:liability|responsible)',
                ],
                'risk_level': RiskLevel.CRITICAL,
                'description': 'Extensive liability or indemnification obligations'
            },
            
            'intellectual_property': {
                'patterns': [
                    r'(?:assign|transfer).*?(?:all|any).*?(?:ip|intellectual property|rights)',
                    r'(?:work for hire|work.for.hire)',
                    r'(?:derivative|based).*?(?:work|creation)',
                    r'(?:exclusive|sole).*?(?:license|right|ownership)',
                    r'(?:perpetual|permanent).*?(?:license|right)',
                    r'(?:waive|surrender).*?(?:moral|attribution).*?(?:rights|claims)',
                ],
                'risk_level': RiskLevel.HIGH,
                'description': 'Intellectual property assignment or licensing risks'
            },
            
            'confidentiality_data': {
                'patterns': [
                    r'(?:perpetual|permanent|indefinite).*?(?:confidentiality|nda)',
                    r'(?:broad|extensive|unlimited).*?(?:confidential|proprietary)',
                    r'(?:personal|sensitive).*?(?:data|information).*?(?:share|disclose)',
                    r'(?:third.party|third party).*?(?:access|share|disclose)',
                    r'(?:retain|keep|store).*?(?:indefinitely|permanently)',
                ],
                'risk_level': RiskLevel.MEDIUM,
                'description': 'Confidentiality or data handling concerns'
            },
            
            'governing_law_jurisdiction': {
                'patterns': [
                    r'(?:foreign|international).*?(?:jurisdiction|law|court)',
                    r'(?:waive|surrender).*?(?:jury|trial|hearing)',
                    r'(?:arbitration|mediation).*?(?:binding|mandatory|required)',
                    r'(?:venue|jurisdiction).*?(?:inconvenient|distant|remote)',
                    r'(?:class action|collective).*?(?:waive|prohibited|forbidden)',
                ],
                'risk_level': RiskLevel.MEDIUM,
                'description': 'Unfavorable legal jurisdiction or dispute resolution'
            },
            
            'payment_financial': {
                'patterns': [
                    r'(?:advance|upfront|prepay).*?(?:payment|fee|cost)',
                    r'(?:non.refundable|nonrefundable|no refund)',
                    r'(?:variable|fluctuating|changing).*?(?:rate|price|fee)',
                    r'(?:unlimited|uncapped).*?(?:expense|cost|liability)',
                    r'(?:compound|compounding).*?(?:interest|rate)',
                    r'(?:personal|individual).*?(?:guarantee|security|collateral)',
                ],
                'risk_level': RiskLevel.MEDIUM,
                'description': 'Unfavorable payment or financial terms'
            }
        }
    
    def detect_risks(self, text: str) -> List[Dict[str, any]]:
        """
        Detect all risk clauses in the provided text
        
        Args:
            text: Contract text to analyze
            
        Returns:
            List of detected risks with details
        """
        detected_risks = []
        text_lower = text.lower()
        
        for risk_category, risk_info in self.risk_patterns.items():
            patterns = risk_info['patterns']
            risk_level = risk_info['risk_level']
            description = risk_info['description']
            
            category_matches = []
            
            for pattern in patterns:
                matches = list(re.finditer(pattern, text_lower, re.IGNORECASE))
                
                for match in matches:
                    # Get context around the match
                    start = max(0, match.start() - 100)
                    end = min(len(text), match.end() + 100)
                    context = text[start:end].strip()
                    
                    category_matches.append({
                        'matched_text': match.group(0),
                        'context': context,
                        'position': match.start(),
                        'pattern': pattern
                    })
            
            if category_matches:
                detected_risks.append({
                    'category': risk_category,
                    'risk_level': risk_level.value,
                    'description': description,
                    'matches': category_matches,
                    'match_count': len(category_matches)
                })
        
        # Sort by risk level priority
        risk_priority = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        detected_risks.sort(key=lambda x: risk_priority.get(x['risk_level'], 4))
        
        return detected_risks
    
    def analyze_clause_risk(self, clause_content: str) -> Dict[str, any]:
        """
        Analyze a specific clause for risks
        
        Args:
            clause_content: Text content of the clause
            
        Returns:
            Risk analysis for the clause
        """
        risks = self.detect_risks(clause_content)
        
        # Calculate overall risk score
        risk_score = 0
        risk_weights = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        
        for risk in risks:
            weight = risk_weights.get(risk['risk_level'], 0)
            risk_score += weight * risk['match_count']
        
        # Determine overall risk level
        if risk_score >= 10:
            overall_risk = 'critical'
        elif risk_score >= 6:
            overall_risk = 'high'
        elif risk_score >= 3:
            overall_risk = 'medium'
        elif risk_score >= 1:
            overall_risk = 'low'
        else:
            overall_risk = 'none'
        
        return {
            'risks': risks,
            'risk_score': risk_score,
            'overall_risk_level': overall_risk,
            'risk_count': len(risks),
            'has_risks': len(risks) > 0
        }
    
    def get_risk_summary(self, all_risks: List[Dict[str, any]]) -> Dict[str, any]:
        """
        Generate a summary of all detected risks
        
        Args:
            all_risks: List of all detected risks
            
        Returns:
            Risk summary statistics
        """
        if not all_risks:
            return {
                'total_risks': 0,
                'risk_distribution': {},
                'most_common_category': None,
                'highest_risk_level': 'none'
            }
        
        # Count risks by level
        risk_distribution = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        category_counts = {}
        
        for risk in all_risks:
            risk_level = risk['risk_level']
            category = risk['category']
            
            risk_distribution[risk_level] += 1
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # Find most common category
        most_common_category = max(category_counts.items(), key=lambda x: x[1])[0] if category_counts else None
        
        # Find highest risk level
        highest_risk_level = 'none'
        for level in ['critical', 'high', 'medium', 'low']:
            if risk_distribution[level] > 0:
                highest_risk_level = level
                break
        
        return {
            'total_risks': len(all_risks),
            'risk_distribution': risk_distribution,
            'most_common_category': most_common_category,
            'highest_risk_level': highest_risk_level,
            'category_breakdown': category_counts
        }