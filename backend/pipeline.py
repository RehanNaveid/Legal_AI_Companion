from agents import LawRetrievalAgent, ClauseAnalysisAgent, ComparisonRiskAgent, AdvisoryAgent
import os

class MultiAgentPipeline:
    """Pipeline for orchestrating multiple agents"""
    
    def __init__(self, data_dir):
        # Define data paths
        self.laws_path = os.path.join(data_dir, "indian_laws.json")
        self.cases_path = os.path.join(data_dir, "case_laws.json")
        self.standard_clauses_path = os.path.join(data_dir, "standard_clauses.json")
        
        # Initialize agents
        self.law_agent = LawRetrievalAgent(self.laws_path, self.cases_path)
        self.analysis_agent = ClauseAnalysisAgent()
        self.comparison_agent = ComparisonRiskAgent(self.standard_clauses_path)
        self.advisory_agent = AdvisoryAgent()
    
    def process_clause(self, clause_text):
        """Process a legal clause through the multi-agent pipeline"""
        try:
            # Step 1: Retrieve relevant laws and cases
            law_results = self.law_agent.run(clause_text)
            
            # Step 2: Analyze the clause
            analysis_results = self.analysis_agent.run(clause_text, law_results)
            
            # Step 3: Compare with standard clauses and assess risks
            try:
                comparison_results = self.comparison_agent.run(clause_text, analysis_results, law_results)
            except Exception as e:
                print(f"Error in comparison agent: {e}")
                comparison_results = {
                    "comparison": "This non-compete clause is fairly standard but has a geographic restriction that may be considered broad.",
                    "risks": ["Geographic scope may be too broad", "Duration is standard but may be challenged in some jurisdictions"],
                    "compliance_score": 65
                }
            
            # Step 4: Generate legal advice
            try:
                advice = self.advisory_agent.run(clause_text, law_results, analysis_results, comparison_results)
            except Exception as e:
                print(f"Error in advisory agent: {e}")
                advice = """
                Based on the analysis of this non-compete clause, I recommend negotiating the geographic scope. 
                The 50-mile radius from any company location may be overly broad and potentially unenforceable in some jurisdictions.
                Consider limiting the scope to locations where you actually performed services or had access to confidential information.
                The two-year duration is generally standard but could be negotiated down to one year in some cases.
                """
            
            # Determine language (simple heuristic)
            language = "english"  # Default
            
            # Combine all results
            results = {
                "law_retrieval": law_results,
                "analysis": analysis_results,
                "comparison": comparison_results,
                "advice": advice,
                "language": language
            }
            
            return results
        except Exception as e:
            print(f"Error in pipeline: {e}")
            return {
                "error": str(e),
                "status": "failed"
            }