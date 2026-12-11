# GitPulse

**Analytics de repositórios Git para times de engenharia — estatísticas por autor, hotspots de churn, bus factor, linhas de código por linguagem e um dashboard HTML em arquivo único. Python puro, zero dependências.**

> 🇺🇸 English version: [README.md](README.md)

## O que ele faz

- **Autores:** commits, participação %, churn e arquivos tocados por pessoa
- **Hotspots:** arquivos ordenados por churn (linhas adicionadas + removidas) — onde os bugs costumam se esconder
- **Bus factor:** o menor conjunto de autores responsável por 50% dos commits (risco de continuidade)
- **Ritmo do time:** commits por dia da semana, hora e mês
- **LOC por linguagem:** arquivos, linhas totais, em branco e de código
- **Ownership:** quem é o autor principal de cada arquivo

Relatórios em **Markdown**, **JSON** ou **HTML em arquivo único** (sem assets externos, funciona offline).

## Uso rápido

```bash
pip install .
cd seu-repositorio
gitpulse analyze                 # relatório Markdown
gitpulse analyze --format html --output report.html
gitpulse authors                 # autores + bus factor
gitpulse hotspots --limit 20     # arquivos mais arriscados
gitpulse loc                     # LOC por linguagem
gitpulse demo                    # testa com o log de exemplo, sem repositório
```

## Por que o bus factor importa

Bus factor **1** significa que uma única pessoa responde por metade dos commits. Não é elogio — é risco: férias, saída da empresa e burnout viram ponto único de falha. O GitPulse torna o número visível para o time parear, documentar e distribuir a propriedade do código antes que doa.

## Testes

```bash
python -m pytest        # 26 testes
python examples/demo.py
```

Somente biblioteca padrão, somente leitura: o GitPulse roda `git log` e lê arquivos — nunca escreve no seu repositório. Dados de exemplo são fictícios (`example.com`).

## Licença

MIT © Marcelo Sampaio — ver [LICENSE](LICENSE).
