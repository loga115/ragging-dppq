import os
from dotenv import load_dotenv
import re
import google.generativeai as genai

# Load Gemini API key from .env file
def detector(plant, symptoms):
    load_dotenv()
    API_KEY = os.getenv('GEMINI_API_KEY')
    if not API_KEY:
        raise ValueError("GEMINI_API_KEY not found in .env file")

    genai.configure(api_key=API_KEY)

    # Get plant name from user and load corresponding diseases description file
    plant = plant.strip().lower()
    # Find the disease description file matching the pattern: plant + description + disease
    files = os.listdir("ipm_handbooks")
    pattern = re.compile(rf"{plant}.*description.*disease.*\.txt", re.IGNORECASE)
    diseases_file = next((f for f in files if pattern.match(f)), None)
    if not diseases_file:
        raise FileNotFoundError(f"no file '{plant}' ({diseases_file})")
    abspath = os.path.abspath(f"ipm_handbooks/{diseases_file}")
    with open(abspath, "r", encoding="utf-8") as f:
        context = f.read() 

    prompt = f"""
    You are an expert in plant pathology. Using the following handbook section, identify the most likely disease based on the farmer's input. 

    Handbook Section:\n{context}\n
    Farmer Input: {symptoms}\n
    Return only the disease name and a brief reason for your choice.
    """

    model = genai.GenerativeModel(model_name="gemini-2.5-pro")
    response = model.generate_content([prompt])
    print("\nGemini Response:")
    print(response.text)

    # example coffee disease: Coffee leaf rust
    #Symptoms: small, pale yellow spots on the upper surface of the leaves
    pattern = re.compile(rf"{plant}.*crop.*ipm.*\.txt", re.IGNORECASE)
    ipmf = next((f for f in files if pattern.match(f)), None)
    if not ipmf:
        raise FileNotFoundError(f"no file '{plant}' ({ipmf})")
    abspath = os.path.abspath(f"ipm_handbooks/{ipmf}")
    with open(abspath, "r", encoding="utf-8") as f:
        ipm_context = f.read()

    ### Disease Section

    disease = response.text.split('\n')[0].strip()
    prompt = f"""
    You are an expert in integrated pest management. Using the following handbook section, return the recommended treatments for the disease specified. 

    Handbook Section:\n{ipm_context}\n
    Disease: {disease}\n
    Return only the treatment recommendations and a brief reason for your choice.
    """

    model = genai.GenerativeModel(model_name="models/gemini-2.5-pro")
    response = model.generate_content([prompt])
    print("\nGemini Treatment Recommendation:")
    print(response.text)

testDic = {
    'coffee': 'yellow spots on leaves',
    'wheat': 'rust spots on leaves',
    'wheat': 'white powdery substance on leaves',
    'maize': 'large leaf lesions',
    'tomato': 'yellowing leaves with dark spots',
    'garlic': 'white mold on bulbs'
}

for p, s in testDic.items():
    print(f"\nTesting for plant: {p} with symptoms: {s}")
    detector(p, s)