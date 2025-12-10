import os
import requests
import os
import requests

def load_env(env_path=".env"):
    """Lightweight .env reader without external libraries."""
    if not os.path.exists(env_path):
        raise FileNotFoundError(f"{env_path} not found")

    with open(env_path, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ[key.strip()] = value.strip()

def get_llama_response(chunk, env_path=".env"):
    # Load env file manually
    load_env(env_path)

    url = os.getenv("OLLAMA_URL")
    model = os.getenv("Model_NAME")
    if not url:
        raise ValueError("OLLAMA_URL not found in .env")
    prompt = f"""
    CRITICAL INSTRUCTION: Return ONLY JSON format. No explanations, no text, just pure JSON.

ANALYZE THIS PL/SQL CODE: {chunk}

EXTRACT ALL TABLE MAPPINGS and return them in this EXACT JSON structure for each row:
[
  {{
    "Target Table Name": "string",
    "Target Column Name": "string", 
    "Source Table Name": "string",
    "Source Column Name": "string",
    "Transformation Logic": "string",
    "Data Type": "string",* put the data type.
    "Primary Key": "", * if the column is part of primary key put the column name else N
    "Nullable": "", * if the column is nullable put Y else N
    "Comments/Business Rules": "string" * this should be added mandatorily.
  }}
]
NOW RETURN ONLY THE JSON ARRAY, NOTHING ELSE AS PER THE RULES BELOW:
FOLLOW THESE RULES:
1. For each CREATE TABLE statement, extract ALL column mappings
2. INclude the temporary tables which are used while transfering the data.
3. For INSERT/SELECT statements, map source to target columns
4. Identify transformations like CASE statements, string functions, calculations
5. Include both explicit and implicit data type conversions
6. only return the JSON array as per the structure above nothing else 
7. suitable Comments/Business Rules has to be present .
    """
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(url, json=payload)

        if response.status_code == 200:
            data = response.json()
            return data.get("response", "")
        else:
            return f"Error {response.status_code}: {response.text}"

    except requests.exceptions.RequestException as e:
        return f"Request failed: {str(e)}"

def get_llama_response2(raw_json, env_path=".env"):
    
    load_env(env_path)

    url = os.getenv("OLLAMA_URL")
    model = os.getenv("Model_NAME")
    if not url:
        raise ValueError("OLLAMA_URL not found in .env")
    Instructions = """
    CRITICAL INSTRUCTION: Return ONLY JSON format. No explanations, no text, just pure JSON.
FOLLOW THESE RULES:
1. Combine all the json together to form a single json.
2. Remove all the duplicate entries and keep only the unique ones.
3. The json should be in Strict json format and remove all the extra spaces, '[]' and new lines or kind of extra data.
4. Strictly no explanation other than json should be given .

    """
    prompt = Instructions + "\n" + raw_json
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(url, json=payload)

        if response.status_code == 200:
            data = response.json()
            return data.get("response", "")
        else:
            return f"Error {response.status_code}: {response.text}"

    except requests.exceptions.RequestException as e:
        return f"Request failed: {str(e)}"


