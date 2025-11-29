import asyncio
import json
from api.core.agent import ClinicalAgent

# Mock Evaluation Dataset
EVAL_SET = [
    {
        "query": "What is the patient's WBC count?",
        "expected_answer_keywords": ["12.5", "elevated", "high"],
        "patient_id": "12345"
    },
    {
        "query": "Does the patient have hypertension?",
        "expected_answer_keywords": ["hypertension", "blood pressure"],
        "patient_id": "12345"
    }
]

async def run_evaluation():
    agent = ClinicalAgent()
    results = []
    
    print(f"Running evaluation on {len(EVAL_SET)} queries...")
    
    for item in EVAL_SET:
        print(f"Querying: {item['query']}")
        try:
            response = await agent.process_query(
                query=item['query'],
                patient_id=item['patient_id']
            )
            
            # Simple keyword matching metric
            hit = any(k.lower() in response.answer.lower() for k in item['expected_answer_keywords'])
            
            results.append({
                "query": item['query'],
                "answer": response.answer,
                "hit": hit,
                "confidence": response.confidence_score
            })
        except Exception as e:
            print(f"Error: {e}")
            
    # Calculate metrics
    accuracy = sum(1 for r in results if r['hit']) / len(results) if results else 0
    print(f"\nEvaluation Complete.")
    print(f"Accuracy: {accuracy * 100:.2f}%")
    
    with open("evaluation_results.json", "w") as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    # Ensure env vars are set or mocked
    asyncio.run(run_evaluation())
