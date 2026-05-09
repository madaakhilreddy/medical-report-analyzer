from PIL import Image, ImageDraw, ImageFont

def create_sample_report():
    # Create a blank white image
    img = Image.new('RGB', (800, 1000), color='white')
    d = ImageDraw.Draw(img)

    # Use default font
    try:
        font = ImageFont.truetype("arial.ttf", 20)
        title_font = ImageFont.truetype("arial.ttf", 36)
    except IOError:
        font = ImageFont.load_default()
        title_font = ImageFont.load_default()

    # Draw text
    text = """
    GLOBAL HEALTH LABS
    --------------------------------------------------------
    Patient: John Doe                  Date: 2026-05-09
    Age/Sex: 45/Male                   Ref By: Dr. Smith
    --------------------------------------------------------

    Test Name                  Value      Unit       Reference Range
    --------------------------------------------------------
    Hemoglobin                 11.2       g/dL       13.0 - 17.0
    RBC Count                  4.5        thou/mm3   4.5 - 5.5
    WBC Count                  12.5       thou/mm3   4.0 - 11.0
    Platelet Count             150        thou/mm3   150 - 450
    Fasting Blood Sugar        135        mg/dL      70 - 100
    Cholesterol (Total)        240        mg/dL      < 200
    Triglycerides              180        mg/dL      < 150
    HDL Cholesterol            40         mg/dL      40 - 60
    LDL Cholesterol            164        mg/dL      < 100
    --------------------------------------------------------
    End of Report
    """
    
    d.text((50, 50), "MEDICAL TEST REPORT", fill=(0, 0, 0), font=title_font)
    
    y_text = 120
    for line in text.split('\n'):
        d.text((50, y_text), line, fill=(0, 0, 0), font=font)
        y_text += 30

    img.save('sample_report.jpg')
    print("Created 'sample_report.jpg' successfully!")

if __name__ == "__main__":
    create_sample_report()
