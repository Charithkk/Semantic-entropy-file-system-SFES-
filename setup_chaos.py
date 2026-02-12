import os
import shutil
import random
from pathlib import Path

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False
    print("Warning: python-docx not installed. Skipping .docx files.")

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False
    print("Warning: reportlab not installed. Skipping .pdf files.")

SEFS_ROOT = "SEFS_ROOT"

# Content Generators
def create_pdf(path, content):
    if not HAS_REPORTLAB:
        return
    c = canvas.Canvas(path, pagesize=letter)
    c.drawString(100, 750, "CONFIDENTIAL DOCUMENT")
    y = 700
    for line in content.split('\n'):
        if y < 50: break
        c.drawString(100, y, line.strip())
        y -= 20
    c.save()

def create_docx(path, content):
    if not HAS_DOCX:
        return
    doc = Document()
    doc.add_heading('Document Title', 0)
    for line in content.split('\n'):
        doc.add_paragraph(line.strip())
    doc.save(path)

def create_txt(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# Define Files (Name, Semantic Content, Cluster)
CHAOS_FILES = [
    # Finance & Business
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
        "name": "Budget_2025.txt",
        "cluster": "finance",
        "content": """
        Annual Budget Planning 2025
        Revenue projections: $5.2M
        Operating expenses: $3.1M
        Marketing budget: $800K
        R&D investment: $1.1M
        Expected profit margin: 20%
        """,
        "type": "txt"
    },
    {
        "name": "Startup_Pitch_Deck.pdf",
        "cluster": "business",
        "content": """
        Pitch Deck: SEFS (Semantic Entropy File System).
        Problem: Disorganized files.
        Solution: AI Agents.
        Market Size: Everyone with a computer.
        Ask: $1M Seed Round.
        Traction: 500 beta users.
        """,
        "type": "pdf"
    },
    {
        "name": "Market_Analysis.docx",
        "cluster": "business",
        "content": """
        Competitive Market Analysis Q4 2024
        Key competitors: Dropbox, Google Drive, OneDrive
        Our differentiator: AI-powered semantic organization
        Target market: Knowledge workers, researchers, legal professionals
        TAM: $15B globally
        Growth rate: 25% YoY
        """,
        "type": "docx"
    },
    
    # AI & Machine Learning
    {
        "name": "Machine_Learning_Basics.docx",
        "cluster": "ai",
        "content": """
        Introduction to Artificial Neural Networks.
        Transformers and Attention Mechanisms.
        Backpropagation algorithm.
        Gradient Descent optimization.
        Deep Learning requires GPU acceleration.
        Training on NVIDIA A100 clusters.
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
        Evaluation metrics: BLEU, ROUGE, Perplexity.
        """,
        "type": "pdf"
    },
    {
        "name": "Neural_Networks_Tutorial.txt",
        "cluster": "ai",
        "content": """
        Building Your First Neural Network
        Step 1: Import TensorFlow/PyTorch
        Step 2: Load and preprocess data
        Step 3: Define model architecture (layers, activations)
        Step 4: Compile with optimizer (Adam, SGD)
        Step 5: Train with fit() method
        Step 6: Evaluate on test set
        Tips: Use callbacks for early stopping
        """,
        "type": "txt"
    },
    {
        "name": "LLM_Research.pdf",
        "cluster": "ai",
        "content": """
        Large Language Model Research Notes
        GPT-4: 1.76 trillion parameters (estimated)
        Claude 3: Constitutional AI approach
        LLaMA 3: Open-source breakthrough
        Key techniques: RLHF, fine-tuning, prompt engineering
        Applications: Code generation, creative writing, analysis
        """,
        "type": "pdf"
    },
    
    # Cooking & Recipes
    {
        "name": "Italian_Pasta_Recipe.txt",
        "cluster": "cooking",
        "content": """
        Authentic Carbonara Recipe.
        Ingredients: Guanciale, Pecorino Romano, Eggs, Black Pepper, Spaghetti.
        Instructions: Boil pasta until al dente. Mix eggs and cheese. Fry guanciale.
        Combine off heat to create creamy sauce. Do not use cream!
        Serves: 4 people. Prep time: 10 min. Cook time: 15 min.
        """,
        "type": "txt"
    },
    {
        "name": "Spicy_Curry.txt",
        "cluster": "cooking",
        "content": """
        Chicken Tikka Masala Recipe.
        Marinate chicken in yogurt and spices (cumin, coriander, turmeric).
        Simmer in tomato based gravy with cream and butter.
        Serve with Naan bread or Basmati rice.
        Garnish with fresh cilantro.
        """,
        "type": "txt"
    },
    {
        "name": "French_Desserts.docx",
        "cluster": "cooking",
        "content": """
        Classic French Pastry Collection
        1. Crème Brûlée - Vanilla custard with caramelized sugar
        2. Macarons - Almond meringue cookies with ganache
        3. Tarte Tatin - Upside-down caramelized apple tart
        4. Madeleines - Small sponge cakes with lemon zest
        5. Éclair - Choux pastry filled with cream
        """,
        "type": "docx"
    },
    {
        "name": "Healthy_Smoothies.pdf",
        "cluster": "cooking",
        "content": """
        10 Nutritious Smoothie Recipes
        Green Power: Spinach, banana, almond milk, protein powder
        Berry Blast: Mixed berries, Greek yogurt, honey, chia seeds
        Tropical Paradise: Mango, pineapple, coconut water, lime
        Chocolate Peanut: Banana, cocoa powder, peanut butter, oat milk
        All recipes under 300 calories!
        """,
        "type": "pdf"
    },
    
    # Travel & Geography
    {
        "name": "Japan_Travel_Guide.pdf",
        "cluster": "travel",
        "content": """
        Ultimate Japan Travel Itinerary
        Tokyo: Shibuya crossing, Senso-ji temple, teamLab Borderless
        Kyoto: Fushimi Inari, Arashiyama bamboo forest, Golden Pavilion
        Osaka: Dotonbori, Osaka Castle, street food paradise
        Best time to visit: Cherry blossom season (March-April)
        Budget: $100-150 per day
        """,
        "type": "pdf"
    },
    {
        "name": "European_Cities.txt",
        "cluster": "travel",
        "content": """
        Top 5 European Cities to Visit
        1. Paris, France - Art, culture, and romance
        2. Barcelona, Spain - Gaudí architecture and beaches
        3. Amsterdam, Netherlands - Canals and museums
        4. Prague, Czech Republic - Medieval charm
        5. Rome, Italy - Ancient history and cuisine
        """,
        "type": "txt"
    },
    {
        "name": "Hiking_Trails.docx",
        "cluster": "travel",
        "content": """
        World's Most Beautiful Hiking Trails
        - Inca Trail, Peru (4-day trek to Machu Picchu)
        - Tour du Mont Blanc, Alps (11-day circuit)
        - Milford Track, New Zealand (53km through fjords)
        - Kilimanjaro, Tanzania (Summit Africa's highest peak)
        - Patagonia W Trek, Chile (5-day adventure)
        """,
        "type": "docx"
    },
    
    # Science & Research
    {
        "name": "Quantum_Computing.pdf",
        "cluster": "science",
        "content": """
        Introduction to Quantum Computing
        Qubits vs Classical Bits: Superposition and Entanglement
        Quantum Gates: Hadamard, CNOT, Pauli gates
        Algorithms: Shor's (factoring), Grover's (search)
        Current hardware: IBM Quantum, Google Sycamore, IonQ
        Use cases: Cryptography, drug discovery, optimization
        """,
        "type": "pdf"
    },
    {
        "name": "Climate_Change_Data.docx",
        "cluster": "science",
        "content": """
        Climate Change Research Summary 2024
        Global temperature: +1.2°C since pre-industrial era
        CO2 levels: 420 ppm (highest in 800,000 years)
        Sea level rise: 3.4mm per year
        Arctic ice: Declining at 13% per decade
        Mitigation strategies: Renewable energy, carbon capture, reforestation
        """,
        "type": "docx"
    },
    {
        "name": "Space_Exploration.txt",
        "cluster": "science",
        "content": """
        Recent Space Missions and Discoveries
        James Webb Telescope: Deepest images of early universe
        Mars Perseverance: Collecting samples for return mission
        Artemis Program: Returning humans to the Moon by 2025
        SpaceX Starship: Fully reusable launch system
        Exoplanet discoveries: 5,500+ confirmed planets
        """,
        "type": "txt"
    },
    
    # Health & Fitness
    {
        "name": "Workout_Plan.txt",
        "cluster": "health",
        "content": """
        12-Week Strength Training Program
        Monday: Chest & Triceps (Bench press, dips, flyes)
        Wednesday: Back & Biceps (Deadlifts, rows, curls)
        Friday: Legs & Shoulders (Squats, lunges, overhead press)
        Progressive overload: Increase weight by 5% each week
        Rest: 60-90 seconds between sets
        Nutrition: 1g protein per lb bodyweight
        """,
        "type": "txt"
    },
    {
        "name": "Meditation_Guide.docx",
        "cluster": "health",
        "content": """
        Mindfulness Meditation for Beginners
        Benefits: Reduced stress, improved focus, better sleep
        Techniques: Breath awareness, body scan, loving-kindness
        Start small: 5 minutes daily, gradually increase
        Apps: Headspace, Calm, Insight Timer
        Best time: Morning after waking or evening before bed
        """,
        "type": "docx"
    },
    {
        "name": "Nutrition_Facts.pdf",
        "cluster": "health",
        "content": """
        Essential Nutrition Guide
        Macronutrients: Protein (4 cal/g), Carbs (4 cal/g), Fats (9 cal/g)
        Micronutrients: Vitamins (A, B, C, D, E, K), Minerals (Iron, Calcium, Zinc)
        Hydration: 2-3 liters water daily
        Fiber: 25-30g per day for digestive health
        Meal timing: Eat within 1 hour post-workout
        """,
        "type": "pdf"
    },
    
    # Technology & Programming
    {
        "name": "Python_Best_Practices.txt",
        "cluster": "programming",
        "content": """
        Python Coding Standards and Best Practices
        - Use PEP 8 style guide
        - Write docstrings for all functions
        - Use type hints (from typing import)
        - List comprehensions over loops when possible
        - Virtual environments for dependency management
        - Unit tests with pytest
        - Use f-strings for formatting
        """,
        "type": "txt"
    },
    {
        "name": "Web_Development.docx",
        "cluster": "programming",
        "content": """
        Modern Web Development Stack 2024
        Frontend: React, Vue, Svelte + TypeScript
        Backend: Node.js, Python (FastAPI), Go
        Database: PostgreSQL, MongoDB, Redis
        Deployment: Docker, Kubernetes, AWS/GCP
        Tools: Git, VS Code, Postman
        Architecture: Microservices, REST APIs, GraphQL
        """,
        "type": "docx"
    },
    {
        "name": "Cybersecurity_101.pdf",
        "cluster": "programming",
        "content": """
        Cybersecurity Fundamentals
        Threats: Malware, phishing, ransomware, DDoS
        Defense: Firewalls, encryption, 2FA, VPNs
        Best practices: Strong passwords, regular updates, backups
        Compliance: GDPR, HIPAA, SOC 2
        Tools: Wireshark, Metasploit, Nmap
        Zero Trust Architecture: Never trust, always verify
        """,
        "type": "pdf"
    },
    
    # Project Management
    {
        "name": "Project_Roadmap_2025.pdf",
        "cluster": "planning",
        "content": """
        Project Roadmap 2025.
        Q1: MVP Launch and beta testing
        Q2: Scalability testing and infrastructure
        Q3: Marketing push and user acquisition
        Q4: Enterprise features and partnerships
        Objectives: Increase user base by 200%
        KPIs: MAU, retention rate, NPS score
        """,
        "type": "pdf"
    },
    {
        "name": "Agile_Methodology.txt",
        "cluster": "planning",
        "content": """
        Agile Project Management Framework
        Sprints: 2-week iterations
        Daily standups: 15-minute sync meetings
        Sprint planning: Define goals and tasks
        Sprint review: Demo completed work
        Sprint retrospective: Continuous improvement
        Tools: Jira, Trello, Linear
        """,
        "type": "txt"
    },
    {
        "name": "Team_Meeting_Notes.docx",
        "cluster": "planning",
        "content": """
        Weekly Team Meeting - January 15, 2025
        Attendees: Engineering, Product, Design teams
        Discussed: Q1 priorities and resource allocation
        Decisions: Hire 2 senior engineers, postpone feature X
        Action items: Update roadmap, schedule interviews
        Next meeting: January 22, 2025
        """,
        "type": "docx"
    },
    
    # Art & Design
    {
        "name": "UI_Design_Principles.pdf",
        "cluster": "design",
        "content": """
        User Interface Design Principles
        1. Consistency - Use uniform patterns
        2. Feedback - Visual responses to user actions
        3. Simplicity - Remove unnecessary elements
        4. Accessibility - WCAG compliance
        5. Hierarchy - Guide user attention
        Tools: Figma, Sketch, Adobe XD
        Color theory: Complementary, analogous, triadic
        """,
        "type": "pdf"
    },
    {
        "name": "Photography_Tips.txt",
        "cluster": "design",
        "content": """
        Photography Composition Techniques
        Rule of thirds: Place subjects off-center
        Leading lines: Guide viewer's eye
        Golden hour: Shoot during sunrise/sunset
        Aperture: f/1.8 for portraits, f/16 for landscapes
        ISO: Keep low (100-400) to avoid noise
        Post-processing: Lightroom, Photoshop
        """,
        "type": "txt"
    },
    {
        "name": "Graphic_Design_Trends.docx",
        "cluster": "design",
        "content": """
        2025 Graphic Design Trends
        - 3D typography and immersive text
        - Maximalist color palettes and gradients
        - Abstract and organic shapes
        - Retro-futurism aesthetic
        - AI-generated art integration
        - Sustainable and eco-conscious design
        Software: Adobe Creative Suite, Affinity Designer
        """,
        "type": "docx"
    },
    
    # Legal & Compliance
    {
        "name": "Privacy_Policy.pdf",
        "cluster": "legal",
        "content": """
        Company Privacy Policy
        Data Collection: User info, usage analytics, cookies
        Data Usage: Service improvement, personalization
        Data Sharing: No third-party sales
        User Rights: Access, deletion, portability
        Security: AES-256 encryption, secure servers
        Compliance: GDPR, CCPA, PIPEDA
        Contact: privacy@company.com
        """,
        "type": "pdf"
    },
    {
        "name": "Contract_Template.docx",
        "cluster": "legal",
        "content": """
        Service Agreement Template
        Parties: Company (Provider) and Client (Recipient)
        Services: As described in Statement of Work
        Term: 12 months, auto-renewal
        Payment: Net 30 payment terms
        Confidentiality: NDA provisions apply
        Termination: 30-day notice required
        Governing Law: State of California
        """,
        "type": "docx"
    },
    {
        "name": "Compliance_Checklist.txt",
        "cluster": "legal",
        "content": """
        Regulatory Compliance Checklist 2025
        [ ] GDPR compliance audit completed
        [ ] Security penetration testing done
        [ ] Employee training on data protection
        [ ] Incident response plan updated
        [ ] Third-party vendor assessments
        [ ] Annual privacy policy review
        [ ] Backup and disaster recovery tested
        """,
        "type": "txt"
    },
]

