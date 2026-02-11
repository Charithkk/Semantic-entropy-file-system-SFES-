import os
import shutil
import random
from docx import Document
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

SEFS_ROOT = "SEFS_ROOT"

# Content Generators
def create_pdf(path, content):
    c = canvas.Canvas(path, pagesize=letter)
    c.drawString(100, 750, "CONFIDENTIAL DOCUMENT")
    y = 700
    for line in content.split('\n'):
        if y < 50: break
        c.drawString(100, y, line.strip())
        y -= 20
    c.save()

def create_docx(path, content):
    doc = Document()
    doc.add_heading('Document Title', 0)
    for line in content.split('\n'):
        doc.add_paragraph(line.strip())
    doc.save(path)

def create_txt(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# Define Files (Name, Semantic Content)
CHAOS_FILES = [
    {
        "name": "Q3_Financial_Results.pdf",
        "cluster": "finance",
        "content": """
        Quarterly Revenue Report Q3 2024.
        Net Profit: 1.2M USD.
        EBITDA increased by 15%.
        Stock buyback program initiated.
        Expenses related to server maintenance.
        """,
        "type": "pdf"
    },
    {
        "name": "Machine_Learning_Basics.docx",
        "cluster": "ai",
        "content": """
        Introduction to Artificial Neural Networks.
        Transformers and Attention Mechanisms.
        Backpropagation algorithm.
        Gradient Descent optimization.
        Deep Learning requires GPU acceleration.
        """,
        "type": "docx"
    },
    {
        "name": "Italian_Pasta_Recipe.txt",
        "cluster": "cooking",
        "content": """
        Authentic Carbonara Recipe.
        Ingredients: Guanciale, Pecorino Romano, Eggs, Black Pepper, Spaghetti.
        Instructions: Boil pasta until al dente. Mix eggs and cheese. Fry guanciale.
        Combine off heat to create creamy sauce. Do not use cream!
        """,
        "type": "txt"
    },
    {
        "name": "Investment_Portfolio.docx",
        "cluster": "finance",
        "content": """
        Portfolio Allocation Strategy.
        60% Equities (S&P 500, NASDAQ).
        30% Bonds (Treasury Yields).
        10% Crypto Assets (Bitcoin, Ethereum).
        Risk assessment: Moderate.
        """,
        "type": "docx"
    },
    {
        "name": "Generative_AI_Paper.pdf",
        "cluster": "ai",
        "content": """
        Latest Advances in Generative Adversarial Networks (GANs).
        Large Language Models (LLMs) like GPT have revolutionized text generation.
        Diffusion models for image synthesis.
        Key challenges: Hallucinations and Bias.
        """,
        "type": "pdf"
    },
    {
        "name": "Spicy_Curry.txt",
        "cluster": "cooking",
        "content": """
        Chicken Tikka Masala Recipe.
        Marinate chicken in yogurt and spices (cumin, coriander, turmeric).
        Simmer in tomato based gravy.
        Serve with Naan bread or Basmati rice.
        """,
        "type": "txt"
    },
    {
        "name": "Project_Roadmap_2025.pdf", # Changed to PDF for variety
        "cluster": "planning",
        "content": """
        Project Roadmap 2025.
        Q1: MVP Launch.
        Q2: Scalability testing.
        Q3: Marketing push.
        Objecitves: Increase user base by 200%.
        """,
        "type": "pdf"
    },
    {
        "name": "Startup_Pitch_Deck.pptx.pdf", # Fake PPTX as PDF
        "cluster": "business",
        "content": """
        Pitch Deck: SEFS (Semantic Entropy File System).
        Problem: Disorganized files.
        Solution: AI Agents.
        Market Size: Everyone with a computer.
        Ask: $1M Seed Round.
        """,
        "type": "pdf"
    }
]

def setup_chaos():
    # 1. Clean Root
    if os.path.exists(SEFS_ROOT):
        # Only remove files, keep folder if exists, or recreate
        shutil.rmtree(SEFS_ROOT)
    os.makedirs(SEFS_ROOT)

    print(f"Creating CHAOS in {SEFS_ROOT} (All files in ROOT)...")
    
    for file_info in CHAOS_FILES:
        # All files go to root directly
        path = os.path.join(SEFS_ROOT, file_info["name"])
            
        print(f" - {file_info['name']} ({file_info['type']})")

        if file_info["type"] == "pdf":
            create_pdf(path, file_info["content"])
        elif file_info["type"] == "docx":
            create_docx(path, file_info["content"])
        else:
            create_txt(path, file_info["content"])
            
    print("\nCHAOS COMPLETE! All files are in SEFS_ROOT. Ready to organize.")

if __name__ == "__main__":
    setup_chaos()
