---
name: central-skills
description: Instalar e localizar skills compartilhadas no Windows.
---
# Central Skills

Use para instalar, importar, localizar ou atualizar uma skill de uso geral. A raiz comum é `~/.agents/skills`, onde `~` representa a pasta pessoal do usuário atual. Cada skill ocupa `<nome>/SKILL.md` e mantém seus recursos na mesma pasta. Resolva referências a partir da pasta da skill, não do projeto aberto. Preserve variantes nativas e mantenha material privado, configurações, credenciais, memórias e skills de projeto fora da biblioteca.

## Instalação

Nos exemplos em PowerShell, `$cli` aponta para `scripts/central.py` dentro da pasta desta skill. Se o arquivo não estiver lá, pare e peça a instalação do pacote completo.

1. Confira `python -I $cli list` e `python -I $cli where NOME`. Se já existir, informe o caminho. Não use instaladores que criam cópias em vários agentes. Uma integração exclusiva precisa de confirmação para instalação local.
2. Antes de baixar um pacote, informe a origem e peça permissão. Fixe a revisão e confira o SHA-256 do artefato com a fonte quando disponível. Nunca ignore bloqueios de segurança. Inspecione o conteúdo fora de qualquer índice de skills. Revise instruções, scripts, licenças, dependências, rede e possíveis segredos. Não execute o pacote durante o registro.
3. Prepare uma pasta com o nome da skill, sem metadados Git ou dados privados. Para pacotes múltiplos, confira as dependências e revise todos os componentes antes de instalar o primeiro. Cada instalação é independente.
4. Execute `python -I $cli check PASTA`. Após revisar a árvore correspondente, execute `python -I $cli install PASTA --reviewed-sha256 HASH_DA_ARVORE`. Este hash não é o do arquivo compactado. O auxiliar não substitui destinos existentes. Em caso de conflito, pare e informe o usuário.
5. Verifique com `python -I $cli where NOME`. Releia o manifesto e confira a descoberta no programa de destino. Se necessário, abra outra sessão. Informe o caminho e os testes realizados.

## Atualização

Compare a árvore inteira e preserve personalizações. Faça backup fora dos índices e peça confirmação para resolver divergências. Não apague recursivamente o conteúdo de junções: elas apontam para a pasta real. Não propague automaticamente alterações de terceiros. O auxiliar não faz atualizações destrutivas.
