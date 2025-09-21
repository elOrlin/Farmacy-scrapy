from scrapy.item import Field
from scrapy.item import Item
from scrapy.spiders import CrawlSpider, Rule
from scrapy.linkextractors import LinkExtractor
from scrapy.loader import ItemLoader
import re
from itemloaders.processors import MapCompose


class Articulo(Item):
    titulo1 = Field()
    contenido = Field()


class Review(Item):
    titulo2 = Field()
    calificacion = Field()


class Video(Item):
    titulo3 = Field()
    fecha_de_publicacion = Field()


class INGCrawler(CrawlSpider):
    name = 'ign'
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 13_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0',
        'CLOSESPIDER_PAGECOUNT': 60
    }

    allowed_domains = ['latam.ign.com']

    download_delay = 1

    start_urls = ['https://latam.ign.com/se/?model=article&q=ps5']

    rules = (
        Rule(LinkExtractor(allow=r'type='), follow=True),
        Rule(LinkExtractor(allow=r'/&page=\d+'), follow=True),

        Rule(LinkExtractor(allow=r'/review/'), callback='parse_review', follow=False),
        Rule(LinkExtractor(allow=r'/video/'), callback='parse_video', follow=False),
        Rule(LinkExtractor(allow=r'/news/'), callback='parse_news', follow=False),
    )

    def limpiar_texto(self, texto):
        nuevoTexto = texto.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ').strip()
        resultado = re.sub(r'[^\x00-\x7F]+', '', nuevoTexto)
        return resultado

    def parse_news(self, response):
        item = ItemLoader(Articulo(), response)
        item.add_xpath('titulo1', '//h1[@id="id_title"]/text()', MapCompose(self.limpiar_texto))
        item.add_xpath('contenido', '//div[@id="id_text"]//*/text()', MapCompose(self.limpiar_texto))

        yield item.load_item()

    def parse_review(self, response):
        item = ItemLoader(Review(), response)
        item.add_xpath('titulo2', '//h1[@class="strong"]/text()', MapCompose(self.limpiar_texto))
        item.add_xpath('calificacion', '//span[@class="side-wrapper side-wrapper hexagon-content"]/text()', MapCompose(self.limpiar_texto))

        yield item.load_item()

    def parse_video(self, response):
        item = ItemLoader(Video(), response)
        item.add_xpath('titulo3', '//h1[contains(@class, "title")]/text()', MapCompose(self.limpiar_texto))
        item.add_xpath('fecha_de_publicacion', '//span[contains(@class, "publish-date")]/text()', MapCompose(self.limpiar_texto))

        yield item.load_item()
