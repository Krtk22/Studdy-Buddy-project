from transformers import pipeline
import torch

# Initialize the QA pipeline with DistilBERT model
print("Loading QA model...")
qa_pipeline = pipeline(
    "question-answering",
    model="distilbert-base-uncased-distilled-squad",
    device=0 if torch.cuda.is_available() else -1  # Use GPU if available
)
print("QA model loaded successfully!")

def answer_question(context, question):
    """
    Answer a question based on provided context using DistilBERT
    
    Args:
        context (str): Context text to search for answer
        question (str): Question to answer
        
    Returns:
        dict: Answer and confidence score
    """
    try:
        # Validate inputs
        if not context or len(context.strip()) == 0:
            return {
                'answer': "No context provided.",
                'confidence': 0.0
            }
        
        if not question or len(question.strip()) == 0:
            return {
                'answer': "No question provided.",
                'confidence': 0.0
            }
        
        # Limit context length (DistilBERT max is 512 tokens, ~2000 chars)
        max_context_length = 2000
        if len(context) > max_context_length:
            # Try to find the most relevant part of context
            # Simple approach: take first chunk (can be improved with semantic search)
            context = context[:max_context_length]
        
        # Get answer from model
        result = qa_pipeline(
            question=question,
            context=context
        )
        
        return {
            'answer': result['answer'],
            'confidence': round(result['score'], 4),
            'start': result['start'],
            'end': result['end']
        }
    
    except Exception as e:
        return {
            'answer': f"Error processing question: {str(e)}",
            'confidence': 0.0
        }
