"""Browser Agent - Web automation using Playwright."""

import asyncio
import logging
from typing import Any, Optional

from playwright.async_api import async_playwright, Browser, Page, Playwright
from config.logging_config import logger


class BrowserAgent:
    """Browser automation agent using Playwright."""

    def __init__(self, headless: bool = True):
        self.headless = headless
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._page: Optional[Page] = None

    async def _ensure_browser(self) -> Page:
        """Ensure browser and page are initialized."""
        if self._playwright is None:
            self._playwright = await async_playwright().start()
        if self._browser is None:
            self._browser = await self._playwright.chromium.launch(headless=self.headless)
        if self._page is None:
            self._page = await self._browser.new_page()
        return self._page

    async def launch(self, headless: bool = True) -> str:
        """Launch the browser."""
        try:
            self.headless = headless
            await self._ensure_browser()
            logger.info("Browser launched (headless=%s)", headless)
            return "Browser launched successfully."
        except Exception as e:
            logger.exception("Failed to launch browser")
            raise RuntimeError(f"Failed to launch browser: {e}") from e

    async def close(self) -> str:
        """Close the browser."""
        try:
            if self._page:
                await self._page.close()
                self._page = None
            if self._browser:
                await self._browser.close()
                self._browser = None
            if self._playwright:
                await self._playwright.stop()
                self._playwright = None
            logger.info("Browser closed")
            return "Browser closed successfully."
        except Exception as e:
            logger.exception("Failed to close browser")
            raise RuntimeError(f"Failed to close browser: {e}") from e

    async def open_url(self, url: str) -> str:
        """Open a URL in the browser."""
        try:
            page = await self._ensure_browser()
            response = await page.goto(url, wait_until="networkidle", timeout=30000)
            title = await page.title()
            current_url = page.url
            logger.info("Opened URL: %s -> %s", url, current_url)
            return f"Opened: {title}\nURL: {current_url}\nStatus: {response.status if response else 'Unknown'}"
        except Exception as e:
            logger.exception("Failed to open URL: %s", url)
            raise RuntimeError(f"Failed to open URL: {e}") from e

    async def google_search(self, query: str) -> str:
        """Perform a Google search."""
        try:
            page = await self._ensure_browser()
            await page.goto("https://www.google.com", wait_until="domcontentloaded")
            await page.fill('textarea[name="q"]', query)
            await page.press('textarea[name="q"]', "Enter")
            await page.wait_for_load_state("domcontentloaded")
            await page.wait_for_selector("div#search", timeout=15000)

            results = await page.eval_on_selector_all(
                "div#search .g",
                "elements => elements.slice(0, 5).map(el => ({ title: el.querySelector('h3')?.innerText || '', url: el.querySelector('a')?.href || '', snippet: el.querySelector('VwiC3b')?.innerText || el.innerText.slice(0, 200) }))"
            )

            output = [f"Google Search Results for: {query}"]
            for i, r in enumerate(results, 1):
                if r.get("title"):
                    output.append(f"{i}. {r['title']}")
                    output.append(f"   URL: {r['url']}")
                    output.append(f"   Snippet: {r['snippet'][:200]}...")
                    output.append("")

            logger.info("Google search completed for: %s", query)
            return "\n".join(output)
        except Exception as e:
            logger.exception("Google search failed for: %s", query)
            raise RuntimeError(f"Google search failed: {e}") from e

    async def youtube_search(self, query: str) -> str:
        """Search YouTube."""
        try:
            page = await self._ensure_browser()
            await page.goto(f"https://www.youtube.com/results?search_query={query}", wait_until="domcontentloaded")
            await page.wait_for_selector("ytd-video-renderer", timeout=15000)

            results = await page.eval_on_selector_all(
                "ytd-video-renderer",
                "elements => elements.slice(0, 5).map(el => ({ title: el.querySelector('#video-title')?.innerText || '', url: el.querySelector('#video-title')?.href || '', channel: el.querySelector('#channel-name')?.innerText || '', views: el.querySelector('#metadata-line span')?.innerText || '' }))"
            )

            output = [f"YouTube Search Results for: {query}"]
            for i, r in enumerate(results, 1):
                if r.get("title"):
                    output.append(f"{i}. {r['title']}")
                    output.append(f"   URL: {r['url']}")
                    output.append(f"   Channel: {r['channel']}")
                    output.append(f"   Views: {r['views']}")
                    output.append("")

            logger.info("YouTube search completed for: %s", query)
            return "\n".join(output)
        except Exception as e:
            logger.exception("YouTube search failed for: %s", query)
            raise RuntimeError(f"YouTube search failed: {e}") from e

    async def go_back(self) -> str:
        """Navigate back."""
        try:
            page = await self._ensure_browser()
            await page.go_back(wait_until="networkidle")
            title = await page.title()
            logger.info("Navigated back to: %s", title)
            return f"Navigated back to: {title}"
        except Exception as e:
            logger.exception("Failed to go back")
            raise RuntimeError(f"Failed to go back: {e}") from e

    async def go_forward(self) -> str:
        """Navigate forward."""
        try:
            page = await self._ensure_browser()
            await page.go_forward(wait_until="networkidle")
            title = await page.title()
            logger.info("Navigated forward to: %s", title)
            return f"Navigated forward to: {title}"
        except Exception as e:
            logger.exception("Failed to go forward")
            raise RuntimeError(f"Failed to go forward: {e}") from e

    async def refresh(self) -> str:
        """Refresh the page."""
        try:
            page = await self._ensure_browser()
            await page.reload(wait_until="networkidle")
            title = await page.title()
            logger.info("Refreshed page: %s", title)
            return f"Refreshed: {title}"
        except Exception as e:
            logger.exception("Failed to refresh")
            raise RuntimeError(f"Failed to refresh: {e}") from e

    async def scroll_up(self, pixels: int = 500) -> str:
        """Scroll up."""
        try:
            page = await self._ensure_browser()
            await page.evaluate(f"window.scrollBy(0, -{pixels})")
            logger.info("Scrolled up by %d pixels", pixels)
            return f"Scrolled up by {pixels} pixels."
        except Exception as e:
            logger.exception("Failed to scroll up")
            raise RuntimeError(f"Failed to scroll up: {e}") from e

    async def scroll_down(self, pixels: int = 500) -> str:
        """Scroll down."""
        try:
            page = await self._ensure_browser()
            await page.evaluate(f"window.scrollBy(0, {pixels})")
            logger.info("Scrolled down by %d pixels", pixels)
            return f"Scrolled down by {pixels} pixels."
        except Exception as e:
            logger.exception("Failed to scroll down")
            raise RuntimeError(f"Failed to scroll down: {e}") from e

    async def click(self, selector: str) -> str:
        """Click an element."""
        try:
            page = await self._ensure_browser()
            await page.click(selector, timeout=10000)
            logger.info("Clicked element: %s", selector)
            return f"Clicked: {selector}"
        except Exception as e:
            logger.exception("Failed to click: %s", selector)
            raise RuntimeError(f"Failed to click: {e}") from e

    async def fill(self, selector: str, value: str) -> str:
        """Fill a form field."""
        try:
            page = await self._ensure_browser()
            await page.fill(selector, value, timeout=10000)
            logger.info("Filled %s with: %s", selector, value[:50])
            return f"Filled {selector} with: {value[:50]}"
        except Exception as e:
            logger.exception("Failed to fill: %s", selector)
            raise RuntimeError(f"Failed to fill: {e}") from e

    async def press_key(self, key: str) -> str:
        """Press a keyboard key."""
        try:
            page = await self._ensure_browser()
            await page.keyboard.press(key)
            logger.info("Pressed key: %s", key)
            return f"Pressed key: {key}"
        except Exception as e:
            logger.exception("Failed to press key: %s", key)
            raise RuntimeError(f"Failed to press key: {e}") from e

    async def wait_for(self, selector: str, timeout: int = 10000) -> str:
        """Wait for an element."""
        try:
            page = await self._ensure_browser()
            await page.wait_for_selector(selector, timeout=timeout)
            logger.info("Waited for element: %s", selector)
            return f"Element found: {selector}"
        except Exception as e:
            logger.exception("Failed to wait for: %s", selector)
            raise RuntimeError(f"Failed to wait for element: {e}") from e

    async def screenshot(self, path: str = "screenshot.png", full_page: bool = True) -> str:
        """Capture a screenshot."""
        try:
            page = await self._ensure_browser()
            await page.screenshot(path=path, full_page=full_page)
            logger.info("Screenshot saved to: %s", path)
            return f"Screenshot saved to: {path}"
        except Exception as e:
            logger.exception("Failed to take screenshot")
            raise RuntimeError(f"Failed to take screenshot: {e}") from e

    async def download(self, url: str, path: str) -> str:
        """Download a file."""
        try:
            page = await self._ensure_browser()
            async with page.expect_download() as download_info:
                await page.goto(url, wait_until="networkidle")
            download = await download_info.value
            await download.save_as(path)
            logger.info("Downloaded %s to %s", url, path)
            return f"Downloaded: {url} -> {path}"
        except Exception as e:
            logger.exception("Failed to download: %s", url)
            raise RuntimeError(f"Failed to download: {e}") from e

    async def upload(self, selector: str, file_path: str) -> str:
        """Upload a file."""
        try:
            page = await self._ensure_browser()
            await page.set_input_files(selector, file_path)
            logger.info("Uploaded %s to %s", file_path, selector)
            return f"Uploaded: {file_path} -> {selector}"
        except Exception as e:
            logger.exception("Failed to upload: %s", file_path)
            raise RuntimeError(f"Failed to upload: {e}") from e

    async def get_title(self) -> str:
        """Get page title."""
        try:
            page = await self._ensure_browser()
            title = await page.title()
            logger.info("Page title: %s", title)
            return title
        except Exception as e:
            logger.exception("Failed to get title")
            raise RuntimeError(f"Failed to get title: {e}") from e

    async def get_url(self) -> str:
        """Get current URL."""
        try:
            page = await self._ensure_browser()
            url = page.url
            logger.info("Current URL: %s", url)
            return url
        except Exception as e:
            logger.exception("Failed to get URL")
            raise RuntimeError(f"Failed to get URL: {e}") from e

    async def execute_js(self, script: str) -> str:
        """Execute JavaScript."""
        try:
            page = await self._ensure_browser()
            result = await page.evaluate(script)
            logger.info("Executed JS: %s", script[:100])
            return f"Result: {result}"
        except Exception as e:
            logger.exception("Failed to execute JS")
            raise RuntimeError(f"Failed to execute JS: {e}") from e

    async def new_tab(self, url: str = "") -> str:
        """Open a new tab."""
        try:
            await self._ensure_browser()
            new_page = await self._browser.new_page()
            if url:
                await new_page.goto(url, wait_until="networkidle")
            self._page = new_page
            title = await new_page.title()
            logger.info("New tab opened: %s", title)
            return f"New tab opened: {title}"
        except Exception as e:
            logger.exception("Failed to open new tab")
            raise RuntimeError(f"Failed to open new tab: {e}") from e

    async def close_tab(self) -> str:
        """Close current tab."""
        try:
            if self._page:
                await self._page.close()
                pages = self._browser.pages
                if pages:
                    self._page = pages[-1]
                else:
                    self._page = None
            logger.info("Tab closed")
            return "Tab closed."
        except Exception as e:
            logger.exception("Failed to close tab")
            raise RuntimeError(f"Failed to close tab: {e}") from e


