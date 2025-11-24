import os
import zipfile
from pathlib import Path
import shutil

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
print(f"⏳ Descompactando {zip_path.name}...")
try:
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(base_models_path)
    print(f"✅ Descompactação concluída!")
except Exception as e:
    print(f"❌ Erro ao descompactar: {e}")
    exit(1)

# Lista o que foi extraído
print(f"\n📁 Estrutura após descompactação:")
for item in sorted(base_models_path.rglob("*")):
    if item.is_file():
        relative = item.relative_to(base_models_path)
        print(f"  {relative}")

# Verifica se adapter_config.json existe
adapter_config = list(base_models_path.rglob("adapter_config.json"))
if adapter_config:
    print(f"\n✅ Encontrado adapter_config.json em: {adapter_config[0].parent}")
else:
    print(f"\n⚠️  adapter_config.json não encontrado!")