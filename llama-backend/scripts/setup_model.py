import os
import zipfile
from pathlib import Path

# Caminho do modelo
script_dir = Path(__file__).parent
base_models_path = script_dir.parent / "models" / "llama-python-coder" / "modelo paa"

print(f"🔍 Procurando ZIP em: {base_models_path}")

# Encontra o arquivo ZIP
zip_files = list(base_models_path.glob("*.zip"))

if not zip_files:
    print("❌ Nenhum arquivo ZIP encontrado!")
    exit(1)

zip_path = zip_files[0]
print(f"📦 Encontrado: {zip_path}")

# Descompacta
print(f"⏳ Descompactando...")
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(base_models_path)

print(f"✅ Descompactação concluída!")

# Lista o que foi extraído
print(f"\n📁 Arquivos extraídos:")
for item in base_models_path.rglob("*"):
    if item.is_file():
        print(f"  {item.relative_to(base_models_path)}")