_browser_agent: Optional[BrowserAgent] = None


def get_browser_agent(headless: bool = True) -> BrowserAgent:
    """Get or create the singleton browser agent."""
    global _browser_agent
    if _browser_agent is None:
        _browser_agent = BrowserAgent(headless=headless)
    return _browser_agent


async def run_browser_action(action: str, **kwargs) -> str:
    """Run a browser action by name."""
    agent = get_browser_agent()
    method = getattr(agent, action, None)
    if method is None:
        raise ValueError(f"Unknown browser action: {action}")
    return await method(**kwargs)


def run(prompt: str) -> str:
    """Run the browser agent with a user prompt."""
    logger.debug("Browser agent received prompt: %s", prompt[:100])

    prompt_lower = prompt.lower().strip()

    try:
        if "launch browser" in prompt_lower or "start browser" in prompt_lower:
            headless = "visible" not in prompt_lower
            return asyncio.run(get_browser_agent(headless=headless).launch(headless))

        if "close browser" in prompt_lower or "quit browser" in prompt_lower:
            return asyncio.run(get_browser_agent().close())

        if prompt_lower.startswith("open "):
            url = prompt[5:].strip()
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            return asyncio.run(get_browser_agent().open_url(url))

        if "google search" in prompt_lower or "search google" in prompt_lower:
            query = prompt_lower.replace("google search", "").replace("search google", "").strip()
            if not query:
                query = prompt
            return asyncio.run(get_browser_agent().google_search(query))

        if "youtube search" in prompt_lower or "search youtube" in prompt_lower:
            query = prompt_lower.replace("youtube search", "").replace("search youtube", "").strip()
            if not query:
                query = prompt
            return asyncio.run(get_browser_agent().youtube_search(query))

        if "go back" in prompt_lower or "back" == prompt_lower:
            return asyncio.run(get_browser_agent().go_back())

        if "go forward" in prompt_lower or "forward" == prompt_lower:
            return asyncio.run(get_browser_agent().go_forward())

        if "refresh" in prompt_lower or "reload" in prompt_lower:
            return asyncio.run(get_browser_agent().refresh())

        if "scroll up" in prompt_lower:
            return asyncio.run(get_browser_agent().scroll_up())

        if "scroll down" in prompt_lower:
            return asyncio.run(get_browser_agent().scroll_down())

        if prompt_lower.startswith("click "):
            selector = prompt[6:].strip()
            return asyncio.run(get_browser_agent().click(selector))

        if prompt_lower.startswith("fill "):
            parts = prompt[5:].strip().split(" ", 1)
            if len(parts) == 2:
                return asyncio.run(get_browser_agent().fill(parts[0], parts[1]))
            return "Usage: fill <selector> <value>"

        if prompt_lower.startswith("press "):
            key = prompt[6:].strip()
            return asyncio.run(get_browser_agent().press_key(key))

        if prompt_lower.startswith("wait for "):
            selector = prompt[9:].strip()
            return asyncio.run(get_browser_agent().wait_for(selector))

        if "screenshot" in prompt_lower:
            path = "screenshot.png"
            if "save as" in prompt_lower:
                path = prompt_lower.split("save as")[1].strip()
            return asyncio.run(get_browser_agent().screenshot(path))

        if prompt_lower.startswith("download "):
            parts = prompt[9:].strip().split(" ", 1)
            if len(parts) == 2:
                return asyncio.run(get_browser_agent().download(parts[0], parts[1]))
            return "Usage: download <url> <path>"

        if prompt_lower.startswith("upload "):
            parts = prompt[7:].strip().split(" ", 1)
            if len(parts) == 2:
                return asyncio.run(get_browser_agent().upload(parts[0], parts[1]))
            return "Usage: upload <selector> <file_path>"

        if "title" in prompt_lower:
            return asyncio.run(get_browser_agent().get_title())

        if "url" in prompt_lower or "current url" in prompt_lower:
            return asyncio.run(get_browser_agent().get_url())

        if prompt_lower.startswith("execute js ") or prompt_lower.startswith("run js "):
            script = prompt.split(" ", 2)[-1]
            return asyncio.run(get_browser_agent().execute_js(script))

        if "new tab" in prompt_lower:
            url = ""
            if "open " in prompt_lower:
                url = prompt_lower.split("open")[1].strip()
            return asyncio.run(get_browser_agent().new_tab(url))

        if "close tab" in prompt_lower:
            return asyncio.run(get_browser_agent().close_tab())

    except Exception as e:
        logger.exception("Browser agent error")
        return f"Browser error: {e}"

    return "Unknown browser command. Try: launch browser, open <url>, google search <query>, youtube search <query>, click <selector>, fill <selector> <value>, scroll up/down, screenshot, etc."