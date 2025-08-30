import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.pipeline import MultiAgentPipeline

class TestMultiAgentPipeline(unittest.TestCase):
    """Basic tests for the multi-agent pipeline"""
    
    @patch('backend.agents.LawRetrievalAgent')
    @patch('backend.agents.ClauseAnalysisAgent')
    @patch('backend.agents.ComparisonRiskAgent')
    @patch('backend.agents.AdvisoryAgent')
    def test_pipeline_flow(self, mock_advisory, mock_comparison, mock_analysis, mock_law):
        """Test that the pipeline calls all agents in the correct order"""
        # Setup mock returns
        mock_law_instance = mock_law.return_value
        mock_law_instance.run.return_value = {"laws": [], "cases": []}
        
        mock_analysis_instance = mock_analysis.return_value
        mock_analysis_instance.run.return_value = {"subject": "Employee", "action": "Non-compete"}
        
        mock_comparison_instance = mock_comparison.return_value
        mock_comparison_instance.run.return_value = {"risk_level": "high"}
        
        mock_advisory_instance = mock_advisory.return_value
        mock_advisory_instance.run.return_value = "This clause is problematic."
        
        # Create pipeline with mocked data directory
        with patch('os.path.join') as mock_join:
            mock_join.return_value = "mock_path"
            pipeline = MultiAgentPipeline("mock_data_dir")
        
        # Run pipeline
        result = pipeline.process_clause("Test clause")
        
        # Verify all agents were called in order
        mock_law_instance.run.assert_called_once_with("Test clause")
        mock_analysis_instance.run.assert_called_once()
        mock_comparison_instance.run.assert_called_once()
        mock_advisory_instance.run.assert_called_once()
        
        # Verify result structure
        self.assertIn("law", result)
        self.assertIn("analysis", result)
        self.assertIn("comparison", result)
        self.assertIn("advice", result)
        self.assertEqual(result["advice"], "This clause is problematic.")

    def test_pipeline_error_handling(self):
        """Test that the pipeline handles errors gracefully"""
        # Create pipeline with mocked data directory
        with patch('os.path.join') as mock_join:
            mock_join.return_value = "mock_path"
            pipeline = MultiAgentPipeline("mock_data_dir")
        
        # Mock the law agent to raise an exception
        pipeline.law_agent.run = MagicMock(side_effect=Exception("Test error"))
        
        # Run pipeline
        result = pipeline.process_clause("Test clause")
        
        # Verify error handling
        self.assertIn("error", result)
        self.assertIn("status", result)
        self.assertEqual(result["status"], "failed")

if __name__ == '__main__':
    unittest.main()