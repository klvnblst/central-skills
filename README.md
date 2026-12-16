# Central Skills

Uma biblioteca de skills para agentes locais no Windows. Mantenha uma única pasta por skill em `~/.agents/skills`, em vez de sincronizar cópias em cada programa.

O auxiliar trabalha apenas com arquivos locais. Não tem telemetria, cliente de rede, serviço residente ou integração com contas. Não baixa pacotes nem executa os scripts das skills que registra.

## Instalar esta skill

Requisitos: Windows, CPython 3.12 ou 3.13, PyYAML 6 e um volume que aceite junções de diretório. Os exemplos usam PowerShell. Se precisar instalar a dependência, use `python -m pip install -r requirements.txt` em um ambiente virtual de confiança. O modo isolado `-I` não lê pacotes da pasta de usuário.

Após revisar o repositório, abra a pasta dele e execute:

```powershell
$lib = Join-Path $HOME '.agents/skills'
$dest = Join-Path $lib 'central-skills'
if (Test-Path -LiteralPath $dest) { throw 'Skill existente: compare antes de atualizar.' }
New-Item -ItemType Directory -Force -Path $lib | Out-Null
New-Item -ItemType Directory -Path $dest -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath ./SKILL.md -Destination $dest
Copy-Item -LiteralPath ./scripts -Destination $dest -Recurse
$cli = Join-Path $dest 'scripts/central.py'
python -I $cli where central-skills
```

Não inicialize um repositório Git dentro da biblioteca pessoal. Se preferir um ambiente virtual, use o mesmo interpretador nos comandos seguintes.

## Registrar outra skill

Para uma pasta local `./exemplo` contendo `SKILL.md` com `name: exemplo`, `description` e corpo em Markdown:

```powershell
python -I $cli check ./exemplo
# Revise os arquivos e confira o hash retornado antes de prosseguir.
python -I $cli install ./exemplo --reviewed-sha256 HASH_DA_ARVORE
python -I $cli where exemplo
python -I $cli list
```

`check` calcula um SHA-256 do inventário. `install` confere novamente o conteúdo e recusa conflitos de nome. O hash identifica o que foi revisado; não comprova autoria nem ausência de código malicioso. Links, alguns arquivos sensíveis e certos executáveis são recusados. Outros arquivos ainda podem conter segredos. Trabalhe com uma pasta local estável, sem edição concorrente.

## Configurar os agentes

- **Codex, Gemini CLI e Copilot CLI:** use a descoberta de `~/.agents/skills` nas versões compatíveis.
- **Hermes:** adicione `~/.agents/skills` à lista `skills.external_dirs`, preservando outras entradas. Mantenha o diretório de criação automática separado para aprendizado privado.
- **Claude Code e OpenCode:** ao instalar novas skills, o auxiliar cria junções se os respectivos diretórios pessoais de skills já existirem. Para disponibilizar a própria `central-skills`, aponte as instruções globais para o manifesto abaixo ou crie uma junção individual em um caminho livre.

Instrução sugerida para cada agente:

> Para localizar ou instalar skills globais, leia `~/.agents/skills/central-skills/SKILL.md`. Use a biblioteca compartilhada e preserve variantes privadas, nativas ou específicas de projetos.

Reabra as sessões para atualizar os índices. Este pacote não migra cópias existentes, não altera configurações dos agentes nem intercepta instaladores externos. Um agente com acesso de escrita pode alterar a mesma skill lida pelos demais. Antes de remover uma junção, confira o destino e remova somente o vínculo.

## Testes

```powershell
python -I -B tests/test_central.py
```

Os testes usam uma biblioteca temporária, sem alterar as skills instaladas.
