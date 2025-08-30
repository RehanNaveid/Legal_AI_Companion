import os
import json
import numpy as np
import faiss
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

class GeminiClient:
    """Utility class for interacting with Gemini API"""
    
    def __init__(self):
        # Update model name to match available models
        self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_text(self, prompt, temperature=0.7):
        """Generate text using Gemini API"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error generating text: {e}")
            return None
    
    def generate_structured_output(self, prompt, output_format, temperature=0.2):
        """Generate structured output (JSON) using Gemini API"""
        try:
            full_prompt = f"{prompt}\n\nPlease provide your response in the following JSON format: {output_format}"
            response = self.model.generate_content(full_prompt)
            # Extract JSON from response
            text_response = response.text
            
            # Handle potential formatting issues and NoneType check
            if text_response is None:
                print("Received None response from Gemini API")
                return {"error": "Empty response from API"}
                
            try:
                if "```json" in text_response:
                    json_str = text_response.split("```json")[1].split("```")[0].strip()
                elif "```" in text_response:
                    json_str = text_response.split("```")[1].split("```")[0].strip()
                else:
                    json_str = text_response
                
                return json.loads(json_str)
            except json.JSONDecodeError:
                print("Failed to parse JSON response")
                return {"error": "Failed to parse structured output"}
            except Exception as e:
                print(f"Error processing response: {e}")
                return {"error": str(e)}
        except Exception as e:
            print(f"Error generating structured output: {e}")
            return {"error": str(e)}


class FAISSSearch:
    """Utility class for semantic search using FAISS"""
    
    def __init__(self, data_path, embedding_dimension=1536):
        self.data_path = data_path
        self.embedding_dimension = embedding_dimension
        self.index = None
        self.data = []
        self.initialize_index()
    
    def initialize_index(self):
        """Initialize FAISS index and load data"""
        try:
            # Load data
            with open(self.data_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            
            # Create FAISS index
            self.index = faiss.IndexFlatL2(self.embedding_dimension)
            
            # For demonstration purposes, we'll use random embeddings
            # In a real implementation, you would use Gemini API or another embedding model
            # to generate embeddings for each item in the data
            embeddings = np.random.random((len(self.data), self.embedding_dimension)).astype('float32')
            
            # Add embeddings to index
            self.index.add(embeddings)
            
            print(f"Initialized FAISS index with {len(self.data)} items")
            return True
        except Exception as e:
            print(f"Error initializing FAISS index: {e}")
            return False
    
    def search(self, query_embedding, k=5):
        """Search for similar items using FAISS"""
        try:
            # In a real implementation, you would generate the query embedding using the same model
            # For demonstration, we'll use a random embedding
            query_embedding = np.random.random((1, self.embedding_dimension)).astype('float32')
            
            # Search index
            distances, indices = self.index.search(query_embedding, k)
            
            # Return results
            results = []
            for i, idx in enumerate(indices[0]):
                if idx < len(self.data):
                    item = self.data[idx].copy()
                    item['relevance_score'] = float(1.0 / (1.0 + distances[0][i]))
                    results.append(item)
            
            return results
        except Exception as e:
            print(f"Error searching FAISS index: {e}")
            return []


def load_json_data(file_path):
    """Load JSON data from file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading JSON data from {file_path}: {e}")
        return []


def save_json_data(data, file_path):
    """Save JSON data to file"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving JSON data to {file_path}: {e}")
        return False