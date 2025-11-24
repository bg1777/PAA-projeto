import sys
import json
import os
from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import torch

# Detecta dispositivo disponível
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"🖥️  Usando device: {device}", file=sys.stderr)

# Paths - usar Path para Windows/Linux/Mac
script_dir = Path(__file__).parent
base_models_path = script_dir.parent / "models" / "llama-python-coder" / "modelo paa"

print(f"🔍 Procurando modelo em: {base_models_path}", file=sys.stderr)

# Encontra a pasta com adapter_config.json recursivamente
model_path = None
for adapter_file in base_models_path.rglob("adapter_config.json"):
    model_path = adapter_file.parent
    break

if not model_path:
    print(f"❌ adapter_config.json não encontrado em {base_models_path}", file=sys.stderr)
    raise FileNotFoundError(f"Nenhum 'adapter_config.json' encontrado em {base_models_path}")

MODEL_PATH = model_path
BASE_MODEL = "unsloth/Llama-3.1-8B-Instruct-bnb-4bit"

print(f"✅ Usando modelo: {MODEL_PATH}", file=sys.stderr)

def load_model():
    """Carrega o modelo uma única vez"""
    print("🔄 Carregando modelo...", file=sys.stderr)
    
    # Se estiver usando CPU, não use quantização
    if device == "cpu":
        print("⚠️  CUDA não disponível. Usando CPU (mais lento).", file=sys.stderr)
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            device_map="cpu",
            torch_dtype=torch.float32
        )
    else:
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            load_in_4bit=True,
            device_map="auto",
            torch_dtype=torch.float16
        )
    
    model = PeftModel.from_pretrained(base_model, str(MODEL_PATH))
    tokenizer = AutoTokenizer.from_pretrained(str(MODEL_PATH))
    model.eval()
    
    print("✅ Modelo carregado!", file=sys.stderr)
    return model, tokenizer

def generate_code(model, tokenizer, instruction, input_text="", max_tokens=128):
    """Gera código Python a partir de uma instrução"""
    if input_text:
        prompt = f'''<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are a helpful Python programming assistant. Provide clear, correct, and well-commented code.<|eot_id|><|start_header_id|>user<|end_header_id|>

{instruction}

{input_text}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

'''
    else:
        prompt = f'''<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are a helpful Python programming assistant. Provide clear, correct, and well-commented code.<|eot_id|><|start_header_id|>user<|end_header_id|>

{instruction}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

'''
    
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id
        )
    
    full_response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    code = full_response.split("assistant<|end_header_id|>")[-1].strip()
    
    return code

def main():
    try:
        # Carrega modelo
        model, tokenizer = load_model()
        
        # Parse da requisição
        req = json.loads(sys.argv[1])
        messages = req["messages"]
        
        # Extrai a última mensagem do usuário
        last_message = messages[-1]["content"]
        
        print(f"🤔 Processando: {last_message[:50]}...", file=sys.stderr)
        
        # Gera resposta (reduzido para 128 tokens para CPU)
        response = generate_code(model, tokenizer, last_message, max_tokens=128)
        
        print(json.dumps({"generated_text": response}))
    
    except Exception as e:
        import traceback
        error_msg = f"{str(e)}\n{traceback.format_exc()}"
        print(json.dumps({"error": error_msg}), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
