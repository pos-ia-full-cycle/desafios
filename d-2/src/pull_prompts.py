"""
Script para fazer pull de prompts do LangSmith Prompt Hub.

Este script:
1. Conecta ao LangSmith usando credenciais do .env
2. Faz pull dos prompts do Hub
3. Salva localmente em prompts/bug_to_user_story_v1.yml


SIMPLIFICADO: Usa serialização nativa do LangChain para extrair prompts.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain import hub
from utils import save_yaml, check_env_vars, print_section_header

load_dotenv()

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def pull_prompts_from_langsmith():
    """Faz pull do prompt do LangSmith Hub e retorna os dados extraídos."""
    print_section_header("Pull de Prompts do LangSmith Hub")

    prompt_name = "leonanluppi/bug_to_user_story_v1"
    print(f"Fazendo pull do prompt: {prompt_name}")

    prompt = hub.pull(prompt_name)

    prompt_data = {
        "description": "Prompt para converter bug reports em user stories (v1 - original)",
        "version": "v1",
        "techniques_applied": [],
    }

    for msg in prompt.messages:
        role = msg.__class__.__name__.lower()
        if "system" in role:
            prompt_data["system_prompt"] = msg.prompt.template
        elif "human" in role:
            prompt_data["user_prompt"] = msg.prompt.template

    print(f"Prompt extraído com sucesso!")
    return prompt_data


def main():
    """Função principal"""
    required_vars = ["LANGSMITH_API_KEY"]
    if not check_env_vars(required_vars):
        return 1

    prompt_data = pull_prompts_from_langsmith()

    output_path = PROMPTS_DIR / "bug_to_user_story_v1.yml"
    if save_yaml(prompt_data, str(output_path)):
        print(f"\nPrompt salvo em: {output_path}")
        return 0
    else:
        print("\nErro ao salvar prompt.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
