"""Testes de ponta a ponta: usuário cria conta e usa todas as abas."""
from datetime import date, timedelta

from app.extensions import db
from app.models import Exercicio, Refeicao, Rotina, Treino


def _exercicio_id(app, nome):
    with app.app_context():
        return db.session.query(Exercicio).filter_by(nome=nome).first().id


def test_registrar_treino_e_ver_detalhe(app, logado):
    ex = _exercicio_id(app, "Supino reto")
    r = logado.post("/treino/registrar", data={"nome": "Upper A", "tipo": "Upper", "exercicio_id": [str(ex)],
                                               "cargas": ["60, 60, 55"], "repeticoes": ["10, 8, 8"]},
                    follow_redirects=True)
    assert "Treino registrado com sucesso".encode() in r.data
    assert b"Supino reto" in r.data and b"Upper A" in r.data
    assert "Upper A".encode() in logado.get("/treino/historico").data


def test_registrar_treino_invalido(app, logado):
    ex = _exercicio_id(app, "Supino reto")
    r = logado.post("/treino/registrar", data={"exercicio_id": [str(ex)], "cargas": ["60, 60"], "repeticoes": ["10"]})
    assert "Confira carga e repeti".encode() in r.data
    r = logado.post("/treino/registrar", data={})
    assert "pelo menos um exerc".encode() in r.data
    with app.app_context():
        assert Treino.query.count() == 0


def test_lancar_por_texto(app, logado):
    r = logado.post("/treino/registrar/texto", data={"nome": "Peito", "texto": "supino reto: 60x10, 60x8\nRosca direta: 20x12"},
                    follow_redirects=True)
    assert b"Peito" in r.data
    with app.app_context():
        assert Treino.query.one().volume_total() == 60 * 10 + 60 * 8 + 20 * 12


def test_texto_invalido(logado):
    r = logado.post("/treino/registrar/texto", data={"texto": "Exercício inexistente: 10x10"})
    assert "não encontrado".encode() in r.data
    r = logado.post("/treino/registrar/texto", data={"texto": "Supino reto: abc"})
    assert "não entendi".encode() in r.data


def test_rotina_criar_e_excluir(app, logado):
    ex = _exercicio_id(app, "Agachamento livre")
    r = logado.post("/treino/rotinas/nova", data={"nome": "Legs", "tipo": "Legs", "dias": [str(date.today().weekday())],
                                                  "exercicio_id": [str(ex)], "series_alvo": ["4"],
                                                  "reps_min": ["6"], "reps_max": ["10"]}, follow_redirects=True)
    assert b"Rotina criada" in r.data and b"Agachamento livre" in r.data
    assert b"Legs" in logado.get("/treino/").data  # aparece como treino de hoje
    with app.app_context():
        rid = Rotina.query.one().id
    assert b"Rotina exclu" in logado.post(f"/treino/rotinas/{rid}/excluir", follow_redirects=True).data


def test_rotina_invalida(logado):
    r = logado.post("/treino/rotinas/nova", data={"nome": "", "exercicio_id": [""]})
    assert b"nome para a rotina" in r.data or "Adicione pelo menos".encode() in r.data


def test_exercicio_proprio(logado):
    r = logado.post("/treino/exercicios", data={"nome": "Remada unilateral", "grupo_id": "2", "equipamento": "Halter"},
                    follow_redirects=True)
    assert b"Remada unilateral" in r.data
    r = logado.post("/treino/exercicios", data={"nome": "Remada unilateral", "grupo_id": "2"})
    assert "já cadastrou".encode() in r.data


def test_evolucao(app, logado):
    ex = _exercicio_id(app, "Supino reto")
    for dias, carga in ((14, "50"), (7, "55"), (0, "60")):
        logado.post("/treino/registrar", data={"data": (date.today() - timedelta(days=dias)).isoformat(), "exercicio_id": [str(ex)],
                                               "cargas": [carga], "repeticoes": ["10"]})
    r = logado.get("/evolucao/")
    assert b"3</strong><span>treinos registrados" in r.data
    r = logado.get(f"/evolucao/exercicio?id={ex}")
    assert b"polyline" in r.data and b"60,0 kg" in r.data