# Random folder names to scatter files
RANDOM_FOLDERS = [
    "Documents_Misc",
    "Archive_2024",
    "Temp_Files",
    "Downloads",
    "Projects_Active",
    "Reference_Material",
    "Work_Stuff",
    "Personal_Docs",
    "Research_Papers",
    "Meeting_Notes",
    "Reports_Q4",
    "Ideas_Brainstorm",
]

def setup_chaos():
    # 1. Clean Root
    if os.path.exists(SEFS_ROOT):
        shutil.rmtree(SEFS_ROOT)
    os.makedirs(SEFS_ROOT)

    print(f"🌪️  Creating ORGANIZED CHAOS in {SEFS_ROOT}...")
    print(f"📁 Creating {len(RANDOM_FOLDERS)} random folders")
    print(f"📄 Distributing {len(CHAOS_FILES)} files randomly\n")
    
    # 2. Create random folders
    folders = []
    for folder in RANDOM_FOLDERS:
        folder_path = os.path.join(SEFS_ROOT, folder)
        os.makedirs(folder_path, exist_ok=True)
        folders.append(folder_path)
    
    # Also add root as a possible location
    folders.append(SEFS_ROOT)
    
    # 3. Randomly distribute files across folders
    created_count = {"txt": 0, "pdf": 0, "docx": 0}
    
    for file_info in CHAOS_FILES:
        # Pick a random folder
        target_folder = random.choice(folders)
        path = os.path.join(target_folder, file_info["name"])
        
        # Get relative path for display
        rel_path = os.path.relpath(path, SEFS_ROOT)
        
        file_type = file_info["type"]
        cluster = file_info["cluster"]
        
        print(f"  📌 {rel_path:<50} [{cluster:>12}] ({file_type})")

        # Create the file based on type
        if file_type == "pdf" and HAS_REPORTLAB:
            create_pdf(path, file_info["content"])
            created_count["pdf"] += 1
        elif file_type == "docx" and HAS_DOCX:
            create_docx(path, file_info["content"])
            created_count["docx"] += 1
        elif file_type == "txt":
            create_txt(path, file_info["content"])
            created_count["txt"] += 1
        else:
            # Fallback to txt if libraries missing
            txt_path = path.replace(f".{file_type}", ".txt")
            create_txt(txt_path, file_info["content"])
            created_count["txt"] += 1
            
    print("\n" + "="*70)
    print(f"✅ CHAOS COMPLETE!")
    print(f"   Created {created_count['txt']} TXT files")
    print(f"   Created {created_count['pdf']} PDF files")
    print(f"   Created {created_count['docx']} DOCX files")
    print(f"   Scattered across {len(RANDOM_FOLDERS)} folders + root")
    print("="*70)
    print("\n🚀 Ready for SEFS to organize! Start the backend to watch the magic.\n")

if __name__ == "__main__":
    setup_chaos()
