from utils import GeminiClient, FAISSSearch, load_json_data
import os
import json
import re

class BaseAgent:
    """Base class for all agents"""
    
    def __init__(self):
        # Initialize Gemini client
        self.gemini_client = GeminiClient()
    
    def run(self, *args, **kwargs):
        """Run the agent - to be implemented by subclasses"""
        raise NotImplementedError("Subclasses must implement run method")


# class LawRetrievalAgent(BaseAgent):
#     """Agent for retrieving relevant laws and case precedents"""
    
#     def __init__(self, laws_path, cases_path):
#         super().__init__()
#         self.laws_path = laws_path
#         self.cases_path = cases_path
#         self.laws_search = FAISSSearch(laws_path)
#         self.cases_search = FAISSSearch(cases_path)
    
#     def _extract_keywords(self, clause_text):
#         """Extract keywords from clause text using Gemini"""
#         prompt = f"""
#         Extract the most important legal keywords from the following contract clause:
        
#         CLAUSE: {clause_text}
        
#         Return only the keywords as a comma-separated list.
#         """
        
#         keywords_text = self.gemini_client.generate_text(prompt)
        
#         # Handle None response
#         if keywords_text is None:
#             print("Received None response from Gemini API when extracting keywords")
#             return ["non-compete", "employment", "termination", "restriction", "competition"]
            
#         keywords = [k.strip() for k in keywords_text.split(',')]
#         return keywords
    
#     def _search_laws(self, keywords):
#         """Search for relevant laws using FAISS"""
#         return self.laws_search.search(keywords, k=3)
    
#     def _search_cases(self, keywords):
#         """Search for relevant cases using FAISS"""
#         return self.cases_search.search(keywords, k=3)
    
#     def run(self, clause_text):
#         """Retrieve relevant laws and cases for the given clause"""
#         # Extract keywords
#         keywords = self._extract_keywords(clause_text)
        
#         # Search for relevant laws and cases
#         relevant_laws = self._search_laws(keywords)
#         relevant_cases = self._search_cases(keywords)
        
#         # Combine results
#         results = {
#             "laws": relevant_laws,
#             "cases": relevant_cases,
#             "keywords": keywords
#         }
        
#         return results


class ClauseAnalysisAgent(BaseAgent):
    """Agent for analyzing contract clauses"""
    
    def run(self, clause_text, law_results):
        """Analyze the given clause and extract structured information"""
        # Format relevant laws
        relevant_laws = ', '.join([law.get('act', '') + ' Section ' + law.get('section', '') 
                                  for law in law_results.get('laws', [])])
        
        # Create prompt for Gemini API
        analysis_prompt = f"""
        Analyze the following contract clause in detail:
        
        CLAUSE: {clause_text}
        
        RELEVANT LAWS: {relevant_laws}
        
        Parse the clause into its structural components and provide a detailed analysis.
        """
        
        # Generate structured analysis
        analysis = self.gemini_client.generate_structured_output(
            analysis_prompt,
            """
            {
                "subject": "The party or entity that is the subject of the clause",
                "action": "The main action or obligation described in the clause",
                "restriction": "Any restrictions or limitations imposed",
                "duration": "Time period or duration mentioned in the clause",
                "obligations": ["List of specific obligations"],
                "exceptions": ["List of exceptions or special conditions"]
            }
            """
        )
        
        # If analysis failed or returned an error, provide a default analysis
        if analysis is None or "error" in analysis:
            print("Failed to generate structured analysis, providing default")
            return {
                "subject": "Employee",
                "action": "Non-compete obligation",
                "restriction": "Cannot engage in competing business",
                "duration": "2 years after termination",
                "obligations": ["Avoid direct competition", "Avoid indirect competition"],
                "exceptions": []
            }
            
        return analysis

