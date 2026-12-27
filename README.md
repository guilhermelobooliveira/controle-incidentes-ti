# Controle demonstrativo de incidentes de TI

Aplicação de linha de comando em Python para registrar incidentes fictícios e acompanhar prioridade e status. Os dados são armazenados em um arquivo JSON local; não há servidor nem serviço de backend.

> **Projeto de portfólio e demonstração.** Foi construído com assistência de inteligência artificial. Não representa, por si só, experiência profissional de desenvolvimento do proprietário do portfólio. Não promete conformidade com ITIL nem substitui processos, ferramentas ou controles de uma organização.

## Funcionalidades

- Registrar incidente com título, descrição, categoria e prioridade.
- Gerar identificador sequencial (`INC-0001`, `INC-0002`...).
- Listar incidentes e filtrar por status e/ou prioridade.
- Atualizar status e prioridade e guardar horários UTC de criação e atualização.
- Persistir alterações em JSON com gravação atômica.
- Dados de exemplo inteiramente fictícios em `dados/incidentes.json`.

## Requisitos e execução

Requer Python 3.10 ou superior. Usa somente a biblioteca padrão; não há pacotes externos.

Na raiz do projeto, execute:

```bash
python -m incidentes listar
python -m incidentes criar --titulo "Falha no acesso" --descricao "Exemplo fictício para teste" --categoria acesso --prioridade alta
python -m incidentes listar --status aberto
python -m incidentes listar --prioridade alta
python -m incidentes atualizar INC-0001 --status em_atendimento --prioridade critica
python -m incidentes listar
```

Prioridades aceitas: `baixa`, `media`, `alta`, `critica`. Status aceitos: `aberto`, `em_atendimento`, `resolvido`, `encerrado`.

Por padrão, a aplicação usa `dados/incidentes.json`. Para não alterar o arquivo de demonstração, passe outro caminho **antes** do subcomando:

```bash
python -m incidentes --arquivo /tmp/meus-incidentes.json criar --titulo "Teste" --descricao "Registro local" --categoria rede --prioridade media
python -m incidentes --arquivo /tmp/meus-incidentes.json listar
```

No Windows, substitua `/tmp/meus-incidentes.json` por um caminho local adequado.

## Testes

Execute os testes automatizados com a biblioteca padrão:

```bash
python -m unittest discover -s tests -v
```

A suíte verifica criação e persistência, geração de IDs, filtros, atualizações, validações e tratamento de arquivo JSON inválido.

## Limitações e uso seguro

- É um protótipo local, de usuário único; não tem autenticação, autorização, API, interface web, banco de dados, auditoria, SLA, notificações, anexos ou execução concorrente segura.
- O JSON pode conter informações sensíveis se forem inseridas. Use apenas dados fictícios; não registre nomes, credenciais, dados pessoais, detalhes de clientes ou informações operacionais reais.
- O arquivo de exemplo está versionado. Se usar outro conjunto de dados, mantenha-o fora do repositório (por exemplo, em caminho local não versionado) e aplique controles adequados de acesso e backup.
- Os campos e fluxos são didáticos: não implicam avaliação de impacto, classificação ou tratamento conforme uma política corporativa, nem conformidade com ITIL.
- Não publique dados reais. Este projeto não é apropriado para uso em produção.

## Estrutura

```text
incidentes/        lógica do registro e interface de linha de comando
tests/             testes automatizados com unittest
dados/             registros de demonstração fictícios
```

## Licença

MIT. Consulte `LICENSE`.
