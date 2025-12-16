import scrapy
import os
from scrapy_playwright.page import PageMethod

class QuotesScrollSpider(scrapy.Spider):
    name = "quotes_scroll"
    custom_settings = {
        'FEEDS': {
            'data/quotes_scroll.json': {
                'format': 'json',
                'overwrite': True
            },
        },
    }

    def start_requests(self):
        url = "https://quotes.toscrape.com/scroll"
        yield scrapy.Request(
            url,
            meta={
                "playwright": True,
                "playwright_include_page": True,
                "playwright_page_methods": [
                    PageMethod("wait_for_selector", "div.quote"),
                    # scrolling using javascript but its a robootic scorll
                    #PageMethod("evaluate", """
                    #     async () => {
                    #        for (let i = 0; i < 10; i++) {
                    #            window.scrollBy(0, document.body.scrollHeight);
                    #            await new Promise(resolve => setTimeout(resolve, 1000));
                    #        }
                    #    }
                    #"""),
                ],
                "playwright_page_init_callback": self.init_page,
            },
            callback=self.parse,
            errback=self.errback_close_page,
        )

    async def init_page(self, page):
                await page.route("**/*.{png,jpg,jpeg,gif,svg,css,woff,woff2}",
                         lambda route: route.abort())
                

    async def parse(self, response):
        
        page = response.meta["playwright_page"]
        js_path = os.path.join(os.path.dirname(__file__), "stealth_scroll.js")
        with open(js_path, "r") as f:
            scroll_js = f.read()
        
        # intial smooth
        await page.evaluate(scroll_js)

        # continuing the scrolling logic
        all_quotes = set()
        scroll_count = 0
        max_scrolls = 12

        while scroll_count < max_scrolls:
            
            await page.wait_for_selector(".quote", timeout=5000)


            quotes = await page.evaluate("""
                () => Array.from(document.querySelectorAll('.quote')).map(q => ({
                    text: q.querySelector('.text')?.textContent,
                    author: q.querySelector('.author')?.textContent,
                    tags: Array.from(q.querySelectorAll('.tag')).map(t => t.textContent)
                }))
            """)

            before_count = len(all_quotes)

            for quote in quotes:
                key = f"{quote['text']}|{quote['author']}"
                if key not in all_quotes:
                    all_quotes.add(key)
                    yield quote
            after_count = len(all_quotes)

            if after_count == before_count:
                break

            # going to the bottom to be certain that we loaded new items
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(2000)
            await page.evaluate(scroll_js)
            scroll_count += 1

        await page.close()
        



    async def errback_close_page(self, failure):
        page = failure.request.meta["playwright_page"]
        if page:
            await page.close()
            self.logger.info("Closed page in errback for %s", failure.request.url)