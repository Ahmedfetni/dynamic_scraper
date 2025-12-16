import scrapy
from scrapy_playwright.page import PageMethod
import os

class QuotesJsSpider(scrapy.Spider):

    name = "quotes_js"
    custom_settings = {
        'FEEDS': {
            'data/quotes_js.json': {
                'format': 'json',
                'overwrite': True
            },
            
        },
    }
    # called before naviagtation 
    def playwright_page_init(self,page):
        script_path = os.path.join(os.path.dirname(__file__), "stealth.js")
        with open(script_path, "r") as f:
            stealth_js = f.read()
        return page.add_init_script(stealth_js)
    
    def start_requests(self):
        urls= [
            "https://quotes.toscrape.com/js",
            "https://quotes.toscrape.com/js/page/2/",
            "https://quotes.toscrape.com/js/page/3/",
        ]
        for url in urls:
            yield scrapy.Request(
                url,
                meta={
                    "playwright": True, # so we pass it to the playwright handler
                    "playwright_include_page": True,
                    "playwright_page_methods": [
                        # waiting for quotes to load
                        PageMethod("wait_for_selector", "div.quote"),
                        # we evaluate the title of the page
                        PageMethod("evaluate", "document.title"),
                    ],
                    "playwright_page_init": self.playwright_page_init,
                },
                callback=self.parse,
                errback=self.errback_close_page,
            )
    async def parse(self, response):
        page = response.meta["playwright_page"]
        for quote in response.css("div.quote"):
            yield {
                "text": quote.css("span.text::text").get(),
                "author": quote.css("small.author::text").get(),
                "tags": quote.css("div.tags a.tag::text").getall(),
            }
        await page.close()
        self.logger.info("Closed page for %s", response.url)

    async def errback_close_page(self, failure):
        page = failure.request.meta["playwright_page"]
        if page:
            await page.close()
        self.logger.warning("Closed page in errback for %s", failure.request.url)

