import requests

OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL = "llama3"

# OLLAMA_API_URL = "http://localhost:11434/api"
# MODEL = "qwen3.5:4b"

# Function to generate email content using the Ollama API
def gen_email(subject, tone, recipient, purpose):
    prompt = f"""
    Write an Email
    
    Subject:{subject}
    Recipient:{recipient}
    Purpose:{purpose}
    Tone::{tone}
    
    Struecture the email into 3 paragraphs maximum. Describe why an experienced data programmer with lots of experience in 
    Python, SQL, and data analysis would be a great fit for the role. Include a call to action at the end of the email with
    a link to the applicant's portfolio. Make sure to include a subject line and a greeting. The email should be professional,
    and concise. Avoid using overly technical jargon, but highlight the applicant's skills and experience in a way that 
    demonstrates their value to the company. 
    """
    
    response = requests.post(
        OLLAMA_API_URL,
        json={
            "model" : MODEL,
            "prompt" : prompt,
            "stream" : False
        }
    )
    
    return response.json()["response"]

# Main function
def main():
    subject = input("Subject: ")
    recipient = input("Recipient: ")
    purpose = input("Purpose: ")
    tone = input("Tone: ")
    
    email = gen_email(subject, tone, recipient, purpose)
    print(email)
    
if __name__ == "__main__":
    main()