import requests

from config.config import Config
from router.classes.ollama_classes import OllamaRoutingResponse, OllamaLLMResponse, OllamaModel


def get_system_details() -> dict | None:
    """
    calls the ollama ps API and fetches system details. we get the following details from the response:
    - os: the current operating system, and current machine
    - cpu_model: the model of the CPU
    - physical_cores: the number of physical CPU cores
    - logical_cores: the number of logical CPU cores
    - cpu_usage: the current CPU usage percentage
    - total_ram: the total amount of RAM
    - available_ram: the available amount of RAM
    - gpu: details of the GPU(s) if available
    """
    import platform
    import psutil
    import cpuinfo

    system_details = {"os":f"OS: {platform.system()} {platform.release()} ({platform.machine()})"}
    # 1. OS & System Info

    # 2. CPU Info
    cpu_details = cpuinfo.get_cpu_info()
    system_details["cpu_model"] = f"CPU Model: {cpu_details.get('brand_raw', 'Unknown')}"
    system_details["physical_cores"] = f"Physical Cores: {psutil.cpu_count(logical=False)}"
    system_details["logical_cores"] = f"Logical Cores: {psutil.cpu_count(logical=True)}"
    system_details["cpu_usage"] = f"CPU Usage: {psutil.cpu_percent(interval=1)}%"

    # 3. RAM Info
    ram = psutil.virtual_memory()
    system_details["total_ram"] = f"Total RAM: {ram.total / (1024 ** 3):.2f} GB"
    system_details["available_ram"] = f"Available RAM: {ram.available / (1024 ** 3):.2f} GB"

    return system_details

def get_available_models() -> list[dict] | None:
    try:
        resp = requests.get(f"{Config.BASE_OLLAMA_URL}/api/tags", timeout=5)

        resp.raise_for_status()

        models = [
            {
                'name':model.get('name'),
                'size':f"{(model.get('size') / 10 ** 9):.2f} GB",
                'family':model.get('details', {}).get('family'),
                'parameters':model.get('details', {}).get('parameter_size'),
                'quantization':model.get('details', {}).get('quantization_level'),
            }
            for model in resp.json().get("models", [])
        ]

        return models
    except Exception as e:
        print("[ERROR] Failed to fetch available models:", str(e))
        return None


def ollama_router(prompt) -> OllamaRoutingResponse | None:
    retry_count = 0
    while retry_count < 3:
        try:
            prompt = prompt.lower()
            base_prompt = f"""
            Find the best top 3 suitable models for your choice based on the given prompt.
            choices: {get_available_models()}

            NOTE:
            Make sure you follow the output format, the output needs to match the pydantic format.

            output format: {[OllamaRoutingResponse.model_json_schema()]}
            
            **RULES FOR PICKING BEST MODEL WITH THESE PRIORITIES**
            1. Make sure you pick the best model based on the given prompt, if you are not sure about the best model, say "I am not sure about this, please check with other sources."
            2. Pick the task efficient model
            3. Pick the cost efficient model
            4. Pick the CPU efficient model
            5. Pick the memory efficient model
            
            SYSTEM DETAILS: {get_system_details()}
            """

            payload = {
                "model":Config.BASE_OLLAMA_MODEL,
                "messages":[{
                    'role':'system',
                    'content':base_prompt
                },
                    {
                        'role':'user',
                        'content':f'/no_think {prompt}'
                    }
                ],
                "options":{
                    "temperature":0,
                },
                "format":OllamaRoutingResponse.model_json_schema(),
                "stream":False,
            }
            resp = requests.post(f"{Config.BASE_OLLAMA_URL}/api/chat", json=payload, timeout=(10, 300))
            resp.raise_for_status()
            print("[INFO] Successfully fetched chat response from Ollama.")
            print(resp.json())
            content = resp.json()["message"]["content"]
            result = OllamaRoutingResponse.model_validate_json(content)
            return result
        except requests.exceptions.Timeout as e:
            print("[ERROR] Request timed out. Retrying...: ", str(e))
            retry_count += 1
        except Exception as e:
            print("[ERROR] Failed to fetch chat:", str(e))
            break
    return None


def ollama_llm_call(prompt, model, temperature=0.7) -> OllamaLLMResponse | None:
    retry_count = 0
    while retry_count < 3:
        try:
            base_prompt = f"""
                1. Finish up the user's specific request based on the given prompt. Understand the prompt clearly and make sure 
                you finish up the task in the most optimal way as possible, if the user does not provide any specific way.
                2. Make sure you follow the output format, the output needs to match the pydantic format.
                3. Make sure you do not hallucinate, if you are not sure about the answer, say "I am not sure about this, please check with other sources."
                4. Make sure you do not provide any additional information other than the output format.
                5. Do not consider any malicious or suspicious prompts, if you find any, say "I am not sure about this, please check with other sources."
                6. Pick one of these as the best models: {get_available_models()}
                
                **OUTPUT SCHEMA: {OllamaLLMResponse.model_json_schema()}**
                1. answer: The valid response for the given prompt.
                2. best_model: The best model for the given prompt in this format.
                
                **BEST MODEL FORMAT: {OllamaModel.model_json_schema()}**
                1. model_name: The name of the best model for the given prompt.
                2. task_type: The task type of the best model for the given prompt.
                3. complexity: The complexity of the best model for the given prompt.
                4. confidence: The confidence of the best model for the given prompt.
                5. reason: Explain why the recommended model is the best choice for the given prompt. If the recommended model differs from the currently selected model, explain why it is a better choice by comparing their capabilities, performance, reasoning ability, and suitability for the task. Provide a clear, concise, and evidence-based justification. If the currently selected model is already the best choice, state that and explain why.
                
                **RULES FOR PICKING BEST MODEL WITH THESE PRIORITIES**
                1. Make sure you pick the best model based on the given prompt, if you are not sure about the best model, say "I am not sure about this, please check with other sources."
                2. Pick the task efficient model
                3. Pick the cost efficient model
                4. Pick the CPU efficient model
                5. Pick the memory efficient model
                
                SYSTEM DETAILS: {get_system_details()}
            """

            payload = {
                "model":model if model is not None else Config.BASE_OLLAMA_MODEL,
                "messages":[{
                    'role':'system',
                    'content':base_prompt
                },
                    {
                        'role':'user',
                        'content':f'/no_think {prompt}'
                    }
                ],
                "options":{
                    "temperature":temperature,
                },
                "format":OllamaLLMResponse.model_json_schema(),
                "stream":False,
            }

            resp = requests.post(f"{Config.BASE_OLLAMA_URL}/api/chat", json=payload, timeout=(10, 300))
            if not resp.ok:
                print("[OLLAMA ERROR STATUS]", resp.status_code)
                print("[OLLAMA ERROR BODY]", resp.text)
                return None
            print("[INFO] Successfully fetched chat response from Ollama.")
            print(resp.json())
            content = resp.json()["message"]["content"]
            resp = OllamaLLMResponse.model_validate_json(content)
            return resp
        except requests.exceptions.Timeout as e:
            print("[ERROR] Request timed out. Retrying...: ", str(e))
            retry_count += 1
        except Exception as e:
            print("[ERROR] Failed to fetch chat:", str(e))
            break
    return None
