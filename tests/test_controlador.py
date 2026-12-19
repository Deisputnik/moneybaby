

def test_puede_gastar_eleven():
    import herramientas.controlador as c
    assert c.puede_gastar_eleven({"musica_de": "ep10"})
    assert c.puede_gastar_eleven({"gasto_eleven": True})
    assert not c.puede_gastar_eleven({})
    assert not c.puede_gastar_eleven({"gasto_eleven": "si"})
