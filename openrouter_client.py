import requests
import base64
import os
import json
import time
from dotenv import load_dotenv

load_dotenv()


class OpenRouterClient:
    def __init__(self, model="nvidia/nemotron-nano-12b-v2-vl:free"):
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables")
        self.model = model
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"

    def _encode_image(self, image_path):
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def analyze_posture(self, image_path, max_retries=3, initial_backoff=1):
        encoded_image = self._encode_image(image_path)

        prompt = """Analyze this person's posture in the image. Return ONLY one of these exact classes:
        - 'no people'
        - 'back posture' 
        - 'good posture'
        
        If you return 'back posture', also include a brief description of the issue in one sentence (max 20 words).
        Focus on spine alignment, shoulder position, and overall body positioning."""

        for attempt in range(max_retries):
            try:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "HTTP-Referer": "https://github.com/pose-corrector",
                    "X-OpenRouter-Title": "Pose Corrector",
                    "Content-Type": "application/json"
                }

                payload = {
                    "model": self.model,
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": prompt
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpeg;base64,{encoded_image}"
                                    }
                                }
                            ]
                        }
                    ]
                }

                response = requests.post(self.api_url, headers=headers, data=json.dumps(payload), timeout=30)
                
                if response.status_code == 404:
                    print(f"Model '{self.model}' not found or not available")
                    print(f"Response body: {response.text[:200]}")
                    raise RuntimeError(f"Model '{self.model}' not found. Check model name on OpenRouter.")
                
                if response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', initial_backoff))
                    if attempt < max_retries - 1:
                        print(f"Rate limited. Retrying in {retry_after} seconds...")
                        time.sleep(retry_after)
                        continue
                    else:
                        raise RuntimeError(f"Rate limited. Max retries ({max_retries}) exceeded.")

                response.raise_for_status()

                result = response.json()
                analysis = result['choices'][0]['message']['content'].strip().lower()

                return self._parse_analysis(analysis)

            except requests.exceptions.Timeout as e:
                if attempt < max_retries - 1:
                    backoff = initial_backoff * (2 ** attempt)
                    print(f"Timeout. Retrying in {backoff} seconds...")
                    time.sleep(backoff)
                    continue
                else:
                    raise RuntimeError(f"API request timed out after {max_retries} attempts: {e}")
            
            except requests.exceptions.RequestException as e:
                if attempt < max_retries - 1:
                    backoff = initial_backoff * (2 ** attempt)
                    print(f"Request failed: {e}. Retrying in {backoff} seconds...")
                    time.sleep(backoff)
                    continue
                else:
                    raise RuntimeError(f"API request failed after {max_retries} attempts: {e}")
            
            except (KeyError, IndexError) as e:
                raise RuntimeError(f"Unexpected API response format: {e}")

        raise RuntimeError(f"Failed to analyze posture after {max_retries} attempts")

    def _parse_analysis(self, analysis):
        analysis_lower = analysis.lower()
        
        if 'no people' in analysis_lower:
            return {"status": "no_people", "issue": "No people detected in image"}

        if 'good posture' in analysis_lower:
            return {"status": "good", "issue": None}

        if 'back posture' in analysis_lower:
            issue = analysis_lower.replace('back posture', '').strip()
            return {"status": "bad", "issue": issue or "Back posture needs correction"}

        return {"status": "unknown", "issue": "Unable to classify posture"}
