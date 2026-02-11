"""
Quick script to generate sample PDF and DOCX files for SEFS demo
"""
import os

# Create PDF using reportlab
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    
    def create_pdf(filename, content):
        c = canvas.Canvas(filename, pagesize=letter)
        c.setFont("Helvetica", 12)
        y = 750
        for line in content.split('\n'):
            c.drawString(72, y, line)
            y -= 20
        c.save()
        print(f"✅ Created {filename}")
    
    # Create sample PDFs
    create_pdf("../SEFS_ROOT/FolderA/robotics_research.pdf", 
               "Robotics and Autonomous Systems\n\n" +
               "Robotic systems combine mechanical engineering, computer vision, and AI.\n" +
               "Autonomous navigation uses SLAM algorithms and sensor fusion.\n" +
               "Machine learning enables robots to adapt to dynamic environments.")
    
    create_pdf("../SEFS_ROOT/FolderD/thai_cuisine.pdf",
               "Thai Cuisine and Culinary Traditions\n\n" +
               "Thai food balances sweet, sour, salty, and spicy flavors.\n" +
               "Tom yum, pad thai, and green curry represent classic dishes.\n" +
               "Fish sauce, lime, chilies, and lemongrass create distinctive tastes.")
               
except Exception as e:
    print(f"❌ PDF creation failed: {e}")
    print("Install: pip install reportlab")

# Create DOCX files using python-docx
try:
    from docx import Document
    
    def create_docx(filename, title, content):
        doc = Document()
        doc.add_heading(title, 0)
        for para in content.split('\n\n'):
            if para.strip():
                doc.add_paragraph(para)
        doc.save(filename)
        print(f"✅ Created {filename}")
    
    # Create sample DOCX files
    create_docx("../SEFS_ROOT/FolderB/reinforcement_learning.docx",
                "Reinforcement Learning Fundamentals",
                "Reinforcement learning trains agents through reward signals. Q-learning and policy gradients optimize decision-making strategies.\n\n" +
                "Deep reinforcement learning combines neural networks with RL algorithms. Applications include game playing, robotics, and autonomous systems.\n\n" +
                "Actor-critic methods and PPO represent modern approaches to continuous control tasks.")
    
    create_docx("../SEFS_ROOT/FolderE/geothermal_energy.docx",
                "Geothermal Energy Systems",
                "Geothermal power taps Earth's internal heat for electricity generation. Heat pumps and binary cycle plants extract thermal energy efficiently.\n\n" +
                "Volcanic regions offer high-temperature resources for power production. Enhanced geothermal systems expand accessible reserves.\n\n" +
                "Sustainable baseload power complements intermittent renewable sources like solar and wind energy.")
                
except Exception as e:
    print(f"❌ DOCX creation failed: {e}")
    print("Install: pip install python-docx")

print("\n✨ File generation complete!")
