from transformers import pipeline
import torch

# Initialize the summarization pipeline with T5 model
print("Loading summarization model...")
summarizer = pipeline(
    "summarization",
    model="t5-small",
    device=0 if torch.cuda.is_available() else -1  # Use GPU if available
)
print("Summarization model loaded successfully!")

def generate_summary(text, max_length=200, min_length=50):
    """
    Generate summary from input text using T5 model
    
    Args:
        text (str): Input text to summarize
        max_length (int): Maximum length of summary
        min_length (int): Minimum length of summary
        
    Returns:
        str: Generated summary
    """
    try:
        # Handle empty text
        if not text or len(text.strip()) == 0:
            return "No text provided for summarization."
        
        # T5 has a maximum input length of 512 tokens
        # Split text into chunks if too long
        max_chunk_length = 1000  # characters, roughly 250 tokens
        
        if len(text) <= max_chunk_length:
            # Text is short enough, summarize directly
            result = summarizer(
                text,
                max_length=max_length,
                min_length=min_length,
                do_sample=False
            )
            return result[0]['summary_text']
        
        # Text is too long, split into chunks and summarize each
        chunks = []
        for i in range(0, len(text), max_chunk_length):
            chunk = text[i:i + max_chunk_length]
            if len(chunk.strip()) > 50:  # Only process meaningful chunks
                chunks.append(chunk)
        
        # Summarize each chunk
        summaries = []
        for chunk in chunks[:5]:  # Limit to first 5 chunks to avoid excessive processing
            try:
                result = summarizer(
                    chunk,
                    max_length=max_length // len(chunks[:5]),
                    min_length=30,
                    do_sample=False
                )
                summaries.append(result[0]['summary_text'])
            except Exception as e:
                print(f"Error summarizing chunk: {e}")
                continue
        
        # Combine all summaries
        combined_summary = " ".join(summaries)
        
        # If combined summary is still too long, summarize again
        if len(combined_summary) > max_chunk_length:
            result = summarizer(
                combined_summary,
                max_length=max_length,
                min_length=min_length,
                do_sample=False
            )
            return result[0]['summary_text']
        
        return combined_summary
    
    except Exception as e:
        raise Exception(f"Error generating summary: {str(e)}")
