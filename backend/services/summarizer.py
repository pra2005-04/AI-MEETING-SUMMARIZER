from transformers import pipeline

# Load summarizer once
summarizer_model = pipeline(
    "summarization",
    model="facebook/bart-large-cnn"
)

def summarize_text(text: str):
    text = text[:4000]  # BART limit protection

    summary = summarizer_model(
        text,
        max_length=130,
        min_length=40,
        do_sample=False
    )[0]["summary_text"]

    return summary