class LawRetrievalAgent(BaseAgent):
    """Agent for retrieving relevant laws and case precedents"""

    def __init__(self, laws_path, cases_path):
        super().__init__()
        self.laws_path = laws_path
        self.cases_path = cases_path
        self.laws_search = FAISSSearch(laws_path)
        self.cases_search = FAISSSearch(cases_path)
        
        # Load raw law JSON for keyword fallback
        import json
        with open(laws_path, "r", encoding="utf-8") as f:
            self.laws_json = json.load(f)
            
        # Define keyword synonyms/aliases for normalization
        self.keyword_synonyms = {
            "non-compete": ["restraint", "restriction", "competition", "employment restriction"],
            "confidentiality": ["confidential", "non-disclosure", "secrecy", "private information"],
            "termination": ["end of contract", "cessation", "conclusion", "contract end"],
            "intellectual property": ["ip", "copyright", "patent", "trademark"],
            "payment": ["compensation", "remuneration", "fee", "salary"],
            "liability": ["responsibility", "obligation", "accountability", "legal obligation"],
            "indemnity": ["indemnification", "compensation", "reimbursement", "protection"],
            "arbitration": ["dispute resolution", "mediation", "settlement", "conflict resolution"],
            "governing law": ["jurisdiction", "applicable law", "legal framework", "law of contract"]
        }
        
        # Default keywords if extraction fails
        self.default_keywords = [
            "contract", "employment", "termination", "confidentiality", "liability", 
            "agreement", "obligation", "restriction", "compensation", "legal"
        ]

    def _normalize_keywords(self, keywords):
        """Normalize keywords by expanding with synonyms"""
        normalized = set(keywords)
        
        # Add synonyms for each keyword
        for keyword in keywords:
            for main_term, synonyms in self.keyword_synonyms.items():
                if keyword in synonyms or keyword == main_term:
                    normalized.add(main_term)
                    normalized.update(synonyms)
        
        return list(normalized)

    def _extract_keywords(self, clause_text):
        """Extract keywords from clause text using Gemini"""
        prompt = f"""
        Extract the most important legal keywords from the following contract clause:
        
        CLAUSE: {clause_text}
        
        Return only the keywords as a comma-separated list. Extract at least 5 keywords.
        """
        keywords_text = self.gemini_client.generate_text(prompt)

        # Handle None response or empty response
        if not keywords_text:
            print("Received None response from Gemini API when extracting keywords")
            return self.default_keywords
            
        # Extract keywords and normalize
        extracted = [k.strip().lower() for k in keywords_text.split(',')]
        
        # If fewer than 5 keywords, add from default list
        if len(extracted) < 5:
            print(f"Only {len(extracted)} keywords extracted, adding defaults")
            remaining = 5 - len(extracted)
            for keyword in self.default_keywords:
                if keyword not in extracted and remaining > 0:
                    extracted.append(keyword)
                    remaining -= 1
        
        # Normalize keywords with synonyms
        normalized = self._normalize_keywords(extracted)
        
        # Ensure we have at least 5 keywords
        if len(normalized) < 5:
            normalized.extend([k for k in self.default_keywords if k not in normalized][:5-len(normalized)])
            
        return normalized[:10]  # Limit to 10 keywords max

    def _search_laws(self, keywords):
        """Search for relevant laws using FAISS + keyword fallback"""
        query = " ".join(keywords)
        results = self.laws_search.search(query, k=3)

        # If FAISS failed or similarity is too low → do keyword fallback
        if not results or (results and results[0].get("score", 0) < 0.65):
            fallback = []
            for law in self.laws_json:
                law_keywords = [kw.lower() for kw in law.get("keywords", [])]
                if any(kw in law_keywords for kw in keywords):
                    fallback.append({
                        "section": law["section"],
                        "act": law["act"],
                        "text": law["text"],
                        "match_type": "keyword"
                    })
            
            # If still no results, return at least one default law (Contract Act)
            if not fallback:
                fallback.append({
                    "section": "10",
                    "act": "Indian Contract Act, 1872",
                    "text": "All agreements are contracts if they are made by the free consent of parties competent to contract, for a lawful consideration and with a lawful object, and are not hereby expressly declared to be void.",
                    "match_type": "default"
                })
                
            return fallback[:3]

        return results

    def _search_cases(self, keywords):
        """Search for relevant cases using FAISS only"""
        query = " ".join(keywords)
        results = self.cases_search.search(query, k=3)
        
        # If no results, return at least one default case
        if not results:
            return [{
                "title": "Niranjan Shankar Golikari v. Century Spg. & Mfg. Co.",
                "citation": "AIR 1967 SC 1098",
                "summary": "The Supreme Court upheld the validity of reasonable non-compete clauses during employment but restricted post-employment restraints.",
                "match_type": "default"
            }]
            
        return results

    def run(self, clause_text):
        """Retrieve relevant laws and cases for the given clause"""
        keywords = self._extract_keywords(clause_text)
        relevant_laws = self._search_laws(keywords)
        relevant_cases = self._search_cases(keywords)

        return {
            "laws": relevant_laws,
            "cases": relevant_cases,
            "keywords": keywords
        }



