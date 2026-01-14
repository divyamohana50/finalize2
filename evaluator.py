"""
evaluator.py
This module evaluates the retrieval accuracy of the API Enquiry Bot
by comparing its results against a pre-defined 'Golden Set' of questions.
"""

# The Golden Set acts as your 'Answer Key' for the demo.
# These queries are designed to test the bot's ability to distinguish 
# between the root version list and specific version details.
GOLDEN_SET = [
    {
        "query": "Show me the v2 details", 
        "expected_path": "/v2"
    },
    {
        "query": "List all available API versions", 
        "expected_path": "/"
    },
    {
        "query": "What is the status of version 3.0?", 
        "expected_path": "/"  # In your JSON, v3 info is listed under the root '/'
    },
    {
        "query": "Get compute version information", 
        "expected_path": "/v2" # v2 is the compute endpoint
    },
    {
        "query": "Where can I find the PDF documentation for v2?",
        "expected_path": "/v2"
    }
]

def check_accuracy(agent_results, golden_data):
    """
    Calculates the percentage of correct path retrievals.
    
    Args:
        agent_results (list): A list of paths retrieved by the vector store.
        golden_data (list): The list of dictionaries containing the expected results.
        
    Returns:
        float: The accuracy percentage (0-100).
    """
    if not agent_results or len(agent_results) == 0:
        return 0.0
        
    correct_count = 0
    total_queries = len(golden_data)
    
    # Iterate through the results and compare with the Golden Set
    for i in range(total_queries):
        # We check if the bot's result matches the 'expected_path' exactly
        if i < len(agent_results) and agent_results[i] == golden_data[i]['expected_path']:
            correct_count += 1
            
    # Calculate accuracy as a percentage
    accuracy = (correct_count / total_queries) * 100
    return round(accuracy, 2)

if __name__ == "__main__":
    # Small test block to verify the logic works independently
    test_results = ["/v2", "/", "/", "/v2", "/v2"]
    print(f"Test Accuracy: {check_accuracy(test_results, GOLDEN_SET)}%")