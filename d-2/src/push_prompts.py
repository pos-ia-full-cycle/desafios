"""
Script para fazer push de prompts otimizados ao LangSmith Prompt Hub.

Este script:
1. Lê os prompts otimizados de prompts/bug_to_user_story_v2.yml
2. Valida os prompts
3. Faz push PÚBLICO para o LangSmith Hub
4. Adiciona metadados (tags, descrição, técnicas utilizadas)
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain import hub
from langchain_core.prompts import ChatPromptTemplate
from utils import load_yaml, check_env_vars, print_section_header

load_dotenv()

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def validate_prompt(prompt_data: dict) -> tuple[bool, list]:
    """Valida estrutura básica de um prompt (versão simplificada)."""
    errors = []

    required_fields = ["description", "version", "system_prompt", "techniques_applied"]
    for field in required_fields:
        if field not in prompt_data:
            errors.append(f"Campo obrigatório faltando: {field}")

    system_prompt = (prompt_data.get("system_prompt") or "").strip()
    if not system_prompt:
        errors.append("system_prompt está vazio")
    if "TODO" in system_prompt or "[TODO]" in system_prompt:
        errors.append("system_prompt ainda contém TODOs")

    techniques = prompt_data.get("techniques_applied") or []
    if len(techniques) < 2:
        errors.append(
            f"Mínimo de 2 técnicas requeridas, encontradas: {len(techniques)}"
        )

    return (len(errors) == 0, errors)


def push_prompt_to_langsmith(prompt_name: str, prompt_data: dict) -> bool:
    """Faz push do prompt otimizado para o LangSmith Hub (PÚBLICO)."""
    print(f"\nFazendo push do prompt: {prompt_name}")

    system_prompt = prompt_data["system_prompt"]
    user_prompt = prompt_data.get("user_prompt", "{bug_report}")

    chat_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("human", user_prompt),
        ]
    )

    techniques = prompt_data.get("techniques_applied", [])
    description = prompt_data.get("description", "")

    tags = ["bug-to-user-story", "mba-ia", "optimized"] + [
        t.lower().replace(" ", "-") for t in techniques
    ]

    try:
        url = hub.push(
            prompt_name,
            chat_prompt,
            new_repo_is_public=True,
            new_repo_description=description,
            tags=tags,
        )
        print(f"✓ Prompt publicado: {url}")
        return True
    except Exception as e:
        print(f"✗ Erro ao publicar prompt: {e}")
        return False


def main():
    print_section_header("Push de Prompts para o LangSmith Hub")

    required_vars = ["LANGSMITH_API_KEY", "USERNAME_LANGSMITH_HUB"]
    if not check_env_vars(required_vars):
        return 1

    username = os.getenv("USERNAME_LANGSMITH_HUB")

    prompt_file = PROMPTS_DIR / "bug_to_user_story_v2.yml"
    prompt_data = load_yaml(str(prompt_file))
    if prompt_data is None:
        return 1

    is_valid, errors = validate_prompt(prompt_data)
    if not is_valid:
        print("✗ Prompt inválido. Erros encontrados:")
        for err in errors:
            print(f"   - {err}")
        return 1
    print("✓ Prompt validado com sucesso")

    prompt_name = f"{username}/bug_to_user_story_v2"
    success = push_prompt_to_langsmith(prompt_name, prompt_data)

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