def test_nutricao_completo(app, logado):
    assert b"falta informar" in logado.get("/nutricao/").data
    logado.post("/peso/registrar", data={"peso": "80"})
    r = logado.post("/nutricao/perfil", data={"sexo": "M", "data_nascimento": "1995-01-01", "altura": "180",
                                              "nivel_atividade": "1.55", "fase": "cut"}, follow_redirects=True)
    assert b"Perfil salvo" in r.data and b"kcal por dia" in r.data
    r = logado.post("/nutricao/diario/item", data={"refeicao": "Almoço", "alimento": "Arroz", "kcal": "200,5",
                                                   "proteina_g": "4", "carboidrato_g": "44", "gordura_g": "1"},
                    follow_redirects=True)
    assert b"Arroz" in r.data and b"Alimento adicionado" in r.data
    with app.app_context():
        item = Refeicao.query.one().itens[0]
        assert item.kcal == 200.5
        iid = item.id
    logado.post(f"/nutricao/diario/item/{iid}/excluir")
    with app.app_context():
        assert Refeicao.query.count() == 0
    assert b"Sugest" in logado.get("/nutricao/ajuste").data


def test_nutricao_validacao(logado):
    assert b"Escolha a refei" in logado.post("/nutricao/diario/item", data={"refeicao": "X", "alimento": "a"},
                                             follow_redirects=True).data
    assert b"n\xc3\xbameros" in logado.post("/nutricao/diario/item", data={"refeicao": "Jantar", "alimento": "a", "kcal": "abc"},
                                           follow_redirects=True).data
    assert b"Informe" in logado.post("/nutricao/perfil", data={"sexo": "M"}, follow_redirects=True).data


def test_isolamento_entre_usuarios(app, client):
    client.post("/cadastro", data={"nome": "A", "email": "a@a.com", "senha": "123456"})
    ex = _exercicio_id(app, "Supino reto")
    client.post("/treino/registrar", data={"exercicio_id": [str(ex)], "cargas": ["10"], "repeticoes": ["10"]})
    client.get("/sair")
    client.post("/cadastro", data={"nome": "B", "email": "b@b.com", "senha": "123456"})
    assert client.get("/treino/historico/1").status_code == 404
    assert client.post("/treino/historico/1/excluir").status_code == 404


def test_montar_refeicao_com_alimentos_do_banco(app, logado):
    r = logado.post("/nutricao/montar", data={"refeicao": "Café da manhã", "kcal_alvo": "500",
                                              "alimentos": "ovo, pão e queijo, banana"})
    assert r.status_code == 200
    for nome in ("Ovo cozido", "Pão francês", "Queijo muçarela", "Banana"):
        assert nome.encode() in r.data
    from app.nutricao.montar import montar_refeicao
    with app.app_context():
        itens, nao = montar_refeicao("ovo, pao, queijo, banana", 500)
        assert nao == [] and len(itens) == 4
        assert 400 <= sum(i["kcal"] for i in itens) <= 620  # porções arredondadas, perto do alvo
        itens, _ = montar_refeicao("3 ovos, 200g de arroz, frango", 700)
        ovo = next(i for i in itens if i["alimento"] == "Ovo cozido")
        arroz = next(i for i in itens if i["alimento"].startswith("Arroz"))
        assert ovo["gramas"] == 150 and ovo["informado"] and arroz["gramas"] == 200


def test_montar_refeicao_alimento_desconhecido_e_erros(logado):
    r = logado.post("/nutricao/montar", data={"refeicao": "Almoço", "kcal_alvo": "600", "alimentos": "ovo, pizza de marte"})
    assert b"pizza de marte" in r.data and b"Ovo cozido" in r.data
    assert "Não reconheci".encode() in logado.post("/nutricao/montar", data={"refeicao": "Almoço", "kcal_alvo": "600", "alimentos": "xyz"}).data
    assert b"Informe as calorias" in logado.post("/nutricao/montar", data={"refeicao": "Almoço", "alimentos": "ovo"}).data


def test_salvar_refeicao_montada_no_diario(app, logado):
    r = logado.post("/nutricao/montar/salvar", data={"refeicao": "Jantar", "alimento": ["Arroz branco cozido", "Peito de frango grelhado"],
                                                     "quantidade": ["150 g", "120 g"], "kcal": ["192", "191"],
                                                     "proteina_g": ["3.8", "38"], "carboidrato_g": ["42", "0"],
                                                     "gordura_g": ["0.3", "3"]}, follow_redirects=True)
    assert b"adicionada ao di" in r.data and b"Peito de frango" in r.data


def test_pagina_404_com_visual_do_app(logado):
    r = logado.get("/treino/historico/999")
    assert r.status_code == 404 and "Página não encontrada".encode() in r.data


def test_seed_corrige_alimento_existente(app):
    from app.models import Alimento
    from app.seed import popular_alimentos
    with app.app_context():
        pao = Alimento.query.filter_by(nome="Pão francês").one()
        pao.unidade_nome = "errado"
        db.session.commit()
        popular_alimentos()
        assert Alimento.query.filter_by(nome="Pão francês").one().unidade_nome == "pão"
        assert Alimento.query.count() >= 50
