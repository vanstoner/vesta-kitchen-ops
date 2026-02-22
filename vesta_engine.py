from google import genai
from google.genai import types
import json
import os
from PIL import Image

class VestaEngine:
    def __init__(self):
        # Using the modern SDK and targeting Gemini 3 Flash
        self.client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
        self.model_id = "gemini-3-flash-preview"

    def verify_recipe(self, recipe_text, personas):
        """Requirement 2: Sanity checks recipes for the family."""
        prompt = f"""
        Analyze this recipe for a family of 6.
        Personas: {personas}
        
        Return a JSON object with these keys:
        'name', 'ingredients' (list), 'cost' (int), 'low_fodmap' (bool), 
        'protein_score' (string), 'sanity_summary', 'instructions' (dict with keys: Main, Mom, 19yo, Dad)
        
        Recipe: {recipe_text}
        """
        try:
            # New SDK uses client.models.generate_content
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type='application/json' # Forces clean JSON
                )
            )
            return json.loads(response.text)
        except Exception as e:
            return {"error": f"Gemini 3 Error: {str(e)}"}

    def process_receipt(self, image_file):
        """Requirement 4/5: Vision-based inventory refill."""
        try:
            img = Image.open(image_file)
            prompt = "Extract items from this receipt. Return JSON list: [{'item_name': str, 'price': float, 'quantity': int}]"
            
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[prompt, img],
                config=types.GenerateContentConfig(
                    response_mime_type='application/json'
                )
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Receipt Processing Error: {e}")
            return []
