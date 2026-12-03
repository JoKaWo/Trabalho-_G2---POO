# Ficha de Academia

Aplicativo web para registrar treinos, acompanhar a progressão de carga, o peso corporal e a alimentação.
Trabalho de G2 de Programação Orientada a Objeto.

Equipe: Elisa Diefenthäler Jost, Josué Kaufmann Wolfgramm, Pedro Kahl Pereira e Vitor Jachini de Lima.

**Tecnologias:** Python 3.10+, Flask (interface web), SQLite com Flask-SQLAlchemy (persistência), Flask-Login (login).

## Como rodar

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

pip install -r requirements.txt
python run.py
```

Abra http://127.0.0.1:5000, crie uma conta e entre.
O banco `instance/ficha.db` é criado sozinho na primeira execução, já com um catálogo de grupos musculares, exercícios e alimentos (kcal e macros por 100 g).
Para começar do zero, apague esse arquivo.

## O que já tem

- Cadastro, login e logout
- Layout com as abas Treino, Evolução, Peso e Nutrição
- Aba Treino: rotinas, registro por formulário e por texto, exercícios próprios, histórico e detalhe
- Aba Evolução: resumo (treinos por semana, volume) e progressão por exercício (1RM estimado)
- Aba Peso: registrar peso, fase e meta, projeção da meta e histórico com gráfico
- Aba Nutrição:
  - **Metas:** perfil (sexo, nascimento, altura, atividade, fase) e metas de calorias e macros (Mifflin-St Jeor)
  - **Montar refeição:** digite os alimentos de uma refeição (ex.: `ovo, pão, queijo, banana`) e o app divide as calorias entre eles, mostrando quantidade, kcal e macros. Dá para fixar quantidade (`3 ovos`, `200g de arroz`) e salvar no diário
  - **Diário:** lançamento por refeição e dia, com totais contra a meta
  - **Ajuste com IA:** sugestão de calorias por regra (ritmo real de peso x ritmo necessário). Não usa IA externa
- As classes do banco em `app/models/`, seguindo o DER do trabalho
- Testes em `tests/` (rode com `pytest`): cobrem login, as quatro abas, montagem de refeição e isolamento entre usuários (45 testes)

## Estrutura

```
app/
  __init__.py          cria o app, registra as abas e o banco
  extensions.py        db (SQLAlchemy) e login_manager
  seed.py              catálogo inicial de exercícios e alimentos
  models/              classes do banco
    usuario.py         Usuario
    treino.py          GrupoMuscular, Exercicio, Rotina, RotinaDia, RotinaExercicio, Treino, Serie
    peso.py            MetaPeso, RegistroPeso
    nutricao.py        Refeicao, ItemAlimentar
    alimento.py        Alimento (catálogo com valores por 100 g)
  auth/                login e cadastro
  treino/  evolucao/  peso/  nutricao/   rotas de cada aba
  templates/           páginas HTML (base.html é o layout comum)
  static/css/style.css estilos e cores
tests/                 testes
```

## Limitações conhecidas

- O "Ajuste com IA" e a montagem de refeição são regras automáticas, sem modelo de IA.
- Na montagem, as porções são arredondadas (1 pão, 1 fatia, 5 em 5 g), então o total pode ficar um pouco abaixo do alvo.
- O lançamento de treino por texto sempre grava com a data de hoje.

## Dicas rápidas

- O usuário logado está em `current_user` (ex.: `current_user.treinos`, `current_user.registros_peso`).
- Para salvar no banco: `db.session.add(objeto)` e depois `db.session.commit()`.
- Se alguma classe em `app/models/` mudar, apague o `instance/ficha.db` local para o banco ser recriado.