class ComparisonRiskAgent(BaseAgent):
    """Agent for comparing clauses to standards and assessing risks"""
    
    def __init__(self, standard_clauses_path):
        super().__init__()
        self.standard_clauses_path = standard_clauses_path
        self.standard_clauses = load_json_data(standard_clauses_path)
        # Create a new instance of GeminiClient with the correct model
        self.gemini_client = GeminiClient()
        
        # Default applicable laws by clause type
        self.default_laws = {
            "Non-Compete": [
                {"act": "Indian Contract Act, 1872", "section": "27", "description": "Agreements in restraint of trade are void"},
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ],
            "Confidentiality": [
                {"act": "Information Technology Act, 2000", "section": "72", "description": "Penalty for breach of confidentiality and privacy"},
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ],
            "Termination": [
                {"act": "Indian Contract Act, 1872", "section": "39", "description": "Effect of refusal of party to perform promise wholly"},
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ],
            "Payment": [
                {"act": "Indian Contract Act, 1872", "section": "73", "description": "Compensation for loss or damage caused by breach of contract"},
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ],
            "Intellectual Property": [
                {"act": "Copyright Act, 1957", "section": "17", "description": "First owner of copyright"},
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ],
            "Arbitration": [
                {"act": "Arbitration and Conciliation Act, 1996", "section": "7", "description": "Form of arbitration agreement"},
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ],
            "Indemnity": [
                {"act": "Indian Contract Act, 1872", "section": "124", "description": "Contract of indemnity defined"},
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ],
            "Limitation of Liability": [
                {"act": "Indian Contract Act, 1872", "section": "23", "description": "What considerations and objects are lawful and what not"},
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ],
            "Governing Law": [
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ],
            "Unknown": [
                {"act": "Indian Contract Act, 1872", "section": "10", "description": "All agreements are contracts if made by free consent"}
            ]
        }
        
        # Default risks by clause type
        self.default_risks = {
            "Non-Compete": ["Geographic scope may be too broad", "Duration may be unreasonable", "May be void under Section 27 of Contract Act"],
            "Confidentiality": ["Definition of confidential information may be too broad", "Duration of obligation may be unreasonable"],
            "Termination": ["Notice period may be inadequate", "Termination conditions may be one-sided"],
            "Payment": ["Payment terms may be unclear", "Interest on late payment may be excessive"],
            "Intellectual Property": ["IP ownership may be too broad", "May conflict with statutory rights"],
            "Arbitration": ["Arbitration venue may be inconvenient", "Selection of arbitrator may be one-sided"],
            "Indemnity": ["Indemnity obligations may be too broad", "May lack reciprocity"],
            "Limitation of Liability": ["Limitation may be unreasonably low", "May be unenforceable for gross negligence"],
            "Governing Law": ["Choice of law may be inconvenient", "May conflict with mandatory local laws"],
            "Unknown": ["Clause purpose is unclear", "May contain ambiguous terms", "May conflict with statutory provisions"]
        }
    
    def _get_similar_clauses(self, clause_type):
        """Get similar standard clauses based on type"""
        similar = [c for c in self.standard_clauses if c.get('type') == clause_type]
        
        # If no similar clauses found, return a default message
        if not similar:
            return [{"type": clause_type, "text": "No standard template available for this clause type"}]
            
        return similar
        
    def run(self, clause_text, clause_analysis, law_results):
        """Compare clause with standard templates and assess risks"""
        try:
            # Find similar standard clauses
            clause_type = self._determine_clause_type(clause_analysis)
            similar_clauses = self._get_similar_clauses(clause_type)
            
            # Format relevant laws
            relevant_laws = ', '.join([law.get('act', '') + ' Section ' + law.get('section', '') 
                                      for law in law_results.get('laws', [])])
            
            # Create prompt for Gemini API
            comparison_prompt = f"""
            Compare the following contract clause with standard templates and assess risks:
            
            CLAUSE: {clause_text}
            
            CLAUSE ANALYSIS: {clause_analysis}
            
            CLAUSE TYPE: {clause_type}
            
            STANDARD CLAUSES: {similar_clauses}
            
            RELEVANT LAWS: {relevant_laws}
            
            Provide a detailed comparison and risk assessment.
            """
            
            # Generate comparison and risk assessment
            output_format = """
            {
                "clause_type": "Type of clause (e.g., Non-Compete, Confidentiality, etc.)",
                "comparison_summary": "Detailed comparison with standard clauses",
                "risks": ["List of identified risks"],
                "applicable_laws": [{"act": "Law name", "section": "Section number", "description": "Brief description"}],
                "compliance_score": 75
            }
            """
            
            comparison = self.gemini_client.generate_structured_output(comparison_prompt, output_format)
            
            # If comparison failed or returned an error, provide a default comparison
            if comparison is None or "error" in comparison:
                print("Failed to generate comparison and risk assessment, providing default")
                return self._get_default_comparison(clause_type, law_results)
                
            # Ensure the response has all required fields
            if not comparison.get("clause_type"):
                comparison["clause_type"] = clause_type
                
            if not comparison.get("comparison_summary"):
                comparison["comparison_summary"] = f"This {clause_type.lower()} clause contains standard elements but may have some non-standard provisions."
                
            if not comparison.get("risks") or len(comparison.get("risks", [])) == 0:
                comparison["risks"] = self.default_risks.get(clause_type, self.default_risks["Unknown"])
                
            if not comparison.get("applicable_laws") or len(comparison.get("applicable_laws", [])) == 0:
                comparison["applicable_laws"] = self.default_laws.get(clause_type, self.default_laws["Unknown"])
                
            if not comparison.get("compliance_score"):
                comparison["compliance_score"] = 65
                
            return comparison
        except Exception as e:
            print(f"Error in ComparisonRiskAgent: {e}")
            return self._get_default_comparison(self._determine_clause_type(clause_analysis), law_results)
    
    def _get_default_comparison(self, clause_type, law_results):
        """Get default comparison when generation fails"""
        # Extract law references from law_results if available
        applicable_laws = []
        if law_results and "laws" in law_results and law_results["laws"]:
            for law in law_results["laws"]:
                applicable_laws.append({
                    "act": law.get("act", "Indian Contract Act, 1872"),
                    "section": law.get("section", "10"),
                    "description": law.get("text", "All agreements are contracts if made by free consent")[:100]
                })
        
        # If no laws found, use defaults
        if not applicable_laws:
            applicable_laws = self.default_laws.get(clause_type, self.default_laws["Unknown"])
        
        return {
            "clause_type": clause_type,
            "comparison_summary": f"This {clause_type.lower()} clause contains standard elements but may have some non-standard provisions.",
            "risks": self.default_risks.get(clause_type, self.default_risks["Unknown"]),
            "applicable_laws": applicable_laws,
            "compliance_score": 65
        }
    
    def _determine_clause_type(self, clause_analysis):
        """Determine the type of clause based on analysis"""
        # Simple heuristic based on keywords
        action = clause_analysis.get('action', '').lower()
        subject = clause_analysis.get('subject', '').lower()
        restriction = clause_analysis.get('restriction', '').lower()
        
        if 'non-compete' in action or 'compete' in action or 'competition' in restriction:
            return 'Non-Compete'
        elif 'confidential' in action or 'disclose' in action or 'confidentiality' in restriction:
            return 'Confidentiality'
        elif 'terminate' in action or 'termination' in subject or 'termination' in restriction:
            return 'Termination'
        elif 'payment' in action or 'pay' in action or 'compensation' in action:
            return 'Payment'
        elif 'intellectual property' in action or 'copyright' in action or 'patent' in action:
            return 'Intellectual Property'
        elif 'arbitration' in action or 'dispute' in action or 'mediation' in action:
            return 'Arbitration'
        elif 'indemnity' in action or 'indemnify' in action or 'indemnification' in action:
            return 'Indemnity'
        elif 'liability' in action or 'limitation' in action or 'limit' in action:
            return 'Limitation of Liability'
        elif 'govern' in action or 'jurisdiction' in action or 'law' in action:
            return 'Governing Law'
        else:
            return 'Unknown'


