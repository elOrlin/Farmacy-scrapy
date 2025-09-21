import pytest
from scrapy.http import HtmlResponse, Request
from ..spiders.ign import INGCrawler   # ajusta el import según tu estructura


@pytest.fixture
def spider():
    return INGCrawler()


def fake_response(url, body, spider):
    """Simula una respuesta HTTP para testear callbacks de Scrapy"""
    request = Request(url=url)
    response = HtmlResponse(url=url, request=request, body=body, encoding='utf-8')
    return response


def test_limpiar_texto(spider):
    texto_sucio = "\n Hola\tMundo\r ñandú"
    resultado = spider.limpiar_texto(texto_sucio)
    assert "Hola Mundo" in resultado
    assert "ñ" not in resultado  # caracteres no ASCII eliminados


def test_parse_news(spider):
    html = """
    <html>
        <h1 id="id_title"> Noticia PS5 </h1>
        <div id="id_text">Contenido de la noticia con <b>detalles</b>.</div>
    </html>
    """
    response = fake_response("https://latam.ign.com/news/test", html, spider)
    results = list(spider.parse_news(response))
    assert len(results) == 1
    item = results[0]
    assert item["titulo1"] == "Noticia PS5"
    assert "Contenido de la noticia" in item["contenido"]


def test_parse_review(spider):
    html = """
    <html>
        <h1 class="strong"> Review del juego </h1>
        <span class="side-wrapper side-wrapper hexagon-content">9.5</span>
    </html>
    """
    response = fake_response("https://latam.ign.com/review/test", html, spider)
    results = list(spider.parse_review(response))
    assert len(results) == 1
    item = results[0]
    assert item["titulo2"] == "Review del juego"
    assert item["calificacion"] == "9.5"


def test_parse_video(spider):
    html = """
    <html>
        <h1 class="title"> Nuevo tráiler PS5 </h1>
        <span class="publish-date">20 Septiembre 2025</span>
    </html>
    """
    response = fake_response("https://latam.ign.com/video/test", html, spider)
    results = list(spider.parse_video(response))
    assert len(results) == 1
    item = results[0]
    assert item["titulo3"] == "Nuevo tráiler PS5"
    assert "2025" in item["fecha_de_publicacion"]
