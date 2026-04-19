"""
Testes automatizados para validação de prompts.
"""
import pytest
import yaml
import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from utils import validate_prompt_structure

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"


def load_prompts(file_path: str):
    """Carrega prompts do arquivo YAML."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


class TestPrompts:
    def test_prompt_has_system_prompt(self):
        """Verifica se o campo 'system_prompt' existe e não está vazio."""
        data = load_prompts(PROMPT_PATH)
        assert "system_prompt" in data, "Campo 'system_prompt' não encontrado"
        assert data["system_prompt"].strip(), "Campo 'system_prompt' está vazio"

    def test_prompt_has_role_definition(self):
        """Verifica se o prompt define uma persona (ex: "Você é um Product Manager")."""
        data = load_prompts(PROMPT_PATH)
        system_prompt = data.get("system_prompt", "")
        assert "Você é" in system_prompt, "Prompt não define uma persona com 'Você é'"

    def test_prompt_mentions_format(self):
        """Verifica se o prompt exige formato Markdown ou User Story padrão."""
        data = load_prompts(PROMPT_PATH)
        system_prompt = data.get("system_prompt", "")
        has_user_story_format = "Como um" in system_prompt or "eu quero" in system_prompt
        has_gherkin = "Dado que" in system_prompt or "Quando" in system_prompt or "Então" in system_prompt
        assert has_user_story_format or has_gherkin, (
            "Prompt não menciona formato de User Story ('Como um...') ou Gherkin"
        )

    def test_prompt_has_few_shot_examples(self):
        """Verifica se o prompt contém exemplos de entrada/saída (técnica Few-shot)."""
        data = load_prompts(PROMPT_PATH)
        system_prompt = data.get("system_prompt", "")
        has_example_marker = "EXEMPLO" in system_prompt or "Bug Report:" in system_prompt
        has_output_marker = "Output esperado:" in system_prompt or "Critérios de Aceitação:" in system_prompt
        assert has_example_marker and has_output_marker, (
            "Prompt não contém exemplos de entrada/saída (Few-shot)"
        )

    def test_prompt_no_todos(self):
        """Garante que não há [TODO] no texto."""
        data = load_prompts(PROMPT_PATH)
        system_prompt = data.get("system_prompt", "")
        user_prompt = data.get("user_prompt", "")
        assert "[TODO]" not in system_prompt, "system_prompt contém [TODO] não resolvido"
        assert "[TODO]" not in user_prompt, "user_prompt contém [TODO] não resolvido"

    def test_minimum_techniques(self):
        """Verifica (através dos metadados do yaml) se pelo menos 2 técnicas foram listadas."""
        data = load_prompts(PROMPT_PATH)
        techniques = data.get("techniques_applied", [])
        assert len(techniques) >= 2, (
            f"Mínimo de 2 técnicas requeridas, encontradas: {len(techniques)}"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