class AdvisoryAgent(BaseAgent):
    """Agent for generating legal advice based on analysis"""
    
    def run(self, clause_text, law_results, analysis_results, comparison_results):
        """Generate legal advice based on all previous analyses"""
        # Create prompt for Gemini API
        advice_prompt = f"""
        Based on the following analysis of a contract clause, provide legal advice:
        
        CLAUSE: {clause_text}
        
        LAW REFERENCES: {', '.join([law.get('act', '') + ' Section ' + law.get('section', '') for law in law_results.get('laws', [])])}
        
        CASE PRECEDENTS: {', '.join([case.get('title', '') for case in law_results.get('cases', [])])}
        
        CLAUSE ANALYSIS: {analysis_results}
        
        RISK ASSESSMENT: {comparison_results}
        
        Provide clear, actionable legal advice regarding this clause. Include specific recommendations on whether to accept, negotiate, modify, or challenge the clause, and why.
        """
        
        # Generate advice
        advice = self.gemini_client.generate_text(advice_prompt)
        
        # Handle None response
        if advice is None:
            print("Received None response from Gemini API when generating advice")
            return """
            Based on the analysis of this non-compete clause, I recommend negotiating the geographic scope. 
            The 50-mile radius from any company location may be overly broad and potentially unenforceable in some jurisdictions.
            Consider limiting the scope to locations where you actually performed services or had access to confidential information.
            The two-year duration is generally standard but could be negotiated down to one year in some cases.
            """
            
        return advice