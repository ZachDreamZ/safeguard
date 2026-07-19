import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def render_terminal():
    html = Path(r"D:\workspace\safeguard\examples\terminal.html").resolve()
    out = Path(r"D:\workspace\safeguard\assets\terminal-preview.png")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        await page.goto(f"file:///{html.as_posix()}", wait_until="networkidle")
        await page.wait_for_timeout(2000)
        box = await page.locator(".term").bounding_box()
        await page.screenshot(path=str(out), clip={"x": box["x"]-40, "y": box["y"]-40, "width": box["width"]+80, "height": box["height"]+80})
        await browser.close()
    print(f"Terminal: {out} ({out.stat().st_size} bytes)")

async def render_arch():
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400">
  <rect width="800" height="400" fill="#0f172a" rx="8"/>
  <text x="400" y="45" text-anchor="middle" fill="#e2e8f0" font-family="sans-serif" font-size="20" font-weight="bold">safeguard Architecture</text>
  <rect x="80" y="90" width="200" height="60" rx="6" fill="#1e293b" stroke="#ef4444" stroke-width="2"/>
  <text x="180" y="125" text-anchor="middle" fill="#ef4444" font-family="monospace" font-size="13">os.environ</text>
  <rect x="360" y="90" width="200" height="60" rx="6" fill="#1e293b" stroke="#22c55e" stroke-width="2"/>
  <text x="460" y="125" text-anchor="middle" fill="#22c55e" font-family="monospace" font-size="13">Env() validator</text>
  <rect x="550" y="90" width="170" height="60" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="2"/>
  <text x="635" y="125" text-anchor="middle" fill="#38bdf8" font-family="monospace" font-size="12">Config object</text>
  <rect x="80" y="220" width="300" height="90" rx="6" fill="#2d1b1b" stroke="#ef4444" stroke-width="1" stroke-dasharray="4"/>
  <text x="230" y="255" text-anchor="middle" fill="#ef4444" font-family="monospace" font-size="13">✗ ValidationError raised</text>
  <text x="230" y="278" text-anchor="middle" fill="#64748b" font-family="monospace" font-size="11">Import fails — app never starts</text>
  <rect x="550" y="220" width="170" height="90" rx="6" fill="#1e293b" stroke="#22c55e" stroke-width="1"/>
  <text x="635" y="255" text-anchor="middle" fill="#22c55e" font-family="monospace" font-size="13">✓ Config ready</text>
  <text x="635" y="278" text-anchor="middle" fill="#64748b" font-family="monospace" font-size="11">env.PORT returns int</text>
  <line x1="280" y1="120" x2="360" y2="120" stroke="#64748b" stroke-width="2" marker-end="url(#a)"/>
  <line x1="560" y1="120" x2="550" y2="120" stroke="#64748b" stroke-width="2" marker-end="url(#a)"/>
  <line x1="460" y1="150" x2="230" y2="220" stroke="#ef4444" stroke-width="1.5" stroke-dasharray="4"/>
  <line x1="460" y1="150" x2="635" y2="220" stroke="#22c55e" stroke-width="1.5"/>
  <text x="340" y="188" text-anchor="middle" fill="#ef4444" font-family="monospace" font-size="11" transform="rotate(-25, 340, 188)">fails</text>
  <text x="550" y="188" text-anchor="middle" fill="#22c55e" font-family="monospace" font-size="11" transform="rotate(25, 550, 188)">passes</text>
  <defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="#64748b"/></marker></defs>
</svg>'''
    html = f"<!DOCTYPE html><html><body style='margin:0;background:#0f172a;'>{svg}</body></html>"
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 800, "height": 420})
        await page.set_content(html)
        await page.wait_for_timeout(1000)
        out = Path(r"D:\workspace\safeguard\assets\architecture.png")
        await page.screenshot(path=str(out))
        await browser.close()
    print(f"Arch: {out} ({out.stat().st_size} bytes)")

async def main():
    await render_terminal()
    await render_arch()

asyncio.run(main())
