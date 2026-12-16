# Shared Agent Skills

Uma biblioteca única de skills para todos os seus harnesses de IA no Windows. Instale cada skill uma única vez em `~/.agents/skills` e disponibilize o mesmo conjunto para **Claude Code**, **Codex**, **Gemini CLI**, **Copilot CLI**, **OpenCode**, **Hermes** e qualquer outro agente compatível com a raiz compartilhada — sem duplicar pastas, sem scripts de sincronização e sem versões divergentes entre ferramentas.

## Por que usar

Quem alterna entre vários agentes de terminal e IDEs acaba copiando a mesma skill em três ou quatro diretórios diferentes. Quando uma instrução muda, metade dos agentes fica desatualizada.

O **Shared Agent Skills** resolve isso com uma fonte única de verdade e um auxiliar mínimo em Python (~160 linhas):

- **Instalação única, vários harnesses:** a pasta canônica vive em `~/.agents/skills/<nome>`. Harnesses com suporte nativo leem direto de lá; para Claude Code e OpenCode, o auxiliar cria junções de diretório NTFS (que funcionam no Windows sem permissão de administrador).
- **Revisão antes de publicar:** `check` gera o SHA-256 de toda a árvore de arquivos e `install` exige o mesmo hash revisado, barrando conflitos de nome, links inesperados e arquivos sensíveis (como `.git`, `.env`, chaves e binários).
- **Instalação atômica com rollback:** se qualquer etapa falhar ao criar as junções, a instalação é revertida sem deixar a biblioteca pela metade nem sobrescrever skills locais ou privadas.
- **Zero infraestrutura paralela:** trabalha apenas com arquivos locais. Sem daemon, sem cliente de rede, sem telemetria, sem contas externas e sem executar scripts das skills registradas.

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
