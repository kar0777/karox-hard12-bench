"""The official MCP client signs in as a hosted connector does (nothing known but the address) and works. client.py URL CODE"""
import asyncio, re, sys
from urllib.parse import parse_qs, urljoin, urlsplit
import httpx
from mcp import ClientSession
from mcp.client.auth import OAuthClientProvider
from mcp.client.streamable_http import streamablehttp_client
from mcp.shared.auth import OAuthClientMetadata
URL, CODE = sys.argv[1:3]; got = {}
class Mem:
    t = c = None
    async def get_tokens(self): return self.t
    async def set_tokens(self, t): self.t = t
    async def get_client_info(self): return self.c
    async def set_client_info(self, c): self.c = c
async def browser(url):
    print("sign-in page:", url.split("?")[0])
    async with httpx.AsyncClient() as h:
        p = await h.get(url); form = dict(re.findall(r"<input type=hidden name=(\w+) value='([^']*)'", p.text)); r = await h.post(urljoin(url, re.search(r"action=(\S+?)>", p.text)[1]), data={**form, "code": CODE})
        print("page", p.status_code, "approve", r.status_code); q = parse_qs(urlsplit(r.headers["location"]).query); got.update(code=q["code"][0], state=q.get("state", [None])[0])
async def back(): return got["code"], got["state"]
async def main():
    auth = OAuthClientProvider(server_url=URL, client_metadata=OAuthClientMetadata(client_name="Claude", redirect_uris=["https://claude.ai/api/mcp/auth_callback"], grant_types=["authorization_code", "refresh_token"], response_types=["code"], token_endpoint_auth_method="none"), storage=Mem(), redirect_handler=browser, callback_handler=back)
    async with streamablehttp_client(URL, auth=auth) as (r, w, _), ClientSession(r, w) as s:
        await s.initialize(); tools = [t.name for t in (await s.list_tools()).tools]; print("tools:", len(tools), tools[:12])
        shell = next(t for t in tools if "bash" in t or "shell" in t); a = await s.call_tool(shell, {"command": "echo it-works; pwd"}); text = a.content[0].text; print(shell, "->", text[:200]); assert "it-works" in text
    print("CONNECTED")
asyncio.run(main())
