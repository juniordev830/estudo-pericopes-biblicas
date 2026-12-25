"""Cria ZIP de fontes local para validação, sem publicação ou licença implícita."""
import argparse
import hashlib
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "README.md", "CHANGELOG.md", "app.py", "relatorio_csv.py", "exemplo.json",
    "docs/ENGENHARIA_REVERSA.md", "docs/specs/csv-sobreposicoes.md",
    "docs/specs/erros-por-bloco.md", "docs/specs/texto-utf8-nos-relatorios.md",
    ".github/workflows/testes.yml", "test_app.py", "test_cobertura_cli.py",
    "test_csv_observacoes.py", "test_diagnostico.py", "test_erros_blocos.py",
    "test_json_size_limit.py", "test_lacunas.py", "test_resumo_cli.py",
    "test_saida_csv.py", "test_sobreposicao_cli.py", "test_stdin.py",
    "test_unicode_exportacao.py", "test_validar_cli.py", "test_validation.py",
    "test_input_safety.py", "test_package.py", "tools/package_release.py",
)


def build(output):
    files = {}
    for name in FILES:
        source = ROOT / name
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"Fonte ausente ou vinculada: {name}")
        files[name] = source.read_bytes()
    files["SHA256SUMS"] = "".join(f"{hashlib.sha256(value).hexdigest()}  {name}\n"
                                for name, value in sorted(files.items())).encode()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, value in sorted(files.items()):
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, value)
    with Path(output).open("xb") as destination:
        destination.write(buffer.getbuffer())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        build(args.output)
    except (ValueError, OSError):
        parser.exit(2, "Não foi possível criar um novo pacote de fontes.\n")
